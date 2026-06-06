import argparse
import numpy as np

from datasets.dataset import Dataset


# -----------------------------
# Arguments
# -----------------------------
def parse_args():
    parser = argparse.ArgumentParser(description="Histopathology segmentation pipeline runner")

    parser.add_argument(
        "--dataset",
        type=str,
        default="consep",
        choices=["consep", "monuseg"],
        help="Dataset to use"
    )

    parser.add_argument(
        "--split",
        type=str,
        default="Train",
        choices=["Train", "Test"],
        help="Dataset split"
    )

    parser.add_argument(
        "--model",
        type=str,
        default="dummy",
        choices=["dummy"],
        help="Model type (later: unet, threshold, etc.)"
    )

    return parser.parse_args()


# -----------------------------
# Model (placeholder)
# -----------------------------
def get_model(name):
    """
    Later this will return real models (UNet, watershed, etc.)
    """
    if name == "dummy":
        return lambda img: np.zeros(img.shape[:2], dtype=np.uint8)
    else:
        raise ValueError(f"Unknown model: {name}")


# -----------------------------
# Dice metric
# -----------------------------
def dice_score(pred, gt):
    pred = pred.astype(bool)
    gt = gt.astype(bool)

    intersection = np.logical_and(pred, gt).sum()
    return (2.0 * intersection) / (pred.sum() + gt.sum() + 1e-8)


# -----------------------------
# Evaluation loop
# -----------------------------
def evaluate(dataset, model):
    dices = []

    for i in range(len(dataset)):
        image, mask = dataset[i]

        pred = model(image)

        score = dice_score(pred, mask)
        dices.append(score)

        print(f"{i}: Dice = {score:.4f}")

    avg = np.mean(dices)

    print("\n----------------------")
    print(f"AVG Dice: {avg:.4f}")
    print("----------------------")

    return avg


# -----------------------------
# Main
# -----------------------------
def main():
    args = parse_args()

    print("\n=== Experiment Config ===")
    print(f"Dataset: {args.dataset}")
    print(f"Split:   {args.split}")
    print(f"Model:   {args.model}")
    print("=========================\n")

    dataset = Dataset(
        name=args.dataset,
        split=args.split
    )

    print(f"Dataset size: {len(dataset)}\n")

    model = get_model(args.model)

    evaluate(dataset, model)


if __name__ == "__main__":
    main()