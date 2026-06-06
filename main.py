from datasets.dataset import Dataset
import numpy as np


def dice_score(pred, gt):
    pred = pred > 0.5
    gt = gt > 0

    intersection = np.sum(pred * gt)
    return (2. * intersection) / (np.sum(pred) + np.sum(gt) + 1e-8)


def dummy_model(image):
    # baseline: random vagy üres pred
    return np.zeros(image.shape[:2])


def main():
    dataset = Dataset("consep", split="Train")

    print("Dataset size:", len(dataset))

    dices = []

    for i in range(len(dataset)):
        image, mask = dataset[i]

        pred = dummy_model(image)

        score = dice_score(pred, mask)
        dices.append(score)

        print(f"{i}: Dice = {score:.4f}")

    print("\nAVG Dice:", np.mean(dices))


if __name__ == "__main__":
    main()
