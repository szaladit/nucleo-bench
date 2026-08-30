from dataclasses import dataclass
from typing import Optional

import numpy as np

from config.sys_config import INSTANCE_MARKER_THRESHOLD, INSTANCE_MIN_SIZE
from models.model_factory import ModelCapabilities
from pipeline.contracts import PredictionRecord
from pipeline.postprocessing.instance_extraction import probability_to_instances
from pipeline.postprocessing.thresholding import probability_to_binary_mask


@dataclass
class PostprocessedPrediction:
    semantic_mask: np.ndarray
    instance_mask: Optional[np.ndarray] = None


def postprocess_prediction(
    record: PredictionRecord,
    threshold: float,
    capabilities: ModelCapabilities,
    config,
    include_instances: bool = True,
):
    semantic_mask = probability_to_binary_mask(record.probability_map, threshold)
    instance_mask = None

    if include_instances and record.instance_target is not None:
        min_size = int(config.get("instance_min_size", INSTANCE_MIN_SIZE))
        kwargs = {
            "method": capabilities.instance_postprocessor,
            "min_area": min_size,
        }
        if capabilities.instance_postprocessor == "watershed":
            kwargs.update({
                "distance_map": record.distance_map,
                "marker_threshold": float(
                    config.get("instance_marker_threshold", INSTANCE_MARKER_THRESHOLD)
                ),
            })

        instance_mask = probability_to_instances(
            record.probability_map,
            threshold,
            **kwargs,
        )

    return PostprocessedPrediction(
        semantic_mask=semantic_mask,
        instance_mask=instance_mask,
    )

