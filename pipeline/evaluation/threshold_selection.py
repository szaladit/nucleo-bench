"""Compatibility façade for the former threshold-specific evaluation module."""

from pipeline.tuning.parameter_search import (
    evaluate_threshold_if_needed,
    get_mean_selection_score,
    select_best_threshold,
    summarize_threshold_search,
)

__all__ = [
    "evaluate_threshold_if_needed",
    "get_mean_selection_score",
    "select_best_threshold",
    "summarize_threshold_search",
]
