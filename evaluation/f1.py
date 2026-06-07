import numpy as np


def f1_score(pred, target, eps=1e-6):
    pred = (pred > 0.5).astype(np.uint8)
    target = target.astype(np.uint8)

    tp = (pred & target).sum()
    fp = (pred & (1 - target)).sum()
    fn = ((1 - pred) & target).sum()

    return (2.0 * tp + eps) / (2.0 * tp + fp + fn + eps)
