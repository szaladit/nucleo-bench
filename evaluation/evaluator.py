import os
import time

import numpy as np
import torch

from evaluation.metrics import compute_metrics, normalize_metric_names
from evaluation.visualization import save_prediction_visualization
from preprocessing.normalization import normalize
from utils.csv_logging import append_metric_rows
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


def evaluate(model, dataset, device, metric_names, split, output_paths, config, resource_monitor_cls):
    model.eval()

    metric_names = normalize_metric_names(metric_names)
    visual_metric = config["eval_visuals_metric"].lower()
    if visual_metric not in metric_names:
        metric_names = normalize_metric_names(metric_names + [visual_metric])

    scores = {name: [] for name in metric_names}
    rows = []
    sample_scores = []
    save_visuals = config["save_eval_visuals"]
    visuals_dir = output_paths["eval_visuals_dir"]
    visuals_limit = config["eval_visuals_limit"]
    threshold = config["prediction_threshold"]
    total_steps = len(dataset)
    start_time = time.perf_counter()
    monitor = resource_monitor_cls(
        output_paths["resource_usage"],
        stage="eval",
        split=split,
        sample_interval=config["resource_sample_interval"],
    )
    monitor.start()

    print_progress(0, total_steps, prefix="Validation", suffix="Elapsed Time: 0.0s")
    with torch.no_grad():
        for i in range(total_steps):
            image, mask = dataset[i]
            image, mask = preprocess_eval_sample(image, mask)

            x = torch.tensor(image, dtype=torch.float32).unsqueeze(0).to(device)
            y = mask

            pred = model(x)
            pred = torch.sigmoid(pred).cpu().numpy()[0, 0]

            metric_values = compute_metrics(pred, y, metric_names)
            sample_scores.append({
                "index": i,
                "score": metric_values[visual_metric],
            })
            monitor.sample(i + 1)
            for name, score in metric_values.items():
                scores[name].append(score)
                rows.append({
                    "stage": "eval",
                    "split": split,
                    "epoch": "",
                    "step": i + 1,
                    "metric": name,
                    "value": score,
                })

            print_progress(
                i + 1,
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

    append_metric_rows(rows, output_paths["eval_metrics"])
    monitor.stop(total_steps)

    return avg_scores
