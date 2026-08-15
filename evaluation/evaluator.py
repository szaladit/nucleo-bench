import os
import time

import cv2
import numpy as np
import torch

from evaluation.instance_metrics import compute_instance_metrics
from evaluation.metrics import METRIC_FUNCTIONS, compute_all_metrics
from evaluation.visualization import (
    save_distancemap_visualization,
    save_prediction_visualization,
)
from models.input_adapter import DEFAULT_INPUT_ADAPTER
from utils.csv_logging import append_eval_metric_rows, append_threshold_search_rows
from utils.progress import format_elapsed, print_progress


VISUAL_SELECTION_METRIC = "dice"
THRESHOLD_SEARCH_MIN = 0.00
THRESHOLD_SEARCH_MAX = 1.00
THRESHOLD_SEARCH_DEPTH = 4
THRESHOLD_SELECTION_METRIC = "dice"
DEFAULT_INSTANCE_MARKER_THRESHOLD = 0.35
DEFAULT_INSTANCE_MIN_SIZE = 8


def get_nuclei_logits(prediction):
    if isinstance(prediction, dict):
        return prediction["nuclei_logits"]

    return prediction


def get_distance_logits(prediction):
    if isinstance(prediction, dict):
        return prediction.get("distance_logits")

    return None


def threshold_key(threshold):
    return round(float(threshold), 6)


def get_mean_selection_score(result):
    scores = result["scores"][THRESHOLD_SELECTION_METRIC]
    return np.mean(scores) if scores else float("-inf")


def remove_small_instances(instance_mask, min_size):
    if min_size <= 0:
        return relabel_instances(instance_mask)

    cleaned = np.zeros_like(instance_mask, dtype=np.int32)
    next_id = 1

    for instance_id in np.unique(instance_mask):
        if instance_id == 0:
            continue

        instance_pixels = instance_mask == instance_id
        if int(instance_pixels.sum()) < min_size:
            continue

        cleaned[instance_pixels] = next_id
        next_id += 1

    return cleaned


def relabel_instances(instance_mask):
    relabeled = np.zeros_like(instance_mask, dtype=np.int32)
    next_id = 1

    for instance_id in np.unique(instance_mask):
        if instance_id == 0:
            continue

        relabeled[instance_mask == instance_id] = next_id
        next_id += 1

    return relabeled


def build_connected_component_instances(pred, threshold, min_size):
    foreground = (pred > threshold).astype(np.uint8)
    _, labels = cv2.connectedComponents(foreground)
    return remove_small_instances(labels, min_size)


def build_watershed_instances(pred, distance_pred, threshold, marker_threshold, min_size):
    foreground = (pred > threshold).astype(np.uint8)
    if foreground.max() == 0:
        return np.zeros_like(foreground, dtype=np.int32)

    distance_pred = np.asarray(distance_pred, dtype=np.float32)
    marker_mask = ((distance_pred > marker_threshold) & (foreground > 0)).astype(np.uint8)
    marker_count, markers = cv2.connectedComponents(marker_mask)

    if marker_count <= 1:
        return build_connected_component_instances(pred, threshold, min_size)

    markers = markers.astype(np.int32)
    unknown = ((foreground > 0) & (markers == 0)).astype(np.uint8)
    watershed_markers = markers + 1
    watershed_markers[foreground == 0] = 0
    watershed_markers[unknown > 0] = 0

    image = np.stack([
        (foreground * 255).astype(np.uint8),
        (np.clip(distance_pred, 0.0, 1.0) * 255).astype(np.uint8),
        np.zeros_like(foreground, dtype=np.uint8),
    ], axis=2)

    watershed_labels = cv2.watershed(image, watershed_markers)
    instance_mask = np.where(watershed_labels > 1, watershed_labels - 1, 0)
    instance_mask[foreground == 0] = 0
    return remove_small_instances(instance_mask, min_size)


def build_pred_instance_mask(record, threshold, config):
    min_size = int(config.get("instance_min_size", DEFAULT_INSTANCE_MIN_SIZE))
    distance_pred = record.get("distance_pred")

    if distance_pred is None:
        return build_connected_component_instances(record["pred"], threshold, min_size)

    marker_threshold = float(
        config.get("instance_marker_threshold", DEFAULT_INSTANCE_MARKER_THRESHOLD)
    )
    return build_watershed_instances(
        record["pred"],
        distance_pred,
        threshold,
        marker_threshold,
        min_size,
    )


def compute_instance_metric_values(record, threshold, config):
    true_instance_mask = record.get("instance_mask")
    if true_instance_mask is None:
        return {}

    true_instance_mask = np.asarray(true_instance_mask)
    target_shape = record["mask"].shape
    if true_instance_mask.shape != target_shape:
        true_instance_mask = cv2.resize(
            true_instance_mask.astype(np.int32),
            (target_shape[1], target_shape[0]),
            interpolation=cv2.INTER_NEAREST,
        )

    pred_instance_mask = build_pred_instance_mask(record, threshold, config)
    return compute_instance_metrics(pred_instance_mask, true_instance_mask)


def update_threshold_search_progress(progress_state, threshold):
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
        suffix=(
            f"threshold: {threshold:.4g}, "
            f"elapsed time: {format_elapsed(time.perf_counter() - progress_state['start_time'])}"
        ),
    )


def score_threshold(
    prediction_records,
    threshold,
    metric_names,
    visual_metric,
    config,
    include_instance_metrics=True,
    progress_state=None,
):
    threshold = threshold_key(threshold)
    scores = {name: [] for name in metric_names}
    rows = []
    sample_scores = []

    for record in prediction_records:
        index = record["index"]
        pred = record["pred"]
        mask = record["mask"]
        metric_values = compute_all_metrics(pred, mask, threshold=threshold)
        if include_instance_metrics:
            metric_values.update(compute_instance_metric_values(record, threshold, config))
        sample_scores.append({
            "index": index,
            "score": metric_values[visual_metric],
        })
        for name, value in metric_values.items():
            scores.setdefault(name, [])
            scores[name].append(value)

        for name in metric_names:
            scores.setdefault(name, [])
            if name not in metric_values:
                scores[name].append("")

        for name in sorted(set(scores) - set(metric_values)):
            scores[name].append("")

        row = {"index": index + 1}
        row.update({
            name: metric_values[name]
            for name in sorted(metric_values)
        })
        rows.append(row)
        update_threshold_search_progress(progress_state, threshold)

    return {
        "threshold": threshold,
        "scores": scores,
        "rows": rows,
        "sample_scores": sample_scores,
    }


def evaluate_threshold_if_needed(
    evaluated_thresholds,
    prediction_records,
    threshold,
    metric_names,
    visual_metric,
    config,
    progress_state=None,
):
    threshold = threshold_key(threshold)
    if threshold not in evaluated_thresholds:
        evaluated_thresholds[threshold] = score_threshold(
            prediction_records,
            threshold,
            metric_names,
            visual_metric,
            config,
            include_instance_metrics=False,
            progress_state=progress_state,
        )

    return evaluated_thresholds[threshold]


def search_best_threshold(prediction_records, metric_names, visual_metric, config):
    low = THRESHOLD_SEARCH_MIN
    high = THRESHOLD_SEARCH_MAX
    evaluated_thresholds = {}
    threshold_budget = 2 if THRESHOLD_SEARCH_DEPTH <= 0 else 2 * THRESHOLD_SEARCH_DEPTH + 3
    progress_state = {
        "current": 0,
        "total": max(1, threshold_budget * len(prediction_records)),
        "last_printed": 0,
        "print_every": max(1, len(prediction_records) // 20),
        "start_time": time.perf_counter(),
        "prefix": "Threshold search",
    }

    print_progress(0, progress_state["total"], prefix="Threshold search", suffix="elapsed time: 0.0s")
    evaluate_threshold_if_needed(
        evaluated_thresholds,
        prediction_records,
        low,
        metric_names,
        visual_metric,
        config,
        progress_state=progress_state,
    )
    evaluate_threshold_if_needed(
        evaluated_thresholds,
        prediction_records,
        high,
        metric_names,
        visual_metric,
        config,
        progress_state=progress_state,
    )

    for _ in range(THRESHOLD_SEARCH_DEPTH):
        mid = (low + high) / 2
        left_mid = (low + mid) / 2
        right_mid = (mid + high) / 2
        candidates = [left_mid, mid, right_mid]

        results = [
            evaluate_threshold_if_needed(
                evaluated_thresholds,
                prediction_records,
                threshold,
                metric_names,
                visual_metric,
                config,
                progress_state=progress_state,
            )
            for threshold in candidates
        ]
        best_result = max(results, key=get_mean_selection_score)
        best_threshold = best_result["threshold"]

        if best_threshold < mid:
            high = mid
        elif best_threshold > mid:
            low = mid
        else:
            low = left_mid
            high = right_mid

    print_progress(
        progress_state["total"],
        progress_state["total"],
        prefix=progress_state["prefix"],
        suffix=f"elapsed time: {format_elapsed(time.perf_counter() - progress_state['start_time'])}",
    )
    return max(evaluated_thresholds.values(), key=get_mean_selection_score), evaluated_thresholds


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


def summarize_metric_scores(scores):
    summary = {}

    for name, metric_scores in scores.items():
        if metric_scores:
            summary[f"{name}_mean"] = np.mean(metric_scores)
            summary[f"{name}_min"] = min(metric_scores)
            summary[f"{name}_max"] = max(metric_scores)
        else:
            summary[f"{name}_mean"] = ""
            summary[f"{name}_min"] = ""
            summary[f"{name}_max"] = ""

    return summary


def select_best_worst_samples(sample_scores, limit):
    if not sample_scores or limit <= 0:
        return []

    worst = sorted(sample_scores, key=lambda item: item["score"])[:limit]
    best = sorted(sample_scores, key=lambda item: item["score"], reverse=True)[:limit]

    selections = []
    for prefix, samples in [("worst", worst), ("best", best)]:
        for rank, sample in enumerate(samples):
            selections.append({
                "prefix": prefix,
                "rank": rank,
                "index": sample["index"],
                "score": sample["score"],
            })

    return selections


def iter_eval_batches(dataset, batch_size):
    batch_size = max(1, int(batch_size))
    batch_items = []
    batch_shape = None

    def build_batch(items):
        indices, images, masks = zip(*items)
        images = torch.stack(images)
        masks = tuple(mask.numpy()[0] for mask in masks)
        return indices, images, masks

    for index in range(len(dataset)):
        image, mask = dataset[index]
        image, mask = DEFAULT_INPUT_ADAPTER.prepare_sample(image, mask)

        if batch_items and image.shape != batch_shape:
            yield build_batch(batch_items)
            batch_items = []

        batch_shape = image.shape
        batch_items.append((index, image, mask))

        if len(batch_items) == batch_size:
            yield build_batch(batch_items)
            batch_items = []
            batch_shape = None

    if batch_items:
        yield build_batch(batch_items)


def save_eval_visual_samples(model, dataset, device, selections, visuals_dir, threshold):
    if not selections:
        return

    model.eval()
    with torch.no_grad():
        for selection in selections:
            image, mask = dataset[selection["index"]]
            original_image = image.copy()
            image, mask = DEFAULT_INPUT_ADAPTER.prepare_sample(image, mask)
            mask = mask.numpy()[0]

            x = image.unsqueeze(0).to(device)
            model_output = model(x)
            pred = get_nuclei_logits(model_output)
            pred = torch.sigmoid(pred).cpu().numpy()[0, 0]
            distance_logits = get_distance_logits(model_output)

            output_path = os.path.join(
                visuals_dir,
                f"{selection['prefix']}_sample_{selection['rank']:03d}.png",
            )

            if distance_logits is not None:
                instance_mask = None
                if hasattr(dataset, "load_instance_mask"):
                    instance_mask = dataset.load_instance_mask(selection["index"])

                pred_distance = torch.sigmoid(distance_logits).cpu().numpy()[0, 0]
                save_distancemap_visualization(
                    original_image,
                    mask,
                    instance_mask,
                    pred,
                    pred_distance,
                    output_path,
                    threshold=threshold,
                )
            else:
                save_prediction_visualization(
                    original_image,
                    mask,
                    pred,
                    output_path,
                    threshold=threshold,
                )


def evaluate(model, dataset, device, output_paths, config, resource_monitor_cls):
    model.eval()

    metric_names = list(METRIC_FUNCTIONS.keys())
    visual_metric = VISUAL_SELECTION_METRIC
    prediction_records = []
    save_visuals = config["save_eval_visuals"]
    visuals_dir = output_paths["eval_visuals_dir"]
    visuals_limit = config["eval_visuals_limit"]
    batch_size = config.get("eval_batch_size", config.get("train_batch_size", 1))
    total_steps = len(dataset)
    start_time = time.perf_counter()
    monitor = resource_monitor_cls(
        output_paths["eval_resource_usage"],
        sample_interval=config["resource_sample_interval"],
        include_epoch=False,
    )
    monitor.start()

    print_progress(0, total_steps, prefix="Validation", suffix="Elapsed Time: 0.0s")
    with torch.no_grad():
        for indices, images, masks in iter_eval_batches(dataset, batch_size):
            x = images.to(device)
            model_output = model(x)
            nuclei_preds = get_nuclei_logits(model_output)
            nuclei_preds = torch.sigmoid(nuclei_preds).cpu().numpy()[:, 0]
            distance_logits = get_distance_logits(model_output)
            distance_preds = None
            if distance_logits is not None:
                distance_preds = torch.sigmoid(distance_logits).cpu().numpy()[:, 0]

            for batch_item_index, (index, pred, mask) in enumerate(zip(indices, nuclei_preds, masks)):
                monitor.sample(index + 1)
                record = {
                    "index": index,
                    "pred": pred,
                    "mask": mask,
                    "instance_mask": None,
                    "distance_pred": None,
                }
                if hasattr(dataset, "load_instance_mask"):
                    record["instance_mask"] = dataset.load_instance_mask(index)
                if distance_preds is not None:
                    record["distance_pred"] = distance_preds[batch_item_index]
                prediction_records.append(record)

            print_progress(
                index + 1,
                total_steps,
                prefix="Validation",
                suffix=f"Elapsed Time: {format_elapsed(time.perf_counter() - start_time)}",
            )

    best_threshold_result, evaluated_thresholds = search_best_threshold(
        prediction_records,
        metric_names,
        visual_metric,
        config,
    )
    best_threshold = best_threshold_result["threshold"]
    final_metric_progress = {
        "current": 0,
        "total": max(1, len(prediction_records)),
        "last_printed": 0,
        "print_every": max(1, len(prediction_records) // 20),
        "start_time": time.perf_counter(),
        "prefix": "Final metrics",
    }
    print_progress(
        0,
        final_metric_progress["total"],
        prefix=final_metric_progress["prefix"],
        suffix="elapsed time: 0.0s",
    )
    final_threshold_result = score_threshold(
        prediction_records,
        best_threshold,
        metric_names,
        visual_metric,
        config,
        include_instance_metrics=True,
        progress_state=final_metric_progress,
    )
    print_progress(
        final_metric_progress["total"],
        final_metric_progress["total"],
        prefix=final_metric_progress["prefix"],
        suffix=f"elapsed time: {format_elapsed(time.perf_counter() - final_metric_progress['start_time'])}",
    )
    scores = final_threshold_result["scores"]
    rows = final_threshold_result["rows"]
    sample_scores = final_threshold_result["sample_scores"]
    avg_scores = summarize_metric_scores(scores)
    avg_scores["prediction_threshold"] = best_threshold
    avg_scores["threshold_selection_metric"] = THRESHOLD_SELECTION_METRIC

    print(
        f"Selected prediction threshold: {best_threshold:.2f} "
        f"by adaptive interval search on mean {THRESHOLD_SELECTION_METRIC}"
    )

    if save_visuals:
        selections = select_best_worst_samples(sample_scores, visuals_limit)
        save_eval_visual_samples(
            model,
            dataset,
            device,
            selections,
            visuals_dir,
            best_threshold,
        )
        print(f"Saved evaluation visualizations: {len(selections)}")

    append_eval_metric_rows(rows, output_paths["eval_metrics"])
    append_threshold_search_rows(
        summarize_threshold_search(evaluated_thresholds, metric_names),
        output_paths["threshold_search"],
        metric_names,
    )
    monitor.stop(total_steps)

    return avg_scores
