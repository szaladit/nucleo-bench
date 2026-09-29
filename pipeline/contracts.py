from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

import numpy as np


@dataclass
class RawPredictionArtifact:
    """Model-native outputs for one sample, before decoding or postprocessing."""

    index: int
    outputs: Dict[str, np.ndarray]
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class DecodedPredictionArtifact:
    """Model output converted into a common, model-independent representation."""

    index: int
    probability_map: np.ndarray
    distance_map: Optional[np.ndarray] = None
    star_distances: Optional[np.ndarray] = None
    hover_map: Optional[np.ndarray] = None
    flow_map: Optional[np.ndarray] = None
    nuclei_type_map: Optional[np.ndarray] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class SegmentationArtifact:
    """Final semantic and optional instance segmentation for one sample."""

    semantic_mask: np.ndarray
    instance_mask: Optional[np.ndarray] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class PredictionRecord:
    """Compatibility evaluation record pairing a decoded prediction with targets."""

    index: int
    probability_map: np.ndarray
    target_mask: Optional[np.ndarray] = None
    instance_target: Optional[np.ndarray] = None
    distance_map: Optional[np.ndarray] = None
    star_distances: Optional[np.ndarray] = None
    hover_map: Optional[np.ndarray] = None
    flow_map: Optional[np.ndarray] = None
    nuclei_type_map: Optional[np.ndarray] = None


@dataclass
class TrainingResult:
    """Artifacts and aggregate values produced by a training stage."""

    checkpoint_path: str
    epoch_losses: List[float] = field(default_factory=list)
    loss_stats: Dict[str, Any] = field(default_factory=dict)


@dataclass
class EvaluationResult:
    """Metrics and the frozen postprocessing parameters of an evaluation stage."""

    metrics: Dict[str, Any]
    prediction_threshold: float
    threshold_selection_metric: str
    output_role: str
    threshold_search_rows: List[Dict[str, Any]] = field(default_factory=list)
