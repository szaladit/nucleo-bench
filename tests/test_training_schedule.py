import json
from pathlib import Path
import random
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import torch

from pipeline.training.settings import apply_training_defaults
from models.model_factory import apply_model_defaults
from pipeline.runner import PipelineRunner
from pipeline.training.trainer import EpochBatchSampler, create_data_loader
from tests.test_pipeline_components import FakeResourceMonitor, build_output_paths


class NumberedDataset:
    def __len__(self):
        return 7

    def __getitem__(self, index):
        return np.full((16, 16, 3), index * 30, dtype=np.uint8), np.zeros((16, 16), dtype=np.uint8)


class TrainingScheduleTests(unittest.TestCase):
    def test_epoch_budget_is_reproducible_and_changes_between_epochs(self):
        sampler = EpochBatchSampler(100, 4, 5, 42)
        first = list(sampler)
        self.assertEqual(len(first), 5)
        self.assertTrue(all(len(batch) == 4 for batch in first))
        self.assertEqual(len(set(sum(first, []))), 20)
        self.assertEqual(first, list(sampler))
        sampler.set_epoch(1)
        self.assertNotEqual(first, list(sampler))
        self.assertNotEqual(first, list(EpochBatchSampler(100, 4, 5, 43)))
        repeated = EpochBatchSampler(100, 4, 5, 42)
        repeated.set_epoch(1)
        self.assertEqual(list(sampler), list(repeated))

    def test_small_dataset_cycles_only_after_a_complete_permutation(self):
        batches = list(EpochBatchSampler(3, 2, 4, 42))
        self.assertEqual(len(batches), 4)
        self.assertTrue(all(len(batch) == 2 for batch in batches))
        indices = sum(batches, [])
        self.assertEqual(set(indices[:3]), {0, 1, 2})
        self.assertEqual(set(indices[3:6]), {0, 1, 2})
        with self.assertRaises(ValueError):
            EpochBatchSampler(0, 2, 4, 42)

    def test_automatic_schedule_visits_every_sample_and_keeps_partial_batch(self):
        loader = create_data_loader(NumberedDataset(), 3, True, training_seed=42)
        batches = list(loader)
        self.assertEqual([len(images) for images, masks in batches], [3, 3, 1])
        values = [round(float(image[0, 0, 0]) * 255 / 30)
                  for images, masks in batches for image in images]
        self.assertEqual(sorted(values), list(range(7)))

    def test_training_settings_reject_invalid_values(self):
        for key in ("training_seed", "train_steps_per_epoch"):
            for value in (-1, 1.5, True, "100"):
                with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                    apply_training_defaults({key: value})
        with self.assertRaises(ValueError):
            apply_training_defaults({"training_seed": 2**31})

    def test_seed_controls_weights_batches_and_training_after_preflight(self):
        config = {
            "model": "unet", "mode": ["train"], "in_channels": 3,
            "out_channels": 1, "base_filters": 2, "depth": 2,
            "tile_size": 16, "tile_stride": 16, "train_dataset": "tiny",
            "epochs": 2, "train_batch_size": 3, "train_steps_per_epoch": 2,
            "training_seed": 42, "learning_rate": 1e-3, "resource_sample_interval": 10,
        }
        apply_model_defaults(config)

        def noisy_preflight(factory, loader, learning_rate, device):
            factory()
            list(loader)
            random.random()
            np.random.random(10)
            torch.rand(10)

        def execute(directory, preflight):
            runner = PipelineRunner(config, output_paths=build_output_paths(directory),
                                    resource_monitor_cls=FakeResourceMonitor)
            runner.device = torch.device("cpu")
            runner.load_dataset = lambda *args: NumberedDataset()
            with patch("pipeline.training.main.check_cuda_training_memory", side_effect=preflight):
                model, result = runner.train()
            environment = json.loads((Path(directory) / "training_environment.json").read_text())
            self.assertEqual(environment["training_seed"], 42)
            self.assertEqual(environment["batches_per_epoch"], 2)
            self.assertTrue(environment["deterministic_algorithms"])
            return {key: value.clone() for key, value in model.state_dict().items()}, result.epoch_losses

        with tempfile.TemporaryDirectory() as first, tempfile.TemporaryDirectory() as second:
            weights_a, losses_a = execute(first, lambda *args: None)
            weights_b, losses_b = execute(second, noisy_preflight)
        self.assertEqual(losses_a, losses_b)
        for key in weights_a:
            self.assertTrue(torch.equal(weights_a[key], weights_b[key]), key)


if __name__ == "__main__":
    unittest.main()
