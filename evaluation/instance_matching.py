import numpy as np


def get_instance_ids(instance_mask):
    instance_ids = np.unique(instance_mask)
    return instance_ids[instance_ids != 0]


def compute_overlap_table(true_instance_mask, pred_instance_mask):
    true_instance_mask = np.asarray(true_instance_mask)
    pred_instance_mask = np.asarray(pred_instance_mask)

    if true_instance_mask.shape != pred_instance_mask.shape:
        raise ValueError("Instance masks must have the same shape.")
    if true_instance_mask.ndim != 2:
        raise ValueError("Instance metrics expect 2D label maps.")

    true_ids = get_instance_ids(true_instance_mask)
    pred_ids = get_instance_ids(pred_instance_mask)
    true_areas = np.array([
        np.sum(true_instance_mask == instance_id)
        for instance_id in true_ids
    ], dtype=np.float64)
    pred_areas = np.array([
        np.sum(pred_instance_mask == instance_id)
        for instance_id in pred_ids
    ], dtype=np.float64)

    overlaps = np.zeros((len(true_ids), len(pred_ids)), dtype=np.float64)
    if len(true_ids) == 0 or len(pred_ids) == 0:
        return true_ids, pred_ids, true_areas, pred_areas, overlaps

    true_lookup = {instance_id: index for index, instance_id in enumerate(true_ids)}
    pred_lookup = {instance_id: index for index, instance_id in enumerate(pred_ids)}
    overlap_pixels = (true_instance_mask > 0) & (pred_instance_mask > 0)

    true_values = true_instance_mask[overlap_pixels]
    pred_values = pred_instance_mask[overlap_pixels]

    for true_id, pred_id in zip(true_values, pred_values):
        overlaps[true_lookup[true_id], pred_lookup[pred_id]] += 1

    return true_ids, pred_ids, true_areas, pred_areas, overlaps


def compute_iou_table(true_areas, pred_areas, overlaps):
    if overlaps.size == 0:
        return np.zeros_like(overlaps, dtype=np.float64)

    unions = true_areas[:, None] + pred_areas[None, :] - overlaps
    return np.divide(
        overlaps,
        unions,
        out=np.zeros_like(overlaps, dtype=np.float64),
        where=unions > 0,
    )


def greedy_match_by_iou(iou_table, min_iou=0.0):
    if iou_table.size == 0:
        return []

    candidate_indices = np.argwhere(iou_table > min_iou)
    candidates = [
        (iou_table[true_index, pred_index], true_index, pred_index)
        for true_index, pred_index in candidate_indices
    ]
    candidates.sort(reverse=True)

    matched_true = set()
    matched_pred = set()
    matches = []

    for iou, true_index, pred_index in candidates:
        if true_index in matched_true or pred_index in matched_pred:
            continue

        matched_true.add(true_index)
        matched_pred.add(pred_index)
        matches.append((true_index, pred_index, iou))

    return matches
