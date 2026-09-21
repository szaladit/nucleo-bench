import time

import cv2
import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import DataLoader

from models.input_adapter import DEFAULT_INPUT_ADAPTER
from pipeline.training.stardist_targets import build_stardist_targets
from utils.csv_logging import append_train_metric_rows
from utils.progress import format_elapsed, print_progress


class DiceLoss(nn.Module):
    def forward(self, pred, target, eps=1e-6):
        pred = torch.sigmoid(pred)

        pred = pred.reshape(-1)
        target = target.reshape(-1)

        intersection = (pred * target).sum()
        dice = (2.0 * intersection + eps) / (pred.sum() + target.sum() + eps)

        return 1.0 - dice


def get_nuclei_logits(prediction):
    if isinstance(prediction, dict):
        return prediction["nuclei_logits"]

    return prediction


def _distance_map_from_instance_mask(instance_mask):
    instance_mask = np.asarray(instance_mask)
    distance_map = np.zeros(instance_mask.shape, dtype=np.float32)

    for instance_id in np.unique(instance_mask):
        if instance_id == 0:
            continue

        current_instance = (instance_mask == instance_id).astype(np.uint8)
        current_distance = cv2.distanceTransform(current_instance, cv2.DIST_L2, 5)
        max_distance = current_distance.max()
        if max_distance > 0:
            current_distance = current_distance / max_distance
        distance_map = np.maximum(distance_map, current_distance)

    return distance_map


def build_distance_targets(masks, instance_masks=None):
    distance_maps = []

    if instance_masks is None:
        instance_masks = masks

    for index in range(instance_masks.shape[0]):
        instance_mask = instance_masks[index].detach().cpu().numpy()
        if instance_mask.ndim == 3:
            instance_mask = instance_mask[0]
        distance_maps.append(_distance_map_from_instance_mask(instance_mask))

    distance_maps = np.stack(distance_maps)
    distance_maps = np.expand_dims(distance_maps, axis=1)
    return torch.from_numpy(distance_maps).to(
        device=masks.device,
        dtype=masks.dtype,
    )


def compute_loss(
    pred,
    target,
    instance_masks=None,
    distance_loss_weight=1.0,
    stardist_probability_loss_weight=1.0,
    stardist_distance_loss_weight=0.2,
    stardist_background_reg=1e-4,
):
    if isinstance(pred, dict):
        nuclei_logits = pred["nuclei_logits"]
        if "radial_distances" in pred:
            radial_predictions = pred["radial_distances"]
            probability_target, radial_target = build_stardist_targets(
                target,
                instance_masks,
                radial_predictions.shape[1],
            )
            probability_loss = BCE_LOSS(nuclei_logits, probability_target)
            foreground = (probability_target > 0).to(radial_predictions.dtype)
            foreground_error = (
                torch.abs(radial_predictions - radial_target) * foreground
            ).mean() / foreground.mean().clamp_min(1e-6)
            background_error = (
                torch.abs(radial_predictions) * (1.0 - foreground)
            ).mean()
            radial_loss = foreground_error + stardist_background_reg * background_error
            return (
                stardist_probability_loss_weight * probability_loss
                + stardist_distance_loss_weight * radial_loss
            )
        distance_logits = pred["distance_logits"]
        distance_target = build_distance_targets(target, instance_masks)

        nuclei_loss = BCE_LOSS(nuclei_logits, target) + DICE_LOSS(nuclei_logits, target)
        distance_loss = DISTANCE_LOSS(torch.sigmoid(distance_logits), distance_target)
        return nuclei_loss + distance_loss_weight * distance_loss

    return BCE_LOSS(pred, target) + DICE_LOSS(pred, target)


BCE_LOSS = nn.BCEWithLogitsLoss()
DICE_LOSS = DiceLoss()
DISTANCE_LOSS = nn.MSELoss()


class InstanceTargetDataset:
    def __init__(self, dataset):
        self.dataset = dataset

    def __len__(self):
        return len(self.dataset)

    def __getitem__(self, idx):
        image, mask = self.dataset[idx]
        instance_mask = self.dataset.load_instance_mask(idx)
        if instance_mask is None:
            instance_mask = mask

        return image, mask, instance_mask


def collate_samples(batch):
    if len(batch[0]) == 3:
        images, masks, instance_masks = zip(*batch)
        images = [DEFAULT_INPUT_ADAPTER.prepare_image(image) for image in images]
        masks = [DEFAULT_INPUT_ADAPTER.prepare_mask(mask) for mask in masks]
        instance_masks = [
            DEFAULT_INPUT_ADAPTER.prepare_mask(instance_mask)
            for instance_mask in instance_masks
        ]
        return (
            torch.stack(images),
            torch.stack(masks),
            torch.stack(instance_masks),
        )

    return DEFAULT_INPUT_ADAPTER.prepare_batch(batch)


def create_data_loader(dataset, batch_size, shuffle, include_instance_masks=False):
    if include_instance_masks:
        dataset = InstanceTargetDataset(dataset)

    return DataLoader(
        dataset,
        batch_size=batch_size,
        shuffle=shuffle,
        collate_fn=collate_samples,
    )


def train_one_epoch(
    model,
    loader,
    optimizer,
    device,
    epoch,
    output_paths,
    resource_monitor_cls,
    resource_sample_interval,
    distance_loss_weight=1.0,
    stardist_probability_loss_weight=1.0,
    stardist_distance_loss_weight=0.2,
    stardist_background_reg=1e-4,
):
    model.train()

    total_loss = 0.0
    total_steps = len(loader)
    rows = []
    start_time = time.perf_counter()
    monitor = resource_monitor_cls(
        output_paths["train_resource_usage"],
        epoch=epoch,
        sample_interval=resource_sample_interval,
    )
    monitor.start()

    print_progress(0, total_steps, prefix="Training batches", suffix="Elapsed Time: 0.0s")

    for step, batch in enumerate(loader, start=1):
        if len(batch) == 3:
            images, masks, instance_masks = batch
            instance_masks = instance_masks.to(device)
        else:
            images, masks = batch
            instance_masks = None

        images = images.to(device)
        masks = masks.to(device)

        pred = model(images)
        loss = compute_loss(
            pred,
            masks,
            instance_masks=instance_masks,
            distance_loss_weight=distance_loss_weight,
            stardist_probability_loss_weight=stardist_probability_loss_weight,
            stardist_distance_loss_weight=stardist_distance_loss_weight,
            stardist_background_reg=stardist_background_reg,
        )

        optimizer.zero_grad()
        loss.backward()
        optimizer.step()

        total_loss += loss.item()
        monitor.sample(step)
        rows.append({
            "index": step,
            "epoch": epoch,
            "loss": loss.item(),
        })

        print_progress(
            step,
            total_steps,
            prefix="Training batches",
            suffix=f"Elapsed Time: {format_elapsed(time.perf_counter() - start_time)}",
        )

    append_train_metric_rows(rows, output_paths["train_metrics"])
    monitor.stop(total_steps)

    return total_loss / total_steps


def save_checkpoint(model, optimizer, epoch, path):
    torch.save({
        "epoch": epoch,
        "model_state": model.state_dict(),
        "optimizer_state": optimizer.state_dict(),
    }, path)


def load_checkpoint(model, path, device, optimizer=None):
    checkpoint = torch.load(path, map_location=device)

    if isinstance(checkpoint, dict) and "model_state" in checkpoint:
        model.load_state_dict(checkpoint["model_state"])
        if optimizer is not None and "optimizer_state" in checkpoint:
            optimizer.load_state_dict(checkpoint["optimizer_state"])
        return checkpoint.get("epoch")

    model.load_state_dict(checkpoint)
    return None
