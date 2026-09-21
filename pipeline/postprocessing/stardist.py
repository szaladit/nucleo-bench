import cv2
import numpy as np

from pipeline.postprocessing.connected_components import remove_small_instances


def distances_to_polygon(distances, point):
    distances = np.asarray(distances, dtype=np.float32)
    angles = np.linspace(0.0, 2.0 * np.pi, len(distances), endpoint=False)
    rows = point[0] + distances * np.sin(angles)
    columns = point[1] + distances * np.cos(angles)
    return np.stack((columns, rows), axis=1)


def _polygon_mask(polygon, shape, bounds=None):
    if bounds is None:
        x0, y0, x1, y1 = 0, 0, shape[1], shape[0]
    else:
        x0, y0, x1, y1 = bounds
    mask = np.zeros((y1 - y0, x1 - x0), dtype=np.uint8)
    shifted = np.rint(polygon - np.array([x0, y0])).astype(np.int32)
    cv2.fillPoly(mask, [shifted], 1)
    return mask


def _bounds(polygon, shape):
    x0 = max(0, int(np.floor(polygon[:, 0].min())))
    y0 = max(0, int(np.floor(polygon[:, 1].min())))
    x1 = min(shape[1], int(np.ceil(polygon[:, 0].max())) + 1)
    y1 = min(shape[0], int(np.ceil(polygon[:, 1].max())) + 1)
    return x0, y0, x1, y1


def _rasterize_polygon(polygon, shape):
    bounds = _bounds(polygon, shape)
    x0, y0, x1, y1 = bounds
    if x0 >= x1 or y0 >= y1:
        return None
    mask = _polygon_mask(polygon, shape, bounds)
    area = int(np.count_nonzero(mask))
    if area == 0:
        return None
    return polygon, bounds, mask, area


def _overlap_fraction(first, second):
    _, first_bounds, first_mask, first_area = first
    _, second_bounds, second_mask, second_area = second
    x0 = max(first_bounds[0], second_bounds[0])
    y0 = max(first_bounds[1], second_bounds[1])
    x1 = min(first_bounds[2], second_bounds[2])
    y1 = min(first_bounds[3], second_bounds[3])
    if x0 >= x1 or y0 >= y1:
        return 0.0
    first_view = first_mask[
        y0 - first_bounds[1]:y1 - first_bounds[1],
        x0 - first_bounds[0]:x1 - first_bounds[0],
    ]
    second_view = second_mask[
        y0 - second_bounds[1]:y1 - second_bounds[1],
        x0 - second_bounds[0]:x1 - second_bounds[0],
    ]
    overlap = np.count_nonzero(
        first_view & second_view
    )
    if overlap == 0:
        return 0.0
    return overlap / min(first_area, second_area)


def stardist_to_instances(
    probability_map,
    radial_distances,
    probability_threshold,
    nms_threshold=0.4,
    boundary_exclusion=2,
    min_area=0,
    max_candidates=4096,
):
    probability_map = np.asarray(probability_map, dtype=np.float32)
    radial_distances = np.asarray(radial_distances, dtype=np.float32)
    if radial_distances.ndim != 3 or radial_distances.shape[:2] != probability_map.shape:
        raise ValueError("StarDist radial distances must have shape (height, width, rays).")
    if not 0 <= nms_threshold <= 1:
        raise ValueError("StarDist NMS threshold must be between zero and one.")

    candidate_mask = probability_map > probability_threshold
    border = max(0, int(boundary_exclusion))
    if border:
        candidate_mask[:border] = False
        candidate_mask[-border:] = False
        candidate_mask[:, :border] = False
        candidate_mask[:, -border:] = False
    points = np.stack(np.nonzero(candidate_mask), axis=1)
    if len(points) == 0:
        return np.zeros(probability_map.shape, dtype=np.uint16)

    scores = probability_map[tuple(points.T)]
    max_candidates = int(max_candidates)
    if max_candidates < 1:
        raise ValueError("StarDist maximum candidates must be at least one.")
    if len(points) > max_candidates:
        retained = np.argpartition(scores, -max_candidates)[-max_candidates:]
        points = points[retained]
        scores = scores[retained]
    order = np.argsort(scores, kind="stable")[::-1]
    selected = []
    spatial_bins = {}
    bin_size = 16

    def occupied_bins(bounds):
        x0, y0, x1, y1 = bounds
        return (
            (bin_y, bin_x)
            for bin_y in range(y0 // bin_size, (max(y0, y1 - 1) // bin_size) + 1)
            for bin_x in range(x0 // bin_size, (max(x0, x1 - 1) // bin_size) + 1)
        )

    for candidate_index in order:
        point = points[candidate_index]
        polygon = distances_to_polygon(
            radial_distances[point[0], point[1]], point
        )
        candidate = _rasterize_polygon(polygon, probability_map.shape)
        if candidate is None:
            continue
        polygon_bounds = candidate[1]
        nearby = set()
        bins = tuple(occupied_bins(polygon_bounds))
        for spatial_bin in bins:
            nearby.update(spatial_bins.get(spatial_bin, ()))
        if any(
            _overlap_fraction(candidate, selected[index]) > nms_threshold
            for index in nearby
        ):
            continue
        selected_index = len(selected)
        selected.append(candidate)
        for spatial_bin in bins:
            spatial_bins.setdefault(spatial_bin, []).append(selected_index)

    labels = np.zeros(probability_map.shape, dtype=np.uint16)
    for instance_id, (polygon, _, _, _) in enumerate(reversed(selected), start=1):
        cv2.fillPoly(labels, [np.rint(polygon).astype(np.int32)], instance_id)
    return remove_small_instances(labels, min_area)
