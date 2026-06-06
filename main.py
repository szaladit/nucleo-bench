import argparse
import torch
import numpy as np

from datasets.dataset_loader import load_dataset
from models.unet import UNet
from evaluation.metrics import dice_score


# -----------------------------
# CONFIG PARSE
# -----------------------------
def parse_args():
    parser = argparse.ArgumentParser()

    parser.add_argument("--dataset", type=str, default="consep")
    parser.add_argument("--split", type=str, default="Train")
    parser.add_argument("--model", type=str, default="unet")

    return parser.parse_args()


# -----------------------------
# PREPROCESS (FIXED)
# -----------------------------
def preprocess(image, mask):
    # numpy → float32
    image = image.astype(np.float32) / 255.0
    mask = mask.astype(np.float32)

    # HWC → CHW
    if image.ndim == 3:
        image = np.transpose(image, (2, 0, 1))

    return image, mask


# -----------------------------
# TRAIN LOOP
# -----------------------------
def train(model, dataset, device):
    model.train()

    optimizer = torch.optim.Adam(model.parameters(), lr=1e-4)
    criterion = torch.nn.BCEWithLogitsLoss()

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

        if i % 5 == 0:
            print(f"[{i}/{len(dataset)}] loss = {loss.item():.4f}")


# -----------------------------
# EVAL LOOP
# -----------------------------
def evaluate(model, dataset, device):
    model.eval()

    scores = []

    with torch.no_grad():
        for i in range(len(dataset)):
            image, mask = dataset[i]
            image, mask = preprocess(image, mask)

            x = torch.tensor(image, dtype=torch.float32).unsqueeze(0).to(device)
            y = mask

            pred = model(x)
            pred = torch.sigmoid(pred).cpu().numpy()[0, 0]

            score = dice_score(pred, y)
            scores.append(score)

            print(f"{i}: Dice = {score:.4f}")

    print("\nAVG Dice:", np.mean(scores))


# -----------------------------
# MAIN
# -----------------------------
def main():
    args = parse_args()

    print("Dataset:", args.dataset)
    print("Split:", args.split)
    print("Model:", args.model)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    dataset = load_dataset(args.dataset, "datasets", args.split)

    print("Dataset size:", len(dataset), "\n")

    model = UNet(in_channels=3, out_channels=1).to(device)

    train(model, dataset, device)
    evaluate(model, dataset, device)


if __name__ == "__main__":
    main()