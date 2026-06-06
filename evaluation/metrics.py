from evaluation.dice import dice_score
from evaluation.iou import iou_score

def compute_metrics(pred, target):
    return {
        "dice": dice_score(pred, target),
        "iou": iou_score(pred, target)
    }