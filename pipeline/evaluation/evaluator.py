"""Backward-compatible facade for the shared evaluation service."""

from pipeline.evaluation.service import EvaluationService, run_evaluation


def evaluate(
    model,
    dataset,
    device,
    output_paths,
    config,
    resource_monitor_cls,
    prediction_threshold=None,
    output_role="eval",
):
    result = run_evaluation(
        model,
        dataset,
        device,
        output_paths,
        config,
        resource_monitor_cls,
        prediction_threshold=prediction_threshold,
        output_role=output_role,
    )
    return result.metrics


__all__ = ["EvaluationService", "evaluate", "run_evaluation"]
