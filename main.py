import json
import os
import sys
import torch

from datasets.dataset_loader import load_preprocessed_dataset, load_raw_dataset
from models.unet import UNet
from evaluation.evaluator import evaluate
from evaluation.metrics import normalize_metric_names
from evaluation.resource_monitor import ResourceMonitor
from preprocessing.preprocess_dataset import preprocess_dataset
from preprocessing.tiling import TiledDataset
from training.preflight import CudaMemoryError, check_cuda_training_memory
from training.trainer import create_data_loader, load_checkpoint, save_checkpoint, train_one_epoch
from utils.run_paths import create_run_paths
from config import CONFIG


def normalize_modes(mode):
    if not isinstance(mode, list):
        raise TypeError("CONFIG['mode'] must be a list, for example ['train'] or ['all'].")

    mode = [item.lower() for item in mode]

    if "all" in mode:
        return ["preprocess", "train", "eval"]

    if "process" in mode:
        mode = [item for item in mode if item != "process"] + ["train", "eval"]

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


def get_role_split(dataset_name, role):
    if dataset_name.lower() == "consep":
        return "Train" if role == "train" else "Test"
    if dataset_name.lower() == "monuseg":
        return "Full"

    raise ValueError(f"Unknown dataset: {dataset_name}")


def load_pipeline_dataset(dataset_name, role, config):
    split = get_role_split(dataset_name, role)
    return load_preprocessed_dataset(
        dataset_name,
        config["preprocessed_root"],
        split,
    )


def get_preprocess_requests(config):
    requests = []
    artifacts = {}

    for role, config_key in [("train", "train_dataset"), ("eval", "eval_dataset")]:
        dataset_name = config[config_key]
        split = get_role_split(dataset_name, role)
        artifact = (dataset_name.lower(), split)

        if artifact in artifacts:
            other_role = artifacts[artifact]
            raise ValueError(
                f"Dataset '{dataset_name}' uses the same '{split}' data for both "
                f"{other_role} and {role}. Define a dataset-specific split policy before "
                "using the same unsplit dataset for training and evaluation."
            )

        artifacts[artifact] = role
        requests.append((dataset_name, split, role))

    return requests


def save_json(data, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as json_file:
        json.dump(data, json_file, indent=4, default=float)


def find_latest_checkpoint_run(runs_root, checkpoint_filename):
    if not os.path.isdir(runs_root):
        raise FileNotFoundError(f"Runs directory not found: {runs_root}")

    run_dirs = [
        os.path.join(runs_root, name)
        for name in os.listdir(runs_root)
        if os.path.isdir(os.path.join(runs_root, name))
    ]
    checkpoint_runs = [
        run_dir
        for run_dir in run_dirs
        if os.path.exists(os.path.join(run_dir, checkpoint_filename))
    ]

    if not checkpoint_runs:
        raise FileNotFoundError(f"No checkpoint found in run directories under: {runs_root}")

    return sorted(checkpoint_runs, key=lambda path: os.path.basename(path))[-1]


def resolve_eval_checkpoint_path(config):
    checkpoint_filename = config["checkpoint_filename"]

    if config["checkpoint"]:
        checkpoint_path = config["checkpoint"]
    elif config["checkpoint_run"]:
        checkpoint_run = config["checkpoint_run"]
        if not os.path.isdir(checkpoint_run):
            checkpoint_run = os.path.join(config["runs_root"], checkpoint_run)
        checkpoint_path = os.path.join(checkpoint_run, checkpoint_filename)
    else:
        checkpoint_run = find_latest_checkpoint_run(config["runs_root"], checkpoint_filename)
        checkpoint_path = os.path.join(checkpoint_run, checkpoint_filename)

    if not os.path.exists(checkpoint_path):
        raise FileNotFoundError(f"Checkpoint not found: {checkpoint_path}")

    return checkpoint_path


def run_preprocessing(config):
    for dataset_name, current_split, role in get_preprocess_requests(config):
        dataset = load_raw_dataset(
            dataset_name,
            config["dataset_root"],
            current_split,
        )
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

        output_dir = os.path.join(config["preprocessed_root"], dataset_name.lower(), current_split)
        saved_count = preprocess_dataset(
            dataset,
            output_dir,
            variants=variants,
            progress_prefix=f"Preprocessing {dataset_name.title()} Dataset",
        )

        print(f"Preprocessed split: {current_split}")
        print(f"Output directory: {output_dir}")
        print(f"Saved samples: {saved_count}\n")


# -----------------------------
# MAIN
# -----------------------------
def main():
    if len(sys.argv) > 1:
        raise ValueError("main.py does not accept CLI arguments. Configure the run in config.py.")

    config = dict(CONFIG)
    config["mode"] = normalize_modes(config["mode"])
    config["evaluation_metrics"] = normalize_metric_names(config["evaluation_metrics"])
    modes = config["mode"]

    if "train" in modes and "eval" in modes:
        get_preprocess_requests(config)

    if "eval" in modes and "train" not in modes:
        try:
            config["checkpoint"] = resolve_eval_checkpoint_path(config)
        except FileNotFoundError as error:
            print(f"Error: {error}")
            sys.exit(1)

    output_paths = create_run_paths(config)
    save_json(config, output_paths["config_snapshot"])

    print("Train dataset:", config["train_dataset"])
    print("Eval dataset:", config["eval_dataset"])
    print("Mode:", ", ".join(modes))
    print("Model:", config["model"])
    print("Run output:", output_paths["run_dir"])
    if any(mode in modes for mode in ["train", "eval"]):
        print("Evaluation metrics:", ", ".join(config["evaluation_metrics"]))
        print()

    if "preprocess" in modes:
        run_preprocessing(config)
        if not any(mode in modes for mode in ["train", "eval"]):
            return

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    def create_model():
        return UNet(
            in_channels=config["in_channels"],
            out_channels=config["out_channels"]
        )

    model = create_model()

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
        )
        check_cuda_training_memory(
            create_model,
            train_loader,
            config["learning_rate"],
            device,
        )

    model = model.to(device)

    train_loss_mean = None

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
            )
            epoch_losses.append(epoch_loss)

        print()
        save_checkpoint(model, optimizer, config["epochs"], output_paths["checkpoint"])
        print("Saved checkpoint:", output_paths["checkpoint"])
        if "eval" in modes:
            print()
        train_loss_mean = sum(epoch_losses) / len(epoch_losses) if epoch_losses else None

    if "eval" in modes and "train" not in modes:
        load_checkpoint(model, config["checkpoint"], device)
        print("Loaded checkpoint:", config["checkpoint"])
        print()

    eval_scores = {}
    if "eval" in modes:
        eval_dataset = load_pipeline_dataset(
            config["eval_dataset"],
            "eval",
            config,
        )

        print("Eval Started:")
        print(f"Eval dataset size: {len(eval_dataset)}")

        eval_scores = evaluate(
            model,
            eval_dataset,
            device,
            config["evaluation_metrics"],
            output_paths,
            config,
            ResourceMonitor,
        )

    save_json({
        "loss_mean": train_loss_mean if train_loss_mean is not None else "",
        "dice_mean": eval_scores.get("dice", ""),
        "iou_mean": eval_scores.get("iou", ""),
    }, output_paths["summary"])

    print()
    print("End of run.")
    print()


if __name__ == "__main__":
    try:
        main()
    except (FileNotFoundError, CudaMemoryError) as error:
        print(f"Error: {error}")
        sys.exit(1)
