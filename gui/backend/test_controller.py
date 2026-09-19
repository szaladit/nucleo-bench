import os
from pathlib import Path

from PySide6.QtCore import Property, Signal, Slot

from config.sys_config import RUNS_ROOT
from gui.backend.tool_process_controller import ROOT_DIR, ToolProcessController


class TestController(ToolProcessController):
    resultChanged = Signal()

    def __init__(self, runs_root=RUNS_ROOT, parent=None):
        super().__init__(parent)
        root = Path(runs_root)
        self._runs_root = root.resolve() if root.is_absolute() else (ROOT_DIR / root).resolve()
        self._result_path = ""

    @Property(str, notify=resultChanged)
    def resultPath(self):
        return self._result_path

    def _validated_run(self, value):
        path = Path(value)
        resolved = path.resolve(strict=True)
        if resolved.parent != self._runs_root or not resolved.is_dir() or path.is_symlink():
            raise ValueError(f"Invalid run directory: {path}")
        return resolved

    @Slot(str, result=bool)
    def startTest(self, run_path):
        if self.running:
            return False
        try:
            run = self._validated_run(run_path)
        except (OSError, ValueError) as error:
            return self._validation_error(str(error))
        self._result_path = ""
        self.resultChanged.emit()
        return self._start_tool(["-m", "usecases.test", str(run)])

    def _handle_success(self, output):
        prefix = "Created run:"
        for line in reversed(output.splitlines()):
            if line.startswith(prefix):
                path = Path(line[len(prefix):].strip())
                if not path.is_absolute():
                    path = ROOT_DIR / path
                self._result_path = os.path.normpath(str(path.resolve(strict=True)))
                self.resultChanged.emit()
                return
        raise ValueError("The test tool did not report the created run directory.")
