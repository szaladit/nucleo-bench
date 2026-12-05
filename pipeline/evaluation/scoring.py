import time

import cv2
import numpy as np

from pipeline.evaluation.instance_metrics import compute_instance_metrics
from pipeline.evaluation.metrics import compute_all_metrics, order_evaluation_metric_names
from pipeline.postprocessing.postprocessor import postprocess_prediction
from utils.progress import format_elapsed, print_progress


def threshold_key(threshold):
    return round(float(threshold), 6)


def _resize_instance_target(instance_target, target_shape):
    instance_target = np.asarray(instance_target)
    if instance_target.shape == target_shape:
        return instance_target

    return cv2.resize(
        instance_target.astype(np.int32),
        (target_shape[1], target_shape[0]),
        interpolation=cv2.INTER_NEAREST,
    )


def create_metric_progress(total, prefix):
    return {
        "current": 0,
        "total": max(1, total),
        "last_printed": 0,
        "print_every": max(1, total // 20),
        "start_time": time.perf_counter(),
        "prefix": prefix,
    }


def update_metric_progress(progress_state):
    if progress_state is None:
        return

    progress_state["current"] += 1
    current = progress_state["current"]
    total = progress_state["total"]
    should_print = (
        current == 1
        or current >= total
        or current - progress_state["last_printed"] >= progress_state["print_every"]
    )
    if not should_print:
        return

    progress_state["last_printed"] = current
    print_progress(
        min(current, total),
        total,
        prefix=progress_state["prefix"],
        suffix=f"Elapsed Time: {format_elapsed(time.perf_counter() - progress_state['start_time'])}",
    )


def score_predictions(
    prediction_records,
    threshold,
    metric_names,
    visual_metric,
    postprocessor,
    config,
    include_instance_metrics=True,
    progress_state=None,
):
    threshold = threshold_key(threshold)
    scores = {name: [] for name in metric_names}
    rows = []
    sample_scores = []

    for record in prediction_records:
        processed = postprocess_prediction(
            record,
            threshold,
            postprocessor,
            config,
            include_instances=include_instance_metrics and record.instance_target is not None,
        )
        metric_values = compute_all_metrics(
            processed.semantic_mask,
            record.target_mask,
            threshold=0.5,
        )

        if processed.instance_mask is not None:
            instance_target = _resize_instance_target(
                record.instance_target,
                record.target_mask.shape,
            )
            metric_values.update(
                compute_instance_metrics(processed.instance_mask, instance_target)
            )

        sample_scores.append({
            "index": record.index,
            "score": metric_values[visual_metric],
        })
        for name in metric_values:
            if name not in scores:
                scores[name] = [""] * len(rows)
        for name in scores:
            scores[name].append(metric_values.get(name, ""))

        row = {"index": record.index + 1}
        row.update({
            name: metric_values[name]
            for name in order_evaluation_metric_names(metric_values)
        })
        if processed.metadata.get("threshold_method") == "otsu":
            row["effective_threshold"] = processed.metadata["effective_threshold"]
        rows.append(row)
        update_metric_progress(progress_state)

    return {
        "threshold": threshold,
        "scores": scores,
        "rows": rows,
        "sample_scores": sample_scores,
    }


def summarize_metric_scores(scores):
    summary = {}
    for name, metric_scores in scores.items():
        numeric_scores = [value for value in metric_scores if value != ""]
        if numeric_scores:
            summary[f"{name}_mean"] = np.mean(numeric_scores)
            summary[f"{name}_min"] = min(numeric_scores)
            summary[f"{name}_max"] = max(numeric_scores)
        else:
            summary[f"{name}_mean"] = ""
            summary[f"{name}_min"] = ""
            summary[f"{name}_max"] = ""
    return summary
