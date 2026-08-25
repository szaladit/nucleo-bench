from pipeline.evaluation.instance_matching import (
    compute_iou_table,
    compute_overlap_table,
    greedy_match_by_iou,
)


def panoptic_quality(true_instance_mask, pred_instance_mask, iou_threshold=0.5):
    _, _, true_areas, pred_areas, overlaps = compute_overlap_table(
        true_instance_mask,
        pred_instance_mask,
    )
    iou_table = compute_iou_table(true_areas, pred_areas, overlaps)
    matches = greedy_match_by_iou(iou_table, min_iou=iou_threshold)

    true_positive = len(matches)
    false_negative = len(true_areas) - true_positive
    false_positive = len(pred_areas) - true_positive
    iou_sum = sum(iou for _, _, iou in matches)

    denominator = true_positive + 0.5 * false_positive + 0.5 * false_negative
    if denominator == 0:
        return {
            "pq": 1.0,
            "sq": 1.0,
            "dq": 1.0,
            "tp": 0,
            "fp": 0,
            "fn": 0,
        }

    segmentation_quality = iou_sum / true_positive if true_positive > 0 else 0.0
    detection_quality = true_positive / denominator
    panoptic_quality_value = iou_sum / denominator

    return {
        "pq": float(panoptic_quality_value),
        "sq": float(segmentation_quality),
        "dq": float(detection_quality),
        "tp": true_positive,
        "fp": false_positive,
        "fn": false_negative,
    }


def pq_score(pred_instance_mask, true_instance_mask, iou_threshold=0.5):
    return panoptic_quality(
        true_instance_mask,
        pred_instance_mask,
        iou_threshold=iou_threshold,
    )["pq"]
