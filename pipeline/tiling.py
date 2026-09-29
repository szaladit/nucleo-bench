"""Reusable tiling strategies shared by preprocessing and inference."""

from dataclasses import dataclass
import math

import numpy as np


OVERLAP_AVERAGE = "overlap_average"
CENTER_VALID = "center_valid"


def _as_pair(value):
    if isinstance(value, int):
        return value, value
    if len(value) != 2:
        raise ValueError("Tiling dimensions must be integers or two-item sequences.")
    return int(value[0]), int(value[1])


def tile_coordinates(image_shape, tile_size, stride):
    height, width = image_shape[:2]
    tile_height, tile_width = _as_pair(tile_size)
    stride_y, stride_x = _as_pair(stride)

    if tile_height <= 0 or tile_width <= 0:
        raise ValueError("tile_size must contain positive values.")
    if stride_y <= 0 or stride_x <= 0:
        raise ValueError("stride must contain positive values.")

    y_positions = list(range(0, max(height - tile_height + 1, 1), stride_y))
    x_positions = list(range(0, max(width - tile_width + 1, 1), stride_x))
    last_y = max(height - tile_height, 0)
    last_x = max(width - tile_width, 0)

    if y_positions[-1] != last_y:
        y_positions.append(last_y)
    if x_positions[-1] != last_x:
        x_positions.append(last_x)

    return [
        (y, x, tile_height, tile_width)
        for y in y_positions
        for x in x_positions
    ]


def extract_tile(array, coord, padding_mode="constant"):
    y, x, tile_height, tile_width = coord
    tile = array[y:y + tile_height, x:x + tile_width]
    pad_height = tile_height - tile.shape[0]
    pad_width = tile_width - tile.shape[1]

    if pad_height <= 0 and pad_width <= 0:
        return tile

    padding = [(0, pad_height), (0, pad_width)]
    padding.extend((0, 0) for _ in range(tile.ndim - 2))
    return np.pad(tile, tuple(padding), mode=padding_mode)


@dataclass(frozen=True)
class TilingPlan:
    strategy_name: str
    tile_size: int
    stride: int
    output_size: int
    margin: int
    padding_mode: str

    def prepare_image(self, image):
        if self.margin == 0:
            return image
        height, width = image.shape[:2]
        trailing_height = self._trailing_valid_padding(height)
        trailing_width = self._trailing_valid_padding(width)
        padding = (
            (self.margin, self.margin + trailing_height),
            (self.margin, self.margin + trailing_width),
        )
        padding += tuple((0, 0) for _ in range(image.ndim - 2))
        mode = self.padding_mode
        if mode == "reflect" and min(image.shape[:2]) < 2:
            mode = "edge"
        return np.pad(image, padding, mode=mode)

    def _trailing_valid_padding(self, length):
        if self.strategy_name != CENTER_VALID:
            return 0
        step_count = math.ceil(max(length - self.output_size, 0) / self.stride)
        covered_length = step_count * self.stride + self.output_size
        return covered_length - length

    def coordinates(self, image_shape):
        return tile_coordinates(image_shape, self.tile_size, self.stride)

    def validate_decoded_shape(self, decoded_shape):
        actual = tuple(int(value) for value in decoded_shape[:2])
        expected = (self.output_size, self.output_size)
        if actual != expected:
            raise ValueError(
                f"Tiling strategy '{self.strategy_name}' expects decoded tiles of "
                f"shape {expected}, but the model produced {actual}."
            )


class OverlapAverageTilingStrategy:
    name = OVERLAP_AVERAGE

    @staticmethod
    def create_plan(tile_size, stride, output_size=None, padding_mode="constant"):
        tile_size = int(tile_size)
        output_size = tile_size if output_size is None else int(output_size)
        if output_size != tile_size:
            raise ValueError(
                "overlap_average requires tile_output_size to equal tile_size."
            )
        return _build_plan(
            OVERLAP_AVERAGE,
            tile_size,
            stride,
            output_size,
            margin=0,
            padding_mode=padding_mode,
        )


class CenterValidTilingStrategy:
    name = CENTER_VALID

    @staticmethod
    def create_plan(tile_size, stride, output_size=None, padding_mode="reflect"):
        tile_size = int(tile_size)
        if output_size is None:
            raise ValueError("center_valid requires tile_output_size.")
        output_size = int(output_size)
        difference = tile_size - output_size
        if difference < 0 or difference % 2 != 0:
            raise ValueError(
                "center_valid requires tile_size - tile_output_size to be "
                "non-negative and even."
            )
        if int(stride) > output_size:
            raise ValueError(
                "center_valid requires tile_stride <= tile_output_size to avoid gaps."
            )
        return _build_plan(
            CENTER_VALID,
            tile_size,
            stride,
            output_size,
            margin=difference // 2,
            padding_mode=padding_mode,
        )


def _build_plan(name, tile_size, stride, output_size, margin, padding_mode):
    stride = int(stride)
    if tile_size <= 0 or stride <= 0 or output_size <= 0:
        raise ValueError("Tiling sizes and stride must be positive.")
    if padding_mode not in {"constant", "reflect", "edge", "symmetric"}:
        raise ValueError(
            "tile_padding_mode must be one of: constant, reflect, edge, symmetric."
        )
    return TilingPlan(
        strategy_name=name,
        tile_size=tile_size,
        stride=stride,
        output_size=output_size,
        margin=margin,
        padding_mode=padding_mode,
    )


TILING_STRATEGIES = {
    OVERLAP_AVERAGE: OverlapAverageTilingStrategy(),
    CENTER_VALID: CenterValidTilingStrategy(),
}


def get_available_tiling_strategy_names():
    return sorted(TILING_STRATEGIES.keys())


def create_tiling_plan(config, tile_size=None, stride=None):
    name = str(config.get("tiling_strategy", OVERLAP_AVERAGE)).lower()
    if name not in TILING_STRATEGIES:
        available = ", ".join(get_available_tiling_strategy_names())
        raise ValueError(f"Unknown tiling strategy: {name}. Available: {available}")

    effective_tile_size = int(tile_size if tile_size is not None else config["tile_size"])
    effective_stride = int(stride if stride is not None else config["tile_stride"])
    output_size = config.get("tile_output_size")
    if name == OVERLAP_AVERAGE and output_size is None:
        output_size = effective_tile_size
    return TILING_STRATEGIES[name].create_plan(
        effective_tile_size,
        effective_stride,
        output_size=output_size,
        padding_mode=str(
            config.get(
                "tile_padding_mode",
                "reflect" if name == CENTER_VALID else "constant",
            )
        ).lower(),
    )


def validate_tiling_config(config):
    if not bool(config.get("use_tiling", False)):
        return config
    create_tiling_plan(config)
    return config
