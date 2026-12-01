"""Postprocessing exports, loaded only when requested."""

from importlib import import_module

_EXPORT_MODULES = {
    "binary_mask_to_connected_components": "pipeline.postprocessing.connected_components",
    "binary_mask_to_instances": "pipeline.postprocessing.instance_extraction",
    "probability_to_instances": "pipeline.postprocessing.instance_extraction",
    "hovernet_to_instances": "pipeline.postprocessing.hovernet",
    "cellpose_to_instances": "pipeline.postprocessing.cellpose",
    "probability_to_binary_mask": "pipeline.postprocessing.thresholding",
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
    "binary_mask_and_distance_map_to_watershed_instances": "pipeline.postprocessing.watershed",
    "binary_mask_to_watershed_instances": "pipeline.postprocessing.watershed"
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
]


def __getattr__(name):
    if name not in _EXPORT_MODULES:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    value = getattr(import_module(_EXPORT_MODULES[name]), name)
    globals()[name] = value
    return value
