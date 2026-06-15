import time

import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import DataLoader

from preprocessing.normalization import normalize
from utils.csv_logging import append_metric_rows
from utils.progress import format_elapsed, print_progress


class DiceLoss(nn.Module):
    def forward(self, pred, target, eps=1e-6):
        pred = torch.sigmoid(pred)

        pred = pred.reshape(-1)
        target = target.reshape(-1)

        intersection = (pred * target).sum()
        dice = (2.0 * intersection + eps) / (pred.sum() + target.sum() + eps)

        return 1.0 - dice


def compute_loss(pred, target):
    return BCE_LOSS(pred, target) + DICE_LOSS(pred, target)


BCE_LOSS = nn.BCEWithLogitsLoss()
DICE_LOSS = DiceLoss()


def preprocess_sample(image, mask):
    image = normalize(image)
    mask = mask.astype(np.float32)

    if image.ndim == 3:
        image = np.transpose(image, (2, 0, 1))

    image = torch.tensor(image, dtype=torch.float32)
    mask = torch.tensor(mask, dtype=torch.float32)

    if mask.ndim == 2:
        mask = mask.unsqueeze(0)

    return image, mask


def collate_samples(batch):
    images, masks = zip(*batch)
    batch = [preprocess_sample(image, mask) for image, mask in zip(images, masks)]
    images, masks = zip(*batch)

    return torch.stack(images), torch.stack(masks)


def create_data_loader(dataset, batch_size, shuffle):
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
    split,
    output_paths,
    resource_monitor_cls,
    resource_sample_interval,
):
    model.train()

    total_loss = 0.0
    total_steps = len(loader)
    rows = []
    start_time = time.perf_counter()
    monitor = resource_monitor_cls(
        output_paths["resource_usage"],
        stage="train",
        split=split,
        epoch=epoch,
        sample_interval=resource_sample_interval,
    )
    monitor.start()

    print_progress(0, total_steps, prefix="Training", suffix="Elapsed Time: 0.0s")

    for step, (images, masks) in enumerate(loader, start=1):
        images = images.to(device)
        masks = masks.to(device)

        pred = model(images)
        loss = compute_loss(pred, masks)

        optimizer.zero_grad()
        loss.backward()
        optimizer.step()

        total_loss += loss.item()
        monitor.sample(step)
        rows.append({
            "stage": "train",
            "split": split,
            "epoch": epoch,
            "step": step,
            "metric": "loss",
            "value": loss.item(),
        })

        print_progress(
            step,
            total_steps,
            prefix="Training",
            suffix=f"Elapsed Time: {format_elapsed(time.perf_counter() - start_time)}",
        )

    append_metric_rows(rows, output_paths["train_metrics"])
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
