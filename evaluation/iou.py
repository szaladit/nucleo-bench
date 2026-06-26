import numpy as np


def iou_score(pred, target, threshold=0.5, eps=1e-6):
    pred = (pred > threshold).astype(np.uint8)
    target = target.astype(np.uint8)

    intersection = (pred & target).sum()
    union = (pred | target).sum()

    if union == 0:
        return 1.0
    if intersection == 0:
        return 0.0

    return intersection / (union + eps)
