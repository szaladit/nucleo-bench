"""RGB/scalar algorithm contracts and integration of the C# coursework port."""

import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
from PIL import Image

from pipeline.image_processing.settings import (
    DEFAULTS, PREPROCESSING_FILTERS, apply_classical_processing_defaults,
    preprocessing_settings, processing_settings, processing_config_fields,
)
from pipeline.image_processing import rgb as pre
from pipeline.image_processing import scalar as post
from pipeline.postprocessing.postprocessor import postprocess_prediction
from pipeline.contracts import PredictionRecord
from pipeline.preprocessing.main import PreprocessingService, ImageProcessedDataset
from utils.dataset_manifest import build_preprocess_fingerprint


class ImageProcessingAlgorithmTests(unittest.TestCase):
    def setUp(self):
        self.image = np.random.default_rng(42).integers(0, 256, (21, 25, 3), dtype=np.uint8)
        self.scalar = np.random.default_rng(42).random((21, 25)).astype(np.float32)

    def test_both_modules_expose_the_same_coursework_algorithms(self):
        names = ("negate", "gamma", "logarithmic", "grayscale", "histogram", "histogram_equalization",
                 "averaging_filter", "gaussian_filter", "sobel", "laplacian", "feature_points",
                 "clahe", "median_filter", "erosion", "dilation", "opening", "closing")
        for name in names:
            self.assertTrue(callable(getattr(pre, name)), name)
            self.assertTrue(callable(getattr(post, name)), name)

    def test_every_selectable_algorithm_preserves_geometry_and_input_values(self):
        original_rgb, original_scalar = self.image.copy(), self.scalar.copy()
        for method in PREPROCESSING_FILTERS:
            with self.subTest(method=method):
                config = {"preprocessing_filter": method, "postprocessing_filter": method}
                rgb = pre.apply_image_processing(self.image, config)
                scalar = post.apply_image_processing(self.scalar, config)
                self.assertEqual(rgb.shape, self.image.shape)
                self.assertEqual(rgb.dtype, np.uint8)
                self.assertEqual(scalar.shape, self.scalar.shape)
                self.assertEqual(scalar.dtype, np.float32)
                self.assertTrue(np.isfinite(scalar).all())
                self.assertGreaterEqual(float(scalar.min()), 0)
                self.assertLessEqual(float(scalar.max()), 1)
                np.testing.assert_array_equal(self.image, original_rgb)
                np.testing.assert_array_equal(self.scalar, original_scalar)

    def test_point_transforms_follow_the_original_gamma_convention(self):
        image = np.array([[[0, 128, 255]]], dtype=np.uint8)
        np.testing.assert_array_equal(pre.negate(image), [[[255, 127, 0]]])
        np.testing.assert_array_equal(pre.gamma(image, 2), [[[0, 64, 255]]])
        np.testing.assert_allclose(post.gamma(np.array([[0, 0.5, 1]], np.float32), 2), [[0, 0.25, 1]])
        np.testing.assert_allclose(post.negate(np.array([[0, 0.25, 1]], np.float32)), [[1, 0.75, 0]])
        logarithmic = pre.logarithmic(image)
        self.assertEqual(int(logarithmic[0, 0, 0]), 0)
        self.assertEqual(int(logarithmic[0, 0, 2]), 255)
        self.assertGreater(int(logarithmic[0, 0, 1]), 128)

    def test_grayscale_uses_30_59_11_weights_and_keeps_three_channels(self):
        primary_colors = np.array([[[255, 0, 0], [0, 255, 0], [0, 0, 255]]], np.uint8)
        expected = np.repeat(np.array([[76, 150, 28]], np.uint8)[:, :, None], 3, axis=2)
        np.testing.assert_array_equal(pre.grayscale(primary_colors), expected)
        scalar = post.grayscale(self.scalar)
        np.testing.assert_array_equal(scalar, self.scalar)
        self.assertFalse(np.shares_memory(scalar, self.scalar))

    def test_histograms_count_pixels_and_constant_equalization_matches_csharp(self):
        rgb = np.full((5, 7, 3), 64, np.uint8)
        scalar = np.full((5, 7), 64 / 255, np.float32)
        for module, image in ((pre, rgb), (post, scalar)):
            counts = module.histogram(image)
            self.assertEqual(counts.shape, (256,))
            self.assertEqual(int(counts.sum()), 35)
            self.assertEqual(int(counts[64]), 35)
            np.testing.assert_array_equal(module.histogram_equalization(image), 0)

    def test_average_and_gaussian_spread_an_impulse_without_quantizing_scalar_maps(self):
        scalar = np.zeros((9, 9), np.float32)
        scalar[4, 4] = 1
        rgb = np.repeat((scalar * 255).astype(np.uint8)[:, :, None], 3, axis=2)
        averaged = pre.averaging_filter(rgb)
        self.assertEqual(int(averaged[4, 4, 0]), 28)
        self.assertEqual(int(np.count_nonzero(averaged[:, :, 0])), 9)
        gaussian = post.gaussian_filter(scalar)
        self.assertGreater(float(gaussian[4, 4]), float(gaussian[3, 3]))
        self.assertAlmostEqual(float(gaussian.sum()), 1.0, places=6)
        self.assertAlmostEqual(float(post.averaging_filter(scalar).sum()), 1.0, places=6)
        # A non-display-grid value survives a median filter unchanged.
        np.testing.assert_array_equal(post.median_filter(np.full((9, 9), 0.123456, np.float32), 7), np.float32(0.123456))
        self.assertTrue(np.isfinite(post.gaussian_filter(scalar, sigma=1e-300)).all())

    def test_edge_detectors_have_zero_response_on_constant_regions(self):
        for module, image in ((pre, np.full_like(self.image, 80)), (post, np.full_like(self.scalar, 0.3))):
            np.testing.assert_array_equal(module.sobel(image), 0)
            np.testing.assert_array_equal(module.laplacian(image), 0)
        ramp = np.tile(np.linspace(0, 1, 9, dtype=np.float32), (9, 1))
        self.assertTrue(np.all(post.sobel(ramp)[2:-2, 2:-2] > 0))
        np.testing.assert_allclose(post.laplacian(ramp)[2:-2, 2:-2], 0, atol=1e-7)

    def test_feature_points_are_coordinates_of_gradient_maxima_not_painted_inputs(self):
        scalar = np.zeros((7, 7), np.float32)
        scalar[3, 3] = 1
        rgb = np.repeat((scalar * 255).astype(np.uint8)[:, :, None], 3, axis=2)
        expected = np.array([[3, 2], [2, 3], [4, 3], [3, 4]], np.int32)
        for module, image in ((pre, rgb), (post, scalar)):
            original = image.copy()
            np.testing.assert_array_equal(module.feature_points(image), expected)
            np.testing.assert_array_equal(image, original)
            self.assertEqual(module.feature_points(np.zeros_like(image)).shape, (0, 2))

    def test_all_rgb_algorithms_leave_reference_semantic_instance_and_type_masks_unchanged(self):
        from test_classical_processing import ImageDataset

        source = ImageDataset()
        for method in PREPROCESSING_FILTERS:
            with self.subTest(method=method):
                dataset = ImageProcessedDataset(source, {"preprocessing_filter": method})
                np.testing.assert_array_equal(dataset[0][1], source.mask)
                np.testing.assert_array_equal(dataset.load_instance_mask(0), source.instances)
                np.testing.assert_array_equal(dataset.load_type_mask(0), source.instances)

    def test_postprocessing_changes_only_predictions_including_native_reconstruction(self):
        probability = np.array([[0.2, 0.7], [0.7, 0.2]], np.float32)
        target = np.array([[0, 1], [1, 0]], np.uint8)
        expected_probability, expected_target = probability.copy(), target.copy()
        record = PredictionRecord(index=0, probability_map=probability, target_mask=target, instance_target=target.copy())
        output = postprocess_prediction(record, 0.5, "connected_components", {
            "postprocessing_filter": "gamma", "postprocessing_gamma": 2.0, "instance_min_size": 0,
        })
        np.testing.assert_array_equal(output.semantic_mask, 0)
        np.testing.assert_array_equal(record.probability_map, expected_probability)
        np.testing.assert_array_equal(record.target_mask, expected_target)
        np.testing.assert_array_equal(record.instance_target, expected_target)
        self.assertEqual(output.metadata["map_filter"], {"method": "gamma", "gamma": 2.0})
        probability = np.zeros((32, 32), np.float32)
        probability[16, 16] = 0.8
        record = PredictionRecord(index=0, probability_map=probability, star_distances=np.full((32, 32, 16), 5, np.float32))
        self.assertEqual(int(postprocess_prediction(record, 0.5, "stardist", {}).instance_mask.max()), 1)
        filtered = postprocess_prediction(record, 0.5, "stardist", {"postprocessing_filter": "gamma", "postprocessing_gamma": 4.0})
        self.assertEqual(int(filtered.instance_mask.max()), 0)

    def test_pre_and_post_parameters_are_independent_and_only_input_processing_changes_cache_identity(self):
        config = {"preprocessing_filter": "gamma", "gamma": 2.0, "postprocessing_filter": "gamma", "postprocessing_gamma": 0.5}
        self.assertEqual(preprocessing_settings(config)["gamma"], 2.0)
        self.assertEqual(processing_settings(config, "postprocessing")["gamma"], 0.5)
        source = dict(source_file_count=0, source_metadata_hash="x", selected_sample_count=1, selected_sample_ids_hash="y")
        def fingerprint(config):
            return build_preprocess_fingerprint(dict(config, use_tiling=False), "tiny", "train", "train", ["original"], source)
        self.assertEqual(fingerprint(config), fingerprint(dict(config, postprocessing_gamma=3.0)))
        self.assertEqual(fingerprint(config), fingerprint(dict(config, preprocessing_save_histogram=True)))
        self.assertNotEqual(fingerprint(config), fingerprint(dict(config, gamma=3.0)))
        self.assertIn("postprocessing_gamma", [f["key"] for f in processing_config_fields(config, "postprocessing")])

    def test_diagnostics_are_saved_separately_and_preserve_sources(self):
        with tempfile.TemporaryDirectory() as directory:
            for stage, module, image in (("preprocessing", pre, self.image), ("postprocessing", post, self.scalar)):
                original = image.copy()
                config = {f"{stage}_save_histogram": True, f"{stage}_save_feature_points": True}
                paths = module.save_processing_diagnostics(image, config, Path(directory) / f"{stage}.sample-1")
                self.assertEqual(set(paths), {"histogram", "feature_points", "arrays"})
                with np.load(paths["arrays"], allow_pickle=False) as arrays:
                    self.assertEqual(int(arrays["histogram_counts"].sum()), image.shape[0] * image.shape[1])
                    self.assertEqual(arrays["feature_points_xy"].shape[1], 2)
                for path in paths.values():
                    self.assertTrue(Path(path).is_file())
                np.testing.assert_array_equal(image, original)
                self.assertEqual(module.save_processing_diagnostics(image, {}, Path(directory) / "disabled"), {})

    def test_preprocessing_analysis_can_be_enabled_without_rebuilding_cached_images(self):
        from test_classical_processing import ImageDataset

        config = {"train_dataset": "tiny", "eval_dataset": "tiny", "use_tiling": False,
                  "use_augmentation": False, "preprocessing_filter": "gamma", "gamma": 2.0}
        with tempfile.TemporaryDirectory() as directory, patch("pipeline.preprocessing.main.PREPROCESSED_ROOT", directory), \
                patch("pipeline.preprocessing.main.prepare_filtered_source", return_value=directory), \
                patch("pipeline.preprocessing.main.load_raw_dataset", return_value=ImageDataset()):
            service = PreprocessingService(config, {}, lambda *args: None)
            try:
                service.run()
            finally:
                service.close()
            config["preprocessing_save_histogram"] = True
            config["preprocessing_save_feature_points"] = True
            with patch("pipeline.preprocessing.main.preprocess_dataset", side_effect=AssertionError("Unexpected cache rebuild")):
                service = PreprocessingService(config, {}, lambda *args: None)
                try:
                    service.run()
                finally:
                    service.close()
            self.assertEqual(len(list(Path(directory).rglob("*.npz"))), 3)

    def test_prediction_exports_both_analysis_stages_without_changing_the_input_file(self):
        from usecases.predict import PredictionUseCase
        from test_classical_processing import PixelModel

        config = dict(DEFAULTS, model="unet", use_tiling=False, preprocessing_filter="negate",
                      postprocessing_filter="gaussian", postprocessing="connected_components", instance_min_size=0,
                      preprocessing_save_histogram=True, preprocessing_save_feature_points=True,
                      postprocessing_save_histogram=True, postprocessing_save_feature_points=True)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            run = root / "run"
            run.mkdir()
            (run / "config.json").write_text(json.dumps(config), encoding="utf-8")
            (run / "summary.json").write_text(json.dumps({"eval_prediction_threshold": 0.5}), encoding="utf-8")
            (run / "checkpoint.pth").write_bytes(b"mock checkpoint")
            source = root / "source.png"
            Image.fromarray(self.image).save(source)
            original_bytes = source.read_bytes()
            with patch("usecases.predict.create_model", return_value=PixelModel()), patch("usecases.predict.load_checkpoint"):
                output = PredictionUseCase().run(str(run), str(source), output_dir=root / "prediction", device_name="cpu")
            summary = json.loads((output / "prediction_summary.json").read_text(encoding="utf-8"))
            result = summary["results"][0]
            self.assertEqual(set(result["image_processing_diagnostics"]), {"preprocessing", "postprocessing"})
            for stage in result["image_processing_diagnostics"].values():
                self.assertTrue(Path(stage["arrays"]).exists())
            self.assertEqual(source.read_bytes(), original_bytes)

    def test_invalid_parameters_and_label_maps_are_rejected(self):
        for config in [
            {"preprocessing_filter": "gamma", "gamma": 0},
            {"postprocessing_filter": "gaussian", "postprocessing_gaussian_sigma": float("nan")},
            {"preprocessing_filter": "average", "filter_radius": 11},
            {"postprocessing_filter": "median", "postprocessing_median_kernel_size": 4},
            {"preprocessing_save_histogram": "true"}, {"postprocessing_feature_threshold": -1},
        ]:
            with self.subTest(config=config), self.assertRaises(ValueError):
                apply_classical_processing_defaults(config)
        labels = np.array([[0, 1, 2]], np.uint16)
        for operation in (post.negate, post.gamma, post.histogram_equalization, post.gaussian_filter, post.erosion):
            with self.subTest(operation=operation.__name__), self.assertRaises(ValueError):
                operation(labels)


if __name__ == "__main__":
    unittest.main()
