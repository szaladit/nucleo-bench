import os
import time


def create_run_paths(config):
    run_id = time.strftime("%Y%m%d_%H%M%S")
    run_dir = os.path.join(config["runs_root"], run_id)
    suffix = 1

    while os.path.exists(run_dir):
        run_dir = os.path.join(config["runs_root"], f"{run_id}_{suffix}")
        suffix += 1

    os.makedirs(run_dir, exist_ok=True)

    return {
        "run_dir": run_dir,
        "config_snapshot": os.path.join(run_dir, config["config_snapshot_filename"]),
        "train_metrics": os.path.join(run_dir, config["train_metrics_filename"]),
        "eval_metrics": os.path.join(run_dir, config["eval_metrics_filename"]),
        "train_resource_usage": os.path.join(run_dir, config["train_resource_usage_filename"]),
        "eval_resource_usage": os.path.join(run_dir, config["eval_resource_usage_filename"]),
        "summary": os.path.join(run_dir, config["summary_filename"]),
        "eval_visuals_dir": os.path.join(run_dir, config["eval_visuals_dirname"]),
        "checkpoint": os.path.join(run_dir, config["checkpoint_filename"]),
    }
