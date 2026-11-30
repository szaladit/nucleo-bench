import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import torch

from models.model_factory import apply_model_defaults, create_model
from pipeline.export.onnx_model import (
    NativeOutputWrapper, export_onnx_run, inspect_export_source,
    resolve_input_shape, verify_outputs,
)


HAS_ONNX = all(importlib.util.find_spec(name) for name in ("onnx", "onnxruntime", "onnxscript"))


class OnnxExportTests(unittest.TestCase):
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
                resolve_input_shape(config, size)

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
                result = export_onnx_run(run, output_dir=target)
                self.assertEqual(result, target)
                metadata = json.loads((target / "metadata.json").read_text())
                self.assertEqual(metadata["model"], name)
                self.assertEqual(metadata["checkpoint_epoch"], 3)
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
