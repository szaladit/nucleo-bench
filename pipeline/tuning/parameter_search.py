import numpy as np

from pipeline.image_processing.settings import uses_otsu
from config.sys_config import (
    THRESHOLD_SEARCH_DEPTH,
    THRESHOLD_SEARCH_MAX,
    THRESHOLD_SEARCH_MIN,
    THRESHOLD_SELECTION_METRIC,
)
from pipeline.evaluation.scoring import create_metric_progress, score_predictions, threshold_key
from pipeline.tuning.scoring import CandidateScore
from utils.progress import print_progress


class ParameterSearch:
    """Generic finite search for decoder and postprocessing parameters."""

    def __init__(self, search_space, scorer):
        self.search_space = search_space
        self.scorer = scorer

    def run(self):
        results = []
        for parameters in self.search_space.candidates():
            score, details = self.scorer(parameters)
            results.append(CandidateScore(parameters, float(score), details))
        if not results:
            raise ValueError("Parameter search space contains no candidates.")
        return max(results, key=lambda result: result.score), results


def get_mean_selection_score(result):
    scores = result["scores"][THRESHOLD_SELECTION_METRIC]
    return np.mean(scores) if scores else float("-inf")


def evaluate_threshold_if_needed(
    evaluated_thresholds,
    prediction_records,
    threshold,
    metric_names,
    visual_metric,
    postprocessor,
    config,
    progress_state=None,
):
    threshold = threshold_key(threshold)
    if threshold not in evaluated_thresholds:
        evaluated_thresholds[threshold] = score_predictions(
            prediction_records,
            threshold,
            metric_names,
            visual_metric,
            postprocessor,
            config,
            include_instance_metrics=False,
            progress_state=progress_state,
        )
    return evaluated_thresholds[threshold]


def select_best_threshold(prediction_records, metric_names, visual_metric, postprocessor, config):
    if uses_otsu(config, postprocessor.name):
        # Otsu has no global threshold to tune. 0.5 is retained solely for the
        # numeric eval/test/prediction API; the processor ignores it per image.
        return 0.5, {}
    low = THRESHOLD_SEARCH_MIN
    high = THRESHOLD_SEARCH_MAX
    evaluated_thresholds = {}
    threshold_budget = 2 if THRESHOLD_SEARCH_DEPTH <= 0 else 2 * THRESHOLD_SEARCH_DEPTH + 3
    progress_state = create_metric_progress(
        threshold_budget * len(prediction_records), "Threshold search"
    )
    print_progress(0, progress_state["total"], prefix="Threshold search", suffix="Elapsed Time: 0.0s")
    for threshold in (low, high):
        evaluate_threshold_if_needed(
            evaluated_thresholds, prediction_records, threshold, metric_names,
            visual_metric, postprocessor, config, progress_state,
        )
    for _ in range(THRESHOLD_SEARCH_DEPTH):
        mid = (low + high) / 2
        left_mid = (low + mid) / 2
        right_mid = (mid + high) / 2
        results = [
            evaluate_threshold_if_needed(
                evaluated_thresholds, prediction_records, threshold, metric_names,
                visual_metric, postprocessor, config, progress_state,
            )
            for threshold in (left_mid, mid, right_mid)
        ]
        best_threshold = max(results, key=get_mean_selection_score)["threshold"]
        if best_threshold < mid:
            high = mid
        elif best_threshold > mid:
            low = mid
        else:
            low = left_mid
            high = right_mid
    best_result = max(evaluated_thresholds.values(), key=get_mean_selection_score)
    return best_result["threshold"], evaluated_thresholds


def summarize_threshold_search(evaluated_thresholds, metric_names):
    rows = []
    for threshold in sorted(evaluated_thresholds):
        scores = evaluated_thresholds[threshold]["scores"]
        row = {"threshold": threshold}
        for name in metric_names:
            metric_scores = scores[name]
            row[f"{name}_mean"] = np.mean(metric_scores) if metric_scores else ""
        rows.append(row)
    return rows
