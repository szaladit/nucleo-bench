import cv2
import numpy as np


def remove_small_instances(instance_mask, min_area):
    if min_area <= 0:
        return instance_mask

    instance_mask = np.asarray(instance_mask)
    output = instance_mask.copy()
    labels, counts = np.unique(instance_mask, return_counts=True)

    for label, count in zip(labels, counts):
        if label == 0:
            continue
        if count < min_area:
            output[instance_mask == label] = 0

    return relabel_instances(output)


def relabel_instances(instance_mask):
    instance_mask = np.asarray(instance_mask)
    output = np.zeros(instance_mask.shape, dtype=np.uint16)

    next_label = 1
    for label in np.unique(instance_mask):
        if label == 0:
            continue
        output[instance_mask == label] = next_label
        next_label += 1

    return output


def binary_mask_to_connected_components(binary_mask, min_area=0, connectivity=8):
    binary_mask = np.asarray(binary_mask).astype(np.uint8)

    if binary_mask.ndim != 2:
        raise ValueError("binary_mask_to_connected_components expects a 2D mask.")
    if connectivity not in (4, 8):
        raise ValueError("connectivity must be 4 or 8.")

    _, labels = cv2.connectedComponents(binary_mask, connectivity=connectivity)
    labels = labels.astype(np.uint16)
    return remove_small_instances(labels, min_area)
