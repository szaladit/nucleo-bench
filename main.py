import argparse
import os
import torch

from datasets.dataset_loader import load_dataset
from models.unet import UNet
from evaluation.evaluator import evaluate
from evaluation.metrics import normalize_metric_names
from evaluation.resource_monitor import ResourceMonitor
from preprocessing.preprocess_dataset import save_preprocessed_dataset
from train import create_data_loader, load_checkpoint, save_checkpoint, train_one_epoch
from utils.run_paths import create_run_paths
from config import CONFIG


# -----------------------------
# CONFIG PARSE
# -----------------------------
def parse_args():
    parser = argparse.ArgumentParser()

    parser.add_argument("--mode", nargs="+", default=CONFIG["mode"], choices=["preprocess", "train", "eval", "process", "all"])
    parser.add_argument("--dataset", type=str, default=CONFIG["dataset"])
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


def load_pipeline_dataset(dataset_name, split, use_augmentation=False):
    return load_dataset(
        dataset_name,
        CONFIG["dataset_root"],
        split,
        use_tiling=CONFIG["use_tiling"],
        tile_size=CONFIG["tile_size"],
        tile_stride=CONFIG["tile_stride"],
        use_augmentation=use_augmentation,
        augmentation_flip_probability=CONFIG["augmentation_flip_probability"],
        use_preprocessed=CONFIG["use_preprocessed_data"],
        preprocessed_root=CONFIG["preprocessed_root"],
    )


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

        if current_split == CONFIG["train_split"] and CONFIG["use_augmentation"]:
            variants = CONFIG["offline_augmentation_variants"]
        else:
            variants = ["original"]

        output_dir = os.path.join(CONFIG["preprocessed_root"], dataset_name.lower(), current_split)
        monitor = ResourceMonitor(
            output_paths["resource_usage"],
            stage="preprocess",
            split=current_split,
            sample_interval=CONFIG["resource_sample_interval"],
        )
        monitor.start()
        saved_count = save_preprocessed_dataset(
            dataset,
            output_dir,
            variants=variants,
            overwrite=CONFIG["preprocess_overwrite"],
            progress_prefix=f"Preprocessing {current_split}",
            resource_monitor=monitor,
        )
        monitor.stop(saved_count)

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

    print("Dataset:", args.dataset)
    print("Mode:", ", ".join(modes))
    print("Model:", args.model)
    print("Run output:", output_paths["run_dir"])
    if any(mode in modes for mode in ["train", "eval"]):
        print("Evaluation metrics:", ", ".join(normalize_metric_names(args.metrics)))

    if "preprocess" in modes:
        run_preprocessing(args.dataset, output_paths, args.split)
        if not any(mode in modes for mode in ["train", "eval"]):
            return

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    model = UNet(
        in_channels=CONFIG["in_channels"],
        out_channels=CONFIG["out_channels"]
    ).to(device)

    if "train" in modes:
        train_split = args.split or CONFIG["train_split"]
        train_dataset = load_pipeline_dataset(
            args.dataset,
            train_split,
            use_augmentation=CONFIG["use_augmentation"] and not CONFIG["use_preprocessed_data"],
        )
        train_loader = create_data_loader(
            train_dataset,
            batch_size=CONFIG["batch_size"],
            shuffle=True,
        )
        optimizer = torch.optim.Adam(model.parameters(), lr=args.lr)

        for epoch in range(args.epochs):
            print("\nTraining Started:")
            print(f"Train dataset size: {len(train_dataset)}")
            print(f"Epoch: {epoch + 1}")
            train_one_epoch(
                model,
                train_loader,
                optimizer,
                device,
                epoch + 1,
                train_split,
                output_paths,
                ResourceMonitor,
                CONFIG["resource_sample_interval"],
            )

        save_checkpoint(model, optimizer, args.epochs, args.checkpoint)
        print("Saved checkpoint:", args.checkpoint)

    if "eval" in modes and "train" not in modes and os.path.exists(args.checkpoint):
        load_checkpoint(model, args.checkpoint, device)
        print("Loaded checkpoint:", args.checkpoint)
    elif "eval" in modes and "train" not in modes:
        print("Checkpoint not found, evaluating an untrained model:", args.checkpoint)

    if "eval" in modes:
        eval_split = args.split or CONFIG["eval_split"]
        eval_dataset = load_pipeline_dataset(args.dataset, eval_split, use_augmentation=False)

        print("\nEval Started:")
        print(f"Eval dataset size: {len(eval_dataset)}")
        print("Epoch:")

        evaluate(
            model,
            eval_dataset,
            device,
            args.metrics,
            eval_split,
            output_paths,
            CONFIG,
            ResourceMonitor,
        )

    print("\nEnd of run.")


if __name__ == "__main__":
    main()
