import numpy as np


def iou_score(pred, target, threshold=0.5, eps=1e-6):
    pred = (pred > threshold).astype(np.uint8)
    target = target.astype(np.uint8)

    intersection = (pred & target).sum()
    union = (pred | target).sum()

    return (intersection + eps) / (union + eps)
