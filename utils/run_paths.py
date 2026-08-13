import os
import time


DATASET_ROOT = "datasets"
PREPROCESSED_ROOT = "generated_files/preprocessed_dataset"
RUNS_ROOT = "generated_files/runs"

CONFIG_SNAPSHOT_FILENAME = "config.json"
TRAIN_METRICS_FILENAME = "train_metrics.csv"
EVAL_METRICS_FILENAME = "eval_metrics.csv"
THRESHOLD_SEARCH_FILENAME = "threshold_search.csv"
TRAIN_RESOURCE_USAGE_FILENAME = "train_resource_usage.csv"
EVAL_RESOURCE_USAGE_FILENAME = "eval_resource_usage.csv"
SUMMARY_FILENAME = "summary.json"
DATASET_MANIFESTS_FILENAME = "dataset_manifests.json"
EVAL_VISUALS_DIRNAME = "eval_visuals"
CHECKPOINT_FILENAME = "checkpoint.pth"


def create_run_paths():
    run_id = time.strftime("%Y%m%d_%H%M%S")
    run_dir = os.path.join(RUNS_ROOT, run_id)
    suffix = 1

    while os.path.exists(run_dir):
        run_dir = os.path.join(RUNS_ROOT, f"{run_id}_{suffix}")
        suffix += 1

    os.makedirs(run_dir, exist_ok=True)

    return {
        "run_dir": run_dir,
        "config_snapshot": os.path.join(run_dir, CONFIG_SNAPSHOT_FILENAME),
        "train_metrics": os.path.join(run_dir, TRAIN_METRICS_FILENAME),
        "eval_metrics": os.path.join(run_dir, EVAL_METRICS_FILENAME),
        "threshold_search": os.path.join(run_dir, THRESHOLD_SEARCH_FILENAME),
        "train_resource_usage": os.path.join(run_dir, TRAIN_RESOURCE_USAGE_FILENAME),
        "eval_resource_usage": os.path.join(run_dir, EVAL_RESOURCE_USAGE_FILENAME),
        "summary": os.path.join(run_dir, SUMMARY_FILENAME),
        "dataset_manifests": os.path.join(run_dir, DATASET_MANIFESTS_FILENAME),
        "eval_visuals_dir": os.path.join(run_dir, EVAL_VISUALS_DIRNAME),
        "checkpoint": os.path.join(run_dir, CHECKPOINT_FILENAME),
    }
