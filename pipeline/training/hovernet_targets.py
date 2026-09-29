"""Official-style horizontal/vertical regression targets for HoVer-Net."""

import numpy as np
import torch


def center_crop_array(array, output_shape):
    output_height, output_width = map(int, output_shape)
    height, width = array.shape[-2:]
    if output_height > height or output_width > width:
        raise ValueError(
            f"Cannot crop target shape {(height, width)} to {(output_height, output_width)}."
        )
    top = (height - output_height) // 2
    left = (width - output_width) // 2
    return array[..., top : top + output_height, left : left + output_width]


def _instance_hv_map(instance_mask, output_shape, min_size=30):
    instance_mask = np.asarray(instance_mask)
    if instance_mask.ndim != 2:
        raise ValueError("HoVer-Net instance targets require a 2D instance-ID mask.")

    crop = center_crop_array(instance_mask, output_shape)
    selected_ids = []
    for instance_id in np.unique(crop):
        if instance_id == 0:
            continue
        if np.count_nonzero(crop == instance_id) >= int(min_size):
            selected_ids.append(instance_id)

    horizontal = np.zeros(instance_mask.shape, dtype=np.float32)
    vertical = np.zeros(instance_mask.shape, dtype=np.float32)
    for instance_id in selected_ids:
        rows, columns = np.nonzero(instance_mask == instance_id)
        if rows.size < 2:
            continue

        center_row = int(rows.mean() + 0.5)
        center_column = int(columns.mean() + 0.5)
        x_values = columns.astype(np.float32) + 1.0 - center_column
        y_values = rows.astype(np.float32) + 1.0 - center_row

        negative = x_values < 0
        positive = x_values > 0
        if np.any(negative):
            x_values[negative] /= -x_values[negative].min()
        if np.any(positive):
            x_values[positive] /= x_values[positive].max()

        negative = y_values < 0
        positive = y_values > 0
        if np.any(negative):
            y_values[negative] /= -y_values[negative].min()
        if np.any(positive):
            y_values[positive] /= y_values[positive].max()

        horizontal[rows, columns] = x_values
        vertical[rows, columns] = y_values

    hv_map = np.stack([horizontal, vertical], axis=0)
    return center_crop_array(hv_map, output_shape)


def build_hovernet_targets(masks, instance_masks, output_shape, min_size=30):
    if instance_masks is None:
        raise ValueError("HoVer-Net training requires instance-ID masks.")

    nuclei_targets = []
    hv_targets = []
    for batch_index in range(instance_masks.shape[0]):
        instance_mask = instance_masks[batch_index].detach().cpu().numpy()
        if instance_mask.ndim == 3:
            instance_mask = instance_mask[0]
        hv_map = _instance_hv_map(
            instance_mask,
            output_shape,
            min_size=min_size,
        )
        nuclei_map = (center_crop_array(instance_mask, output_shape) > 0).astype(np.int64)
        nuclei_targets.append(nuclei_map)
        hv_targets.append(hv_map)

    nuclei_targets = torch.from_numpy(np.stack(nuclei_targets)).to(
        device=masks.device,
        dtype=torch.long,
    )
    hv_targets = torch.from_numpy(np.stack(hv_targets)).to(
        device=masks.device,
        dtype=masks.dtype,
    )
    return nuclei_targets, hv_targets
