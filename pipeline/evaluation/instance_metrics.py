from pipeline.evaluation.aji import aji_score
from pipeline.evaluation.pq import panoptic_quality


def compute_instance_metrics(pred_instance_mask, true_instance_mask, pq_iou_threshold=0.5):
    pq_values = panoptic_quality(
        true_instance_mask,
        pred_instance_mask,
        iou_threshold=pq_iou_threshold,
    )

    return {
        "aji": aji_score(pred_instance_mask, true_instance_mask),
        "pq": pq_values["pq"],
        "sq": pq_values["sq"],
        "dq": pq_values["dq"],
        "tp": pq_values["tp"],
        "fp": pq_values["fp"],
        "fn": pq_values["fn"],
    }
