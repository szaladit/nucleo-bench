import os
from pathlib import Path

from PySide6.QtCore import Property, QUrl, Signal, Slot

from config.sys_config import PREDICTIONS_ROOT, RUNS_ROOT
from gui.backend.tool_process_controller import ROOT_DIR, ToolProcessController


class PredictionController(ToolProcessController):
    resultChanged = Signal()

    def __init__(self, runs_root=RUNS_ROOT, predictions_root=PREDICTIONS_ROOT, parent=None):
        super().__init__(parent)
        runs = Path(runs_root)
        predictions = Path(predictions_root)
        self._runs_root = runs.resolve() if runs.is_absolute() else (ROOT_DIR / runs).resolve()
        self._predictions_root = predictions.resolve() if predictions.is_absolute() else (ROOT_DIR / predictions).resolve()
        self._result_path = ""

    @Property(str, notify=resultChanged)
    def resultPath(self):
        return self._result_path

    @staticmethod
    def _local_path(value):
        value = str(value or "").strip()
        if value.startswith("file:"):
            return Path(QUrl(value).toLocalFile())
        return Path(value)

    def _validated_run(self, value):
        path = self._local_path(value)
        resolved = path.resolve(strict=True)
        if resolved.parent != self._runs_root or not resolved.is_dir() or path.is_symlink():
            raise ValueError(f"Invalid run directory: {path}")
        return resolved

    @Slot(str, str, str, str, str, bool, bool, result=bool)
    def startPrediction(
        self,
        run_path,
        input_path,
        output_path,
        threshold_text,
        device,
        recursive,
        disable_tiling,
    ):
        if self.running:
            return False
        try:
            run = self._validated_run(run_path)
            input_value = self._local_path(input_path).resolve(strict=True)
            if not input_value.is_file() and not input_value.is_dir():
                raise ValueError(f"Invalid prediction input: {input_value}")
            threshold = None
            if str(threshold_text).strip():
                threshold = float(threshold_text)
                if not 0.0 <= threshold <= 1.0:
                    raise ValueError("Prediction threshold must be between 0 and 1.")
        except (OSError, ValueError) as error:
            return self._validation_error(str(error))

        arguments = ["-m", "usecases.predict", str(run), "--input", str(input_value)]
        if str(output_path).strip():
            output_value = self._local_path(output_path).resolve()
            arguments.extend(["--output-dir", str(output_value)])
        if threshold is not None:
            arguments.extend(["--threshold", str(threshold)])
        normalized_device = str(device or "").strip().lower()
        if normalized_device and normalized_device != "default":
            arguments.extend(["--device", normalized_device])
        if recursive:
            arguments.append("--recursive")
        if disable_tiling:
            arguments.append("--no-tiling")

        self._result_path = ""
        self.resultChanged.emit()
        return self._start_tool(arguments)

    def _handle_success(self, output):
        prefix = "Created predictions:"
        for line in reversed(output.splitlines()):
            if line.startswith(prefix):
                path = Path(line[len(prefix):].strip())
                if not path.is_absolute():
                    path = ROOT_DIR / path
                self._result_path = os.path.normpath(str(path.resolve(strict=True)))
                self.resultChanged.emit()
                return
        raise ValueError("The prediction tool did not report its output directory.")
