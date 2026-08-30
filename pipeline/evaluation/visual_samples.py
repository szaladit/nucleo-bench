import os

import torch

from models.input_adapter import DEFAULT_INPUT_ADAPTER
from models.output_adapter import DEFAULT_OUTPUT_ADAPTER
from pipeline.evaluation.visualization import (
    save_distancemap_visualization,
    save_prediction_visualization,
)


def select_best_worst_samples(sample_scores, limit):
    if not sample_scores or limit <= 0:
        return []

    worst = sorted(sample_scores, key=lambda item: item["score"])[:limit]
    best = sorted(sample_scores, key=lambda item: item["score"], reverse=True)[:limit]
    selections = []
    for prefix, samples in (("worst", worst), ("best", best)):
        for rank, sample in enumerate(samples):
            selections.append({
                "prefix": prefix,
                "rank": rank,
                "index": sample["index"],
                "score": sample["score"],
            })
    return selections


def save_selected_visuals(
    model,
    dataset,
    device,
    selections,
    visuals_dir,
    threshold,
    output_adapter=DEFAULT_OUTPUT_ADAPTER,
):
    if not selections:
        return

    model.eval()
    with torch.no_grad():
        for selection in selections:
            image, mask = dataset[selection["index"]]
            original_image = image.copy()
            image, mask = DEFAULT_INPUT_ADAPTER.prepare_sample(image, mask)
            target_mask = mask.numpy()[0]

            model_output = model(image.unsqueeze(0).to(device))
            nuclei_logits = output_adapter.get_nuclei_logits(model_output)
            probability_map = torch.sigmoid(nuclei_logits).cpu().numpy()[0, 0]
            distance_logits = output_adapter.get_distance_logits(model_output)

            output_path = os.path.join(
                visuals_dir,
                f"{selection['prefix']}_sample_{selection['rank']:03d}.png",
            )
            if distance_logits is None:
                save_prediction_visualization(
                    original_image,
                    target_mask,
                    probability_map,
                    output_path,
                    threshold=threshold,
                )
                continue

            instance_target = None
            if hasattr(dataset, "load_instance_mask"):
                instance_target = dataset.load_instance_mask(selection["index"])
            distance_map = torch.sigmoid(distance_logits).cpu().numpy()[0, 0]
            save_distancemap_visualization(
                original_image,
                target_mask,
                instance_target,
                probability_map,
                distance_map,
                output_path,
                threshold=threshold,
            )

