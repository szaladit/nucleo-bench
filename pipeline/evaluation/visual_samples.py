import os

import numpy as np
import torch

from models.input_adapter import DEFAULT_INPUT_ADAPTER
from models.output_adapter import DEFAULT_OUTPUT_ADAPTER
from pipeline.contracts import RawPredictionArtifact
from pipeline.decoding import create_decoder
from pipeline.evaluation.visualization import (
    save_distancemap_visualization,
    save_prediction_visualization,
)
from pipeline.postprocessing.postprocessor import get_postprocessor


def _center_crop(array, output_shape):
    array = np.asarray(array)
    output_height, output_width = map(int, output_shape)
    height, width = array.shape[:2]
    if (height, width) == (output_height, output_width):
        return array
    top = (height - output_height) // 2
    left = (width - output_width) // 2
    return array[top : top + output_height, left : left + output_width, ...]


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
    config,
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
            distance_logits = output_adapter.get_distance_logits(model_output)
            outputs = {
                "nuclei_logits": nuclei_logits.cpu().numpy()[0, 0],
            }
            if distance_logits is not None:
                outputs["distance_logits"] = distance_logits.cpu().numpy()[0, 0]
            radial_distances = output_adapter.get_radial_distances(model_output)
            if radial_distances is not None:
                outputs["radial_distances"] = radial_distances.cpu().numpy()[0]
            hover_map = output_adapter.get_hover_map(model_output)
            if hover_map is not None:
                outputs["hover_map"] = hover_map.cpu().numpy()[0]
            flow_map = output_adapter.get_flow_map(model_output)
            if flow_map is not None:
                outputs["flow_map"] = flow_map.cpu().numpy()[0]
            nuclei_type_logits = output_adapter.get_nuclei_type_logits(model_output)
            if nuclei_type_logits is not None:
                outputs["nuclei_type_logits"] = nuclei_type_logits.cpu().numpy()[0]
            decoded = create_decoder(config).decode(
                RawPredictionArtifact(index=selection["index"], outputs=outputs)
            )
            processed = get_postprocessor(config).process(
                decoded,
                threshold,
                config,
                include_instances=True,
            )
            visualization_prediction = processed.semantic_mask.astype("float32")
            if target_mask.shape != visualization_prediction.shape:
                original_image = _center_crop(
                    original_image,
                    visualization_prediction.shape,
                )
                target_mask = _center_crop(
                    target_mask,
                    visualization_prediction.shape,
                )

            output_path = os.path.join(
                visuals_dir,
                f"{selection['prefix']}_sample_{selection['rank']:03d}.png",
            )
            if distance_logits is None:
                save_prediction_visualization(
                    original_image,
                    target_mask,
                    visualization_prediction,
                    output_path,
                    threshold=0.5,
                )
                continue

            instance_target = None
            if hasattr(dataset, "load_instance_mask"):
                instance_target = dataset.load_instance_mask(selection["index"])
                if instance_target is not None:
                    instance_target = _center_crop(
                        instance_target,
                        visualization_prediction.shape,
                    )
            save_distancemap_visualization(
                original_image,
                target_mask,
                instance_target,
                visualization_prediction,
                decoded.distance_map,
                output_path,
                threshold=0.5,
            )
