import os
import time

import numpy as np
import torch

from evaluation.metrics import compute_all_metrics, normalize_metric_names
from evaluation.visualization import save_prediction_visualization
from preprocessing.normalization import normalize
from utils.csv_logging import append_eval_metric_rows
from utils.progress import format_elapsed, print_progress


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


def preprocess_eval_sample(image, mask):
    image = normalize(image)
    mask = mask.astype(np.float32)

    if image.ndim == 3:
        image = np.transpose(image, (2, 0, 1))

    return image, mask


def iter_eval_batches(dataset, batch_size):
    batch_size = max(1, int(batch_size))
    batch_items = []
    batch_shape = None

    def build_batch(items):
        indices, images, masks = zip(*items)
        images = torch.tensor(np.stack(images), dtype=torch.float32)
        return indices, images, masks

    for index in range(len(dataset)):
        image, mask = dataset[index]
        image, mask = preprocess_eval_sample(image, mask)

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
            image, mask = preprocess_eval_sample(image, mask)

            x = torch.tensor(image, dtype=torch.float32).unsqueeze(0).to(device)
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


def evaluate(model, dataset, device, metric_names, output_paths, config, resource_monitor_cls):
    model.eval()

    normalize_metric_names(metric_names)
    visual_metric = config["eval_visuals_metric"].lower()
    normalize_metric_names([visual_metric])

    metric_names = ["dice", "iou"]
    scores = {name: [] for name in metric_names}
    rows = []
    sample_scores = []
    save_visuals = config["save_eval_visuals"]
    visuals_dir = output_paths["eval_visuals_dir"]
    visuals_limit = config["eval_visuals_limit"]
    threshold = config["prediction_threshold"]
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
                metric_values = compute_all_metrics(pred, mask)
                sample_scores.append({
                    "index": index,
                    "score": metric_values[visual_metric],
                })
                monitor.sample(index + 1)
                for name in metric_names:
                    scores[name].append(metric_values[name])

                rows.append({
                    "index": index + 1,
                    "dice": metric_values["dice"],
                    "iou": metric_values["iou"],
                })

            print_progress(
                index + 1,
                total_steps,
                prefix="Validation",
                suffix=f"Elapsed Time: {format_elapsed(time.perf_counter() - start_time)}",
            )

    avg_scores = {
        name: np.mean(metric_scores)
        for name, metric_scores in scores.items()
    }

    if save_visuals:
        selections = select_best_worst_samples(sample_scores, visuals_limit)
        save_eval_visual_samples(
            model,
            dataset,
            device,
            selections,
            visuals_dir,
            threshold,
        )
        print(f"Saved evaluation visualizations: {len(selections)}")

    append_eval_metric_rows(rows, output_paths["eval_metrics"])
    monitor.stop(total_steps)

    return avg_scores
