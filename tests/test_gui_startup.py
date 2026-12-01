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
gui.QLocale.setDefault(gui.QLocale("hu_HU"))
def check_application(app):
    assert gui.QLocale().name() == "en_US"
    assert not app.windowIcon().isNull()
    if sys.platform == "win32":
        import ctypes
        app_id = ctypes.c_wchar_p()
        get_app_id = ctypes.windll.shell32.GetCurrentProcessExplicitAppUserModelID
        get_app_id.argtypes = [ctypes.POINTER(ctypes.c_wchar_p)]
        get_app_id.restype = ctypes.c_long
        assert get_app_id(ctypes.byref(app_id)) == 0
        assert app_id.value == "NucleoBench.Desktop"
        free = ctypes.windll.ole32.CoTaskMemFree
        free.argtypes = [ctypes.c_void_p]
        free(ctypes.cast(app_id, ctypes.c_void_p))
    app.processEvents()
    return 0
with patch.object(gui, "SleepPolicyGuard"), patch.object(
    gui.QGuiApplication, "exec", check_application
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
