"""Preview transactions and the complete filtered-dataset training workflow."""

from copy import deepcopy
import hashlib
import json
from pathlib import Path
import tempfile
import time
import unittest
from unittest.mock import patch

import numpy as np
from PIL import Image
from PySide6.QtCore import QUrl, QSize
from PySide6.QtGui import QGuiApplication, QImage
from PySide6.QtTest import QTest

from config.usr_config import CONFIG
from datasets.dataset_loader import load_raw_dataset
from gui.backend.config_controller import ConfigController
from pipeline.image_processing.rgb import apply_image_processing
from pipeline.image_processing.settings import preprocessing_snapshot, validate_preprocessing_steps
from pipeline.preprocessing.main import PreprocessingService, load_pipeline_dataset
from pipeline.preprocessing.workspace import FilteredDatasetWorkspace


def step(name="negate", amount=100, **parameters):
    return dict(algorithm=name, amount=amount, parameters=parameters)


class FileDataset:
    has_instance_masks = True

    def __init__(self, root, count=7):
        self.root = Path(root)
        self.paths = []
        self.instances = np.ones((16, 16), np.uint16)
        self.instances[:, 8:] = 2
        image_dir = self.root / "NuInsSeg" / "tissue" / "tissue images"
        mask_dir = image_dir.parent / "label masks"
        image_dir.mkdir(parents=True)
        mask_dir.mkdir()
        for index in range(count):
            path = image_dir / f"source_{index}.png"
            image = np.full((16, 16, 3), 10 + index, np.uint8)
            Image.fromarray(image).save(path)
            Image.fromarray(self.instances).save(mask_dir / path.name)
            self.paths.append(path)

    def __len__(self):
        return len(self.paths)

    def __getitem__(self, index):
        with Image.open(self.paths[index]) as image:
            return np.array(image), np.ones((16, 16), np.uint8)

    def load_instance_mask(self, index):
        return self.instances.copy()

    def get_sample_id(self, index):
        return self.paths[index].stem

    def get_source_files(self):
        return [str(path) for path in self.paths]


class PreprocessingWorkflowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QGuiApplication.instance() or QGuiApplication([])

    def wait_preview(self, editor):
        deadline = time.monotonic() + 10
        while editor.busy and time.monotonic() < deadline:
            QTest.qWait(20)
        self.assertFalse(editor.busy)
        self.assertEqual(editor.errorMessage, "")

    def test_chain_order_amount_and_disabled_profile(self):
        image = np.full((3, 3, 3), 64, np.uint8)
        config = dict(image_preprocessing_enabled=True, image_preprocessing_steps=[step(amount=50)])
        np.testing.assert_array_equal(apply_image_processing(image, config), 128)
        config["image_preprocessing_enabled"] = False
        np.testing.assert_array_equal(apply_image_processing(image, config), image)
        first = dict(image_preprocessing_enabled=True, image_preprocessing_steps=[step(), step("gamma", gamma=2)])
        second = dict(first, image_preprocessing_steps=list(reversed(first["image_preprocessing_steps"])))
        self.assertFalse(np.array_equal(apply_image_processing(image, first), apply_image_processing(image, second)))
        self.assertEqual(preprocessing_snapshot(config), dict(schema_version=1, enabled=False, steps=[]))
        with self.assertRaises(ValueError):
            validate_preprocessing_steps([step(amount=101)])
        with self.assertRaises(ValueError):
            validate_preprocessing_steps([step(), step()])

    def test_apply_discard_reset_and_tabs_are_independent(self):
        controller = ConfigController()
        editor = controller.imagePreprocessingEditor
        self.addCleanup(lambda: controller.imagePreprocessingEditor.shutdown())
        controller.setImagePreprocessingEnabled(True)
        self.assertTrue(controller.editImagePreprocessing())
        editor.setAmount("gamma", 70)
        editor.setParameter("gamma", "gamma", 0.65)
        self.assertEqual(controller.currentConfig["image_preprocessing_steps"], [])
        editor.discard()
        self.assertEqual(controller.currentConfig["image_preprocessing_steps"], [])
        controller.editImagePreprocessing()
        editor.setAmount("gamma", 70)
        editor.setParameter("gamma", "gamma", 0.65)
        self.assertTrue(editor.apply())
        editor.discard()
        profile = preprocessing_snapshot(controller.currentConfig)
        self.assertEqual(profile["steps"], [step("gamma", 70.0, gamma=0.65)])
        controller.addTab()
        controller.editImagePreprocessing()
        editor.resetAll()
        editor.apply()
        editor.discard()
        self.assertEqual(preprocessing_snapshot(controller.currentConfig)["steps"], [])
        controller.selectTab(0)
        self.assertEqual(preprocessing_snapshot(controller.currentConfig), profile)
        controller.setImagePreprocessingEnabled(False)
        self.assertFalse(preprocessing_snapshot(controller.currentConfig)["enabled"])
        controller.setImagePreprocessingEnabled(True)
        self.assertEqual(preprocessing_snapshot(controller.currentConfig), profile)
        controller.setModeEnabled("preprocess", False)
        self.assertIn("preprocess", controller.currentConfig["mode"])

    def test_four_samples_share_live_settings_and_latest_update_wins(self):
        controller = ConfigController()
        editor = controller.imagePreprocessingEditor
        self.addCleanup(lambda: controller.imagePreprocessingEditor.shutdown())
        controller.editImagePreprocessing()
        with tempfile.TemporaryDirectory() as directory:
            paths = []
            for index in range(4):
                path = Path(directory) / f"preview_{index}.png"
                Image.fromarray(np.full((20, 20, 3), index * 30 + 10, np.uint8)).save(path)
                paths.append(path)
            before = [path.read_bytes() for path in paths]
            self.assertTrue(editor.setImages([QUrl.fromLocalFile(str(path)) for path in paths]))
            editor.setAmount("negate", 100)
            self.wait_preview(editor)
            for index in range(4):
                self.assertEqual(editor.provider.images[f"processed/{index}"].pixelColor(0, 0).red(), 245 - index * 30)
                self.assertEqual(editor.provider.images[f"original/{index}"].pixelColor(0, 0).red(), 10 + index * 30)
                size = QSize()
                provided = editor.provider.requestImage(f"1/processed/{index}", size, QSize())
                self.assertIsInstance(provided, QImage)
                self.assertEqual(size, QSize(20, 20))
            editor.setAmount("negate", 90)
            editor.setAmount("negate", 25)
            self.wait_preview(editor)
            self.assertEqual(editor.provider.images["processed/0"].pixelColor(0, 0).red(), 69)
            editor.resetAll()
            self.wait_preview(editor)
            self.assertEqual(editor.provider.images["processed/0"].pixelColor(0, 0).red(), 10)
            self.assertEqual([path.read_bytes() for path in paths], before)
            self.assertFalse(editor.setImages([str(paths[0])] * 5))
        editor.discard()

    def test_workspace_excludes_other_runs_and_only_resets_its_own_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            untouched = base / "existing_dataset" / "keep.txt"
            untouched.parent.mkdir()
            untouched.write_text("keep", encoding="utf-8")
            first, second = FilteredDatasetWorkspace(base), FilteredDatasetWorkspace(base)
            first.acquire()
            try:
                first.reset()
                (first.root / "stale.txt").write_text("stale", encoding="utf-8")
                with self.assertRaisesRegex(RuntimeError, "another run"):
                    second.acquire()
                first.reset()
                self.assertFalse((first.root / "stale.txt").exists())
                self.assertEqual(untouched.read_text(encoding="utf-8"), "keep")
            finally:
                first.close()
            second.acquire()
            second.close()

    def test_all_dataset_files_are_filtered_for_all_roles_and_rebuilt_next_run(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            dataset = FileDataset(root / "originals")
            before = [hashlib.sha256(path.read_bytes()).hexdigest() for path in dataset.paths]
            config = dict(train_dataset="nuinsseg", eval_dataset="nuinsseg", use_tiling=False, use_augmentation=False,
                          image_preprocessing_enabled=True, image_preprocessing_steps=[step()])
            run = root / "run"
            run.mkdir()
            (run / "existing.txt").write_text("retained", encoding="utf-8")
            cache = root / "preprocessed"
            with patch("pipeline.preprocessing.main.PREPROCESSED_ROOT", str(cache)), \
                    patch("pipeline.preprocessing.main.DATASET_ROOT", str(dataset.root)):
                service = PreprocessingService(config, {"run_dir": str(run)}, lambda *args: None)
                try:
                    service.run()
                    total = 0
                    for role in ("train", "eval", "test"):
                        expected = load_raw_dataset("nuinsseg", str(dataset.root), role=role)
                        prepared = cache / "nuinsseg" / role
                        self.assertEqual(len(list((prepared / "images").glob("*.png"))), len(expected))
                        loaded = load_pipeline_dataset("nuinsseg", role, config)
                        for index in range(len(expected)):
                            np.testing.assert_array_equal(loaded[index][0], 255 - expected[index][0])
                            np.testing.assert_array_equal(loaded[index][1], expected[index][1])
                            np.testing.assert_array_equal(loaded.load_instance_mask(index), dataset.instances)
                        total += len(expected)
                    self.assertEqual(total, 7)
                    copied_images = list((cache / "filtered_dataset" / "raw_datasets").rglob("tissue images/*.png"))
                    self.assertEqual(len(copied_images), 7)
                finally:
                    service.close()
                stale = cache / "filtered_dataset" / "stale.txt"
                stale.write_text("remove next run", encoding="utf-8")
                config["image_preprocessing_steps"] = [step("gamma", gamma=1)]
                next_service = PreprocessingService(config, {"run_dir": str(root / "next_run")}, lambda *args: None)
                try:
                    next_service.run()
                    self.assertFalse(stale.exists())
                    expected = load_raw_dataset("nuinsseg", str(dataset.root), role="train")
                    np.testing.assert_array_equal(load_pipeline_dataset("nuinsseg", "train", config)[0][0], expected[0][0])
                finally:
                    next_service.close()
            self.assertEqual([hashlib.sha256(path.read_bytes()).hexdigest() for path in dataset.paths], before)
            self.assertEqual((run / "existing.txt").read_text(encoding="utf-8"), "retained")
            self.assertEqual(json.loads((run / "image_processing.json").read_text(encoding="utf-8"))["steps"], [step(amount=100.0)])

    def test_real_training_reads_the_filtered_copies_and_retains_standard_run_artifacts(self):
        from test_classical_processing import Monitor
        from test_pipeline_components import TinyTrainModel
        from usecases.train_eval import TrainEvaluationUseCase
        from utils.run_paths import create_run_paths

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            dataset = FileDataset(root / "originals")
            config = deepcopy(CONFIG)
            config.update(mode=["train"], model="unet", train_dataset="nuinsseg", eval_dataset="nuinsseg", use_tiling=False,
                          use_augmentation=False, epochs=1, train_batch_size=4, train_steps_per_epoch=1,
                          image_preprocessing_enabled=True, image_preprocessing_steps=[step()])
            with patch("utils.run_paths.RUNS_ROOT", str(root / "runs")):
                paths = create_run_paths(config)
            with patch("pipeline.preprocessing.main.PREPROCESSED_ROOT", str(root / "cache")), \
                    patch("pipeline.preprocessing.main.DATASET_ROOT", str(dataset.root)), \
                    patch("usecases.train_eval.create_run_plots") as plots:
                runner = TrainEvaluationUseCase(config, output_paths=paths, resource_monitor_cls=Monitor)
                runner.create_model = TinyTrainModel
                runner.run()
                plots.assert_called_once_with(paths["run_dir"])
                self.assertIsNone(runner.preprocessing_service._workspace)
            run = Path(paths["run_dir"])
            for name in ("config.json", "checkpoint.pth", "train_metrics.csv", "summary.json", "dataset_manifests.json", "image_processing.json"):
                self.assertTrue((run / name).is_file(), name)
            manifest = json.loads((run / "dataset_manifests.json").read_text(encoding="utf-8"))
            self.assertEqual(Path(manifest["datasets"]["train"]["manifest"]["artifact"]["output_dir"]),
                             root / "cache" / "nuinsseg" / "train")
            self.assertEqual(len(list((root / "cache" / "filtered_dataset" / "raw_datasets").rglob("tissue images/*.png"))), 7)
            self.assertFalse((run / "images").exists())

    def test_disabled_filters_rebuild_the_source_copy_and_reuse_the_ordinary_cache(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            dataset = FileDataset(root / "originals")
            cache = root / "cache"
            config = dict(train_dataset="nuinsseg", eval_dataset="nuinsseg", use_tiling=False,
                          use_augmentation=False, image_preprocessing_enabled=False,
                          image_preprocessing_steps=[step()])
            with patch("pipeline.preprocessing.main.DATASET_ROOT", str(dataset.root)), \
                    patch("pipeline.preprocessing.main.PREPROCESSED_ROOT", str(cache)), \
                    patch("pipeline.preprocessing.source_copy.apply_image_processing", side_effect=AssertionError("Disabled filtering")):
                first = PreprocessingService(config, {}, lambda *args: None)
                try:
                    first.run(roles=("train",))
                    for source in dataset.paths:
                        copied = cache / "filtered_dataset/raw_datasets" / source.relative_to(dataset.root)
                        self.assertEqual(source.read_bytes(), copied.read_bytes())
                    self.assertTrue((cache / "nuinsseg/train/images").is_dir())
                    self.assertFalse((cache / "nuinsseg/eval").exists())
                    self.assertFalse((cache / "nuinsseg/test").exists())
                finally:
                    first.close()
                stale = cache / "filtered_dataset/stale.txt"
                stale.write_text("discard next run", encoding="utf-8")
                with patch("pipeline.preprocessing.main.preprocess_dataset", side_effect=AssertionError("Unchanged cache rebuilt")):
                    second = PreprocessingService(config, {}, lambda *args: None)
                    try:
                        second.run(roles=("train",))
                        self.assertFalse(stale.exists())
                        self.assertEqual(len(list((cache / "filtered_dataset/raw_datasets").rglob("tissue images/*.png"))), 7)
                    finally:
                        second.close()


if __name__ == "__main__":
    unittest.main()
