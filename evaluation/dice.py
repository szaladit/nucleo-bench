import numpy as np

def dice_score(pred, target, eps=1e-6):
    pred = (pred > 0.5).astype(np.uint8)
    target = target.astype(np.uint8)

    intersection = (pred * target).sum()
    return (2.0 * intersection + eps) / (pred.sum() + target.sum() + eps)