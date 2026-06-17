import argparse
import csv
import os
import sys
from pathlib import Path

import matplotlib.pyplot as plt


DEFAULT_OUTPUT_DIRNAME = "plots"
DEFAULT_RUNS_ROOT = Path("generated_files/runs")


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


def collect_series(rows, x_column, y_columns, group_by_epoch=False, epoch_column="epoch"):
    series = []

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
            else:
                label = y_column

            series.append((label, x_values, y_values))

    return series


def save_plot(rows, x_column, y_columns, title, x_label, y_label, output_path, group_by_epoch=False):
    series = collect_series(rows, x_column, y_columns, group_by_epoch=group_by_epoch)
    if not series:
        return False

    plt.figure(figsize=(10, 5))

    color_by_label = {}
    color_cycle = plt.rcParams["axes.prop_cycle"].by_key()["color"]

    for label, x_values, y_values in series:
        plot_args = {"label": label, "linewidth": 2}
        if group_by_epoch:
            if label not in color_by_label:
                color_by_label[label] = color_cycle[len(color_by_label) % len(color_cycle)]
            plot_args["color"] = color_by_label[label]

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
    return True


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
):
    rows = read_csv_if_exists(run_dir / csv_name)
    if not rows:
        return []

    output_path = output_dir / filename
    created = save_plot(
        rows=rows,
        x_column="index",
        y_columns=columns,
        title=title,
        x_label=x_label,
        y_label=y_label,
        output_path=output_path,
        group_by_epoch=group_by_epoch,
    )
    return [output_path] if created else []


def plot_resource_usage(run_dir, output_dir, csv_name, prefix, group_by_epoch=False):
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
        (
            ["gpu_percent"],
            f"{prefix} GPU usage",
            "Elapsed time (seconds)",
            "GPU (%)",
            f"{prefix.lower()}_gpu_usage.png",
        ),
    ]

    for columns, title, x_label, y_label, filename in resource_groups:
        output_path = output_dir / filename
        created = save_plot(
            rows=rows,
            x_column="elapsed_seconds",
            y_columns=columns,
            title=f"{title} by epoch" if group_by_epoch else title,
            x_label=x_label,
            y_label=y_label,
            output_path=output_path,
            group_by_epoch=group_by_epoch,
        )
        if created:
            created_paths.append(output_path)

    return created_paths


def plot_run(run_dir, output_dir=None):
    run_dir = Path(run_dir)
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
        )
    )
    created_paths.extend(
        plot_metrics(
            run_dir=run_dir,
            output_dir=output_dir,
            csv_name="eval_metrics.csv",
            columns=["dice", "iou", "f1"],
            title="Evaluation metrics",
            x_label="Sample",
            y_label="Score",
            filename="evaluation_metrics.png",
        )
    )
    created_paths.extend(
        plot_resource_usage(
            run_dir,
            output_dir,
            "train_resource_usage.csv",
            "Train",
            group_by_epoch=True,
        )
    )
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
        default=None,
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
