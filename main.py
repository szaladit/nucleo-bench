import json
import os
import sys

import torch

from datasets.dataset_loader import load_preprocessed_dataset, load_raw_dataset
from models.model_factory import create_model, get_available_model_names
from pipeline.evaluation.evaluator import evaluate
from pipeline.evaluation.metrics import INSTANCE_METRIC_NAMES, SEMANTIC_METRIC_NAMES
from pipeline.evaluation.resource_monitor import ResourceMonitor
from pipeline.preprocessing.preprocess_dataset import preprocess_dataset
from pipeline.preprocessing.tiling import TiledDataset
from config.sys_config import GENERATED_SPLIT_RATIOS, GENERATED_SPLIT_SEED
from pipeline.training.preflight import CudaMemoryError, check_cuda_training_memory
from pipeline.training.trainer import create_data_loader, load_checkpoint, save_checkpoint, train_one_epoch
from utils.dataset_manifest import (
    build_run_dataset_manifest_snapshot,
    build_split_manifest,
    is_preprocessed_split_current,
    update_dataset_manifest,
    validate_preprocessed_split_policy,
)
from utils.run_paths import (
    CHECKPOINT_FILENAME,
    DATASET_ROOT,
    PREPROCESSED_ROOT,
    RUNS_ROOT,
    create_run_paths,
    get_dataset_code,
    get_model_code,
    get_pipeline_code,
    get_postprocessing_code,
    get_preprocessing_code,
    get_pipeline_type_code,
)
from config import CONFIG


def normalize_modes(mode):
    if not isinstance(mode, list):
        raise TypeError("CONFIG['mode'] must be a list, for example ['train'] or ['all'].")

    mode = [item.lower() for item in mode]

    if "all" in mode:
        return ["preprocess", "train", "eval"]

    valid_modes = {"preprocess", "train", "eval"}
    unknown_modes = [item for item in mode if item not in valid_modes]
    if unknown_modes:
        available = ", ".join(sorted(valid_modes | {"all"}))
        raise ValueError(f"Unknown mode(s): {unknown_modes}. Available: {available}")

    ordered_modes = []
    for item in ["preprocess", "train", "eval"]:
        if item in mode:
            ordered_modes.append(item)

    return ordered_modes


def print_evaluation_metric_info():
    print("Semantic metrics:", ", ".join(SEMANTIC_METRIC_NAMES))
    print(
        "Instance metrics:",
        f"{', '.join(INSTANCE_METRIC_NAMES)} when instance masks are available",
    )


def load_pipeline_dataset(dataset_name, role, config=None):
    if config is not None:
        validate_preprocessed_split_policy(
            PREPROCESSED_ROOT,
            dataset_name,
            role,
            config,
        )
    return load_preprocessed_dataset(
        dataset_name,
        PREPROCESSED_ROOT,
        role,
    )


def get_preprocess_requests(config, roles=("train", "eval", "test")):
    requests = []
    for role, config_key in [
        ("train", "train_dataset"),
        ("eval", "eval_dataset"),
        ("test", "eval_dataset"),
    ]:
        if role not in roles:
            continue

        dataset_name = config[config_key]
        requests.append((dataset_name, role, role))

    return requests


def save_json(data, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as json_file:
        json.dump(data, json_file, indent=4, default=float)


def summarize_values(values):
    if not values:
        return {"mean": "", "min": "", "max": ""}

    return {
        "mean": sum(values) / len(values),
        "min": min(values),
        "max": max(values),
    }


def build_run_summary(loss_stats, test_scores, config, eval_scores=None):
    summary = {
        f"loss_{stat_name}": loss_stats.get(stat_name, "")
        for stat_name in ["mean", "min", "max"]
    }
    summary["pipeline_code"] = get_pipeline_code(config)
    summary["pipeline_type"] = get_pipeline_type_code(config)
    summary["train_dataset_code"] = get_dataset_code(config.get("train_dataset", ""))
    summary["eval_dataset_code"] = get_dataset_code(config.get("eval_dataset", ""))
    summary["preprocessing_code"] = get_preprocessing_code(config)
    summary["model_code"] = get_model_code(config)
    summary["postprocessing_code"] = get_postprocessing_code(config)
    summary["model"] = config.get("model", "")

    metric_names = sorted({
        key.rsplit("_", 1)[0]
        for key in test_scores
        if key.endswith(("_mean", "_min", "_max"))
    })
    for name in metric_names:
        for stat_name in ["mean", "min", "max"]:
            metric_key = f"{name}_{stat_name}"
            summary[metric_key] = test_scores.get(metric_key, "")

    summary["prediction_threshold"] = test_scores.get(
        "prediction_threshold",
        (eval_scores or {}).get("prediction_threshold", ""),
    )
    summary["threshold_selection_metric"] = test_scores.get(
        "threshold_selection_metric",
        (eval_scores or {}).get("threshold_selection_metric", ""),
    )
    for key, value in (eval_scores or {}).items():
        summary[f"eval_{key}"] = value
    return summary


def find_latest_checkpoint_run():
    if not os.path.isdir(RUNS_ROOT):
        raise FileNotFoundError(f"Runs directory not found: {RUNS_ROOT}")

    run_dirs = [
        os.path.join(RUNS_ROOT, name)
        for name in os.listdir(RUNS_ROOT)
        if os.path.isdir(os.path.join(RUNS_ROOT, name))
    ]
    checkpoint_runs = [
        run_dir
        for run_dir in run_dirs
        if os.path.exists(os.path.join(run_dir, CHECKPOINT_FILENAME))
    ]

    if not checkpoint_runs:
        raise FileNotFoundError(f"No checkpoint found in run directories under: {RUNS_ROOT}")

    return sorted(checkpoint_runs, key=lambda path: os.path.basename(path))[-1]


def resolve_eval_checkpoint_path():
    checkpoint_run = find_latest_checkpoint_run()
    checkpoint_path = os.path.join(checkpoint_run, CHECKPOINT_FILENAME)

    if not os.path.exists(checkpoint_path):
        raise FileNotFoundError(f"Checkpoint not found: {checkpoint_path}")

    return checkpoint_path


def create_pipeline_model(config):
    return create_model(config)


def uses_instance_targets(config):
    return config["model"].lower() == "distancemap_unet"


def run_preprocessing(config, roles=("train", "eval", "test")):
    for dataset_name, current_split, role in get_preprocess_requests(config, roles=roles):
        raw_dataset = load_raw_dataset(
            dataset_name,
            DATASET_ROOT,
            role=role,
            split_strategy=config.get("split_strategy", "official"),
            split_ratios=GENERATED_SPLIT_RATIOS,
            split_seed=GENERATED_SPLIT_SEED,
        )
        dataset = raw_dataset
        if config["use_tiling"]:
            dataset = TiledDataset(
                dataset,
                tile_size=config["tile_size"],
                stride=config["tile_stride"],
            )

        if role == "train" and config["use_augmentation"]:
            variants = config["offline_augmentation_variants"]
        else:
            variants = ["original"]

        output_dir = os.path.join(PREPROCESSED_ROOT, dataset_name.lower(), current_split)
        if is_preprocessed_split_current(
            PREPROCESSED_ROOT,
            dataset_name,
            current_split,
            config,
            role,
            variants,
            output_dir,
            raw_dataset,
        ):
            print(f"Preprocessed split is up to date: {dataset_name} {current_split}")
            print(f"Output directory: {output_dir}")
            print("Skipping preprocessing.\n")
            continue

        saved_count = preprocess_dataset(
            dataset,
            output_dir,
            variants=variants,
            progress_prefix=f"Preprocessing {dataset_name.title()} Dataset",
        )
        update_dataset_manifest(
            PREPROCESSED_ROOT,
            dataset_name,
            current_split,
            build_split_manifest(
                config,
                dataset_name,
                current_split,
                role,
                variants,
                output_dir,
                saved_count,
                raw_dataset,
            ),
        )

        print(f"Preprocessed split: {current_split}")
        print(f"Output directory: {output_dir}")
        print(f"Saved samples: {saved_count}\n")


def save_run_dataset_manifest_snapshot(config, output_paths, roles):
    save_json(
        build_run_dataset_manifest_snapshot(
            PREPROCESSED_ROOT,
            get_preprocess_requests(config, roles=roles),
        ),
        output_paths["dataset_manifests"],
    )


def create_run_plots(run_dir):
    from tools.plot_metrics import plot_run

    return plot_run(run_dir)


# -----------------------------
# MAIN
# -----------------------------
def main():
    if len(sys.argv) > 1:
        raise ValueError("main.py does not accept CLI arguments. Configure the run in config/usr_config.py.")

    config = dict(CONFIG)
    config["split_ratios"] = dict(GENERATED_SPLIT_RATIOS)
    config["split_seed"] = GENERATED_SPLIT_SEED
    config["mode"] = normalize_modes(config["mode"])
    modes = config["mode"]
    eval_checkpoint_path = None
    evaluation_modes = {"eval"}

    if evaluation_modes.intersection(modes) and "train" not in modes:
        try:
            eval_checkpoint_path = resolve_eval_checkpoint_path()
        except FileNotFoundError as error:
            print(f"Error: {error}")
            sys.exit(1)

    output_paths = create_run_paths(config)
    save_json(config, output_paths["config_snapshot"])

    print("Train dataset:", config["train_dataset"])
    print("Eval dataset:", config["eval_dataset"])
    print("Split strategy:", config.get("split_strategy", "official"))
    print("Mode:", ", ".join(modes))
    print("Model:", config["model"])
    print("Run output:", output_paths["run_dir"])
    if "train" in modes or evaluation_modes.intersection(modes):
        print_evaluation_metric_info()
        print()

    if "preprocess" in modes:
        preprocess_roles = tuple(role for role in ("train", "eval") if role in modes)
        if not preprocess_roles:
            preprocess_roles = ("train", "eval", "test")
        run_preprocessing(config, roles=preprocess_roles)
        save_run_dataset_manifest_snapshot(
            config,
            output_paths,
            roles=preprocess_roles,
        )
        if "train" not in modes and not evaluation_modes.intersection(modes):
            return

    if "train" in modes or evaluation_modes.intersection(modes):
        active_dataset_roles = tuple(
            role for role in ("train", "eval")
            if role in modes
        )
        save_run_dataset_manifest_snapshot(config, output_paths, active_dataset_roles)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = create_pipeline_model(config)

    train_dataset = None
    train_loader = None
    if "train" in modes:
        train_dataset = load_pipeline_dataset(
            config["train_dataset"],
            "train",
            config,
        )
        train_loader = create_data_loader(
            train_dataset,
            batch_size=config["train_batch_size"],
            shuffle=True,
            include_instance_masks=uses_instance_targets(config),
        )
        check_cuda_training_memory(
            lambda: create_pipeline_model(config),
            train_loader,
            config["learning_rate"],
            device,
        )

    model = model.to(device)

    train_loss_stats = summarize_values([])

    if "train" in modes:
        optimizer = torch.optim.Adam(model.parameters(), lr=config["learning_rate"])

        epoch_losses = []
        for epoch in range(config["epochs"]):
            if epoch > 0:
                print()
            print("Training Started:")
            print(f"Train dataset size: {len(train_dataset)} samples")
            print(f"Epoch: {epoch + 1}")
            epoch_loss = train_one_epoch(
                model,
                train_loader,
                optimizer,
                device,
                epoch + 1,
                output_paths,
                ResourceMonitor,
                config["resource_sample_interval"],
                distance_loss_weight=config.get("distance_loss_weight", 1.0),
            )
            epoch_losses.append(epoch_loss)

        print()
        save_checkpoint(model, optimizer, config["epochs"], output_paths["checkpoint"])
        print("Saved checkpoint:", output_paths["checkpoint"])
        if evaluation_modes.intersection(modes):
            print()
        train_loss_stats = summarize_values(epoch_losses)

    if evaluation_modes.intersection(modes) and "train" not in modes:
        load_checkpoint(model, eval_checkpoint_path, device)
        print("Loaded checkpoint:", eval_checkpoint_path)
        print()

    eval_scores = {}
    if "eval" in modes:
        eval_dataset = load_pipeline_dataset(
            config["eval_dataset"],
            "eval",
            config,
        )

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
        build_run_summary(train_loss_stats, {}, config, eval_scores),
        output_paths["summary"],
    )

    create_run_plots(output_paths["run_dir"])
    print()
    print("End of run.")
    print()


if __name__ == "__main__":
    try:
        main()
    except (FileNotFoundError, CudaMemoryError) as error:
        print(f"Error: {error}")
        sys.exit(1)
