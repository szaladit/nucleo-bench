"""Algorithm behavior and parity across preprocessing, eval and prediction."""

import csv
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
from PIL import Image
import torch

from pipeline.image_processing.settings import (
    DEFAULTS, apply_classical_processing_defaults, preprocessing_settings,
)
from pipeline.contracts import PredictionRecord
from pipeline.evaluation.main import EvaluationService
from pipeline.inference.image import predict_image
from pipeline.image_processing.scalar import (
    clean_binary_mask, probability_to_instances, threshold_probability_map,
    fixed_threshold, otsu_threshold, erosion, dilation, opening, closing,
    connected_components, distance_transform, remove_small_objects,
)
from pipeline.postprocessing.postprocessor import get_postprocessor, postprocess_prediction
from pipeline.image_processing.rgb import (
    apply_image_processing, clahe, median_filter,
)
from pipeline.preprocessing.main import PreprocessingService, ImageProcessedDataset
from pipeline.tuning.parameter_search import select_best_threshold
from utils.dataset_manifest import (
    build_preprocess_fingerprint, validate_preprocessed_split_policy,
)


class ImageDataset:
    has_instance_masks = True

    def __init__(self):
        rng = np.random.default_rng(42)
        self.image = rng.integers(60, 170, (32, 32, 3), dtype=np.uint8)
        self.mask = np.ones((32, 32), dtype=np.uint8)
        self.instances = np.ones((32, 32), dtype=np.uint16)
        self.instances[:, 16:] = 2

    def __len__(self):
        return 1

    def __getitem__(self, index):
        return self.image.copy(), self.mask.copy()

    def load_instance_mask(self, index):
        return self.instances.copy()

    def load_type_mask(self, index):
        return self.instances.astype(np.uint8)

    def get_sample_id(self, index):
        return "image-0"

    def get_group_id(self, index):
        return "patient-0"

    def get_stratum(self, index):
        return "tissue-0"

    def get_source_files(self):
        return []


class PixelModel(torch.nn.Module):
    def forward(self, images):
        return (images[:, :1] - 0.5) * 10


class Monitor:
    def __init__(self, *args, **kwargs):
        pass

    def start(self):
        pass

    def sample(self, *args):
        pass

    def stop(self, *args):
        pass


class ClassicalProcessingTests(unittest.TestCase):
    def test_median_removes_isolated_impulse_without_altering_input_or_geometry(self):
        image = np.full((15, 15, 3), 80, dtype=np.uint8)
        image[7, 7] = 255
        original = image.copy()
        filtered = median_filter(image)
        self.assertEqual(filtered.dtype, np.uint8)
        self.assertEqual(filtered.shape, image.shape)
        np.testing.assert_array_equal(filtered, np.full_like(image, 80))
        np.testing.assert_array_equal(image, original)

    def test_clahe_increases_luminance_contrast_and_keeps_rgb_geometry(self):
        gray = np.tile(np.arange(64, 128, dtype=np.uint8), (64, 1))
        image = np.repeat(gray[:, :, None], 3, axis=2)
        filtered = clahe(image, grid_size=1)
        self.assertEqual(filtered.shape, image.shape)
        self.assertEqual(filtered.dtype, np.uint8)
        self.assertGreater(int(np.ptp(filtered[:, :, 0])), int(np.ptp(gray)))
        np.testing.assert_array_equal(image[:, :, 0], gray)

    def test_filtered_dataset_preserves_all_targets_and_identifiers(self):
        source = ImageDataset()
        filtered = ImageProcessedDataset(source, {"preprocessing_filter": "median"})
        self.assertTrue(filtered.has_instance_masks)
        self.assertEqual(filtered.get_sample_id(0), source.get_sample_id(0))
        self.assertEqual(filtered.get_group_id(0), source.get_group_id(0))
        self.assertEqual(filtered.get_stratum(0), source.get_stratum(0))
        np.testing.assert_array_equal(filtered[0][1], source.mask)
        np.testing.assert_array_equal(filtered.load_instance_mask(0), source.instances)
        np.testing.assert_array_equal(filtered.load_type_mask(0), source.instances)

    def test_preprocessing_filters_full_images_before_tiles_for_every_role(self):
        source = ImageDataset()
        config = {
            "train_dataset": "tiny", "eval_dataset": "tiny", "use_tiling": True,
            "tile_size": 16, "tile_stride": 16, "use_augmentation": False,
            "preprocessing_filter": "clahe", "clahe_grid_size": 2,
        }
        expected = apply_image_processing(source.image, config)[:16, :16]
        prepared = ImageDataset()
        prepared.image = apply_image_processing(source.image, config)
        with tempfile.TemporaryDirectory() as directory, patch(
            "pipeline.preprocessing.main.PREPROCESSED_ROOT", directory,
        ), patch("pipeline.preprocessing.main.prepare_filtered_source", return_value=str(Path(directory) / "filtered_dataset/raw_datasets")), \
                patch("pipeline.preprocessing.main.load_raw_dataset", return_value=prepared) as loader:
            service = PreprocessingService(config, {}, lambda *args: None)
            try:
                service.run()
            finally:
                service.close()
            self.assertTrue(all(call.args[1] == str(Path(directory) / "filtered_dataset/raw_datasets") for call in loader.call_args_list))
            for role in ("train", "eval", "test"):
                root = Path(directory) / "tiny" / role
                filename = "sample_000000_original.png"
                with Image.open(root / "images" / filename) as im:
                    np.testing.assert_array_equal(np.array(im), expected)
                with Image.open(root / "instance_masks" / filename) as im:
                    np.testing.assert_array_equal(np.array(im), source.instances[:16, :16])
                with Image.open(root / "type_masks" / filename) as im:
                    np.testing.assert_array_equal(np.array(im), source.instances[:16, :16])
                validate_preprocessed_split_policy(directory, "tiny", role, config)
                with self.assertRaisesRegex(FileNotFoundError, "image_filter"):
                    validate_preprocessed_split_policy(
                        directory, "tiny", role, dict(config, preprocessing_filter="none"),
                    )

    def test_prediction_matches_full_image_filter_then_normalization_with_or_without_tiles(self):
        source = ImageDataset()
        for method in ("clahe", "median"):
            config = {
                "model": "unet", "preprocessing_filter": method, "clahe_grid_size": 2,
                "tile_size": 16, "tile_stride": 16, "eval_batch_size": 2,
            }
            filtered = apply_image_processing(source.image, config).astype(np.float32) / 255
            expected = 1 / (1 + np.exp(-(filtered[:, :, 0] - 0.5) * 10))
            for tiled in (False, True):
                with self.subTest(method=method, tiled=tiled):
                    decoded = predict_image(PixelModel(), source.image, torch.device("cpu"), config, tiled)
                    np.testing.assert_allclose(decoded.probability_map, expected, rtol=1e-6)

    def test_filter_fingerprint_uses_active_parameters_and_preserves_legacy_none(self):
        config = {"use_tiling": False}
        source = {
            "source_file_count": 0, "source_metadata_hash": "source",
            "selected_sample_count": 1, "selected_sample_ids_hash": "ids",
        }

        def fingerprint(cfg):
            return build_preprocess_fingerprint(cfg, "tiny", "train", "train", ["original"], source)

        plain = fingerprint(config)
        self.assertNotIn("image_filter", plain)
        self.assertEqual(plain, fingerprint(dict(config, preprocessing_filter="none")))
        clahe = dict(config, preprocessing_filter="clahe")
        self.assertNotEqual(plain, fingerprint(clahe))
        self.assertNotEqual(fingerprint(clahe), fingerprint(dict(clahe, clahe_clip_limit=3.0)))
        self.assertEqual(fingerprint(clahe), fingerprint(dict(clahe, median_kernel_size=7)))

    def test_otsu_separates_two_modes_independently_of_fixed_threshold(self):
        probability = np.full((20, 20), 0.15, dtype=np.float32)
        probability[:, 10:] = 0.8
        target = np.zeros_like(probability, dtype=np.uint8)
        target[:, 10:] = 1
        for ignored_threshold in (0.01, 0.99):
            mask, selected = threshold_probability_map(probability, ignored_threshold, "otsu")
            np.testing.assert_array_equal(mask, target)
            self.assertLess(selected, 0.8)
            self.assertGreaterEqual(selected, 0)
        for value in (0.0, 1.0):
            mask, _ = threshold_probability_map(np.full((3, 3), value), 0.5, "otsu")
            np.testing.assert_array_equal(mask, np.full((3, 3), int(value), dtype=np.uint8))

    def test_opening_removes_isolated_noise_and_closing_fills_a_small_hole(self):
        mask = np.zeros((25, 25), dtype=np.uint8)
        mask[6:19, 6:19] = 1
        mask[1, 1] = 1
        mask[12, 12] = 0
        original = mask.copy()
        cleaned = clean_binary_mask(mask, {"morphology_opening_size": 3, "morphology_closing_size": 3})
        self.assertEqual(cleaned[1, 1], 0)
        self.assertEqual(cleaned[12, 12], 1)
        self.assertEqual(cleaned[10, 10], 1)
        np.testing.assert_array_equal(mask, original)

    def test_named_morphological_algorithms_operate_independently(self):
        mask = np.zeros((15, 15), dtype=np.uint8)
        mask[4:11, 4:11] = 1
        self.assertLess(int(erosion(mask).sum()), int(mask.sum()))
        self.assertGreater(int(dilation(mask).sum()), int(mask.sum()))
        noisy = mask.copy()
        noisy[1, 1] = 1
        self.assertEqual(opening(noisy)[1, 1], 0)
        ring = mask.copy()
        ring[7, 7] = 0
        self.assertEqual(closing(ring)[7, 7], 1)
        distances = distance_transform(mask)
        self.assertEqual(float(distances[0, 0]), 0)
        self.assertGreater(float(distances[7, 7]), float(distances[4, 4]))
        labels = connected_components(noisy)
        self.assertEqual(int(labels.max()), 2)
        filtered = remove_small_objects(labels, min_area=2)
        self.assertEqual(int(filtered.max()), 1)
        self.assertEqual(int(filtered[1, 1]), 0)
        fixed, threshold = fixed_threshold(mask.astype(np.float32), 0.5)
        automatic, _ = otsu_threshold(mask.astype(np.float32))
        np.testing.assert_array_equal(fixed, mask)
        np.testing.assert_array_equal(automatic, mask)
        self.assertEqual(threshold, 0.5)

    def test_package_exports_keep_legacy_aliases_and_expose_named_algorithms(self):
        import pipeline.postprocessing as api

        self.assertIs(api.binary_mask_to_connected_components, connected_components)
        self.assertIs(api.binary_mask_to_watershed_instances, api.watershed)
        self.assertIs(api.binary_mask_and_distance_map_to_watershed_instances, api.watershed_from_distance_map)
        self.assertIs(api.erosion, erosion)
        self.assertIs(api.otsu_threshold, otsu_threshold)

    def test_hole_filling_preserves_background_connected_to_the_image_border(self):
        mask = np.ones((15, 15), dtype=np.uint8)
        mask[4:7, 4:7] = 0
        mask[9:12, 9:] = 0
        cleaned = clean_binary_mask(mask, {"fill_holes": True})
        self.assertTrue(np.all(cleaned[4:7, 4:7]))
        self.assertFalse(np.any(cleaned[9:12, 9:]))
        np.testing.assert_array_equal(clean_binary_mask(np.zeros_like(mask), {"fill_holes": True}), 0)

    def test_cleanup_reaches_semantic_and_instance_masks_for_both_extractors(self):
        probability = np.zeros((40, 40), dtype=np.float32)
        probability[5:16, 5:16] = 0.9
        probability[24:35, 24:35] = 0.9
        probability[10, 10] = 0
        probability[1, 1] = 0.9
        record = PredictionRecord(index=0, probability_map=probability)
        config = {"morphology_opening_size": 3, "fill_holes": True, "instance_min_size": 0}
        for name in ("connected_components", "watershed"):
            with self.subTest(processor=name):
                processed = postprocess_prediction(record, 0.5, name, config)
                semantic_only = postprocess_prediction(record, 0.5, name, config, include_instances=False)
                self.assertEqual(processed.semantic_mask[1, 1], 0)
                self.assertEqual(processed.semantic_mask[10, 10], 1)
                self.assertEqual(int(processed.instance_mask.max()), 2)
                self.assertEqual(processed.instance_mask[1, 1], 0)
                self.assertGreater(processed.instance_mask[10, 10], 0)
                np.testing.assert_array_equal(processed.semantic_mask, semantic_only.semantic_mask)

    def test_disabled_settings_retain_historical_outputs(self):
        probability = np.random.default_rng(3).random((20, 20)).astype(np.float32)
        record = PredictionRecord(index=0, probability_map=probability)
        for name in ("connected_components", "watershed"):
            config = {"instance_min_size": 2}
            processed = postprocess_prediction(record, 0.5, name, config)
            legacy = probability_to_instances(probability, 0.5, method=name, min_area=2)
            np.testing.assert_array_equal(processed.semantic_mask, probability > 0.5)
            np.testing.assert_array_equal(processed.instance_mask, legacy)

    def test_eval_and_test_use_otsu_without_global_threshold_search(self):
        source = ImageDataset()
        source.image[:] = 0
        source.image[8:24, 8:24] = 255
        source.mask = (source.image[:, :, 0] > 0).astype(np.uint8)
        source.instances = source.mask.astype(np.uint16)
        config = {
            "model": "unet", "postprocessing": "connected_components", "threshold_method": "otsu",
            "eval_batch_size": 1, "resource_sample_interval": 1,
            "instance_min_size": 0, "save_eval_visuals": False,
        }
        for role in ("eval", "test"):
            with self.subTest(role=role), tempfile.TemporaryDirectory() as directory, patch(
                "pipeline.evaluation.main.select_best_threshold", side_effect=AssertionError("Unexpected search"),
            ):
                paths = {
                    f"{role}_metrics": str(Path(directory) / "metrics.csv"),
                    f"{role}_resource_usage": str(Path(directory) / "resources.csv"),
                    "threshold_search": str(Path(directory) / "threshold.csv"),
                }
                result = EvaluationService(Monitor).run(
                    PixelModel(), source, torch.device("cpu"), paths, config,
                    prediction_threshold=0.5 if role == "test" else None, output_role=role,
                )
                self.assertEqual(result.threshold_selection_metric, "otsu_per_image")
                self.assertGreater(result.metrics["dice_mean"], 0.999)
                self.assertGreater(result.metrics["pq_mean"], 0.999)
                self.assertEqual(result.threshold_search_rows, [])
                self.assertFalse(Path(paths["threshold_search"]).exists())
                with Path(paths[f"{role}_metrics"]).open(newline="") as handle:
                    rows = list(csv.DictReader(handle))
                self.assertIn("effective_threshold", rows[0])
                self.assertLess(float(rows[0]["effective_threshold"]), 0.1)
        self.assertEqual(
            select_best_threshold([], [], "dice", get_postprocessor("connected_components"), config),
            (0.5, {}),
        )

    def test_native_stardist_ignores_generic_cleanup_settings(self):
        probability = np.zeros((32, 32), dtype=np.float32)
        probability[16, 16] = 0.99
        record = PredictionRecord(
            index=0, probability_map=probability,
            star_distances=np.full((32, 32, 16), 5, dtype=np.float32),
        )
        baseline = postprocess_prediction(record, 0.5, "stardist", {})
        alternative = postprocess_prediction(record, 0.5, "stardist", {
            "threshold_method": "otsu", "morphology_opening_size": 31, "fill_holes": True,
        })
        self.assertEqual(int(baseline.instance_mask.max()), 1)
        np.testing.assert_array_equal(baseline.instance_mask, alternative.instance_mask)
        np.testing.assert_array_equal(baseline.semantic_mask, alternative.semantic_mask)

    def test_invalid_settings_fail_before_processing(self):
        invalid = [
            {"preprocessing_filter": "unknown"},
            {"preprocessing_filter": "median", "median_kernel_size": 2},
            {"preprocessing_filter": "clahe", "clahe_clip_limit": float("nan")},
            {"preprocessing_filter": "clahe", "clahe_grid_size": 0},
            {"threshold_method": "unknown"}, {"morphology_opening_size": 2},
            {"morphology_closing_size": -1}, {"fill_holes": "false"},
        ]
        for config in invalid:
            with self.subTest(config=config), self.assertRaises(ValueError):
                apply_classical_processing_defaults(config)
        for data in (np.array([[np.nan]]), np.array([[-0.1]]), np.array([[1.1]])):
            with self.assertRaises(ValueError):
                threshold_probability_map(data, 0.5, "otsu")

    def test_saved_run_loaders_do_not_inherit_new_filters_from_current_user_config(self):
        from usecases import predict, test as final_test
        from tools import reevaluate_run

        current = dict(DEFAULTS, preprocessing_filter="clahe", threshold_method="otsu", fill_holes=True)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "config.json").write_text(json.dumps({"model": "unet"}), encoding="utf-8")
            (root / "summary.json").write_text(json.dumps({"eval_prediction_threshold": 0.4}), encoding="utf-8")
            (root / "checkpoint.pth").write_bytes(b"not read by config loaders")
            with patch.object(predict, "CONFIG", current):
                configs = [predict.load_run_config(root)]
            with patch.object(reevaluate_run, "CONFIG", current):
                configs.append(reevaluate_run.load_run_config(root))
            with patch.object(final_test, "CONFIG", current):
                configs.append(final_test.load_source_run(str(root))[2])
            for config in configs:
                self.assertEqual({key: config[key] for key in DEFAULTS}, DEFAULTS)


if __name__ == "__main__":
    unittest.main()
