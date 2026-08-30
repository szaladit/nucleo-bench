import time

import numpy as np
import torch

from models.input_adapter import DEFAULT_INPUT_ADAPTER
from models.output_adapter import DEFAULT_OUTPUT_ADAPTER
from pipeline.contracts import PredictionRecord
from utils.progress import format_elapsed, print_progress


def iter_prediction_batches(dataset, batch_size):
    batch_size = max(1, int(batch_size))
    batch_items = []
    batch_shape = None

    def build_batch(items):
        indices, images, masks = zip(*items)
        return indices, torch.stack(images), tuple(mask.numpy()[0] for mask in masks)

    for index in range(len(dataset)):
        image, mask = dataset[index]
        image, mask = DEFAULT_INPUT_ADAPTER.prepare_sample(image, mask)

        if batch_items and image.shape != batch_shape:
            yield build_batch(batch_items)
            batch_items = []

        batch_shape = image.shape
        batch_items.append((index, image, mask))

        if len(batch_items) == batch_size:
            yield build_batch(batch_items)
            batch_items = []
            batch_shape = None

    if batch_items:
        yield build_batch(batch_items)


def predict_dataset(
    model,
    dataset,
    device,
    batch_size,
    phase_label,
    monitor=None,
    output_adapter=DEFAULT_OUTPUT_ADAPTER,
):
    model.eval()
    records = []
    total_steps = len(dataset)
    start_time = time.perf_counter()

    print_progress(0, total_steps, prefix=phase_label, suffix="Elapsed Time: 0.0s")
    with torch.no_grad():
        for indices, images, masks in iter_prediction_batches(dataset, batch_size):
            model_output = model(images.to(device))
            nuclei_logits = output_adapter.get_nuclei_logits(model_output)
            probability_maps = torch.sigmoid(nuclei_logits).cpu().numpy()[:, 0]

            distance_logits = output_adapter.get_distance_logits(model_output)
            distance_maps = None
            if distance_logits is not None:
                distance_maps = torch.sigmoid(distance_logits).cpu().numpy()[:, 0]

            last_index = indices[-1]
            for batch_item_index, (index, probability_map, target_mask) in enumerate(
                zip(indices, probability_maps, masks)
            ):
                if monitor is not None:
                    monitor.sample(index + 1)

                instance_target = None
                if hasattr(dataset, "load_instance_mask"):
                    instance_target = dataset.load_instance_mask(index)

                distance_map = None
                if distance_maps is not None:
                    distance_map = distance_maps[batch_item_index]

                records.append(PredictionRecord(
                    index=index,
                    probability_map=np.asarray(probability_map),
                    target_mask=np.asarray(target_mask),
                    instance_target=instance_target,
                    distance_map=distance_map,
                ))

            print_progress(
                last_index + 1,
                total_steps,
                prefix=phase_label,
                suffix=f"Elapsed Time: {format_elapsed(time.perf_counter() - start_time)}",
            )

    return records

