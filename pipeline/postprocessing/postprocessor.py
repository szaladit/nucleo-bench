from dataclasses import dataclass
from typing import Optional

import numpy as np

from config.sys_config import (
    DEFAULT_POSTPROCESSING_BY_MODEL,
    INSTANCE_MARKER_THRESHOLD,
    INSTANCE_MIN_SIZE,
    POSTPROCESSING_CODE_BY_NAME,
    WATERSHED_DISTANCE_THRESHOLD_RATIO,
)
from pipeline.contracts import PredictionRecord
from pipeline.postprocessing.instance_extraction import probability_to_instances
from pipeline.postprocessing.thresholding import probability_to_binary_mask


@dataclass
class PostprocessedPrediction:
    semantic_mask: np.ndarray
    instance_mask: Optional[np.ndarray] = None


@dataclass(frozen=True)
class Postprocessor:
    """Reusable semantic and instance-mask conversion strategy."""

    name: str
    code: str

    def process(self, record, threshold, config, include_instances=True):
        semantic_mask = probability_to_binary_mask(record.probability_map, threshold)
        instance_mask = None
        if include_instances:
            instance_mask = self._extract_instances(record, threshold, config)
        return PostprocessedPrediction(semantic_mask, instance_mask)

    def _extract_instances(self, record, threshold, config):
        min_size = int(config.get("instance_min_size", INSTANCE_MIN_SIZE))
        return probability_to_instances(
            record.probability_map,
            threshold,
            method=self.name,
            min_area=min_size,
        )


class ConnectedComponentsPostprocessor(Postprocessor):
    pass


class WatershedPostprocessor(Postprocessor):
    def _extract_instances(self, record, threshold, config):
        return probability_to_instances(
            record.probability_map,
            threshold,
            method=self.name,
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


POSTPROCESSOR_REGISTRY = {
    "connected_components": ConnectedComponentsPostprocessor(
        name="connected_components",
        code=POSTPROCESSING_CODE_BY_NAME["connected_components"],
    ),
    "watershed": WatershedPostprocessor(
        name="watershed",
        code=POSTPROCESSING_CODE_BY_NAME["watershed"],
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
