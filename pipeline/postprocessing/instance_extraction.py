from pipeline.postprocessing.connected_components import binary_mask_to_connected_components
from pipeline.postprocessing.thresholding import probability_to_binary_mask
from pipeline.postprocessing.watershed import (
    binary_mask_and_distance_map_to_watershed_instances,
    binary_mask_to_watershed_instances,
)


INSTANCE_EXTRACTION_METHODS = {
    "connected_components",
    "watershed",
}


def binary_mask_to_instances(
    binary_mask,
    method="connected_components",
    distance_map=None,
    probability_map=None,
    marker_threshold=0.35,
    min_area=0,
    watershed_distance_threshold_ratio=0.4,
):
    method = method.lower()

    if method == "connected_components":
        return binary_mask_to_connected_components(binary_mask, min_area=min_area)

    if method == "watershed":
        if distance_map is not None:
            return binary_mask_and_distance_map_to_watershed_instances(
                binary_mask,
                distance_map,
                marker_threshold=marker_threshold,
                min_area=min_area,
            )

        return binary_mask_to_watershed_instances(
            binary_mask,
            probability_map=probability_map,
            distance_threshold_ratio=watershed_distance_threshold_ratio,
            min_area=min_area,
        )

    available_methods = ", ".join(sorted(INSTANCE_EXTRACTION_METHODS))
    raise ValueError(f"Unknown instance extraction method: {method}. Available: {available_methods}")


def probability_to_instances(
    probability_map,
    threshold,
    method="connected_components",
    distance_map=None,
    marker_threshold=0.35,
    min_area=0,
    watershed_distance_threshold_ratio=0.4,
):
    binary_mask = probability_to_binary_mask(probability_map, threshold)
    return binary_mask_to_instances(
        binary_mask,
        method=method,
        distance_map=distance_map,
        probability_map=probability_map,
        marker_threshold=marker_threshold,
        min_area=min_area,
        watershed_distance_threshold_ratio=watershed_distance_threshold_ratio,
    )
