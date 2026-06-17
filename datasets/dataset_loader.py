import os
from datasets.consep_parser import ConSepParser
from datasets.monuseg_parser import MoNuSegParser
from datasets.dataset import Dataset
from datasets.preprocessed_dataset import PreprocessedDataset
from preprocessing.augmentation import augment
from preprocessing.tiling import TiledDataset


def load_dataset(
    name,
    root,
    split="Train",
    use_tiling=False,
    tile_size=256,
    tile_stride=128,
    use_augmentation=False,
    augmentation_flip_probability=0.5,
    use_preprocessed=False,
    preprocessed_root="generated_files/preprocessed_dataset",
):
    name = name.lower()

    if use_preprocessed:
        return PreprocessedDataset(os.path.join(preprocessed_root, name, split))

    if name == "consep":
        backend = ConSepParser(
            root=os.path.join(root, "consep"),
            split=split
        )

    elif name == "monuseg":
        backend = MoNuSegParser(
            root=os.path.join(root, "monuseg")
        )

    else:
        raise ValueError(f"Unknown dataset: {name}")

    transform = None

    if use_augmentation:
        transform = lambda image, mask: augment(
            image,
            mask,
            flip_probability=augmentation_flip_probability,
        )

    dataset = Dataset(backend)

    if use_tiling:
        return TiledDataset(dataset, tile_size=tile_size, stride=tile_stride, transform=transform)

    return Dataset(backend, transform=transform)
