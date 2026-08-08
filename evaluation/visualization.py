import os

import cv2
import numpy as np
from PIL import Image, ImageDraw


def _to_rgb_image(image):
    image = np.asarray(image)

    if image.dtype != np.uint8:
        image = np.clip(image, 0, 255).astype(np.uint8)

    if image.ndim == 2:
        image = np.stack([image, image, image], axis=-1)

    return image


def _to_binary_mask(mask, threshold=0.5):
    mask = np.asarray(mask)

    if mask.ndim == 3:
        mask = np.squeeze(mask)

    return mask > threshold


def _resize_mask(mask, size):
    mask_image = Image.fromarray(mask.astype(np.uint8) * 255)
    mask_image = mask_image.resize(size, Image.Resampling.NEAREST)
    return np.array(mask_image) > 0


def _resize_float_map(value_map, size):
    map_image = Image.fromarray(np.asarray(value_map, dtype=np.float32))
    map_image = map_image.resize(size, Image.Resampling.BILINEAR)
    return np.array(map_image, dtype=np.float32)


def _normalize_float_map(value_map):
    value_map = np.asarray(value_map, dtype=np.float32)
    min_value = value_map.min()
    max_value = value_map.max()

    if max_value <= min_value:
        return np.zeros(value_map.shape, dtype=np.float32)

    return (value_map - min_value) / (max_value - min_value)


def _to_heatmap(value_map):
    value_map = _normalize_float_map(value_map)

    red = np.clip(2.0 * value_map - 0.2, 0, 1)
    green = np.clip(1.8 * (1.0 - np.abs(value_map - 0.5) * 2.0), 0, 1)
    blue = np.clip(1.0 - 1.8 * value_map, 0, 1)

    heatmap = np.stack([red, green, blue], axis=-1)
    return np.clip(heatmap * 255, 0, 255).astype(np.uint8)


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


def _overlay_mask(image, mask, color, alpha=0.45):
    output = image.astype(np.float32).copy()
    color = np.array(color, dtype=np.float32)
    output[mask] = (1.0 - alpha) * output[mask] + alpha * color
    return np.clip(output, 0, 255).astype(np.uint8)


def _error_overlay(image, pred_mask, target_mask, alpha=0.55):
    output = image.astype(np.float32).copy()

    true_positive = pred_mask & target_mask
    false_positive = pred_mask & ~target_mask
    false_negative = ~pred_mask & target_mask

    colors = {
        "tp": np.array([0, 220, 80], dtype=np.float32),
        "fp": np.array([255, 60, 60], dtype=np.float32),
        "fn": np.array([60, 130, 255], dtype=np.float32),
    }

    for mask, color in [
        (true_positive, colors["tp"]),
        (false_positive, colors["fp"]),
        (false_negative, colors["fn"]),
    ]:
        output[mask] = (1.0 - alpha) * output[mask] + alpha * color

    return np.clip(output, 0, 255).astype(np.uint8)


def _add_label(panel, label):
    label_height = 32
    panel_image = Image.fromarray(panel)
    label_width = ImageDraw.Draw(Image.new("RGB", (1, 1))).textbbox((0, 0), label)[2] + 20
    canvas_width = max(panel_image.width, label_width)
    canvas = Image.new("RGB", (canvas_width, panel_image.height + label_height), "white")
    canvas.paste(panel_image, (0, label_height))

    draw = ImageDraw.Draw(canvas)
    draw.text((10, 9), label, fill=(20, 20, 20))

    return canvas


def _save_panel_row(panels, output_path):
    width = sum(panel.width for panel in panels)
    height = max(panel.height for panel in panels)
    canvas = Image.new("RGB", (width, height), "white")

    x_offset = 0
    for panel in panels:
        canvas.paste(panel, (x_offset, 0))
        x_offset += panel.width

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    canvas.save(output_path)


def _save_panel_grid(rows, output_path):
    column_count = max(len(row) for row in rows)
    column_widths = [
        max(row[column].width for row in rows if column < len(row))
        for column in range(column_count)
    ]
    row_heights = [max(panel.height for panel in row) for row in rows]

    canvas = Image.new("RGB", (sum(column_widths), sum(row_heights)), "white")
    y_offset = 0
    for row, row_height in zip(rows, row_heights):
        x_offset = 0
        for column, panel in enumerate(row):
            canvas.paste(panel, (x_offset, y_offset))
            x_offset += column_widths[column]
        y_offset += row_height

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    canvas.save(output_path)


def save_prediction_visualization(
    image,
    target,
    pred,
    output_path,
    threshold=0.5,
):
    image = _to_rgb_image(image)
    image_size = (image.shape[1], image.shape[0])

    target_mask = _to_binary_mask(target)
    pred_mask = _to_binary_mask(pred, threshold=threshold)

    if target_mask.shape != image.shape[:2]:
        target_mask = _resize_mask(target_mask, image_size)
    if pred_mask.shape != image.shape[:2]:
        pred_mask = _resize_mask(pred_mask, image_size)

    panels = [
        _add_label(image, "Original"),
        _add_label(_overlay_mask(image, target_mask, color=(0, 220, 80)), "Ground Truth"),
        _add_label(_overlay_mask(image, pred_mask, color=(255, 60, 60)), "Prediction"),
        _add_label(_error_overlay(image, pred_mask, target_mask), "Errors"),
    ]

    _save_panel_row(panels, output_path)


def save_distancemap_visualization(
    image,
    target,
    instance_target,
    pred,
    pred_distance,
    output_path,
    threshold=0.5,
):
    image = _to_rgb_image(image)
    image_size = (image.shape[1], image.shape[0])

    target_mask = _to_binary_mask(target)
    pred_mask = _to_binary_mask(pred, threshold=threshold)

    if target_mask.shape != image.shape[:2]:
        target_mask = _resize_mask(target_mask, image_size)
    if pred_mask.shape != image.shape[:2]:
        pred_mask = _resize_mask(pred_mask, image_size)

    if instance_target is None:
        target_distance = np.zeros(image.shape[:2], dtype=np.float32)
    else:
        target_distance = _distance_map_from_instance_mask(instance_target)
        if target_distance.shape != image.shape[:2]:
            target_distance = _resize_float_map(target_distance, image_size)

    if pred_distance.shape != image.shape[:2]:
        pred_distance = _resize_float_map(pred_distance, image_size)

    rows = [
        [
            _add_label(image, "Original"),
            _add_label(_error_overlay(image, pred_mask, target_mask), "Errors"),
        ],
        [
            _add_label(_overlay_mask(image, target_mask, color=(0, 220, 80)), "Ground Truth"),
            _add_label(_overlay_mask(image, pred_mask, color=(255, 60, 60)), "Prediction"),
        ],
        [
            _add_label(_to_heatmap(target_distance), "GT Distance"),
            _add_label(_to_heatmap(pred_distance), "Pred Distance"),
        ],
    ]

    _save_panel_grid(rows, output_path)
