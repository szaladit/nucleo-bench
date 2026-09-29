"""Reference-aligned HoVer-Net NP/HV watershed reconstruction."""

import cv2
import numpy as np
from scipy import ndimage

from pipeline.postprocessing.connected_components import (
    relabel_instances,
    remove_small_instances,
)


def hovernet_to_instances(
    probability_map,
    hover_map,
    probability_threshold=0.5,
    marker_threshold=0.4,
    min_size=10,
    sobel_kernel_size=21,
):
    probability_map = np.asarray(probability_map, dtype=np.float32)
    hover_map = np.asarray(hover_map, dtype=np.float32)
    if probability_map.ndim != 2:
        raise ValueError("HoVer-Net probability_map must be 2D.")
    if hover_map.shape != (*probability_map.shape, 2):
        raise ValueError("HoVer-Net hover_map must have shape HxWx2.")
    if sobel_kernel_size <= 1 or sobel_kernel_size % 2 == 0:
        raise ValueError("HoVer-Net Sobel kernel size must be an odd integer above 1.")

    binary = (probability_map >= float(probability_threshold)).astype(np.uint8)
    if not np.any(binary):
        return np.zeros(probability_map.shape, dtype=np.uint16)

    _, components = cv2.connectedComponents(binary, connectivity=8)
    components = remove_small_instances(components, int(min_size))
    binary = (components > 0).astype(np.uint8)
    if not np.any(binary):
        return np.zeros(probability_map.shape, dtype=np.uint16)

    horizontal = cv2.normalize(
        hover_map[..., 0],
        None,
        alpha=0,
        beta=1,
        norm_type=cv2.NORM_MINMAX,
        dtype=cv2.CV_32F,
    )
    vertical = cv2.normalize(
        hover_map[..., 1],
        None,
        alpha=0,
        beta=1,
        norm_type=cv2.NORM_MINMAX,
        dtype=cv2.CV_32F,
    )
    sobel_horizontal = cv2.Sobel(
        horizontal,
        cv2.CV_64F,
        1,
        0,
        ksize=int(sobel_kernel_size),
    )
    sobel_vertical = cv2.Sobel(
        vertical,
        cv2.CV_64F,
        0,
        1,
        ksize=int(sobel_kernel_size),
    )
    sobel_horizontal = 1.0 - cv2.normalize(
        sobel_horizontal,
        None,
        alpha=0,
        beta=1,
        norm_type=cv2.NORM_MINMAX,
        dtype=cv2.CV_32F,
    )
    sobel_vertical = 1.0 - cv2.normalize(
        sobel_vertical,
        None,
        alpha=0,
        beta=1,
        norm_type=cv2.NORM_MINMAX,
        dtype=cv2.CV_32F,
    )

    boundary = np.maximum(sobel_horizontal, sobel_vertical)
    boundary = boundary - (1 - binary)
    boundary[boundary < 0] = 0
    distance = -cv2.GaussianBlur((1.0 - boundary) * binary, (3, 3), 0)

    boundary_mask = (boundary >= float(marker_threshold)).astype(np.uint8)
    marker = binary.astype(np.int32) - boundary_mask.astype(np.int32)
    marker[marker < 0] = 0
    marker = ndimage.binary_fill_holes(marker > 0).astype(np.uint8)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    marker = cv2.morphologyEx(marker, cv2.MORPH_OPEN, kernel)
    marker, _ = ndimage.label(marker)
    marker = remove_small_instances(marker, int(min_size))
    if not np.any(marker):
        return relabel_instances(components)

    marker_image = marker.astype(np.int32) + 1
    unknown = (binary > 0) & (marker == 0)
    marker_image[unknown] = 0
    marker_image[binary == 0] = 1
    distance_image = cv2.normalize(
        distance,
        None,
        alpha=0,
        beta=255,
        norm_type=cv2.NORM_MINMAX,
        dtype=cv2.CV_8U,
    )
    watershed_image = cv2.cvtColor(distance_image, cv2.COLOR_GRAY2BGR)
    watershed_labels = cv2.watershed(watershed_image, marker_image)
    instances = np.where(watershed_labels > 1, watershed_labels - 1, 0)
    instances[binary == 0] = 0
    instances = remove_small_instances(instances, int(min_size))
    return relabel_instances(instances)
