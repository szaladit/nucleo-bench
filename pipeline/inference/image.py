import numpy as np
import torch

from models.input_adapter import DEFAULT_INPUT_ADAPTER
from pipeline.contracts import DecodedPredictionArtifact
from pipeline.decoding import create_decoder
from pipeline.inference.runner import run_batch_inference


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


def tile_coordinates(image_shape, tile_size, stride):
    height, width = image_shape[:2]
    y_positions = list(range(0, max(height - tile_size + 1, 1), stride))
    x_positions = list(range(0, max(width - tile_size + 1, 1), stride))
    last_y = max(height - tile_size, 0)
    last_x = max(width - tile_size, 0)
    if y_positions[-1] != last_y:
        y_positions.append(last_y)
    if x_positions[-1] != last_x:
        x_positions.append(last_x)
    return [(y, x, tile_size, tile_size) for y in y_positions for x in x_positions]


def extract_tile(image, coord):
    y, x, tile_height, tile_width = coord
    tile = image[y:y + tile_height, x:x + tile_width]
    pad_height = tile_height - tile.shape[0]
    pad_width = tile_width - tile.shape[1]
    if pad_height <= 0 and pad_width <= 0:
        return tile
    return np.pad(tile, ((0, pad_height), (0, pad_width), (0, 0)), mode="constant")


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
        metadata=dict(decoded.metadata),
    )


def predict_tiled_image(model, image, device, model_or_config, tile_size, stride, batch_size):
    height, width = image.shape[:2]
    probability_sum = np.zeros((height, width), dtype=np.float32)
    weight_sum = np.zeros((height, width), dtype=np.float32)
    distance_sum = None
    radial_sum = None
    coords = tile_coordinates(image.shape, tile_size, stride)
    for start in range(0, len(coords), batch_size):
        batch_coords = coords[start:start + batch_size]
        tiles = [extract_tile(image, coord) for coord in batch_coords]
        decoded_batch = _decode_batch(
            model, tiles, device, model_or_config
        )
        if decoded_batch[0].distance_map is not None and distance_sum is None:
            distance_sum = np.zeros((height, width), dtype=np.float32)
        if decoded_batch[0].star_distances is not None and radial_sum is None:
            radial_sum = np.zeros(
                (height, width, decoded_batch[0].star_distances.shape[-1]),
                dtype=np.float32,
            )
        for batch_index, coord in enumerate(batch_coords):
            y, x, tile_height, tile_width = coord
            target_height = min(tile_height, height - y)
            target_width = min(tile_width, width - x)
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
    weight_sum = np.maximum(weight_sum, 1.0)
    return DecodedPredictionArtifact(
        index=0,
        probability_map=probability_sum / weight_sum,
        distance_map=distance_sum / weight_sum if distance_sum is not None else None,
        star_distances=(
            radial_sum / weight_sum[..., None] if radial_sum is not None else None
        ),
    )


def predict_image(model, image, device, config, use_tiling):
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
    return predict_full_image(model, image, device, config)


def predict_image_artifact(model, image, device, config, use_tiling, index=0):
    decoded = predict_image(model, image, device, config, use_tiling)
    decoded.index = index
    return decoded
