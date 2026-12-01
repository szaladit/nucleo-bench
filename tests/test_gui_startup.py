"""Keep the menu independent of training and image-processing runtimes."""

import os
from pathlib import Path
import subprocess
import sys
import unittest


class GuiStartupTests(unittest.TestCase):
    def test_menu_opens_without_loading_training_or_export_runtimes(self):
        script = '''
import importlib.abc
import sys
import time
from unittest.mock import patch

class BlockHeavyImports(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if fullname.split(".")[0] in {"torch", "cv2", "scipy", "skimage", "onnx", "onnxruntime"}:
            raise AssertionError("GUI startup imported " + fullname)

sys.meta_path.insert(0, BlockHeavyImports())
started = time.perf_counter()
import gui.main as gui
with patch.object(gui, "SleepPolicyGuard"), patch.object(
    gui.QGuiApplication, "exec", lambda self: self.processEvents() or 0
):
    assert gui.main() == 0
assert "pipeline.runner" not in sys.modules
print("Menu ready in", round(time.perf_counter() - started, 3), "seconds")
'''
        result = subprocess.run(
            [sys.executable, "-c", script],
            cwd=Path(__file__).resolve().parents[1],
            env=dict(os.environ, QT_QPA_PLATFORM="offscreen"),
            capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Menu ready", result.stdout)


if __name__ == "__main__":
    unittest.main()
