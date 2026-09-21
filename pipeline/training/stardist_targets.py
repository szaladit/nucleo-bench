import cv2
import numpy as np
import torch


def normalized_edt(instance_mask):
    """Normalized per-instance Euclidean distance transform used as object probability."""
    labels = np.asarray(instance_mask)
    probability = np.zeros(labels.shape, dtype=np.float32)
    for instance_id in np.unique(labels):
        if instance_id == 0:
            continue
        current = (labels == instance_id).astype(np.uint8)
        distance = cv2.distanceTransform(current, cv2.DIST_L2, 5)
        maximum = float(distance.max())
        if maximum > 0:
            probability[current > 0] = distance[current > 0] / maximum
    return probability


def star_distances(instance_mask, n_rays):
    """Compute radial boundary distances for every foreground pixel."""
    labels = np.asarray(instance_mask)
    if labels.ndim != 2:
        raise ValueError("StarDist targets require a two-dimensional instance mask.")
    if n_rays < 3:
        raise ValueError("StarDist requires at least three rays.")

    height, width = labels.shape
    output = np.zeros((n_rays, height, width), dtype=np.float32)
    rows, columns = np.nonzero(labels > 0)
    if len(rows) == 0:
        return output
    source_labels = labels[rows, columns]
    maximum_steps = int(np.ceil(np.hypot(height, width))) + 2

    for ray in range(n_rays):
        angle = 2.0 * np.pi * ray / n_rays
        row_step = np.sin(angle)
        column_step = np.cos(angle)
        active = np.ones(len(rows), dtype=bool)
        distances = np.zeros(len(rows), dtype=np.float32)
        for step in range(1, maximum_steps + 1):
            if not active.any():
                break
            active_indices = np.flatnonzero(active)
            sampled_rows = np.rint(rows[active_indices] + step * row_step).astype(np.int64)
            sampled_columns = np.rint(columns[active_indices] + step * column_step).astype(np.int64)
            inside = (
                (sampled_rows >= 0)
                & (sampled_rows < height)
                & (sampled_columns >= 0)
                & (sampled_columns < width)
            )
            same_instance = np.zeros(len(active_indices), dtype=bool)
            valid = np.flatnonzero(inside)
            same_instance[valid] = (
                labels[sampled_rows[valid], sampled_columns[valid]]
                == source_labels[active_indices[valid]]
            )
            finished = active_indices[~same_instance]
            if len(finished):
                correction = 1.0 - 0.5 / max(abs(row_step), abs(column_step))
                distances[finished] = max(step - correction, 0.5)
                active[finished] = False
        distances[active] = float(maximum_steps)
        output[ray, rows, columns] = distances
    return output


def build_stardist_targets(masks, instance_masks, n_rays):
    if instance_masks is None:
        instance_masks = masks
    probabilities = []
    distances = []
    for sample in instance_masks:
        labels = sample.detach().cpu().numpy()
        if labels.ndim == 3:
            labels = labels[0]
        probabilities.append(normalized_edt(labels))
        distances.append(star_distances(labels, n_rays))
    probability_tensor = torch.from_numpy(np.stack(probabilities)[:, None]).to(
        device=masks.device, dtype=masks.dtype
    )
    distance_tensor = torch.from_numpy(np.stack(distances)).to(
        device=masks.device, dtype=masks.dtype
    )
    return probability_tensor, distance_tensor
