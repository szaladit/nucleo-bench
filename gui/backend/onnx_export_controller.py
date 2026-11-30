from pathlib import Path

from PySide6.QtCore import Property, Signal, Slot, QUrl

from gui.backend.tool_process_controller import ToolProcessController, ROOT_DIR


class OnnxExportController(ToolProcessController):
    resultChanged = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._result_path = ""

    @Property(str, notify=resultChanged)
    def resultPath(self):
        return self._result_path

    @Property(str, notify=resultChanged)
    def resultUrl(self):
        return QUrl.fromLocalFile(self._result_path).toString() if self._result_path else ""

    @Slot(str, int, result=bool)
    def startExport(self, run_path, input_size=0):
        if self.running:
            return False
        from pipeline.export.onnx_model import inspect_export_source
        try:
            run_dir = inspect_export_source(run_path)
            if input_size < 0:
                raise ValueError("Input size must be nonnegative; 0 uses the saved size.")
        except (OSError, ValueError) as error:
            return self._validation_error(str(error))
        self._result_path = ""
        self.resultChanged.emit()
        arguments = ["tools/export_onnx.py", str(run_dir)]
        if input_size:
            arguments.extend(["--input-size", str(input_size)])
        return self._start_tool(arguments)

    def _handle_success(self, output):
        prefix = "Exported ONNX:"
        for line in reversed(output.splitlines()):
            if line.startswith(prefix):
                path = Path(line[len(prefix):].strip())
                if not path.is_absolute():
                    path = ROOT_DIR / path
                path = path.resolve(strict=True)
                if not (path / "model.onnx").is_file() or not (path / "metadata.json").is_file():
                    raise ValueError("ONNX export did not produce a complete output directory.")
                self._result_path = str(path)
                self.resultChanged.emit()
                return
        raise ValueError("The ONNX tool did not report an export directory.")
