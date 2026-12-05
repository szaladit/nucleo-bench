"""Postprocessing exports, loaded only when requested."""

from importlib import import_module

_EXPORT_MODULES = {
    "binary_mask_to_connected_components": "pipeline.image_processing.scalar",
    "binary_mask_to_instances": "pipeline.image_processing.scalar",
    "probability_to_instances": "pipeline.image_processing.scalar",
    "hovernet_to_instances": "pipeline.postprocessing.hovernet",
    "cellpose_to_instances": "pipeline.postprocessing.cellpose",
    "probability_to_binary_mask": "pipeline.image_processing.scalar",
    "POSTPROCESSOR_REGISTRY": "pipeline.postprocessing.postprocessor",
    "ConnectedComponentsPostprocessor": "pipeline.postprocessing.postprocessor",
    "PostprocessedPrediction": "pipeline.postprocessing.postprocessor",
    "Postprocessor": "pipeline.postprocessing.postprocessor",
    "WatershedPostprocessor": "pipeline.postprocessing.postprocessor",
    "StarDistPostprocessor": "pipeline.postprocessing.postprocessor",
    "HoVerNetPostprocessor": "pipeline.postprocessing.postprocessor",
    "CellposePostprocessor": "pipeline.postprocessing.postprocessor",
    "CellViTPostprocessor": "pipeline.postprocessing.postprocessor",
    "get_available_postprocessor_names": "pipeline.postprocessing.postprocessor",
    "get_postprocessor": "pipeline.postprocessing.postprocessor",
    "postprocess_prediction": "pipeline.postprocessing.postprocessor",
    "resolve_postprocessing_name": "pipeline.postprocessing.postprocessor",
    "binary_mask_and_distance_map_to_watershed_instances": "pipeline.image_processing.scalar",
    "binary_mask_to_watershed_instances": "pipeline.image_processing.scalar",
}

_CLASSICAL_FUNCTIONS = (
    'clahe', 'median_filter', 'negate', 'gamma', 'logarithmic', 'grayscale', 'histogram',
    'histogram_equalization', 'averaging_filter', 'gaussian_filter', 'sobel', 'laplacian',
    'feature_points', 'fixed_threshold', 'otsu_threshold', 'erosion', 'dilation', 'opening', 'closing',
    'fill_holes', 'connected_components', 'distance_transform', 'watershed',
    'watershed_from_distance_map', 'remove_small_objects',
)

_EXPORT_MODULES.update({name: "pipeline.image_processing.scalar" for name in _CLASSICAL_FUNCTIONS})

# Preserve the package-level API while keeping one implementation per algorithm.
_EXPORT_ALIASES = {
    "binary_mask_to_connected_components": "connected_components",
    "binary_mask_to_watershed_instances": "watershed",
    "binary_mask_and_distance_map_to_watershed_instances": "watershed_from_distance_map",
}


__all__ = [
    "binary_mask_to_connected_components",
    "binary_mask_and_distance_map_to_watershed_instances",
    "binary_mask_to_instances",
    "binary_mask_to_watershed_instances",
    "probability_to_binary_mask",
    "probability_to_instances",
    "hovernet_to_instances",
    "cellpose_to_instances",
    "POSTPROCESSOR_REGISTRY",
    "ConnectedComponentsPostprocessor",
    "PostprocessedPrediction",
    "Postprocessor",
    "WatershedPostprocessor",
    "StarDistPostprocessor",
    "HoVerNetPostprocessor",
    "CellposePostprocessor",
    "CellViTPostprocessor",
    "get_available_postprocessor_names",
    "get_postprocessor",
    "postprocess_prediction",
    "resolve_postprocessing_name",
    *_CLASSICAL_FUNCTIONS,
]


def __getattr__(name):
    if name not in _EXPORT_MODULES:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    value = getattr(import_module(_EXPORT_MODULES[name]), _EXPORT_ALIASES.get(name, name))
    globals()[name] = value
    return value
