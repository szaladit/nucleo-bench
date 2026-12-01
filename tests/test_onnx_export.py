import importlib.util
import json
from pathlib import Path
from datetime import datetime
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import torch

from models.model_factory import apply_model_defaults, create_model
from pipeline.export.onnx_metadata import EXPORT_METADATA_KEY, read_export_metadata
from pipeline.export.onnx_model import (
    NativeOutputWrapper, export_onnx_run, inspect_export_source,
    resolve_input_shape, verify_outputs, default_export_directory, load_export_config,
)


HAS_ONNX = all(importlib.util.find_spec(name) for name in ("onnx", "onnxruntime", "onnxscript"))


class OnnxExportTests(unittest.TestCase):
    def test_default_export_destination_and_timestamp_collision(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "exported_runs"
            with patch("pipeline.export.onnx_model.EXPORTED_RUNS_ROOT", str(root)), \
                    patch("pipeline.export.onnx_model.datetime") as clock:
                clock.now.return_value = datetime(2026, 11, 30, 12, 0, 0, 123456)
                first = default_export_directory()
                self.assertEqual(first, root / "20261130_120000_ONNX")
                first.mkdir(parents=True)
                second = default_export_directory()
                self.assertEqual(second, root / "20261130_120000_123456_ONNX")
                self.assertNotEqual(first, second)

    def test_incomplete_run_is_rejected_without_export(self):
        with tempfile.TemporaryDirectory() as directory:
            run = Path(directory)
            (run / "config.json").write_text('{"model": "unet"}')
            with self.assertRaisesRegex(FileNotFoundError, "checkpoint.pth"):
                inspect_export_source(run)
            self.assertFalse((run / "exports").exists())

    def test_model_geometry_is_validated(self):
        for config, size in [({"model": "unet", "in_channels": 3}, 31),
                             ({"model": "hovernet", "in_channels": 3, "hovernet_mode": "fast"}, 128)]:
            with self.subTest(model=config["model"]), self.assertRaises(ValueError):
                resolve_input_shape(dict(config, tile_size=size))

    def test_export_geometry_must_be_saved_and_does_not_follow_current_defaults(self):
        with tempfile.TemporaryDirectory() as directory:
            run = Path(directory)
            path = run / "config.json"
            path.write_text('{"model": "unet", "tile_size": 128}')
            with patch.dict("usecases.predict.CONFIG", {"tile_size": 512}):
                self.assertEqual(resolve_input_shape(load_export_config(run)), (1, 3, 128, 128))
                path.write_text('{"model": "unet"}')
                with self.assertRaisesRegex(ValueError, "missing tile_size"):
                    load_export_config(run)

    def test_numerical_mismatch_and_nonfinite_outputs_are_rejected(self):
        wrapper = NativeOutputWrapper(torch.nn.Identity(), ["nuclei_logits"])
        sample = torch.ones(1, 1, 4, 4)
        for value in [np.zeros(sample.shape, np.float32), np.full(sample.shape, np.nan, np.float32)]:
            session = unittest.mock.Mock()
            session.run.return_value = [value]
            with self.assertRaisesRegex(ValueError, "verification failed"):
                verify_outputs(session, wrapper, [("sample", sample)], ["nuclei_logits"], 1e-3, 1e-5)

    @unittest.skipUnless(HAS_ONNX, "Install tools/setup/requirements-onnx.txt for actual ONNX roundtrips")
    def test_registered_models_export_and_run_with_all_native_outputs(self):
        previous_threads = torch.get_num_threads()
        torch.set_num_threads(2)
        self.addCleanup(torch.set_num_threads, previous_threads)
        for name in ["unet", "distancemap_unet", "stardist", "cellpose", "cellvit", "hovernet"]:
            with self.subTest(model=name), tempfile.TemporaryDirectory() as directory:
                run = Path(directory) / "saved_run"
                run.mkdir()
                config = {"model": name, "tile_size": 256 if name == "hovernet" else 32,
                          "tile_stride": 128 if name == "hovernet" else 32,
                          "in_channels": 3, "out_channels": 1,
                          "base_filters": 4, "depth": 2,
                          "cellpose_base_channels": 8,
                          "cellvit_embed_dim": 64, "cellvit_depth": 4,
                          "cellvit_num_heads": 4, "cellvit_decoder_scale": 0.25}
                apply_model_defaults(config)
                model = create_model(config).eval()
                if name == "hovernet":
                    # Untrained residual towers can amplify FP32 cancellation.
                    # Keep a finite, bounded smoke-test checkpoint; this is not a trained-model claim.
                    with torch.no_grad():
                        for module in model.modules():
                            if isinstance(module, torch.nn.Conv2d):
                                module.weight.mul_(0.1)
                config_path = run / "config.json"
                config_path.write_text(json.dumps(config))
                checkpoint = run / "checkpoint.pth"
                torch.save({"model_state": model.state_dict(), "epoch": 3}, checkpoint)
                before = checkpoint.stat().st_mtime_ns
                expected_output_names = (
                    list(model(torch.rand(1, 3, config["tile_size"], config["tile_size"])))
                    if name != "unet" else ["nuclei_logits"]
                )
                del model
                target = Path(directory) / "export"
                if name == "unet":
                    with patch("pipeline.export.onnx_model.EXPORTED_RUNS_ROOT", str(Path(directory) / "exported_runs")):
                        result = export_onnx_run(run)
                    self.assertEqual(result.parent, Path(directory) / "exported_runs")
                    self.assertRegex(result.name, r"^\d{8}_\d{6}(?:_\d{6})?_ONNX$")
                    self.assertFalse((run / "exports").exists())
                    target = result
                else:
                    result = export_onnx_run(run, output_dir=target)
                self.assertEqual(result, target)
                self.assertEqual({p.name for p in target.iterdir()}, {"model.onnx"})
                metadata = read_export_metadata(target / "model.onnx")
                import onnxruntime as ort
                session = ort.InferenceSession(str(target / "model.onnx"), providers=["CPUExecutionProvider"])
                self.assertEqual(json.loads(session.get_modelmeta().custom_metadata_map[EXPORT_METADATA_KEY]), metadata)
                del session
                self.assertEqual(metadata["model"], name)
                self.assertEqual(metadata["checkpoint_epoch"], 3)
                self.assertEqual(metadata["input"]["shape"][2:], [config["tile_size"]] * 2)
                self.assertEqual(metadata["effective_config"]["tile_size"], config["tile_size"])
                self.assertEqual(metadata["verification"]["status"], "passed")
                self.assertEqual([o["name"] for o in metadata["outputs"]], expected_output_names)
                self.assertEqual(len(metadata["verification"]["checks"]), 2)
                self.assertEqual(checkpoint.stat().st_mtime_ns, before)
                with self.assertRaises(FileExistsError):
                    export_onnx_run(run, output_dir=target)

    @unittest.skipUnless(HAS_ONNX, "ONNX dependencies not installed")
    def test_failed_verification_does_not_publish_export(self):
        with tempfile.TemporaryDirectory() as directory:
            run = Path(directory) / "run"
            run.mkdir()
            (run / "config.json").write_text(json.dumps({"model": "stardist", "depth": 1,
                                                         "base_filters": 4, "tile_size": 16}))
            config = json.loads((run / "config.json").read_text())
            apply_model_defaults(config)
            torch.save(create_model(config).state_dict(), run / "checkpoint.pth")
            target = Path(directory) / "failed_export"
            with patch("pipeline.export.onnx_model.verify_outputs", side_effect=ValueError("parity failure")):
                with self.assertRaisesRegex(ValueError, "parity failure"):
                    export_onnx_run(run, target)
            self.assertFalse(target.exists())
            self.assertFalse(list(Path(directory).glob('.onnx-export-*')))


if __name__ == "__main__":
    unittest.main()
