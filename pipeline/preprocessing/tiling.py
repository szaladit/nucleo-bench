import numpy as np


def _as_pair(value):
    if isinstance(value, int):
        return value, value
    return value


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


def extract_tile(array, coord):
    y, x, tile_height, tile_width = coord
    tile = array[y:y + tile_height, x:x + tile_width]

    pad_height = tile_height - tile.shape[0]
    pad_width = tile_width - tile.shape[1]

    if pad_height <= 0 and pad_width <= 0:
        return tile

    if tile.ndim == 2:
        padding = ((0, pad_height), (0, pad_width))
    else:
        padding = ((0, pad_height), (0, pad_width), (0, 0))

    return np.pad(tile, padding, mode="constant")


class TiledDataset:
    def __init__(self, dataset, tile_size=256, stride=128):
        self.dataset = dataset
        self.tile_size = tile_size
        self.stride = stride
        self.tiles = []
        self._cached_image_index = None
        self._cached_sample = None

        for image_index in range(len(dataset)):
            image, _ = dataset[image_index]
            for coord in tile_coordinates(image.shape, tile_size, stride):
                self.tiles.append((image_index, coord))

    def __len__(self):
        return len(self.tiles)

    def __getitem__(self, idx):
        image_index, coord = self.tiles[idx]
        if image_index != self._cached_image_index:
            self._cached_sample = self.dataset[image_index]
            self._cached_image_index = image_index

        image, mask = self._cached_sample

        image_tile = extract_tile(image, coord)
        mask_tile = extract_tile(mask, coord)

        return image_tile, mask_tile

    def load_instance_mask(self, idx):
        if not hasattr(self.dataset, "load_instance_mask"):
            return None

        instance_mask = self.dataset.load_instance_mask(self.tiles[idx][0])
        if instance_mask is None:
            return None

        return extract_tile(instance_mask, self.tiles[idx][1])

    def load_type_mask(self, idx):
        if not hasattr(self.dataset, "load_type_mask"):
            return None

        type_mask = self.dataset.load_type_mask(self.tiles[idx][0])
        if type_mask is None:
            return None

        return extract_tile(type_mask, self.tiles[idx][1])

    def get_sample_id(self, idx):
        image_index, (y, x, height, width) = self.tiles[idx]
        source_id = (
            self.dataset.get_sample_id(image_index)
            if hasattr(self.dataset, "get_sample_id")
            else str(image_index)
        )
        return f"{source_id}:tile:{y}:{x}:{height}:{width}"

    def get_group_id(self, idx):
        image_index = self.tiles[idx][0]
        if hasattr(self.dataset, "get_group_id"):
            return self.dataset.get_group_id(image_index)
        return self.get_sample_id(idx)

    def get_stratum(self, idx):
        image_index = self.tiles[idx][0]
        if hasattr(self.dataset, "get_stratum"):
            return self.dataset.get_stratum(image_index)
        return ""

    def get_source_files(self):
        if hasattr(self.dataset, "get_source_files"):
            return self.dataset.get_source_files()
        return []

    @property
    def has_instance_masks(self):
        return bool(getattr(self.dataset, "has_instance_masks", False))
