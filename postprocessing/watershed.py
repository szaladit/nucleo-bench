import cv2
import numpy as np

from postprocessing.connected_components import relabel_instances, remove_small_instances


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
