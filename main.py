import argparse
import os
import torch
import numpy as np

from datasets.dataset_loader import load_dataset
from models.unet import UNet
from evaluation.metrics import compute_metrics, normalize_metric_names
from evaluation.visualization import save_prediction_visualization
from preprocessing.normalization import normalize
from config import CONFIG


# -----------------------------
# CONFIG PARSE
# -----------------------------
def parse_args():
    parser = argparse.ArgumentParser()

    parser.add_argument("--mode", type=str, default=CONFIG["mode"], choices=["train", "eval", "both"])
    parser.add_argument("--dataset", type=str, default=CONFIG["dataset"])
    parser.add_argument("--split", type=str, default=None)
    parser.add_argument("--model", type=str, default=CONFIG["model"])
    parser.add_argument("--epochs", type=int, default=CONFIG["epochs"])
    parser.add_argument("--lr", type=float, default=CONFIG["learning_rate"])
    parser.add_argument("--checkpoint", type=str, default=CONFIG["checkpoint_path"])
    parser.add_argument("--metrics", nargs="+", default=CONFIG["evaluation_metrics"])

    return parser.parse_args()


# -----------------------------
# PREPROCESS (FIXED)
# -----------------------------
def preprocess(image, mask):
    # Convert NumPy arrays to float32.
    image = normalize(image)
    mask = mask.astype(np.float32)

    # Convert image layout from HWC to CHW.
    if image.ndim == 3:
        image = np.transpose(image, (2, 0, 1))

    return image, mask


# -----------------------------
# TRAIN LOOP
# -----------------------------
def train(model, dataset, device, learning_rate):
    model.train()

    optimizer = torch.optim.Adam(model.parameters(), lr=learning_rate)
    criterion = torch.nn.BCEWithLogitsLoss()
    total_loss = 0.0

    for i in range(len(dataset)):
        image, mask = dataset[i]

        image, mask = preprocess(image, mask)

        x = torch.tensor(image, dtype=torch.float32).unsqueeze(0).to(device)
        y = torch.tensor(mask, dtype=torch.float32).unsqueeze(0).unsqueeze(0).to(device)

        pred = model(x)

        loss = criterion(pred, y)

        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        total_loss += loss.item()

        if i % 5 == 0:
            print(f"[{i}/{len(dataset)}] loss = {loss.item():.4f}")

    return total_loss / len(dataset)


# -----------------------------
# EVAL LOOP
# -----------------------------
def evaluate(model, dataset, device, metric_names):
    model.eval()

    metric_names = normalize_metric_names(metric_names)
    scores = {name: [] for name in metric_names}
    save_visuals = CONFIG["save_eval_visuals"]
    visuals_dir = CONFIG["eval_visuals_dir"]
    visuals_limit = CONFIG["eval_visuals_limit"]
    threshold = CONFIG["prediction_threshold"]

    with torch.no_grad():
        for i in range(len(dataset)):
            image, mask = dataset[i]
            original_image = image.copy()
            image, mask = preprocess(image, mask)

            x = torch.tensor(image, dtype=torch.float32).unsqueeze(0).to(device)
            y = mask

            pred = model(x)
            pred = torch.sigmoid(pred).cpu().numpy()[0, 0]

            metric_values = compute_metrics(pred, y, metric_names)
            for name, score in metric_values.items():
                scores[name].append(score)

            values = ", ".join(
                f"{name.upper()} = {score:.4f}"
                for name, score in metric_values.items()
            )
            print(f"{i}: {values}")

            if save_visuals and i < visuals_limit:
                output_path = os.path.join(visuals_dir, f"sample_{i:03d}.png")
                save_prediction_visualization(
                    original_image,
                    y,
                    pred,
                    output_path,
                    threshold=threshold,
                )

    avg_scores = {
        name: np.mean(metric_scores)
        for name, metric_scores in scores.items()
    }

    print()
    for name, score in avg_scores.items():
        print(f"AVG {name.upper()}: {score:.4f}")

    return avg_scores


# -----------------------------
# MAIN
# -----------------------------
def main():
    args = parse_args()

    print("Dataset:", args.dataset)
    print("Mode:", args.mode)
    print("Model:", args.model)
    print("Evaluation metrics:", ", ".join(normalize_metric_names(args.metrics)))

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    model = UNet(
        in_channels=CONFIG["in_channels"],
        out_channels=CONFIG["out_channels"]
    ).to(device)

    if args.mode in ["train", "both"]:
        train_split = args.split or CONFIG["train_split"]
        train_dataset = load_dataset(args.dataset, CONFIG["dataset_root"], train_split)

        print("Train split:", train_split)
        print("Train dataset size:", len(train_dataset), "\n")

        for epoch in range(args.epochs):
            avg_loss = train(model, train_dataset, device, args.lr)
            print(f"\nEpoch {epoch + 1}/{args.epochs}")
            print(f"Train Loss: {avg_loss:.4f}")

        torch.save(model.state_dict(), args.checkpoint)
        print("Saved checkpoint:", args.checkpoint)

    if args.mode == "eval" and os.path.exists(args.checkpoint):
        model.load_state_dict(torch.load(args.checkpoint, map_location=device))
        print("Loaded checkpoint:", args.checkpoint)
    elif args.mode == "eval":
        print("Checkpoint not found, evaluating an untrained model:", args.checkpoint)

    if args.mode in ["eval", "both"]:
        eval_split = args.split or CONFIG["eval_split"]
        eval_dataset = load_dataset(args.dataset, CONFIG["dataset_root"], eval_split)

        print("\nEval split:", eval_split)
        print("Eval dataset size:", len(eval_dataset), "\n")

        evaluate(model, eval_dataset, device, args.metrics)


if __name__ == "__main__":
    main()
