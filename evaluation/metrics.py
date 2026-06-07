from evaluation.dice import dice_score
from evaluation.f1 import f1_score
from evaluation.iou import iou_score

METRIC_FUNCTIONS = {
    "dice": dice_score,
    "f1": f1_score,
    "iou": iou_score,
}


def normalize_metric_names(metric_names):
    if isinstance(metric_names, str):
        metric_names = [metric_names]

    metric_names = [name.lower() for name in metric_names]
    if "all" in metric_names:
        return list(METRIC_FUNCTIONS.keys())

    unknown_metrics = [name for name in metric_names if name not in METRIC_FUNCTIONS]
    if unknown_metrics:
        available = ", ".join(list(METRIC_FUNCTIONS.keys()) + ["all"])
        raise ValueError(f"Unknown evaluation metric(s): {unknown_metrics}. Available: {available}")

    return metric_names


def compute_metrics(pred, target, metric_names=None):
    if metric_names is None:
        metric_names = METRIC_FUNCTIONS.keys()

    metric_names = normalize_metric_names(metric_names)
    return {
        name: METRIC_FUNCTIONS[name](pred, target)
        for name in metric_names
    }


def compute_all_metrics(pred, target):
    return {
        "dice": dice_score(pred, target),
        "f1": f1_score(pred, target),
        "iou": iou_score(pred, target)
    }
