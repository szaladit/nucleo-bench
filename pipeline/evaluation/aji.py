import numpy as np

from pipeline.evaluation.instance_matching import (
    compute_iou_table,
    compute_overlap_table,
    greedy_match_by_iou,
)


def aggregated_jaccard_index(true_instance_mask, pred_instance_mask):
    _, _, true_areas, pred_areas, overlaps = compute_overlap_table(
        true_instance_mask,
        pred_instance_mask,
    )
    iou_table = compute_iou_table(true_areas, pred_areas, overlaps)
    matches = greedy_match_by_iou(iou_table, min_iou=0.0)

    matched_true = {true_index for true_index, _, _ in matches}
    matched_pred = {pred_index for _, pred_index, _ in matches}

    intersection_sum = 0.0
    union_sum = 0.0

    for true_index, pred_index, _ in matches:
        intersection = overlaps[true_index, pred_index]
        union = true_areas[true_index] + pred_areas[pred_index] - intersection
        intersection_sum += intersection
        union_sum += union

    unmatched_true_area = sum(
        true_areas[index]
        for index in range(len(true_areas))
        if index not in matched_true
    )
    unmatched_pred_area = sum(
        pred_areas[index]
        for index in range(len(pred_areas))
        if index not in matched_pred
    )
    denominator = union_sum + unmatched_true_area + unmatched_pred_area

    if denominator == 0:
        return 1.0

    return float(intersection_sum / denominator)


def aji_score(pred_instance_mask, true_instance_mask):
    return aggregated_jaccard_index(true_instance_mask, pred_instance_mask)
