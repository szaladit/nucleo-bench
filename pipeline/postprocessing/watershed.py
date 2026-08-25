import cv2
import numpy as np

from pipeline.postprocessing.connected_components import (
    binary_mask_to_connected_components,
    relabel_instances,
    remove_small_instances,
)


def _to_watershed_image(probability_map, distance_map):
    source = distance_map if probability_map is None else probability_map
    source = np.asarray(source, dtype=np.float32)

    if source.max() > source.min():
        source = (source - source.min()) / (source.max() - source.min())
    else:
        source = np.zeros_like(source, dtype=np.float32)

    image = np.clip(source * 255, 0, 255).astype(np.uint8)
    return cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)


def binary_mask_to_watershed_instances(
    binary_mask,
    probability_map=None,
    distance_threshold_ratio=0.4,
    min_area=0,
):
    binary_mask = np.asarray(binary_mask).astype(np.uint8)

    if binary_mask.ndim != 2:
        raise ValueError("binary_mask_to_watershed_instances expects a 2D mask.")
    if not 0 < distance_threshold_ratio <= 1:
        raise ValueError("distance_threshold_ratio must be in the (0, 1] range.")
    if not np.any(binary_mask):
        return np.zeros(binary_mask.shape, dtype=np.uint16)

    distance_map = cv2.distanceTransform(binary_mask, cv2.DIST_L2, 5)
    max_distance = distance_map.max()
    if max_distance <= 0:
        return np.zeros(binary_mask.shape, dtype=np.uint16)

    sure_foreground = (distance_map >= distance_threshold_ratio * max_distance).astype(np.uint8)
    _, markers = cv2.connectedComponents(sure_foreground)

    markers = markers.astype(np.int32) + 1
    unknown = (binary_mask > 0) & (sure_foreground == 0)
    markers[unknown] = 0

    watershed_image = _to_watershed_image(probability_map, distance_map)
    markers = cv2.watershed(watershed_image, markers)

    instance_mask = np.zeros(binary_mask.shape, dtype=np.uint16)
    foreground = markers > 1
    instance_mask[foreground] = (markers[foreground] - 1).astype(np.uint16)

    instance_mask = relabel_instances(instance_mask)
    return remove_small_instances(instance_mask, min_area)


def binary_mask_and_distance_map_to_watershed_instances(
    binary_mask,
    distance_map,
    marker_threshold=0.35,
    min_area=0,
):
    binary_mask = np.asarray(binary_mask).astype(np.uint8)
    distance_map = np.asarray(distance_map, dtype=np.float32)

    if binary_mask.ndim != 2:
        raise ValueError("binary_mask_and_distance_map_to_watershed_instances expects a 2D mask.")
    if distance_map.shape != binary_mask.shape:
        raise ValueError("distance_map shape must match binary_mask shape.")
    if not np.any(binary_mask):
        return np.zeros(binary_mask.shape, dtype=np.uint16)

    marker_mask = ((distance_map > marker_threshold) & (binary_mask > 0)).astype(np.uint8)
    marker_count, markers = cv2.connectedComponents(marker_mask)

    if marker_count <= 1:
        return binary_mask_to_connected_components(binary_mask, min_area=min_area)

    markers = markers.astype(np.int32)
    unknown = ((binary_mask > 0) & (markers == 0)).astype(np.uint8)
    watershed_markers = markers + 1
    watershed_markers[binary_mask == 0] = 0
    watershed_markers[unknown > 0] = 0

    image = np.stack([
        (binary_mask * 255).astype(np.uint8),
        (np.clip(distance_map, 0.0, 1.0) * 255).astype(np.uint8),
        np.zeros_like(binary_mask, dtype=np.uint8),
    ], axis=2)

    watershed_labels = cv2.watershed(image, watershed_markers)
    instance_mask = np.where(watershed_labels > 1, watershed_labels - 1, 0)
    instance_mask[binary_mask == 0] = 0
    return remove_small_instances(instance_mask, min_area)
