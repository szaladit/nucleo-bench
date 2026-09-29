"""Classic Cellpose v3 diffusion-flow target generation."""

import numpy as np
import torch


def _instance_flow(instance_mask):
    instance_mask = np.asarray(instance_mask)
    flow = np.zeros((2, *instance_mask.shape), dtype=np.float32)

    for instance_id in np.unique(instance_mask):
        if instance_id == 0:
            continue
        rows, columns = np.nonzero(instance_mask == instance_id)
        if rows.size == 0:
            continue
        top, bottom = rows.min(), rows.max() + 1
        left, right = columns.min(), columns.max() + 1
        local_rows, local_columns = np.nonzero(
            instance_mask[top:bottom, left:right] == instance_id
        )
        local_rows = local_rows.astype(np.int32) + 1
        local_columns = local_columns.astype(np.int32) + 1
        center_row = local_rows.mean()
        center_column = local_columns.mean()
        center_index = np.argmin(
            (local_rows - center_row) ** 2 + (local_columns - center_column) ** 2
        )
        center_row = local_rows[center_index]
        center_column = local_columns[center_index]
        local_height = bottom - top + 2
        local_width = right - left + 2
        density = np.zeros(local_height * local_width, dtype=np.float64)
        iterations = 2 * (local_height + local_width)
        for _ in range(iterations):
            density[center_row * local_width + center_column] += 1.0
            density[local_rows * local_width + local_columns] = (
                density[local_rows * local_width + local_columns]
                + density[(local_rows - 1) * local_width + local_columns]
                + density[(local_rows + 1) * local_width + local_columns]
                + density[local_rows * local_width + local_columns - 1]
                + density[local_rows * local_width + local_columns + 1]
                + density[(local_rows - 1) * local_width + local_columns - 1]
                + density[(local_rows - 1) * local_width + local_columns + 1]
                + density[(local_rows + 1) * local_width + local_columns - 1]
                + density[(local_rows + 1) * local_width + local_columns + 1]
            ) / 9.0

        dy = (
            density[(local_rows + 1) * local_width + local_columns]
            - density[(local_rows - 1) * local_width + local_columns]
        )
        dx = (
            density[local_rows * local_width + local_columns + 1]
            - density[local_rows * local_width + local_columns - 1]
        )
        norm = np.sqrt(dy * dy + dx * dx) + 1e-60
        flow[0, top + local_rows - 1, left + local_columns - 1] = dy / norm
        flow[1, top + local_rows - 1, left + local_columns - 1] = dx / norm
    return flow


def build_cellpose_targets(masks, instance_masks=None):
    if instance_masks is None:
        instance_masks = masks
    probability_targets = []
    flow_targets = []
    for index in range(instance_masks.shape[0]):
        instances = instance_masks[index].detach().cpu().numpy()
        if instances.ndim == 3:
            instances = instances[0]
        probability_targets.append((instances > 0).astype(np.float32))
        flow_targets.append(_instance_flow(instances.astype(np.int32)))
    probability = torch.from_numpy(np.stack(probability_targets)).unsqueeze(1)
    flows = torch.from_numpy(np.stack(flow_targets))
    return (
        probability.to(device=masks.device, dtype=masks.dtype),
        flows.to(device=masks.device, dtype=masks.dtype),
    )
