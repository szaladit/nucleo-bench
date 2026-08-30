import argparse
import csv
import json
import os
import shutil
import sys
from pathlib import Path

import torch


ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from config import CONFIG
from config.sys_config import GENERATED_SPLIT_RATIOS, GENERATED_SPLIT_SEED
from pipeline.evaluation.evaluator import evaluate
from pipeline.evaluation.metrics import INSTANCE_METRIC_NAMES, SEMANTIC_METRIC_NAMES
from pipeline.evaluation.resource_monitor import ResourceMonitor
from main import (
    build_run_summary,
    create_run_plots,
    load_pipeline_dataset,
    save_json,
    save_run_dataset_manifest_snapshot,
    summarize_values,
)
from models.model_factory import create_model, get_available_model_names
from pipeline.training.trainer import load_checkpoint
from utils.run_paths import (
    CHECKPOINT_FILENAME,
    CONFIG_SNAPSHOT_FILENAME,
    RUNS_ROOT,
    SUMMARY_FILENAME,
    TRAIN_METRICS_FILENAME,
    TRAIN_RESOURCE_USAGE_FILENAME,
    create_run_paths,
)


def read_json(path):
    with open(path, encoding="utf-8") as json_file:
        return json.load(json_file)


def resolve_run_dir(run_arg, runs_root=RUNS_ROOT):
    run_path = Path(run_arg)
    if run_path.is_dir():
        return run_path

    candidate = Path(runs_root) / run_arg
    if candidate.is_dir():
        return candidate

    raise FileNotFoundError(f"Run directory not found: {run_arg}")


def load_run_config(run_dir):
    config_path = run_dir / CONFIG_SNAPSHOT_FILENAME
    if not config_path.exists():
        raise FileNotFoundError(f"Run config snapshot not found: {config_path}")

    config = dict(CONFIG)
    config.update(read_json(config_path))
    config["mode"] = ["eval"]
    config.setdefault("split_strategy", "official")
    config.setdefault("split_ratios", dict(GENERATED_SPLIT_RATIOS))
    config.setdefault("split_seed", GENERATED_SPLIT_SEED)
    config["reevaluated_from_run"] = run_dir.name
    return config


def resolve_checkpoint_path(run_dir):
    checkpoint_path = run_dir / CHECKPOINT_FILENAME
    if not checkpoint_path.exists():
        raise FileNotFoundError(f"Checkpoint not found: {checkpoint_path}")

    return checkpoint_path


def copy_if_exists(source_path, destination_path):
    if not source_path.exists():
        return False

    os.makedirs(os.path.dirname(destination_path), exist_ok=True)
    shutil.copy2(source_path, destination_path)
    return True


def copy_source_training_artifacts(source_run_dir, output_paths):
    copied = []
    artifact_pairs = [
        (TRAIN_METRICS_FILENAME, output_paths["train_metrics"]),
        (TRAIN_RESOURCE_USAGE_FILENAME, output_paths["train_resource_usage"]),
        (CHECKPOINT_FILENAME, output_paths["checkpoint"]),
    ]

    for filename, destination_path in artifact_pairs:
        if copy_if_exists(source_run_dir / filename, destination_path):
            copied.append(filename)

    return copied


def load_source_loss_stats(source_run_dir):
    summary_path = source_run_dir / SUMMARY_FILENAME
    loss_stats = summarize_values([])
    if summary_path.exists():
        summary = read_json(summary_path)
        loss_stats = {
            stat_name: summary.get(f"loss_{stat_name}", "")
            for stat_name in ["mean", "min", "max"]
        }
        if all(value != "" for value in loss_stats.values()):
            return loss_stats

    train_metrics_path = source_run_dir / TRAIN_METRICS_FILENAME
    if not train_metrics_path.exists():
        return loss_stats

    losses_by_epoch = {}
    with open(train_metrics_path, newline="") as csv_file:
        for row in csv.DictReader(csv_file):
            loss = row.get("loss", "")
            if loss != "":
                losses_by_epoch.setdefault(row.get("epoch", ""), []).append(float(loss))

    epoch_losses = [
        sum(losses) / len(losses)
        for losses in losses_by_epoch.values()
        if losses
    ]

    return summarize_values(epoch_losses)


def build_summary(eval_scores, source_loss_stats, config):
    return build_run_summary(source_loss_stats, {}, config, eval_scores)


def print_evaluation_metric_info():
    print("Semantic metrics:", ", ".join(SEMANTIC_METRIC_NAMES))
    print(
        "Instance metrics:",
        f"{', '.join(INSTANCE_METRIC_NAMES)} when instance masks are available",
    )


def parse_args():
    parser = argparse.ArgumentParser(
        description="Run evaluation again for a saved training run checkpoint."
    )
    parser.add_argument(
        "run",
        help="Run directory path or run ID containing checkpoint.pth and config.json.",
    )
    parser.add_argument(
        "--eval-dataset",
        default=None,
        help="Optional evaluation dataset override. Defaults to the dataset stored in the run config.",
    )
    return parser.parse_args()


def main():
    args = parse_args()

    try:
        source_run_dir = resolve_run_dir(args.run)
        checkpoint_path = resolve_checkpoint_path(source_run_dir)
        config = load_run_config(source_run_dir)
    except FileNotFoundError as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(1)

    if args.eval_dataset:
        config["eval_dataset"] = args.eval_dataset

    output_paths = create_run_paths(config)
    copied_artifacts = copy_source_training_artifacts(source_run_dir, output_paths)
    save_json(config, output_paths["config_snapshot"])
    save_run_dataset_manifest_snapshot(config, output_paths, roles=("eval",))

    print("Reevaluating run:", os.path.normpath(source_run_dir))
    print("Checkpoint:", os.path.normpath(checkpoint_path))
    print("Eval dataset:", config["eval_dataset"])
    print("Model:", config["model"])
    print_evaluation_metric_info()
    print("New run output:", output_paths["run_dir"])
    if copied_artifacts:
        print("Copied source artifacts:", ", ".join(copied_artifacts))
    print()

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = create_model(config).to(device)
    load_checkpoint(model, checkpoint_path, device)
    print("Loaded checkpoint:", os.path.normpath(checkpoint_path))
    print()

    eval_dataset = load_pipeline_dataset(config["eval_dataset"], "eval", config)
    print("Evaluation Started:")
    print(f"Eval dataset size: {len(eval_dataset)}")
    eval_scores = evaluate(
        model,
        eval_dataset,
        device,
        output_paths,
        config,
        ResourceMonitor,
        output_role="eval",
    )

    save_json(
        build_summary(
            eval_scores,
            load_source_loss_stats(source_run_dir),
            config,
        ),
        output_paths["summary"],
    )

    create_run_plots(output_paths["run_dir"])
    print()
    print("End of reevaluation.")
    print("Created run:", output_paths["run_dir"])


if __name__ == "__main__":
    main()
