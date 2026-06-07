import os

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

    width = sum(panel.width for panel in panels)
    height = max(panel.height for panel in panels)
    canvas = Image.new("RGB", (width, height), "white")

    x_offset = 0
    for panel in panels:
        canvas.paste(panel, (x_offset, 0))
        x_offset += panel.width

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    canvas.save(output_path)
