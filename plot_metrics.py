import argparse
import csv
import os
from pathlib import Path

import matplotlib.pyplot as plt


DEFAULT_OUTPUT_DIRNAME = "plots"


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


def to_float(value):
    try:
        if value == "":
            return None
        return float(value)
    except (TypeError, ValueError):
        return None


def collect_series(rows, x_column, y_columns):
    series = []

    for y_column in y_columns:
        x_values = []
        y_values = []

        for row in rows:
            x = to_float(row.get(x_column))
            y = to_float(row.get(y_column))
            if x is not None and y is not None:
                x_values.append(x)
                y_values.append(y)

        if x_values and y_values:
            series.append((y_column, x_values, y_values))

    return series


def collect_epoch_series(rows, x_column, y_column, epoch_column="epoch"):
    grouped_rows = {}

    for row in rows:
        epoch = row.get(epoch_column)
        x = to_float(row.get(x_column))
        y = to_float(row.get(y_column))

        if epoch is None or x is None or y is None:
            continue

        grouped_rows.setdefault(epoch, []).append((x, y))

    def epoch_sort_key(epoch):
        numeric_epoch = to_float(epoch)
        if numeric_epoch is None:
            return (1, epoch)
        return (0, numeric_epoch)

    series = []
    for epoch in sorted(grouped_rows, key=epoch_sort_key):
        points = sorted(grouped_rows[epoch], key=lambda point: point[0])
        x_values = [point[0] for point in points]
        y_values = [point[1] for point in points]
        series.append((f"Epoch {epoch}", x_values, y_values))

    return series


def save_line_plot(rows, x_column, y_columns, title, x_label, y_label, output_path):
    series = collect_series(rows, x_column, y_columns)
    if not series:
        return False

    plt.figure(figsize=(10, 5))

    for label, x_values, y_values in series:
        plt.plot(x_values, y_values, label=label, linewidth=2)

    plt.xlabel(x_label)
    plt.ylabel(y_label)
    plt.title(title)
    plt.grid(True, alpha=0.3)

    if len(series) > 1:
        plt.legend()

    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close()
    return True


def save_epoch_line_plot(rows, x_column, y_column, title, x_label, y_label, output_path):
    series = collect_epoch_series(rows, x_column, y_column)
    if not series:
        return False

    plt.figure(figsize=(10, 5))

    for label, x_values, y_values in series:
        plt.plot(x_values, y_values, label=label, linewidth=2)

    plt.xlabel(x_label)
    plt.ylabel(y_label)
    plt.title(title)
    plt.grid(True, alpha=0.3)
    plt.legend(title="Epoch")
    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close()
    return True


def plot_training_loss(run_dir, output_dir):
    rows = read_csv_if_exists(run_dir / "train_metrics.csv")
    if not rows:
        return []

    output_path = output_dir / "training_loss.png"
    created = save_epoch_line_plot(
        rows=rows,
        x_column="index",
        y_column="loss",
        title="Training loss by epoch",
        x_label="Step",
        y_label="Loss",
        output_path=output_path,
    )
    return [output_path] if created else []


def plot_eval_metrics(run_dir, output_dir):
    rows = read_csv_if_exists(run_dir / "eval_metrics.csv")
    if not rows:
        return []

    output_path = output_dir / "evaluation_metrics.png"
    created = save_line_plot(
        rows=rows,
        x_column="index",
        y_columns=["dice", "iou", "f1"],
        title="Evaluation metrics",
        x_label="Sample",
        y_label="Score",
        output_path=output_path,
    )
    return [output_path] if created else []


def plot_resource_usage(run_dir, output_dir, csv_name, prefix):
    rows = read_csv_if_exists(run_dir / csv_name)
    if not rows:
        return []

    created_paths = []
    resource_groups = [
        (
            ["cpu_percent"],
            f"{prefix} CPU usage",
            "Elapsed time (seconds)",
            "CPU (%)",
            f"{prefix.lower()}_cpu_usage.png",
        ),
        (
            ["ram_mb", "gpu_memory_mb", "gpu_peak_memory_mb"],
            f"{prefix} memory usage",
            "Elapsed time (seconds)",
            "Memory (MB)",
            f"{prefix.lower()}_memory_usage.png",
        ),
    ]

    for columns, title, x_label, y_label, filename in resource_groups:
        output_path = output_dir / filename
        created = save_line_plot(
            rows=rows,
            x_column="elapsed_seconds",
            y_columns=columns,
            title=title,
            x_label=x_label,
            y_label=y_label,
            output_path=output_path,
        )
        if created:
            created_paths.append(output_path)

    return created_paths


def plot_run(run_dir, output_dir=None):
    run_dir = Path(run_dir)
    output_dir = prepare_output_dir(run_dir, output_dir)

    created_paths = []
    created_paths.extend(plot_training_loss(run_dir, output_dir))
    created_paths.extend(plot_eval_metrics(run_dir, output_dir))
    created_paths.extend(plot_resource_usage(run_dir, output_dir, "train_resource_usage.csv", "Train"))
    created_paths.extend(plot_resource_usage(run_dir, output_dir, "eval_resource_usage.csv", "Eval"))

    if (run_dir / "resource_usage.csv").exists():
        created_paths.extend(plot_resource_usage(run_dir, output_dir, "resource_usage.csv", "Resource"))

    return created_paths


def parse_args():
    parser = argparse.ArgumentParser(
        description="Create PNG diagrams from training/evaluation run CSV files."
    )
    parser.add_argument(
        "--run",
        required=True,
        help="Run directory that contains train_metrics.csv, eval_metrics.csv, and resource CSV files.",
    )
    parser.add_argument(
        "--output-dir",
        default=None,
        help="Directory for generated PNG files. Defaults to <run>/plots.",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    created_paths = plot_run(args.run, args.output_dir)

    if not created_paths:
        print("No plots were created. Check that the run directory contains supported CSV files.")
        return

    print("Created plots:")
    for path in created_paths:
        print(f"- {os.path.normpath(path)}")


if __name__ == "__main__":
    main()
