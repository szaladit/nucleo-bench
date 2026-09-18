from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

import numpy as np


@dataclass
class PredictionRecord:
    """One model prediction paired with the targets required for evaluation."""

    index: int
    probability_map: np.ndarray
    target_mask: Optional[np.ndarray] = None
    instance_target: Optional[np.ndarray] = None
    distance_map: Optional[np.ndarray] = None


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
