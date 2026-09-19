import numpy as np


def colorize_instance_mask(instance_mask):
    instance_mask = np.asarray(instance_mask)
    output = np.zeros((*instance_mask.shape, 3), dtype=np.uint8)
    for instance_id in np.unique(instance_mask):
        if instance_id == 0:
            continue
        color = np.array(
            [(37 * instance_id) % 255, (97 * instance_id) % 255, (173 * instance_id) % 255],
            dtype=np.uint8,
        )
        output[instance_mask == instance_id] = color
    return output


def overlay_semantic_mask(image, semantic_mask, alpha=0.45):
    output = image.astype(np.float32).copy()
    color = np.array([255, 60, 60], dtype=np.float32)
    mask = np.asarray(semantic_mask) > 0
    output[mask] = (1.0 - alpha) * output[mask] + alpha * color
    return np.clip(output, 0, 255).astype(np.uint8)


def overlay_instance_mask(image, instance_mask, alpha=0.45):
    output = image.astype(np.float32).copy()
    colors = colorize_instance_mask(instance_mask).astype(np.float32)
    mask = np.asarray(instance_mask) > 0
    output[mask] = (1.0 - alpha) * output[mask] + alpha * colors[mask]
    return np.clip(output, 0, 255).astype(np.uint8)
