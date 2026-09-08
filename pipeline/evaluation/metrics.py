from pipeline.evaluation.dice import dice_score
from pipeline.evaluation.iou import iou_score

METRIC_FUNCTIONS = {
    "dice": dice_score,
    "iou": iou_score,
}

SEMANTIC_METRIC_NAMES = tuple(METRIC_FUNCTIONS.keys())
INSTANCE_METRIC_NAMES = ("aji", "pq", "sq", "dq", "tp", "fp", "fn")
EVALUATION_METRIC_NAMES = SEMANTIC_METRIC_NAMES + INSTANCE_METRIC_NAMES


def order_evaluation_metric_names(metric_names):
    metric_names = list(metric_names)
    priority = {
        name: index
        for index, name in enumerate(EVALUATION_METRIC_NAMES)
    }
    return sorted(
        metric_names,
        key=lambda name: (priority.get(name, len(priority)), name),
    )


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


def compute_metrics(pred, target, metric_names=None, threshold=0.5):
    if metric_names is None:
        metric_names = METRIC_FUNCTIONS.keys()

    metric_names = normalize_metric_names(metric_names)
    return {
        name: METRIC_FUNCTIONS[name](pred, target, threshold=threshold)
        for name in metric_names
    }


def compute_all_metrics(pred, target, threshold=0.5):
    return {
        name: metric_function(pred, target, threshold=threshold)
        for name, metric_function in METRIC_FUNCTIONS.items()
    }
