import argparse
import json
import os
import torch

from datasets.dataset_loader import load_dataset
from models.unet import UNet
from evaluation.evaluator import evaluate
from evaluation.metrics import normalize_metric_names
from evaluation.resource_monitor import ResourceMonitor
from preprocessing.preprocess_dataset import save_preprocessed_dataset
from training.trainer import create_data_loader, load_checkpoint, save_checkpoint, train_one_epoch
from utils.run_paths import create_run_paths
from config import CONFIG


# -----------------------------
# CONFIG PARSE
# -----------------------------
def parse_args():
    parser = argparse.ArgumentParser()

    parser.add_argument("--mode", nargs="+", default=CONFIG["mode"], choices=["preprocess", "train", "eval", "process", "all"])
    parser.add_argument("--train-dataset", type=str, default=CONFIG["train_dataset"])
    parser.add_argument("--eval-dataset", type=str, default=CONFIG["eval_dataset"])
    parser.add_argument("--preprocess-dataset", type=str, default=None)
    parser.add_argument("--split", type=str, default=None)
    parser.add_argument("--model", type=str, default=CONFIG["model"])
    parser.add_argument("--epochs", type=int, default=CONFIG["epochs"])
    parser.add_argument("--lr", type=float, default=CONFIG["learning_rate"])
    parser.add_argument("--checkpoint", type=str, default=CONFIG["checkpoint_path"])
    parser.add_argument("--metrics", nargs="+", default=CONFIG["evaluation_metrics"])

    return parser.parse_args()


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

    return None


def load_pipeline_dataset(dataset_name, role, use_augmentation=False):
    split = get_role_split(dataset_name, role)
    return load_dataset(
        dataset_name,
        CONFIG["dataset_root"],
        split or "",
        use_tiling=CONFIG["use_tiling"],
        tile_size=CONFIG["tile_size"],
        tile_stride=CONFIG["tile_stride"],
        use_augmentation=use_augmentation,
        augmentation_flip_probability=CONFIG["augmentation_flip_probability"],
        use_preprocessed=CONFIG["use_preprocessed_data"],
        preprocessed_root=CONFIG["preprocessed_root"],
    )


def save_json(data, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as json_file:
        json.dump(data, json_file, indent=4, default=float)


def build_effective_config(args, modes):
    effective_config = dict(CONFIG)
    effective_config.update({
        "mode": modes,
        "train_dataset": args.train_dataset,
        "eval_dataset": args.eval_dataset,
        "preprocess_dataset": args.preprocess_dataset or args.train_dataset,
        "model": args.model,
        "epochs": args.epochs,
        "learning_rate": args.lr,
        "checkpoint_path": args.checkpoint,
        "evaluation_metrics": normalize_metric_names(args.metrics),
    })
    return effective_config


def run_preprocessing(dataset_name, output_paths, split=None):
    splits = [split] if split else CONFIG["preprocess_splits"]

    for current_split in splits:
        dataset = load_dataset(
            dataset_name,
            CONFIG["dataset_root"],
            current_split,
            use_tiling=CONFIG["use_tiling"],
            tile_size=CONFIG["tile_size"],
            tile_stride=CONFIG["tile_stride"],
            use_augmentation=False,
        )

        if current_split == "Train" and CONFIG["use_augmentation"]:
            variants = CONFIG["offline_augmentation_variants"]
        else:
            variants = ["original"]

        output_dir = os.path.join(CONFIG["preprocessed_root"], dataset_name.lower(), current_split)
        saved_count = save_preprocessed_dataset(
            dataset,
            output_dir,
            variants=variants,
            overwrite=CONFIG["preprocess_overwrite"],
            progress_prefix=f"Preprocessing {dataset_name.title()} Dataset",
        )

        print(f"Preprocessed split: {current_split}")
        print(f"Output directory: {output_dir}")
        print(f"Saved samples: {saved_count}\n")


# -----------------------------
# MAIN
# -----------------------------
def main():
    args = parse_args()
    modes = normalize_modes(args.mode)
    output_paths = create_run_paths(CONFIG)
    effective_config = build_effective_config(args, modes)
    save_json(effective_config, output_paths["config_snapshot"])

    print("Train dataset:", args.train_dataset)
    print("Eval dataset:", args.eval_dataset)
    print("Mode:", ", ".join(modes))
    print("Model:", args.model)
    print("Run output:", output_paths["run_dir"])
    if any(mode in modes for mode in ["train", "eval"]):
        print("Evaluation metrics:", ", ".join(normalize_metric_names(args.metrics)))
        print()

    if "preprocess" in modes:
        run_preprocessing(effective_config["preprocess_dataset"], output_paths, args.split)
        if not any(mode in modes for mode in ["train", "eval"]):
            return

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    model = UNet(
        in_channels=CONFIG["in_channels"],
        out_channels=CONFIG["out_channels"]
    ).to(device)

    train_loss_mean = None
    last_epoch = ""

    if "train" in modes:
        train_dataset = load_pipeline_dataset(
            args.train_dataset,
            "train",
            use_augmentation=CONFIG["use_augmentation"] and not CONFIG["use_preprocessed_data"],
        )
        train_loader = create_data_loader(
            train_dataset,
            batch_size=CONFIG["batch_size"],
            shuffle=True,
        )
        optimizer = torch.optim.Adam(model.parameters(), lr=args.lr)

        epoch_losses = []
        for epoch in range(args.epochs):
            if epoch > 0:
                print()
            print("Training Started:")
            print(f"Train dataset size: {len(train_dataset)}")
            print(f"Epoch: {epoch + 1}")
            epoch_loss = train_one_epoch(
                model,
                train_loader,
                optimizer,
                device,
                epoch + 1,
                output_paths,
                ResourceMonitor,
                CONFIG["resource_sample_interval"],
            )
            epoch_losses.append(epoch_loss)

        save_checkpoint(model, optimizer, args.epochs, args.checkpoint)
        print("Saved checkpoint:", args.checkpoint)
        if "eval" in modes:
            print()
        train_loss_mean = sum(epoch_losses) / len(epoch_losses) if epoch_losses else None
        last_epoch = args.epochs

    if "eval" in modes and "train" not in modes and os.path.exists(args.checkpoint):
        load_checkpoint(model, args.checkpoint, device)
        print("Loaded checkpoint:", args.checkpoint)
        print()
    elif "eval" in modes and "train" not in modes:
        print("Checkpoint not found, evaluating an untrained model:", args.checkpoint)
        print()

    eval_scores = {}
    if "eval" in modes:
        eval_dataset = load_pipeline_dataset(args.eval_dataset, "eval", use_augmentation=False)

        print("Eval Started:")
        print(f"Eval dataset size: {len(eval_dataset)}")
        print(f"Epoch: {last_epoch}")

        eval_scores = evaluate(
            model,
            eval_dataset,
            device,
            args.metrics,
            last_epoch,
            output_paths,
            CONFIG,
            ResourceMonitor,
        )

    save_json({
        "loss_mean": train_loss_mean if train_loss_mean is not None else "",
        "dice_mean": eval_scores.get("dice", ""),
        "iou_mean": eval_scores.get("iou", ""),
        "f1_mean": eval_scores.get("f1", ""),
    }, output_paths["summary"])

    print()
    print("End of run.")


if __name__ == "__main__":
    main()
