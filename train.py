import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader

import numpy as np

from datasets.dataset_loader import load_dataset
from models.unet import UNet
from evaluation.dice import dice_score
from preprocessing.normalization import normalize
from config import CONFIG


# =========================
# CONFIG
# =========================
DATASET_NAME = CONFIG["dataset"]
SPLIT = CONFIG["train_split"]
VAL_SPLIT = CONFIG["eval_split"]

EPOCHS = CONFIG["epochs"]
BATCH_SIZE = CONFIG["batch_size"]
LR = CONFIG["learning_rate"]

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")


# =========================
# LOSS FUNCTIONS
# =========================
class DiceLoss(nn.Module):
    def forward(self, pred, target, eps=1e-6):
        pred = torch.sigmoid(pred)

        pred = pred.reshape(-1)
        target = target.reshape(-1)

        intersection = (pred * target).sum()
        dice = (2. * intersection + eps) / (pred.sum() + target.sum() + eps)

        return 1 - dice


bce_loss = nn.BCEWithLogitsLoss()
dice_loss = DiceLoss()


def compute_loss(pred, mask):
    return bce_loss(pred, mask) + dice_loss(pred, mask)


# =========================
# PREPROCESS
# =========================
def preprocess(image, mask):
    image = normalize(image)
    image = np.transpose(image, (2, 0, 1))

    image = torch.tensor(image)
    mask = torch.tensor(mask).float()

    if mask.ndim == 2:
        mask = mask.unsqueeze(0)

    return image, mask


# =========================
# TRAIN ONE EPOCH
# =========================
def train_one_epoch(model, loader, optimizer):
    model.train()

    total_loss = 0

    for images, masks in loader:
        images = images.to(DEVICE)
        masks = masks.to(DEVICE)

        preds = model(images)
        loss = compute_loss(preds, masks)

        optimizer.zero_grad()
        loss.backward()
        optimizer.step()

        total_loss += loss.item()

    return total_loss / len(loader)


# =========================
# VALIDATION
# =========================
def validate(model, loader):
    model.eval()

    dices = []

    with torch.no_grad():
        for images, masks in loader:
            images = images.to(DEVICE)
            masks = masks.to(DEVICE)

            preds = model(images)
            preds = torch.sigmoid(preds)

            preds = (preds > 0.5).float()

            for i in range(len(images)):
                d = dice_score(
                    masks[i].cpu().numpy(),
                    preds[i].cpu().numpy()
                )
                dices.append(d)

    return np.mean(dices)


# =========================
# CHECKPOINT
# =========================
def save_checkpoint(model, optimizer, epoch, path="checkpoint.pth"):
    torch.save({
        "epoch": epoch,
        "model_state": model.state_dict(),
        "optimizer_state": optimizer.state_dict()
    }, path)


# =========================
# MAIN TRAIN LOOP
# =========================
def main():
    print("DEVICE:", DEVICE)

    # dataset
    train_dataset = load_dataset(DATASET_NAME, CONFIG["dataset_root"], SPLIT)

    # simple wrapper for batching
    def collate(batch):
        imgs, masks = zip(*batch)

        batch = [preprocess(i, m) for i, m in zip(imgs, masks)]
        imgs, masks = zip(*batch)

        return torch.stack(imgs), torch.stack(masks)

    loader = DataLoader(
        train_dataset,
        batch_size=BATCH_SIZE,
        shuffle=True,
        collate_fn=collate
    )

    val_dataset = load_dataset(DATASET_NAME, CONFIG["dataset_root"], VAL_SPLIT)
    val_loader = DataLoader(
        val_dataset,
        batch_size=1,
        shuffle=False,
        collate_fn=collate
    )

    # model
    model = UNet().to(DEVICE)
    optimizer = optim.Adam(model.parameters(), lr=LR)

    # training loop
    for epoch in range(EPOCHS):
        train_loss = train_one_epoch(model, loader, optimizer)
        val_dice = validate(model, val_loader)

        print(f"\nEpoch {epoch+1}/{EPOCHS}")
        print(f"Train Loss: {train_loss:.4f}")
        print(f"Val Dice:   {val_dice:.4f}")

        save_checkpoint(model, optimizer, epoch, CONFIG["checkpoint_path"])


if __name__ == "__main__":
    main()
