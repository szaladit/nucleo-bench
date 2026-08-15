import os
import time

from config.sys_config import (
    CHECKPOINT_FILENAME,
    CONFIG_SNAPSHOT_FILENAME,
    DATASET_MANIFESTS_FILENAME,
    DATASET_ROOT,
    EVAL_METRICS_FILENAME,
    EVAL_RESOURCE_USAGE_FILENAME,
    EVAL_VISUALS_DIRNAME,
    PREPROCESSED_ROOT,
    RUNS_ROOT,
    SUMMARY_FILENAME,
    THRESHOLD_SEARCH_FILENAME,
    TRAIN_METRICS_FILENAME,
    TRAIN_RESOURCE_USAGE_FILENAME,
)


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
