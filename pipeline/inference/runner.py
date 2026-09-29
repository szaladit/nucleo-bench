import time

import numpy as np
import torch

from models.input_adapter import DEFAULT_INPUT_ADAPTER
from models.output_adapter import DEFAULT_OUTPUT_ADAPTER
from pipeline.contracts import PredictionRecord, RawPredictionArtifact
from pipeline.decoding import create_decoder
from utils.progress import format_elapsed, print_progress


def iter_prediction_batches(dataset, batch_size):
    batch_size = max(1, int(batch_size))
    batch_items = []
    batch_shape = None

    def build_batch(items):
        indices, images, _ = zip(*items)
        return indices, torch.stack(images)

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


def run_batch_inference(model, images, device, indices=None, output_adapter=DEFAULT_OUTPUT_ADAPTER):
    """Run only the model forward pass and retain model-native logits."""
    model_output = model(images.to(device))
    nuclei = output_adapter.get_nuclei_logits(model_output).detach().cpu().numpy()[:, 0]
    distance_output = output_adapter.get_distance_logits(model_output)
    distances = None
    if distance_output is not None:
        distances = distance_output.detach().cpu().numpy()[:, 0]
    radial_output = output_adapter.get_radial_distances(model_output)
    radial_distances = None
    if radial_output is not None:
        radial_distances = radial_output.detach().cpu().numpy()
    hover_output = output_adapter.get_hover_map(model_output)
    hover_maps = None
    if hover_output is not None:
        hover_maps = hover_output.detach().cpu().numpy()
    flow_output = output_adapter.get_flow_map(model_output)
    flow_maps = None
    if flow_output is not None:
        flow_maps = flow_output.detach().cpu().numpy()
    type_output = output_adapter.get_nuclei_type_logits(model_output)
    type_logits = None
    if type_output is not None:
        type_logits = type_output.detach().cpu().numpy()

    if indices is None:
        indices = range(len(nuclei))
    artifacts = []
    for batch_index, index in enumerate(indices):
        outputs = {"nuclei_logits": np.asarray(nuclei[batch_index])}
        if distances is not None:
            outputs["distance_logits"] = np.asarray(distances[batch_index])
        if radial_distances is not None:
            outputs["radial_distances"] = np.asarray(radial_distances[batch_index])
        if hover_maps is not None:
            outputs["hover_map"] = np.asarray(hover_maps[batch_index])
        if flow_maps is not None:
            outputs["flow_map"] = np.asarray(flow_maps[batch_index])
        if type_logits is not None:
            outputs["nuclei_type_logits"] = np.asarray(type_logits[batch_index])
        artifacts.append(RawPredictionArtifact(index=int(index), outputs=outputs))
    return artifacts


def run_dataset_inference(
    model,
    dataset,
    device,
    batch_size,
    phase_label,
    monitor=None,
    output_adapter=DEFAULT_OUTPUT_ADAPTER,
):
    """Produce raw prediction artifacts without decoding or using ground truth."""
    model.eval()
    artifacts = []
    total_steps = len(dataset)
    start_time = time.perf_counter()
    print_progress(0, total_steps, prefix=phase_label, suffix="Elapsed Time: 0.0s")
    with torch.no_grad():
        for indices, images in iter_prediction_batches(dataset, batch_size):
            artifacts.extend(
                run_batch_inference(
                    model,
                    images,
                    device,
                    indices=indices,
                    output_adapter=output_adapter,
                )
            )
            if monitor is not None:
                for index in indices:
                    monitor.sample(index + 1)
            print_progress(
                indices[-1] + 1,
                total_steps,
                prefix=phase_label,
                suffix=f"Elapsed Time: {format_elapsed(time.perf_counter() - start_time)}",
            )
    return artifacts


def decode_dataset_predictions(raw_artifacts, dataset, model_or_config):
    """Decode cached raw outputs and attach targets only for evaluation."""
    decoder = create_decoder(model_or_config)
    records = []
    for artifact in raw_artifacts:
        decoded = decoder.decode(artifact)
        image, target = dataset[artifact.index]
        _, target = DEFAULT_INPUT_ADAPTER.prepare_sample(image, target)
        target = _center_crop_tensor(target, decoded.probability_map.shape)
        instance_target = None
        if hasattr(dataset, "load_instance_mask"):
            instance_target = dataset.load_instance_mask(artifact.index)
            if instance_target is not None:
                instance_target = _center_crop_array(
                    instance_target,
                    decoded.probability_map.shape,
                )
        records.append(
            PredictionRecord(
                index=decoded.index,
                probability_map=decoded.probability_map,
                target_mask=np.asarray(target.numpy()[0]),
                instance_target=instance_target,
                distance_map=decoded.distance_map,
                star_distances=decoded.star_distances,
                hover_map=decoded.hover_map,
                flow_map=decoded.flow_map,
                nuclei_type_map=decoded.nuclei_type_map,
            )
        )
    return records


def _center_crop_array(array, output_shape):
    array = np.asarray(array)
    output_height, output_width = map(int, output_shape)
    height, width = array.shape[-2:]
    if (height, width) == (output_height, output_width):
        return array
    if output_height > height or output_width > width:
        raise ValueError(
            f"Prediction shape {(output_height, output_width)} exceeds target shape {(height, width)}."
        )
    top = (height - output_height) // 2
    left = (width - output_width) // 2
    return array[..., top : top + output_height, left : left + output_width]


def _center_crop_tensor(tensor, output_shape):
    output_height, output_width = map(int, output_shape)
    height, width = tensor.shape[-2:]
    if (height, width) == (output_height, output_width):
        return tensor
    top = (height - output_height) // 2
    left = (width - output_width) // 2
    return tensor[..., top : top + output_height, left : left + output_width]
