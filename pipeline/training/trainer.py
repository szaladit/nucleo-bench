import time

import cv2
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import DataLoader, Sampler

from models.input_adapter import DEFAULT_INPUT_ADAPTER
from pipeline.training.hovernet_targets import build_hovernet_targets
from pipeline.training.cellpose_targets import build_cellpose_targets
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


def _hovernet_dice_loss(class_probabilities, target_classes, smooth=1e-3):
    target_one_hot = F.one_hot(
        target_classes,
        num_classes=class_probabilities.shape[1],
    )
    target_one_hot = target_one_hot.permute(0, 3, 1, 2).to(class_probabilities.dtype)
    intersection = torch.sum(class_probabilities * target_one_hot, dim=(0, 2, 3))
    prediction_sum = torch.sum(class_probabilities, dim=(0, 2, 3))
    target_sum = torch.sum(target_one_hot, dim=(0, 2, 3))
    return torch.sum(
        1.0 - (2.0 * intersection + smooth) / (
            prediction_sum + target_sum + smooth
        )
    )


def _hovernet_gradient_loss(prediction, target, nuclei_target):
    coordinates = torch.arange(
        -2,
        3,
        dtype=prediction.dtype,
        device=prediction.device,
    )
    horizontal, vertical = torch.meshgrid(coordinates, coordinates, indexing="ij")
    denominator = horizontal.square() + vertical.square() + 1e-15
    horizontal_kernel = (horizontal / denominator).reshape(1, 1, 5, 5)
    vertical_kernel = (vertical / denominator).reshape(1, 1, 5, 5)

    def gradients(values):
        horizontal_gradient = F.conv2d(
            values[:, 0:1],
            horizontal_kernel,
            padding=2,
        )
        vertical_gradient = F.conv2d(
            values[:, 1:2],
            vertical_kernel,
            padding=2,
        )
        return torch.cat([horizontal_gradient, vertical_gradient], dim=1)

    focus = (nuclei_target > 0).to(prediction.dtype).unsqueeze(1).expand(-1, 2, -1, -1)
    squared_error = (gradients(prediction) - gradients(target)).square() * focus
    return squared_error.sum() / focus.sum().clamp_min(1e-8)


def _compute_hovernet_loss(
    prediction,
    target,
    instance_masks,
    np_ce_weight,
    np_dice_weight,
    hv_mse_weight,
    hv_msge_weight,
    target_min_size,
):
    class_logits = prediction["nuclei_class_logits"]
    hover_prediction = prediction["hover_map"]
    nuclei_target, hover_target = build_hovernet_targets(
        target,
        instance_masks,
        hover_prediction.shape[-2:],
        min_size=target_min_size,
    )
    class_probabilities = torch.softmax(class_logits, dim=1)
    nuclei_cross_entropy = F.cross_entropy(class_logits, nuclei_target)
    nuclei_dice = _hovernet_dice_loss(class_probabilities, nuclei_target)
    hover_mse = F.mse_loss(hover_prediction, hover_target)
    hover_msge = _hovernet_gradient_loss(
        hover_prediction,
        hover_target,
        nuclei_target,
    )
    return (
        np_ce_weight * nuclei_cross_entropy
        + np_dice_weight * nuclei_dice
        + hv_mse_weight * hover_mse
        + hv_msge_weight * hover_msge
    )


def _compute_cellpose_loss(
    prediction,
    target,
    instance_masks,
    flow_loss_weight,
    probability_loss_weight,
):
    probability_target, flow_target = build_cellpose_targets(target, instance_masks)
    flow_loss = F.mse_loss(prediction["flow_map"], 5.0 * flow_target)
    probability_loss = F.binary_cross_entropy_with_logits(
        prediction["nuclei_logits"],
        probability_target,
    )
    return flow_loss_weight * flow_loss + probability_loss_weight * probability_loss


def _compute_cellvit_loss(
    prediction,
    target,
    instance_masks,
    binary_ce_weight,
    binary_dice_weight,
    hv_mse_weight,
    hv_msge_weight,
    type_ce_weight,
    type_dice_weight,
    type_masks,
):
    binary_logits = prediction["cellvit_binary_logits"]
    hover_prediction = prediction["hover_map"]
    nuclei_target, hover_target = build_hovernet_targets(
        target,
        instance_masks,
        hover_prediction.shape[-2:],
        min_size=0,
    )
    binary_probabilities = torch.softmax(binary_logits, dim=1)
    total = (
        binary_ce_weight * F.cross_entropy(binary_logits, nuclei_target)
        + binary_dice_weight * _hovernet_dice_loss(
            binary_probabilities,
            nuclei_target,
        )
        + hv_mse_weight * F.mse_loss(hover_prediction, hover_target)
        + hv_msge_weight * _hovernet_gradient_loss(
            hover_prediction,
            hover_target,
            nuclei_target,
        )
    )
    if type_ce_weight > 0 or type_dice_weight > 0:
        type_logits = prediction["nuclei_type_logits"]
        if type_masks is None:
            raise ValueError(
                "Typed CellViT loss requires dataset-provided nuclei type masks."
            )
        type_target = type_masks[:, 0].to(dtype=torch.long)
        target_height, target_width = type_logits.shape[-2:]
        height, width = type_target.shape[-2:]
        top = (height - target_height) // 2
        left = (width - target_width) // 2
        type_target = type_target[
            ...,
            top : top + target_height,
            left : left + target_width,
        ]
        if int(type_target.max()) >= type_logits.shape[1]:
            raise ValueError(
                "CellViT nuclei type target contains a class outside the configured type head."
            )
        type_probabilities = torch.softmax(type_logits, dim=1)
        total = total + type_ce_weight * F.cross_entropy(
            type_logits,
            type_target,
        ) + type_dice_weight * _hovernet_dice_loss(
            type_probabilities,
            type_target,
        )
    return total


def compute_loss(
    pred,
    target,
    instance_masks=None,
    distance_loss_weight=1.0,
    stardist_probability_loss_weight=1.0,
    stardist_distance_loss_weight=0.2,
    stardist_background_reg=1e-4,
    hovernet_np_ce_weight=1.0,
    hovernet_np_dice_weight=1.0,
    hovernet_hv_mse_weight=1.0,
    hovernet_hv_msge_weight=1.0,
    hovernet_target_min_size=30,
    cellpose_flow_loss_weight=0.5,
    cellpose_probability_loss_weight=1.0,
    cellvit_binary_ce_weight=1.0,
    cellvit_binary_dice_weight=1.0,
    cellvit_hv_mse_weight=2.5,
    cellvit_hv_msge_weight=8.0,
    cellvit_type_ce_weight=0.0,
    cellvit_type_dice_weight=0.0,
    type_masks=None,
):
    if isinstance(pred, dict):
        nuclei_logits = pred["nuclei_logits"]
        if "cellvit_binary_logits" in pred:
            return _compute_cellvit_loss(
                pred,
                target,
                instance_masks,
                cellvit_binary_ce_weight,
                cellvit_binary_dice_weight,
                cellvit_hv_mse_weight,
                cellvit_hv_msge_weight,
                cellvit_type_ce_weight,
                cellvit_type_dice_weight,
                type_masks,
            )
        if "hover_map" in pred:
            return _compute_hovernet_loss(
                pred,
                target,
                instance_masks,
                hovernet_np_ce_weight,
                hovernet_np_dice_weight,
                hovernet_hv_mse_weight,
                hovernet_hv_msge_weight,
                hovernet_target_min_size,
            )
        if "flow_map" in pred:
            return _compute_cellpose_loss(
                pred,
                target,
                instance_masks,
                cellpose_flow_loss_weight,
                cellpose_probability_loss_weight,
            )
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
    def __init__(self, dataset, include_type_masks=False):
        self.dataset = dataset
        self.include_type_masks = bool(include_type_masks)

    def __len__(self):
        return len(self.dataset)

    def __getitem__(self, idx):
        image, mask = self.dataset[idx]
        instance_mask = self.dataset.load_instance_mask(idx)
        if instance_mask is None:
            instance_mask = mask

        if not self.include_type_masks:
            return image, mask, instance_mask
        type_mask = self.dataset.load_type_mask(idx)
        if type_mask is None:
            raise ValueError(
                "Typed CellViT training requires a type mask for every sample."
            )
        return image, mask, instance_mask, type_mask


def collate_samples(batch):
    if len(batch[0]) == 4:
        images, masks, instance_masks, type_masks = zip(*batch)
        return (
            torch.stack([DEFAULT_INPUT_ADAPTER.prepare_image(image) for image in images]),
            torch.stack([DEFAULT_INPUT_ADAPTER.prepare_mask(mask) for mask in masks]),
            torch.stack([
                DEFAULT_INPUT_ADAPTER.prepare_mask(instance_mask)
                for instance_mask in instance_masks
            ]),
            torch.stack([
                DEFAULT_INPUT_ADAPTER.prepare_mask(type_mask)
                for type_mask in type_masks
            ]),
        )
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


class EpochBatchSampler(Sampler):
    """An exact batch budget, drawing seeded permutations of the full dataset.

    A fresh permutation is drawn only after exhausting the preceding one.
    Small datasets cycle as needed, always producing full batches.
    """

    def __init__(self, dataset_size, batch_size, steps, seed):
        if dataset_size <= 0:
            raise ValueError("Cannot train on an empty dataset.")
        if batch_size <= 0 or steps <= 0:
            raise ValueError("Batch size and steps must be positive.")
        self.dataset_size = dataset_size
        self.batch_size = batch_size
        self.steps = steps
        self.seed = seed
        self.epoch = 0

    def set_epoch(self, epoch):
        self.epoch = epoch

    def __len__(self):
        return self.steps

    def __iter__(self):
        generator = torch.Generator().manual_seed(self.seed + self.epoch)
        indices = iter(())
        for _ in range(self.steps):
            batch = []
            while len(batch) < self.batch_size:
                try:
                    batch.append(next(indices))
                except StopIteration:
                    indices = iter(torch.randperm(self.dataset_size, generator=generator).tolist())
            yield batch


def create_data_loader(
    dataset,
    batch_size,
    shuffle,
    include_instance_masks=False,
    include_type_masks=False,
    steps_per_epoch=0,
    training_seed=None,
):
    if include_instance_masks:
        dataset = InstanceTargetDataset(
            dataset,
            include_type_masks=include_type_masks,
        )

    generator = None if training_seed is None else torch.Generator().manual_seed(training_seed)
    if steps_per_epoch:
        return DataLoader(
            dataset,
            batch_sampler=EpochBatchSampler(
                len(dataset), batch_size, steps_per_epoch,
                42 if training_seed is None else training_seed,
            ),
            collate_fn=collate_samples,
            generator=generator,
        )
    return DataLoader(
        dataset,
        batch_size=batch_size,
        shuffle=shuffle,
        collate_fn=collate_samples,
        generator=generator,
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
    hovernet_np_ce_weight=1.0,
    hovernet_np_dice_weight=1.0,
    hovernet_hv_mse_weight=1.0,
    hovernet_hv_msge_weight=1.0,
    hovernet_target_min_size=30,
    cellpose_flow_loss_weight=0.5,
    cellpose_probability_loss_weight=1.0,
    cellvit_binary_ce_weight=1.0,
    cellvit_binary_dice_weight=1.0,
    cellvit_hv_mse_weight=2.5,
    cellvit_hv_msge_weight=8.0,
    cellvit_type_ce_weight=0.0,
    cellvit_type_dice_weight=0.0,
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
        type_masks = None
        if len(batch) == 4:
            images, masks, instance_masks, type_masks = batch
            instance_masks = instance_masks.to(device)
            type_masks = type_masks.to(device)
        elif len(batch) == 3:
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
            hovernet_np_ce_weight=hovernet_np_ce_weight,
            hovernet_np_dice_weight=hovernet_np_dice_weight,
            hovernet_hv_mse_weight=hovernet_hv_mse_weight,
            hovernet_hv_msge_weight=hovernet_hv_msge_weight,
            hovernet_target_min_size=hovernet_target_min_size,
            cellpose_flow_loss_weight=cellpose_flow_loss_weight,
            cellpose_probability_loss_weight=cellpose_probability_loss_weight,
            cellvit_binary_ce_weight=cellvit_binary_ce_weight,
            cellvit_binary_dice_weight=cellvit_binary_dice_weight,
            cellvit_hv_mse_weight=cellvit_hv_mse_weight,
            cellvit_hv_msge_weight=cellvit_hv_msge_weight,
            cellvit_type_ce_weight=cellvit_type_ce_weight,
            cellvit_type_dice_weight=cellvit_type_dice_weight,
            type_masks=type_masks,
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

    if isinstance(checkpoint, dict) and "desc" in checkpoint:
        state_dict = checkpoint["desc"]
        if state_dict and all(key.startswith("module.") for key in state_dict):
            state_dict = {
                key.removeprefix("module."): value
                for key, value in state_dict.items()
            }
        model.load_state_dict(state_dict)
        return checkpoint.get("epoch")

    model.load_state_dict(checkpoint)
    return None
