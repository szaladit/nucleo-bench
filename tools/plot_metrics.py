import argparse
import csv
import json
import os
import re
import sys
from pathlib import Path

import matplotlib.pyplot as plt
from scipy.signal import savgol_filter

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from config import CONFIG
from pipeline.evaluation.metrics import SEMANTIC_METRIC_NAMES
from config.sys_config import (
    PLOTS_DIRNAME,
    PLOT_LOSS_SMOOTHING_POLYORDER,
    PLOT_LOSS_SMOOTHING_WINDOW,
    CONFIG_SNAPSHOT_FILENAME,
    RUNS_ROOT,
)


DEFAULT_OUTPUT_DIRNAME = PLOTS_DIRNAME
DEFAULT_RUNS_ROOT = Path(RUNS_ROOT)
INSTANCE_COUNT_COLORS = {
    "tp": "tab:green",
    "fp": "tab:red",
    "fn": "tab:blue",
    "ground_truth": "black",
}
INSTANCE_QUALITY_LABELS = {
    "aji": "AJI - Aggregated Jaccard Index",
    "pq": "PQ - Panoptic Quality",
    "sq": "SQ - Segmentation Quality",
    "dq": "DQ - Detection Quality",
}


def read_csv_if_exists(path):
    if not path.exists():
        return []

    with open(path, newline="") as csv_file:
        return list(csv.DictReader(csv_file))


def prepare_output_dir(run_dir, output_dir):
    if output_dir is None:
        output_dir = run_dir / DEFAULT_OUTPUT_DIRNAME
    else:
        output_dir = Path(output_dir)

    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir


def find_latest_run_dir(runs_root=DEFAULT_RUNS_ROOT):
    runs_root = Path(runs_root)

    if not runs_root.exists():
        raise FileNotFoundError(f"Runs directory not found: {runs_root}")

    run_dirs = [path for path in runs_root.iterdir() if path.is_dir()]
    if not run_dirs:
        raise FileNotFoundError(f"No run directories found in: {runs_root}")

    return sorted(run_dirs, key=lambda path: path.name)[-1]


def resolve_run_dir(run_arg):
    if run_arg:
        run_dir = Path(run_arg)
        if not run_dir.is_dir():
            raise FileNotFoundError(f"Run directory not found: {run_dir}")
        return run_dir

    return find_latest_run_dir()


def to_float(value):
    try:
        if value == "":
            return None
        return float(value)
    except (TypeError, ValueError):
        return None


def epoch_sort_key(epoch):
    numeric_epoch = to_float(epoch)
    if numeric_epoch is None:
        return (1, epoch)
    return (0, numeric_epoch)


def normalize_epoch_id(epoch):
    numeric_epoch = to_float(epoch)
    if numeric_epoch is not None and numeric_epoch.is_integer():
        return str(int(numeric_epoch))
    return str(epoch)


def collect_series(rows, x_column, y_columns, group_by_epoch=False, epoch_column="epoch"):
    series = []
    has_multiple_columns = len(y_columns) > 1

    for y_column in y_columns:
        grouped_points = {}

        for row in rows:
            epoch = row.get(epoch_column)
            x = to_float(row.get(x_column))
            y = to_float(row.get(y_column))

            if x is None or y is None:
                continue

            if group_by_epoch:
                if epoch is None:
                    continue
                series_key = epoch
            else:
                series_key = y_column

            grouped_points.setdefault(series_key, []).append((x, y))

        if group_by_epoch:
            sorted_keys = sorted(grouped_points, key=epoch_sort_key)
        else:
            sorted_keys = grouped_points.keys()

        for series_key in sorted_keys:
            points = sorted(grouped_points[series_key], key=lambda point: point[0])
            x_values = [point[0] for point in points]
            y_values = [point[1] for point in points]

            if group_by_epoch:
                label = f"Epoch {series_key}"
                if has_multiple_columns:
                    label = f"{label} {y_column}"
            else:
                label = y_column

            series.append((label, x_values, y_values))

    return series


def smooth_loss_values(values):
    point_count = len(values)
    if point_count < 3:
        return values

    requested_window = max(3, int(PLOT_LOSS_SMOOTHING_WINDOW))
    window_length = min(requested_window, point_count)
    if window_length % 2 == 0:
        window_length -= 1

    polyorder = max(1, int(PLOT_LOSS_SMOOTHING_POLYORDER))
    polyorder = min(polyorder, window_length - 1)
    if window_length <= polyorder:
        return values

    return savgol_filter(values, window_length=window_length, polyorder=polyorder).tolist()


def build_epoch_smoothed_series(rows, epoch_column="epoch", value_column="loss"):
    grouped_values = {}

    for row in rows:
        epoch = row.get(epoch_column)
        value = to_float(row.get(value_column))
        if epoch is None or value is None:
            continue
        grouped_values.setdefault(epoch, []).append(value)

    series = []
    for epoch in sorted(grouped_values, key=epoch_sort_key):
        values = grouped_values[epoch]
        x_values = list(range(1, len(values) + 1))
        series.append((f"Epoch {epoch}", x_values, smooth_loss_values(values)))

    return series


def indexed_output_path(output_path, index):
    return output_path.with_name(f"{output_path.stem}_{index:03d}{output_path.suffix}")


def chunk_series(series, max_items):
    if max_items is None or max_items <= 0:
        return [series]

    return [
        series[index:index + max_items]
        for index in range(0, len(series), max_items)
    ]


def get_series_epoch(label):
    if not label.startswith("Epoch "):
        return None

    parts = label.split()
    if len(parts) < 2:
        return None

    return normalize_epoch_id(parts[1])


def get_series_epochs(series):
    epochs = []
    for label, _, _ in series:
        epoch = get_series_epoch(label)
        if epoch is not None and epoch not in epochs:
            epochs.append(epoch)
    return epochs


def load_plot_config(run_dir):
    snapshot = Path(run_dir) / CONFIG_SNAPSHOT_FILENAME
    if not snapshot.exists():
        # Preserve CLI support for legacy CSV-only directories.
        return dict(CONFIG)
    with snapshot.open(encoding="utf-8") as source:
        config = json.load(source)
    if not isinstance(config, dict):
        raise ValueError(f"Run configuration must be a JSON object: {snapshot}")
    return config


def get_plot_epoch_selection(plot_config=None):
    config = CONFIG if plot_config is None else plot_config
    selected_epochs = config.get("plot_selected_epochs", [])
    return {normalize_epoch_id(epoch) for epoch in selected_epochs}


def filter_series_by_config(series, plot_config=None):
    selected_epochs = get_plot_epoch_selection(plot_config)

    return [
        item
        for item in series
        if get_series_epoch(item[0]) in selected_epochs
    ]


def chunk_series_by_epoch(series, max_epochs):
    if max_epochs is None or max_epochs <= 0:
        return [series]

    epochs = get_series_epochs(series)

    if not epochs:
        return chunk_series(series, max_epochs)

    chunks = []
    for index in range(0, len(epochs), max_epochs):
        epoch_chunk = set(epochs[index:index + max_epochs])
        chunks.append([
            item
            for item in series
            if get_series_epoch(item[0]) in epoch_chunk
        ])

    return chunks


def chunk_title_suffix(series_chunk):
    epochs = get_series_epochs(series_chunk)

    if not epochs:
        return None

    return f"Epoch {epochs[0]} - Epoch {epochs[-1]}"


def save_series_plot(
    series,
    title,
    x_label,
    y_label,
    output_path,
    group_by_epoch=False,
    label_overrides=None,
    color_overrides=None,
    points_only=False,
):
    if not series:
        return None

    label_overrides = label_overrides or {}
    color_overrides = color_overrides or {}
    plt.figure(figsize=(10, 5))

    color_by_label = {}
    color_cycle = plt.rcParams["axes.prop_cycle"].by_key()["color"]

    for label, x_values, y_values in series:
        plot_args = {"label": label_overrides.get(label, label)}
        if label in color_overrides:
            plot_args["color"] = color_overrides[label]
        elif group_by_epoch:
            if label not in color_by_label:
                color_by_label[label] = color_cycle[len(color_by_label) % len(color_cycle)]
            plot_args["color"] = color_by_label[label]

        if points_only:
            plot_args.update({"s": 6, "alpha": 0.8})
            plt.scatter(x_values, y_values, **plot_args)
        else:
            plot_args["linewidth"] = 1
            plt.plot(x_values, y_values, **plot_args)

    plt.xlabel(x_label)
    plt.ylabel(y_label)
    plt.title(title)
    plt.grid(True, alpha=0.3)

    if len(series) > 1 or group_by_epoch:
        handles, labels = plt.gca().get_legend_handles_labels()
        unique_entries = dict(zip(labels, handles))
        plt.legend(unique_entries.values(), unique_entries.keys())

    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close()
    return output_path


def save_plot(
    rows,
    x_column,
    y_columns,
    title,
    x_label,
    y_label,
    output_path,
    group_by_epoch=False,
    label_overrides=None,
    color_overrides=None,
    points_only=False,
    plot_config=None,
):
    series = collect_series(rows, x_column, y_columns, group_by_epoch=group_by_epoch)
    if not series:
        return []

    if group_by_epoch:
        series = filter_series_by_config(series, plot_config)
        if not series:
            return []
        config = CONFIG if plot_config is None else plot_config
        max_series_per_plot = int(config.get("plot_max_epochs_per_image", 5))
        series_chunks = chunk_series_by_epoch(series, max_series_per_plot)
    else:
        series_chunks = chunk_series(series, None)
    use_indexed_paths = len(series_chunks) > 1 or group_by_epoch
    created_paths = []

    for index, series_chunk in enumerate(series_chunks, start=1):
        current_output_path = indexed_output_path(output_path, index) if use_indexed_paths else output_path
        current_title = title

        if len(series_chunks) > 1:
            suffix = chunk_title_suffix(series_chunk)
            if suffix:
                current_title = f"{title} ({suffix})"

        created_path = save_series_plot(
            series_chunk,
            title=current_title,
            x_label=x_label,
            y_label=y_label,
            output_path=current_output_path,
            group_by_epoch=group_by_epoch,
            label_overrides=label_overrides,
            color_overrides=color_overrides,
            points_only=points_only,
        )
        if created_path:
            created_paths.append(created_path)

    return created_paths


def plot_metrics(
    run_dir,
    output_dir,
    csv_name,
    columns,
    title,
    x_label,
    y_label,
    filename,
    group_by_epoch=False,
    label_overrides=None,
    color_overrides=None,
    points_only=False,
    plot_config=None,
):
    rows = read_csv_if_exists(run_dir / csv_name)
    if not rows:
        return []

    output_path = output_dir / filename
    created_paths = save_plot(
        rows=rows,
        x_column="index",
        y_columns=columns,
        title=title,
        x_label=x_label,
        y_label=y_label,
        output_path=output_path,
        group_by_epoch=group_by_epoch,
        label_overrides=label_overrides,
        color_overrides=color_overrides,
        points_only=points_only,
        plot_config=load_plot_config(run_dir) if plot_config is None else plot_config,
    )
    return created_paths


def add_ground_truth_instance_counts(rows):
    enriched_rows = []
    for row in rows:
        enriched_row = dict(row)
        true_positive = to_float(row.get("tp"))
        false_negative = to_float(row.get("fn"))
        if true_positive is not None and false_negative is not None:
            enriched_row["ground_truth"] = true_positive + false_negative
        enriched_rows.append(enriched_row)
    return enriched_rows


def plot_instance_detection_counts(run_dir, output_dir, csv_name, stage_name, filename):
    rows = add_ground_truth_instance_counts(read_csv_if_exists(run_dir / csv_name))
    if not rows:
        return []

    return save_plot(
        rows=rows,
        x_column="index",
        y_columns=["tp", "fp", "fn", "ground_truth"],
        title=f"{stage_name} instance detection counts",
        x_label="Sample",
        y_label="Count",
        output_path=output_dir / filename,
        label_overrides={
            "tp": "True Positive",
            "fp": "False Positive",
            "fn": "False Negative",
            "ground_truth": "GT Count",
        },
        color_overrides=INSTANCE_COUNT_COLORS,
        points_only=True,
    )


def plot_resource_usage(run_dir, output_dir, csv_name, prefix, group_by_epoch=False, plot_config=None):
    rows = read_csv_if_exists(run_dir / csv_name)
    if not rows:
        return []

    plot_config = load_plot_config(run_dir) if plot_config is None else plot_config
    created_paths = []
    resource_groups = [
        (
            ["cpu_percent"],
            f"{prefix} CPU usage",
            "Elapsed Time (seconds)",
            "CPU (%)",
            f"{prefix.lower()}_cpu_usage.png",
        ),
        (
            ["ram_mb"],
            f"{prefix} RAM usage",
            "Elapsed Time (seconds)",
            "Memory (MB)",
            f"{prefix.lower()}_ram_usage.png",
        ),
        (
            ["gpu_memory_mb"],
            f"{prefix} GPU memory usage",
            "Elapsed Time (seconds)",
            "Memory (MB)",
            f"{prefix.lower()}_gpu_memory_usage.png",
        ),
        (
            ["gpu_peak_memory_mb"],
            f"{prefix} GPU peak memory usage",
            "Elapsed Time (seconds)",
            "Memory (MB)",
            f"{prefix.lower()}_gpu_peak_memory_usage.png",
        ),
        (
            ["gpu_percent"],
            f"{prefix} GPU usage",
            "Elapsed Time (seconds)",
            "GPU (%)",
            f"{prefix.lower()}_gpu_usage.png",
        ),
    ]

    for columns, title, x_label, y_label, filename in resource_groups:
        output_path = output_dir / filename
        new_paths = save_plot(
            rows=rows,
            x_column="elapsed_seconds",
            y_columns=columns,
            title=f"{title} by epoch" if group_by_epoch else title,
            x_label=x_label,
            y_label=y_label,
            output_path=output_path,
            group_by_epoch=group_by_epoch,
            plot_config=plot_config,
        )
        created_paths.extend(new_paths)

    return created_paths


def plot_training_epoch_curves(run_dir, output_dir, plot_config=None):
    plot_config = load_plot_config(run_dir) if plot_config is None else plot_config
    rows = read_csv_if_exists(run_dir / "train_metrics.csv")
    series = filter_series_by_config(build_epoch_smoothed_series(rows), plot_config)
    if not series:
        return []

    max_epochs = int(plot_config.get("plot_max_epochs_per_image", 5))
    series_chunks = chunk_series_by_epoch(series, max_epochs)
    output_path = output_dir / "training_loss_epoch_curves.png"
    created_paths = []

    for index, series_chunk in enumerate(series_chunks, start=1):
        current_output_path = (
            indexed_output_path(output_path, index)
            if len(series_chunks) > 1
            else output_path
        )
        title = "Smoothed training-loss curves for selected epochs"
        suffix = chunk_title_suffix(series_chunk)
        if len(series_chunks) > 1 and suffix:
            title = f"{title} ({suffix})"

        created_path = save_series_plot(
            series_chunk,
            title=title,
            x_label="Step within epoch",
            y_label="Smoothed loss",
            output_path=current_output_path,
            group_by_epoch=True,
        )
        if created_path:
            created_paths.append(created_path)

    return created_paths


def plot_run(run_dir, output_dir=None):
    run_dir = Path(run_dir)
    plot_config = load_plot_config(run_dir)
    output_dir = prepare_output_dir(run_dir, output_dir)

    created_paths = []
    created_paths.extend(
        plot_metrics(
            run_dir=run_dir,
            output_dir=output_dir,
            csv_name="train_metrics.csv",
            columns=["loss"],
            title="Training loss by epoch",
            x_label="Step",
            y_label="Loss",
            filename="training_loss.png",
            group_by_epoch=True,
            plot_config=plot_config,
        )
    )
    created_paths.extend(
        plot_metrics(
            run_dir=run_dir,
            output_dir=output_dir,
            csv_name="eval_metrics.csv",
            columns=list(SEMANTIC_METRIC_NAMES),
            title="Evaluation semantic metrics",
            x_label="Sample",
            y_label="Score",
            filename="evaluation_semantic_metrics.png",
            points_only=True,
        )
    )
    created_paths.extend(
        plot_metrics(
            run_dir=run_dir,
            output_dir=output_dir,
            csv_name="eval_metrics.csv",
            columns=["aji", "pq", "sq", "dq"],
            title="Evaluation instance quality metrics",
            x_label="Sample",
            y_label="Score",
            filename="evaluation_instance_quality_metrics.png",
            label_overrides=INSTANCE_QUALITY_LABELS,
            points_only=True,
        )
    )
    created_paths.extend(
        plot_instance_detection_counts(
            run_dir,
            output_dir,
            "eval_metrics.csv",
            "Evaluation",
            "evaluation_instance_detection_counts.png",
        )
    )
    created_paths.extend(plot_training_epoch_curves(run_dir, output_dir, plot_config))
    created_paths.extend(
        plot_metrics(
            run_dir=run_dir,
            output_dir=output_dir,
            csv_name="test_metrics.csv",
            columns=list(SEMANTIC_METRIC_NAMES),
            title="Test semantic metrics",
            x_label="Sample",
            y_label="Score",
            filename="test_semantic_metrics.png",
            points_only=True,
        )
    )
    created_paths.extend(
        plot_metrics(
            run_dir=run_dir,
            output_dir=output_dir,
            csv_name="test_metrics.csv",
            columns=["aji", "pq", "sq", "dq"],
            title="Test instance quality metrics",
            x_label="Sample",
            y_label="Score",
            filename="test_instance_quality_metrics.png",
            label_overrides=INSTANCE_QUALITY_LABELS,
            points_only=True,
        )
    )
    created_paths.extend(
        plot_instance_detection_counts(
            run_dir,
            output_dir,
            "test_metrics.csv",
            "Test",
            "test_instance_detection_counts.png",
        )
    )
    created_paths.extend(
        plot_resource_usage(
            run_dir,
            output_dir,
            "train_resource_usage.csv",
            "Train",
            group_by_epoch=True,
            plot_config=plot_config,
        )
    )
    created_paths.extend(plot_resource_usage(run_dir, output_dir, "eval_resource_usage.csv", "Eval"))
    created_paths.extend(
        plot_resource_usage(
            run_dir,
            output_dir,
            "test_resource_usage.csv",
            "Test",
        )
    )

    if (run_dir / "resource_usage.csv").exists():
        created_paths.extend(plot_resource_usage(run_dir, output_dir, "resource_usage.csv", "Resource"))

    # Regeneration may now need fewer chunks; don't leave obsolete epoch images
    # in Saved runs alongside the newly generated selection.
    epoch_image = re.compile(
        r"(?:training_loss(?:_epoch_curves)?|train_(?:cpu_usage|ram_usage|gpu_memory_usage|gpu_peak_memory_usage|gpu_usage))(?:_\d{3})?\.png"
    )
    created_names = {path.name for path in created_paths}
    for path in output_dir.iterdir():
        if path.is_file() and epoch_image.fullmatch(path.name) and path.name not in created_names:
            path.unlink()
    return created_paths


def parse_args():
    parser = argparse.ArgumentParser(
        description="Create PNG diagrams from training/eval/test run CSV files."
    )
    parser.add_argument(
        "--run",
        default=None,
        help="Run directory containing training, eval, test, and resource CSV files.",
    )
    parser.add_argument(
        "--output-dir",
        default=None,
        help="Directory for generated PNG files. Defaults to <run>/plots.",
    )
    return parser.parse_args()


def main():
    args = parse_args()

    try:
        run_dir = resolve_run_dir(args.run)
    except FileNotFoundError as error:
        print(f"Error: {error}")
        sys.exit(1)

    print(f"Selected run: {os.path.normpath(run_dir)}")

    created_paths = plot_run(run_dir, args.output_dir)

    if not created_paths:
        print("No plots were created. Check that the run directory contains supported CSV files.")
        return

    print("Created plots:")
    for path in created_paths:
        print(f"- {os.path.normpath(path)}")


if __name__ == "__main__":
    main()
