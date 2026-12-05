"""Native source copies preserve split/target contracts and filter before splitting."""

import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
from PIL import Image
from scipy.io import savemat

from config.sys_config import GENERATED_SPLIT_RATIOS, GENERATED_SPLIT_SEED
from datasets.dataset_loader import DATASET_NAMES, load_native_datasets, load_raw_dataset
from datasets.dataset_splitter import split_dataset_indices
from pipeline.image_processing.rgb import apply_image_processing
from pipeline.preprocessing.augmentation import apply_spatial_variant
from pipeline.preprocessing.main import PreprocessingService, load_pipeline_dataset
from pipeline.preprocessing.source_copy import prepare_filtered_source
from pipeline.preprocessing.tiling import TiledDataset


def write_image(path, value=80, size=16):
    path.parent.mkdir(parents=True, exist_ok=True)
    y, x = np.indices((size, size))
    image = np.stack(((x + value) % 256, (y + value) % 256, (x + y + value) % 256), -1).astype(np.uint8)
    Image.fromarray(image).save(path)


def write_mat(path, size=16):
    path.parent.mkdir(parents=True, exist_ok=True)
    mask = np.ones((size, size), np.uint16)
    mask[:, size // 2:] = 2
    savemat(path, {"inst_map": mask})


def native_fixtures(root):
    for folder, roles in (("ConSep", ("Train", "Test")), ("cpm17", ("train", "test"))):
        for role in roles:
            for index in range(2 if role.lower() == "train" else 1):
                write_image(root / folder / role / "Images" / f"sample_{index}.png", 30 + index)
                write_mat(root / folder / role / "Labels" / f"sample_{index}.mat")
    xml = '<Annotations><Region><Vertices><Vertex X="1" Y="1"/><Vertex X="10" Y="1"/><Vertex X="10" Y="10"/><Vertex X="1" Y="10"/></Vertices></Region></Annotations>'
    for image, annotation, size in (
        (root / "MoNuSeg/TissueImages/sample.tif", root / "MoNuSeg/Annotations/sample.xml", 1000),
        (root / "MoNuSAC/patient/sample.tif", root / "MoNuSAC/patient/sample.xml", 16),
    ):
        write_image(image, size=size)
        annotation.parent.mkdir(parents=True, exist_ok=True)
        annotation.write_text(xml, encoding="utf-8")
    for index in (1, 2):
        write_image(root / "Lizard" / f"lizard_images{index}" / f"sample_{index}.png")
        write_mat(root / "Lizard/lizard_labels/Labels" / f"sample_{index}.mat")
    for index in range(7):
        suffix = ".jpg" if index == 0 else ".png"
        write_image(root / "NuInsSeg/tissue/tissue images" / f"sample_{index}{suffix}", 60 + index)
        mask_path = root / "NuInsSeg/tissue/label masks" / f"sample_{index}.tif"
        mask_path.parent.mkdir(parents=True, exist_ok=True)
        mask = np.ones((16, 16), np.uint16)
        mask[:, 8:] = 2
        Image.fromarray(mask).save(mask_path)
    for directory, fold in (("Training", "fold1"), ("Validation", "fold2"), ("Testing", "fold3")):
        images = root / "PanNuke" / directory / "images" / fold
        masks = root / "PanNuke" / directory / "masks" / fold
        images.mkdir(parents=True)
        masks.mkdir(parents=True)
        np.save(images / "images.npy", np.full((1, 256, 256, 3), 75, np.float64))
        np.save(images / "types.npy", np.array(["Breast"]))
        labels = np.zeros((1, 256, 256, 6), np.uint16)
        labels[0, :, :, 0] = 1
        labels[0, :, 128:, 0] = 2
        np.save(masks / "masks.npy", labels)


def file_hashes(root):
    return {path.relative_to(root): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in root.rglob("*") if path.is_file()}


class FilteredDatasetSourceTests(unittest.TestCase):
    def test_all_native_formats_keep_ids_splits_and_annotations_with_and_without_filters(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            original = root / "original"
            native_fixtures(original)
            hashes = file_hashes(original)
            for enabled in (False, True):
                with self.subTest(enabled=enabled):
                    config = dict(image_preprocessing_enabled=enabled,
                                  image_preprocessing_steps=[dict(algorithm="negate", amount=100, parameters={})])
                    destination = root / str(enabled)
                    with patch("pipeline.preprocessing.source_copy.apply_image_processing", wraps=apply_image_processing) as filtering:
                        prepare_filtered_source(config, original, destination, ("all_dataset", "consep"))
                        expected_calls = sum(len(part) for name in DATASET_NAMES
                                             for part in load_native_datasets(name, str(original)).values()) if enabled else 0
                        self.assertEqual(filtering.call_count, expected_calls)
                    if not enabled:
                        self.assertEqual(file_hashes(destination), hashes)
                    for name in DATASET_NAMES:
                        source_parts = load_native_datasets(name, str(original))
                        copied_parts = load_native_datasets(name, str(destination))
                        self.assertEqual(source_parts.keys(), copied_parts.keys())
                        for partition, source in source_parts.items():
                            copied = copied_parts[partition]
                            self.assertEqual(len(source), len(copied))
                            for index in range(len(source)):
                                self.assertEqual(source.get_sample_id(index), copied.get_sample_id(index))
                                self.assertEqual(source.get_group_id(index), copied.get_group_id(index))
                                self.assertEqual(source.get_stratum(index), copied.get_stratum(index))
                                expected = apply_image_processing(source[index][0], config)
                                np.testing.assert_array_equal(copied[index][0], expected)
                                np.testing.assert_array_equal(copied[index][1], source[index][1])
                                np.testing.assert_array_equal(copied.load_instance_mask(index), source.load_instance_mask(index))
                                np.testing.assert_array_equal(copied.load_type_mask(index), source.load_type_mask(index))
                            backend = source.backend
                            image_files = ({Path(backend.image_path)} if hasattr(backend, "image_path") else
                                           {Path(pair[0]) for pair in backend.samples} if hasattr(backend, "samples") else
                                           {Path(backend.image_dir) / filename for filename in backend.images})
                            for path in source.get_source_files():
                                path = Path(path)
                                if path not in image_files:
                                    self.assertEqual((destination / path.relative_to(original)).read_bytes(), path.read_bytes())
                        for strategy in ("official", "generated"):
                            for role in ("train", "eval", "test"):
                                before = load_raw_dataset(name, str(original), role=role, split_strategy=strategy)
                                after = load_raw_dataset(name, str(destination), role=role, split_strategy=strategy)
                                self.assertEqual([before.get_sample_id(i) for i in range(len(before))],
                                                 [after.get_sample_id(i) for i in range(len(after))])
                    self.assertEqual(file_hashes(original), hashes)

    def test_filtering_finishes_before_split_and_is_not_repeated_by_tiling_or_diagnostics(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            original, cache = root / "original", root / "cache"
            native_fixtures(original)
            for strategy in ("official", "generated"):
                with self.subTest(strategy=strategy):
                    events = []
                    config = dict(train_dataset="nuinsseg", eval_dataset="nuinsseg", split_strategy=strategy,
                                  use_tiling=True, tile_size=8, tile_stride=8, use_augmentation=True,
                                  offline_augmentation_variants=["original", "rot90"],
                                  image_preprocessing_enabled=True,
                                  image_preprocessing_steps=[dict(algorithm="gamma", amount=70, parameters=dict(gamma=0.65))],
                                  preprocessing_save_histogram=True, preprocessing_save_feature_points=True)

                    def transform(image, config):
                        events.append("filter")
                        return apply_image_processing(image, config)

                    def split(*args, **kwargs):
                        events.append("split")
                        return split_dataset_indices(*args, **kwargs)

                    with patch("pipeline.preprocessing.main.DATASET_ROOT", str(original)), \
                            patch("pipeline.preprocessing.main.PREPROCESSED_ROOT", str(cache)), \
                            patch("pipeline.preprocessing.source_copy.apply_image_processing", side_effect=transform) as filtering, \
                            patch("datasets.dataset_splitter.split_dataset_indices", side_effect=split):
                        service = PreprocessingService(config, {}, lambda *args: None)
                        try:
                            service.run()
                            self.assertEqual(events[:7], ["filter"] * 7)
                            self.assertTrue(all(event == "split" for event in events[7:]))
                            self.assertGreater(len(events), 7)
                            self.assertEqual(filtering.call_count, 7)
                            for role in ("train", "eval", "test"):
                                expected = load_raw_dataset("nuinsseg", str(original), role=role, split_strategy=strategy)
                                # Independent reference: transform full images once, then use
                                # the existing tile and spatial augmentation implementations.
                                class ReferenceImages:
                                    def __len__(self):
                                        return len(expected)
                                    def __getitem__(self, index):
                                        image, mask = expected[index]
                                        return apply_image_processing(image, config), mask
                                tiles = TiledDataset(ReferenceImages(), tile_size=8, stride=8)
                                variants = config["offline_augmentation_variants"] if role == "train" else ["original"]
                                loaded = load_pipeline_dataset("nuinsseg", role, config)
                                self.assertEqual(len(loaded), len(tiles) * len(variants))
                                for index in range(len(tiles)):
                                    image, mask = tiles[index]
                                    for variant_index, variant in enumerate(variants):
                                        item = index * len(variants) + variant_index
                                        np.testing.assert_array_equal(loaded[item][0], apply_spatial_variant(image, variant))
                                        np.testing.assert_array_equal(loaded[item][1], apply_spatial_variant(mask, variant))
                            self.assertEqual(filtering.call_count, 7)
                        finally:
                            service.close()


if __name__ == "__main__":
    unittest.main()
