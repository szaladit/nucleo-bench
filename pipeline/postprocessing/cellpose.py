"""Flow-dynamics instance reconstruction aligned with classic Cellpose v3."""

import numpy as np
from scipy.ndimage import binary_fill_holes, find_objects, map_coordinates, maximum_filter1d

from pipeline.training.cellpose_targets import _instance_flow


def _renumber(labels):
    labels = np.asarray(labels)
    result = np.zeros(labels.shape, dtype=np.uint32)
    for new_id, old_id in enumerate(np.unique(labels[labels > 0]), start=1):
        result[labels == old_id] = new_id
    return result.astype(np.uint16 if result.max(initial=0) < 65536 else np.uint32)


def _follow_flows(flow_map, foreground, iterations):
    height, width = foreground.shape
    coordinates = np.stack(
        np.meshgrid(
            np.arange(height, dtype=np.float32),
            np.arange(width, dtype=np.float32),
            indexing="ij",
        )
    )
    indices = np.nonzero(foreground)
    points = coordinates[:, indices[0], indices[1]]
    scaled_flow = np.asarray(flow_map, dtype=np.float32) / 5.0
    for _ in range(int(iterations)):
        delta = np.stack([
            map_coordinates(
                scaled_flow[axis],
                points,
                order=1,
                mode="nearest",
            )
            for axis in range(2)
        ])
        points += delta
        points[0] = np.clip(points[0], 0, height - 1)
        points[1] = np.clip(points[1], 0, width - 1)
    coordinates[:, indices[0], indices[1]] = points
    return coordinates


def _convergence_masks(points, foreground, max_size_fraction=0.4, padding=20):
    shape = foreground.shape
    flattened = [points[axis][foreground].astype(np.int32) for axis in range(2)]
    edges = [np.arange(-0.5 - padding, length + 0.5 + padding, 1) for length in shape]
    histogram, _ = np.histogramdd(tuple(flattened), bins=edges)
    local_maximum = maximum_filter1d(histogram, 5, axis=0)
    local_maximum = maximum_filter1d(local_maximum, 5, axis=1)
    seeds = np.nonzero((histogram >= local_maximum - 1e-6) & (histogram > 10))
    if len(seeds[0]) == 0:
        return np.zeros(shape, dtype=np.uint16)
    # Assign lower-density basins first so stronger peaks win overlapping pixels,
    # matching the pinned Cellpose implementation.
    ordering = np.argsort(histogram[seeds])
    pixels = [
        [np.array([seeds[0][index]]), np.array([seeds[1][index]])]
        for index in ordering
    ]
    offsets = np.stack(np.nonzero(np.ones((3, 3), dtype=bool)), axis=1) - 1
    for _ in range(5):
        for index, pixel_set in enumerate(pixels):
            current = np.stack(pixel_set, axis=1)
            expanded = (current[:, None, :] + offsets[None, :, :]).reshape(-1, 2)
            valid = (
                (expanded[:, 0] >= 0)
                & (expanded[:, 0] < histogram.shape[0])
                & (expanded[:, 1] >= 0)
                & (expanded[:, 1] < histogram.shape[1])
            )
            expanded = np.unique(expanded[valid], axis=0)
            expanded = expanded[
                histogram[expanded[:, 0], expanded[:, 1]] > 2
            ]
            pixels[index] = [expanded[:, 0], expanded[:, 1]]

    basins = np.zeros(histogram.shape, dtype=np.uint32)
    for index, pixel_set in enumerate(pixels, start=1):
        basins[tuple(pixel_set)] = index
    foreground_labels = basins[
        flattened[0] + padding,
        flattened[1] + padding,
    ]
    endpoint_labels = np.zeros(shape, dtype=np.uint32)
    endpoint_labels[foreground] = foreground_labels
    maximum_size = int(np.prod(shape) * float(max_size_fraction))
    if maximum_size > 0:
        identifiers, counts = np.unique(endpoint_labels, return_counts=True)
        for identifier in identifiers[(identifiers > 0) & (counts > maximum_size)]:
            endpoint_labels[endpoint_labels == identifier] = 0
    return _renumber(endpoint_labels)


def _fill_holes_and_remove_small(labels, minimum_size):
    result = labels.copy()

    def remove_small(values):
        if minimum_size <= 0:
            return values
        identifiers, counts = np.unique(values, return_counts=True)
        for identifier in identifiers[(identifiers > 0) & (counts < minimum_size)]:
            values[values == identifier] = 0
        return _renumber(values)

    result = remove_small(result)
    for identifier, object_slice in enumerate(find_objects(result), start=1):
        if object_slice is None:
            continue
        local = result[object_slice]
        filled = binary_fill_holes(local == identifier)
        local[filled] = identifier
    return remove_small(result)


def _remove_bad_flows(labels, predicted_flows, threshold):
    if threshold is None or threshold <= 0 or labels.max() == 0:
        return labels
    reconstructed = _instance_flow(labels)
    result = labels.copy()
    for identifier in range(1, int(labels.max()) + 1):
        region = labels == identifier
        if not np.any(region):
            continue
        error = sum(
            np.mean((reconstructed[axis, region] - predicted_flows[axis, region] / 5.0) ** 2)
            for axis in range(2)
        )
        if error > threshold:
            result[region] = 0
    return _renumber(result)


def cellpose_to_instances(
    cell_probability_map,
    flow_map,
    cell_probability_threshold=0.5,
    flow_threshold=0.4,
    iterations=200,
    min_size=15,
    max_size_fraction=0.4,
):
    probabilities = np.asarray(cell_probability_map, dtype=np.float32)
    flows = np.asarray(flow_map, dtype=np.float32)
    if flows.shape[0] != 2 and flows.shape[-1] == 2:
        flows = np.moveaxis(flows, -1, 0)
    if flows.shape != (2, *probabilities.shape):
        raise ValueError("Cellpose flow_map must have shape [2,H,W] or [H,W,2].")
    foreground = probabilities > float(cell_probability_threshold)
    if not np.any(foreground):
        return np.zeros(probabilities.shape, dtype=np.uint16)
    endpoints = _follow_flows(flows, foreground, iterations)
    labels = _convergence_masks(
        endpoints,
        foreground,
        max_size_fraction=max_size_fraction,
    )
    labels = _remove_bad_flows(labels, flows, flow_threshold)
    return _fill_holes_and_remove_small(labels, int(min_size))
