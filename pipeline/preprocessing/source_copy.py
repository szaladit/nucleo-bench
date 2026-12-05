"""Materialize filtered native sources before the ordinary dataset loader splits them."""

import time
from pathlib import Path
import shutil

import numpy as np
from PIL import Image

from datasets.dataset_loader import DATASET_NAMES, load_native_datasets
from pipeline.image_processing.rgb import apply_image_processing
from pipeline.image_processing.settings import preprocessing_settings
from utils.progress import format_elapsed, print_progress


def _image_sources(backend):
    """Describe the image containers used by the existing native parsers."""
    if hasattr(backend, "image_path"):
        return [(Path(backend.image_path).absolute(), backend, None)]
    if hasattr(backend, "samples"):
        return [(Path(sample[0]).absolute(), backend, index)
                for index, sample in enumerate(backend.samples)]
    return [(Path(backend.image_dir, name).absolute(), backend, index)
            for index, name in enumerate(backend.images)]


def prepare_filtered_source(config, source_root, output_root, dataset_names):
    """Copy native annotations verbatim and filter each full RGB image once.

    The resulting root is accepted by load_raw_dataset without changing its
    split rules, sample IDs, grouping or target parsing. PanNuke retains its
    native NPY containers and is written one image at a time. JPEG inputs are
    saved as PNG with the same stem, supported by the NuInsSeg parser, to avoid
    introducing compression changes after the previewed filter.
    """
    source_root = Path(source_root).absolute()
    output_root = Path(output_root).absolute()
    settings = preprocessing_settings(config)
    filtering = settings["method"] != "none" and (settings["method"] != "chain" or bool(settings["steps"]))
    original, destination = source_root.resolve(), output_root.resolve()
    if original == destination or original in destination.parents or destination in original.parents:
        raise ValueError("The filtered source must be separate from the original dataset tree.")
    names = dict.fromkeys(name.lower() for selected in dataset_names
                         for name in (DATASET_NAMES if selected.lower() == "all_dataset" else (selected,)))
    images, source_files = {}, set()
    # This only inventories native partitions: no split or target parsing yet.
    for name in names:
        for dataset in load_native_datasets(name, str(source_root)).values():
            source_files.update(Path(path).absolute() for path in dataset.get_source_files())
            for path, backend, index in _image_sources(dataset.backend):
                images.setdefault(path, (backend, index))

    def copied_path(source):
        relative = source.relative_to(source_root)
        path = output_root / relative
        if not path.resolve().is_relative_to(destination):
            raise ValueError("Invalid filtered source path.")
        path.parent.mkdir(parents=True, exist_ok=True)
        return path

    output_root.mkdir(parents=True, exist_ok=True)
    annotations = sorted(source_files - images.keys())
    start = time.perf_counter()
    for position, source in enumerate(annotations, 1):
        shutil.copy2(source, copied_path(source))
        print_progress(position, len(annotations), prefix="Copying dataset annotations",
                       suffix=f"Elapsed Time: {format_elapsed(time.perf_counter() - start)}")

    total = sum(len(backend) if index is None else 1 for backend, index in images.values())
    completed = 0
    start = time.perf_counter()
    print_progress(0, total, prefix="Image preprocessing", suffix="Elapsed Time: 0.0s")
    for source, (backend, index) in images.items():
        target = copied_path(source)
        if not filtering:
            shutil.copy2(source, target)
            completed += len(backend) if index is None else 1
            print_progress(completed, total, prefix="Image preprocessing",
                           suffix=f"Elapsed Time: {format_elapsed(time.perf_counter() - start)}")
        elif index is None:
            # Keep the native array shape/dtype without loading the complete
            # image or mask collection into RAM.
            output = np.lib.format.open_memmap(target, mode="w+", dtype=backend.images.dtype,
                                               shape=backend.images.shape)
            try:
                for item in range(len(backend)):
                    output[item] = apply_image_processing(backend.load_image(item), config)
                    completed += 1
                    print_progress(completed, total, prefix="Image preprocessing",
                                   suffix=f"Elapsed Time: {format_elapsed(time.perf_counter() - start)}")
                output.flush()
            finally:
                del output
        else:
            image = apply_image_processing(backend.load_image(index), config)
            if target.suffix.lower() in {".jpg", ".jpeg"}:
                target = target.with_suffix(".png")
            Image.fromarray(image).save(target)
            completed += 1
            print_progress(completed, total, prefix="Image preprocessing",
                           suffix=f"Elapsed Time: {format_elapsed(time.perf_counter() - start)}")
    return str(output_root)
