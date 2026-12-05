from dataclasses import dataclass, replace
from config.sys_config import (
    DEFAULT_POSTPROCESSING_BY_MODEL,
    INSTANCE_MARKER_THRESHOLD,
    INSTANCE_MIN_SIZE,
    POSTPROCESSING_CODE_BY_NAME,
    WATERSHED_DISTANCE_THRESHOLD_RATIO,
)
from pipeline.contracts import PredictionRecord, SegmentationArtifact


PostprocessedPrediction = SegmentationArtifact


@dataclass(frozen=True)
class Postprocessor:
    """Reusable semantic and instance-mask conversion strategy."""

    name: str
    code: str

    def process(self, record, threshold, config, include_instances=True):
        from pipeline.image_processing.settings import processing_settings
        from pipeline.image_processing.scalar import apply_image_processing

        settings = processing_settings(config, "postprocessing")
        if settings["method"] != "none":
            record = replace(record, probability_map=apply_image_processing(record.probability_map, config))
        processed = self._process(record, threshold, config, include_instances)
        if settings["method"] != "none":
            processed.metadata["map_filter"] = settings
        return processed

    def _process(self, record, threshold, config, include_instances=True):
        from pipeline.image_processing.scalar import threshold_probability_map, clean_binary_mask

        semantic_mask, effective_threshold = threshold_probability_map(
            record.probability_map, threshold, config.get("threshold_method", "fixed"),
        )
        semantic_mask = clean_binary_mask(semantic_mask, config)
        instance_mask = None
        if include_instances:
            instance_mask = self._extract_instances(record, semantic_mask, config)
        return PostprocessedPrediction(semantic_mask, instance_mask, metadata={
            "threshold_method": config.get("threshold_method", "fixed"),
            "effective_threshold": effective_threshold,
        })

    def _extract_instances(self, record, binary_mask, config):
        min_size = int(config.get("instance_min_size", INSTANCE_MIN_SIZE))
        from pipeline.image_processing.scalar import binary_mask_to_instances

        return binary_mask_to_instances(
            binary_mask,
            method=self.name,
            min_area=min_size,
        )


class ConnectedComponentsPostprocessor(Postprocessor):
    pass


class WatershedPostprocessor(Postprocessor):
    def _extract_instances(self, record, binary_mask, config):
        from pipeline.image_processing.scalar import binary_mask_to_instances

        return binary_mask_to_instances(
            binary_mask,
            method=self.name,
            probability_map=record.probability_map,
            distance_map=record.distance_map,
            marker_threshold=float(
                config.get("instance_marker_threshold", INSTANCE_MARKER_THRESHOLD)
            ),
            min_area=int(config.get("instance_min_size", INSTANCE_MIN_SIZE)),
            watershed_distance_threshold_ratio=float(
                config.get(
                    "watershed_distance_threshold_ratio",
                    WATERSHED_DISTANCE_THRESHOLD_RATIO,
                )
            ),
        )


class StarDistPostprocessor(Postprocessor):
    def _process(self, record, threshold, config, include_instances=True):
        if record.star_distances is None:
            raise ValueError("StarDist postprocessing requires radial distance predictions.")
        from pipeline.postprocessing.stardist import stardist_to_instances

        instance_mask = stardist_to_instances(
            record.probability_map,
            record.star_distances,
            probability_threshold=threshold,
            nms_threshold=float(config.get("stardist_nms_threshold", 0.4)),
            boundary_exclusion=int(config.get("stardist_boundary_exclusion", 2)),
            min_area=int(config.get("instance_min_size", INSTANCE_MIN_SIZE)),
            max_candidates=int(config.get("stardist_max_candidates", 4096)),
        )
        semantic_mask = (instance_mask > 0).astype("uint8")
        return PostprocessedPrediction(
            semantic_mask,
            instance_mask if include_instances else None,
        )


class HoVerNetPostprocessor(Postprocessor):
    def _process(self, record, threshold, config, include_instances=True):
        if record.hover_map is None:
            raise ValueError("HoVer-Net postprocessing requires horizontal/vertical maps.")
        from pipeline.postprocessing.hovernet import hovernet_to_instances

        instance_mask = hovernet_to_instances(
            record.probability_map,
            record.hover_map,
            probability_threshold=threshold,
            marker_threshold=float(config.get("hovernet_marker_threshold", 0.4)),
            min_size=int(config.get("hovernet_min_size", 10)),
            sobel_kernel_size=int(config.get("hovernet_sobel_kernel_size", 21)),
        )
        semantic_mask = (instance_mask > 0).astype("uint8")
        return PostprocessedPrediction(
            semantic_mask,
            instance_mask if include_instances else None,
        )


class CellposePostprocessor(Postprocessor):
    def _process(self, record, threshold, config, include_instances=True):
        if record.flow_map is None:
            raise ValueError("Cellpose postprocessing requires Y/X flow predictions.")
        from pipeline.postprocessing.cellpose import cellpose_to_instances

        instance_mask = cellpose_to_instances(
            record.probability_map,
            record.flow_map,
            cell_probability_threshold=threshold,
            flow_threshold=float(config.get("cellpose_flow_threshold", 0.4)),
            iterations=int(config.get("cellpose_dynamics_iterations", 200)),
            min_size=int(config.get("cellpose_min_size", 15)),
            max_size_fraction=float(config.get("cellpose_max_size_fraction", 0.4)),
        )
        semantic_mask = (instance_mask > 0).astype("uint8")
        return PostprocessedPrediction(
            semantic_mask,
            instance_mask if include_instances else None,
        )


class CellViTPostprocessor(Postprocessor):
    def _process(self, record, threshold, config, include_instances=True):
        if record.hover_map is None:
            raise ValueError("CellViT postprocessing requires horizontal/vertical maps.")
        from pipeline.postprocessing.hovernet import hovernet_to_instances

        instance_mask = hovernet_to_instances(
            record.probability_map,
            record.hover_map,
            probability_threshold=threshold,
            marker_threshold=float(config.get("cellvit_marker_threshold", 0.4)),
            min_size=int(config.get("cellvit_min_size", 10)),
            sobel_kernel_size=int(config.get("cellvit_sobel_kernel_size", 21)),
        )
        semantic_mask = (instance_mask > 0).astype("uint8")
        return PostprocessedPrediction(
            semantic_mask,
            instance_mask if include_instances else None,
        )


POSTPROCESSOR_REGISTRY = {
    "connected_components": ConnectedComponentsPostprocessor(
        name="connected_components",
        code=POSTPROCESSING_CODE_BY_NAME["connected_components"],
    ),
    "watershed": WatershedPostprocessor(
        name="watershed",
        code=POSTPROCESSING_CODE_BY_NAME["watershed"],
    ),
    "stardist": StarDistPostprocessor(
        name="stardist",
        code=POSTPROCESSING_CODE_BY_NAME["stardist"],
    ),
    "hovernet": HoVerNetPostprocessor(
        name="hovernet",
        code=POSTPROCESSING_CODE_BY_NAME["hovernet"],
    ),
    "cellpose": CellposePostprocessor(
        name="cellpose",
        code=POSTPROCESSING_CODE_BY_NAME["cellpose"],
    ),
    "cellvit": CellViTPostprocessor(
        name="cellvit",
        code=POSTPROCESSING_CODE_BY_NAME["cellvit"],
    ),
}


def get_available_postprocessor_names():
    return sorted(POSTPROCESSOR_REGISTRY)


def resolve_postprocessing_name(config):
    configured = str(config.get("postprocessing", "")).strip().lower()
    if configured:
        return configured
    return DEFAULT_POSTPROCESSING_BY_MODEL.get(
        str(config.get("model", "")).lower(),
        "connected_components",
    )


def get_postprocessor(postprocessing):
    if isinstance(postprocessing, Postprocessor):
        return postprocessing
    name = (
        resolve_postprocessing_name(postprocessing)
        if isinstance(postprocessing, dict)
        else str(postprocessing).strip().lower()
    )
    try:
        return POSTPROCESSOR_REGISTRY[name]
    except KeyError as error:
        available = ", ".join(get_available_postprocessor_names())
        raise ValueError(
            f"Unknown postprocessing component: {name}. Available: {available}"
        ) from error


def postprocess_prediction(
    record: PredictionRecord,
    threshold: float,
    postprocessing,
    config,
    include_instances: bool = True,
):
    return get_postprocessor(postprocessing).process(
        record,
        threshold,
        config,
        include_instances=include_instances,
    )
