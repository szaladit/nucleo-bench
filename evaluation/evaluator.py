import os
import time

import numpy as np
import torch

from evaluation.metrics import METRIC_FUNCTIONS, compute_all_metrics
from evaluation.visualization import save_prediction_visualization
from models.input_adapter import DEFAULT_INPUT_ADAPTER
from utils.csv_logging import append_eval_metric_rows
from utils.progress import format_elapsed, print_progress


VISUAL_SELECTION_METRIC = "dice"
THRESHOLD_SEARCH_MIN = 0.30
THRESHOLD_SEARCH_MAX = 0.70
THRESHOLD_SEARCH_STEP = 0.05
THRESHOLD_SELECTION_METRIC = "dice"


def get_threshold_candidates():
    count = int(round((THRESHOLD_SEARCH_MAX - THRESHOLD_SEARCH_MIN) / THRESHOLD_SEARCH_STEP))
    return [
        round(THRESHOLD_SEARCH_MIN + index * THRESHOLD_SEARCH_STEP, 2)
        for index in range(count + 1)
    ]


def select_best_threshold(scores_by_threshold):
    ranked_thresholds = []

    for threshold, scores in scores_by_threshold.items():
        selection_scores = scores[THRESHOLD_SELECTION_METRIC]
        mean_score = np.mean(selection_scores) if selection_scores else float("-inf")
        ranked_thresholds.append((mean_score, threshold))

    return max(ranked_thresholds)[1]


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
            pred = model(x)
            pred = torch.sigmoid(pred).cpu().numpy()[0, 0]

            output_path = os.path.join(
                visuals_dir,
                f"{selection['prefix']}_sample_{selection['rank']:03d}.png",
            )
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
    threshold_candidates = get_threshold_candidates()
    scores_by_threshold = {
        threshold: {name: [] for name in metric_names}
        for threshold in threshold_candidates
    }
    rows_by_threshold = {
        threshold: []
        for threshold in threshold_candidates
    }
    sample_scores_by_threshold = {
        threshold: []
        for threshold in threshold_candidates
    }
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
            preds = model(x)
            preds = torch.sigmoid(preds).cpu().numpy()[:, 0]

            for index, pred, mask in zip(indices, preds, masks):
                monitor.sample(index + 1)

                for threshold in threshold_candidates:
                    metric_values = compute_all_metrics(pred, mask, threshold=threshold)
                    sample_scores_by_threshold[threshold].append({
                        "index": index,
                        "score": metric_values[visual_metric],
                    })
                    for name in metric_names:
                        scores_by_threshold[threshold][name].append(metric_values[name])

                    row = {"index": index + 1}
                    row.update({
                        name: metric_values[name]
                        for name in metric_names
                    })
                    rows_by_threshold[threshold].append(row)

            print_progress(
                index + 1,
                total_steps,
                prefix="Validation",
                suffix=f"Elapsed Time: {format_elapsed(time.perf_counter() - start_time)}",
            )

    best_threshold = select_best_threshold(scores_by_threshold)
    scores = scores_by_threshold[best_threshold]
    rows = rows_by_threshold[best_threshold]
    sample_scores = sample_scores_by_threshold[best_threshold]
    avg_scores = {
        name: np.mean(metric_scores)
        for name, metric_scores in scores.items()
    }
    avg_scores["prediction_threshold"] = best_threshold
    avg_scores["threshold_selection_metric"] = THRESHOLD_SELECTION_METRIC

    print(
        f"Selected prediction threshold: {best_threshold:.2f} "
        f"by mean {THRESHOLD_SELECTION_METRIC}"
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
    monitor.stop(total_steps)

    return avg_scores
