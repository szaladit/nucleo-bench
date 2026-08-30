import argparse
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
from config.sys_config import (
    CHECKPOINT_FILENAME,
    CONFIG_SNAPSHOT_FILENAME,
    EVAL_METRICS_FILENAME,
    EVAL_RESOURCE_USAGE_FILENAME,
    GENERATED_SPLIT_RATIOS,
    GENERATED_SPLIT_SEED,
    RUNS_ROOT,
    SUMMARY_FILENAME,
    THRESHOLD_SEARCH_FILENAME,
    TRAIN_METRICS_FILENAME,
    TRAIN_RESOURCE_USAGE_FILENAME,
)
from main import (
    build_run_summary,
    create_run_plots,
    load_pipeline_dataset,
    run_preprocessing,
    save_json,
    save_run_dataset_manifest_snapshot,
)
from models.model_factory import create_model
from pipeline.evaluation.evaluator import evaluate
from pipeline.evaluation.resource_monitor import ResourceMonitor
from pipeline.training.trainer import load_checkpoint
from tools.reevaluate_run import load_source_loss_stats
from utils.run_paths import create_run_paths


def read_json(path):
    with open(path, encoding="utf-8") as json_file:
        return json.load(json_file)


def resolve_run_dir(run_arg):
    run_path = Path(run_arg)
    if run_path.is_dir():
        return run_path

    candidate = Path(RUNS_ROOT) / run_arg
    if candidate.is_dir():
        return candidate

    raise FileNotFoundError(f"Run directory not found: {run_arg}")


def load_source_run(run_arg):
    run_dir = resolve_run_dir(run_arg)
    config_path = run_dir / CONFIG_SNAPSHOT_FILENAME
    summary_path = run_dir / SUMMARY_FILENAME
    checkpoint_path = run_dir / CHECKPOINT_FILENAME

    for path in (config_path, summary_path, checkpoint_path):
        if not path.exists():
            raise FileNotFoundError(f"Required source run artifact not found: {path}")

    config = dict(CONFIG)
    config.update(read_json(config_path))
    config["mode"] = ["test"]
    config["tested_from_run"] = run_dir.name
    config.setdefault("split_strategy", "official")
    config.setdefault("split_ratios", dict(GENERATED_SPLIT_RATIOS))
    config.setdefault("split_seed", GENERATED_SPLIT_SEED)

    summary = read_json(summary_path)
    threshold = summary.get("eval_prediction_threshold", summary.get("prediction_threshold"))
    if threshold in (None, ""):
        raise ValueError(
            "The source run has no eval-selected prediction threshold. "
            "Run eval before final test."
        )

    return run_dir, checkpoint_path, config, summary, float(threshold)


def copy_source_artifacts(source_run_dir, output_paths):
    artifact_pairs = [
        (TRAIN_METRICS_FILENAME, output_paths["train_metrics"]),
        (TRAIN_RESOURCE_USAGE_FILENAME, output_paths["train_resource_usage"]),
        (EVAL_METRICS_FILENAME, output_paths["eval_metrics"]),
        (EVAL_RESOURCE_USAGE_FILENAME, output_paths["eval_resource_usage"]),
        (THRESHOLD_SEARCH_FILENAME, output_paths["threshold_search"]),
        (CHECKPOINT_FILENAME, output_paths["checkpoint"]),
    ]

    copied = []
    for filename, destination in artifact_pairs:
        source = source_run_dir / filename
        if not source.exists():
            continue
        os.makedirs(os.path.dirname(destination), exist_ok=True)
        shutil.copy2(source, destination)
        copied.append(filename)
    return copied


def build_test_summary(source_summary, test_scores, loss_stats, config, threshold):
    summary = build_run_summary(loss_stats, test_scores, config)
    for key, value in source_summary.items():
        if key.startswith("eval_"):
            summary[key] = value
    summary.setdefault("eval_prediction_threshold", threshold)
    summary.setdefault(
        "eval_threshold_selection_metric",
        source_summary.get("threshold_selection_metric", ""),
    )
    summary["tested_from_run"] = config["tested_from_run"]
    return summary


def parse_args():
    parser = argparse.ArgumentParser(
        description="Run the final held-out test for a saved, eval-completed run."
    )
    parser.add_argument(
        "run",
        help="Source run directory path or run ID containing checkpoint, config, and eval threshold.",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    try:
        source_run_dir, checkpoint_path, config, source_summary, threshold = load_source_run(args.run)
    except (FileNotFoundError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(1)

    output_paths = create_run_paths(config)
    copied = copy_source_artifacts(source_run_dir, output_paths)
    save_json(config, output_paths["config_snapshot"])

    print("Final test source run:", os.path.normpath(source_run_dir))
    print("Eval-selected threshold:", threshold)
    print("Test dataset:", config["eval_dataset"])
    print("New run output:", output_paths["run_dir"])
    if copied:
        print("Copied source artifacts:", ", ".join(copied))
    print()

    run_preprocessing(config, roles=("test",))
    save_run_dataset_manifest_snapshot(config, output_paths, roles=("test",))

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = create_model(config).to(device)
    load_checkpoint(model, checkpoint_path, device)

    test_dataset = load_pipeline_dataset(config["eval_dataset"], "test", config)
    print("Test Started:")
    print(f"Test dataset size: {len(test_dataset)}")
    test_scores = evaluate(
        model,
        test_dataset,
        device,
        output_paths,
        config,
        ResourceMonitor,
        prediction_threshold=threshold,
        output_role="test",
    )

    save_json(
        build_test_summary(
            source_summary,
            test_scores,
            load_source_loss_stats(source_run_dir),
            config,
            threshold,
        ),
        output_paths["summary"],
    )

    create_run_plots(output_paths["run_dir"])
    print()
    print("End of final test.")
    print("Created run:", output_paths["run_dir"])


if __name__ == "__main__":
    main()
