import numpy as np
import torch

from models.input_adapter import DEFAULT_INPUT_ADAPTER
from pipeline.contracts import DecodedPredictionArtifact
from pipeline.decoding import create_decoder
from pipeline.inference.runner import run_batch_inference
from pipeline.tiling import CENTER_VALID, create_tiling_plan, extract_tile


MODEL_DOWNSAMPLING_FACTOR = 4


def pad_to_multiple(image, multiple=MODEL_DOWNSAMPLING_FACTOR):
    height, width = image.shape[:2]
    padded_height = ((height + multiple - 1) // multiple) * multiple
    padded_width = ((width + multiple - 1) // multiple) * multiple
    if padded_height == height and padded_width == width:
        return image, (height, width)
    padded = np.zeros((padded_height, padded_width, image.shape[2]), dtype=image.dtype)
    padded[:height, :width] = image
    return padded, (height, width)


def _decode_batch(model, images, device, model_or_config):
    tensors = [DEFAULT_INPUT_ADAPTER.prepare_image(image) for image in images]
    batch = torch.stack(tensors)
    with torch.no_grad():
        raw = run_batch_inference(model, batch, device)
    decoder = create_decoder(model_or_config)
    decoded = [decoder.decode(artifact) for artifact in raw]
    return decoded


def predict_full_image(model, image, device, model_or_config):
    depth = (
        int(model_or_config.get("depth", 3 if model_or_config.get("model") == "stardist" else 2))
        if isinstance(model_or_config, dict)
        else 2
    )
    padded, original_shape = pad_to_multiple(image, multiple=2 ** depth)
    decoded = _decode_batch(model, [padded], device, model_or_config)[0]
    height, width = original_shape
    return DecodedPredictionArtifact(
        index=decoded.index,
        probability_map=decoded.probability_map[:height, :width],
        distance_map=(
            decoded.distance_map[:height, :width]
            if decoded.distance_map is not None else None
        ),
        star_distances=(
            decoded.star_distances[:height, :width]
            if decoded.star_distances is not None else None
        ),
        hover_map=(
            decoded.hover_map[:height, :width]
            if decoded.hover_map is not None else None
        ),
        flow_map=(
            decoded.flow_map[:height, :width]
            if decoded.flow_map is not None else None
        ),
        nuclei_type_map=(
            decoded.nuclei_type_map[:height, :width]
            if decoded.nuclei_type_map is not None else None
        ),
        metadata=dict(decoded.metadata),
    )


def predict_tiled_image(model, image, device, model_or_config, tile_size, stride, batch_size):
    height, width = image.shape[:2]
    config = model_or_config if isinstance(model_or_config, dict) else {}
    plan = create_tiling_plan(config, tile_size=tile_size, stride=stride)
    working_image = plan.prepare_image(image)
    probability_sum = np.zeros((height, width), dtype=np.float32)
    weight_sum = np.zeros((height, width), dtype=np.float32)
    distance_sum = None
    radial_sum = None
    hover_sum = None
    flow_sum = None
    nuclei_type_sum = None
    coords = plan.coordinates(working_image.shape)
    for start in range(0, len(coords), batch_size):
        batch_coords = coords[start:start + batch_size]
        tiles = [
            extract_tile(working_image, coord, padding_mode=plan.padding_mode)
            for coord in batch_coords
        ]
        decoded_batch = _decode_batch(
            model, tiles, device, model_or_config
        )
        for decoded in decoded_batch:
            plan.validate_decoded_shape(decoded.probability_map.shape)
        if decoded_batch[0].distance_map is not None and distance_sum is None:
            distance_sum = np.zeros((height, width), dtype=np.float32)
        if decoded_batch[0].star_distances is not None and radial_sum is None:
            radial_sum = np.zeros(
                (height, width, decoded_batch[0].star_distances.shape[-1]),
                dtype=np.float32,
            )
        if decoded_batch[0].hover_map is not None and hover_sum is None:
            hover_sum = np.zeros((height, width, 2), dtype=np.float32)
        if decoded_batch[0].flow_map is not None and flow_sum is None:
            flow_sum = np.zeros((height, width, 2), dtype=np.float32)
        if decoded_batch[0].nuclei_type_map is not None and nuclei_type_sum is None:
            nuclei_type_sum = np.zeros(
                (height, width, decoded_batch[0].nuclei_type_map.shape[-1]),
                dtype=np.float32,
            )
        for batch_index, coord in enumerate(batch_coords):
            y, x, tile_height, tile_width = coord
            decoded_height, decoded_width = decoded_batch[batch_index].probability_map.shape
            target_height = min(decoded_height, height - y)
            target_width = min(decoded_width, width - x)
            if target_height <= 0 or target_width <= 0:
                continue
            probability_sum[y:y + target_height, x:x + target_width] += (
                decoded_batch[batch_index].probability_map[:target_height, :target_width]
            )
            weight_sum[y:y + target_height, x:x + target_width] += 1.0
            if distance_sum is not None:
                distance_sum[y:y + target_height, x:x + target_width] += (
                    decoded_batch[batch_index].distance_map[:target_height, :target_width]
                )
            if radial_sum is not None:
                radial_sum[y:y + target_height, x:x + target_width] += (
                    decoded_batch[batch_index].star_distances[:target_height, :target_width]
                )
            if hover_sum is not None:
                hover_sum[y:y + target_height, x:x + target_width] += (
                    decoded_batch[batch_index].hover_map[:target_height, :target_width]
                )
            if flow_sum is not None:
                flow_sum[y:y + target_height, x:x + target_width] += (
                    decoded_batch[batch_index].flow_map[:target_height, :target_width]
                )
            if nuclei_type_sum is not None:
                nuclei_type_sum[y:y + target_height, x:x + target_width] += (
                    decoded_batch[batch_index].nuclei_type_map[:target_height, :target_width]
                )
    weight_sum = np.maximum(weight_sum, 1.0)
    return DecodedPredictionArtifact(
        index=0,
        probability_map=probability_sum / weight_sum,
        distance_map=distance_sum / weight_sum if distance_sum is not None else None,
        star_distances=(
            radial_sum / weight_sum[..., None] if radial_sum is not None else None
        ),
        hover_map=(
            hover_sum / weight_sum[..., None] if hover_sum is not None else None
        ),
        flow_map=(
            flow_sum / weight_sum[..., None] if flow_sum is not None else None
        ),
        nuclei_type_map=(
            nuclei_type_sum / weight_sum[..., None]
            if nuclei_type_sum is not None else None
        ),
    )


def predict_image(model, image, device, config, use_tiling):
    from pipeline.image_processing.rgb import apply_image_processing

    image = apply_image_processing(image, config)
    if use_tiling:
        return predict_tiled_image(
            model,
            image,
            device,
            config,
            tile_size=int(config["tile_size"]),
            stride=int(config["tile_stride"]),
            batch_size=int(config.get("eval_batch_size", config.get("train_batch_size", 1))),
        )
    if config.get("tiling_strategy") == CENTER_VALID:
        raise ValueError(
            "The center_valid strategy requires tiled inference because one decoded "
            "tile does not cover the complete input tile."
        )
    return predict_full_image(model, image, device, config)


def predict_image_artifact(model, image, device, config, use_tiling, index=0):
    decoded = predict_image(model, image, device, config, use_tiling)
    decoded.index = index
    return decoded
