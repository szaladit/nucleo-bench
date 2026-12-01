from pathlib import Path

from PySide6.QtCore import Property, Signal, Slot, QUrl

from gui.backend.tool_process_controller import ToolProcessController, ROOT_DIR


class OnnxExportController(ToolProcessController):
    resultChanged = Signal()
    inputChanged = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._result_path = ""
        self._input_size = 0
        self._source_run = None

    @Property(int, notify=inputChanged)
    def inputSize(self):
        return self._input_size

    @Property(bool, notify=inputChanged)
    def canExport(self):
        return self._input_size > 0

    @Slot(str, result=bool)
    def prepareExport(self, run_path):
        if self.running:
            return False
        from pipeline.export.onnx_model import inspect_export_source, load_export_config
        self._input_size = 0
        self._source_run = None
        try:
            run_dir = inspect_export_source(run_path)
            self._input_size = load_export_config(run_dir)["tile_size"]
            self._source_run = run_dir
        except (OSError, ValueError) as error:
            self.inputChanged.emit()
            return self._validation_error(str(error))
        self.inputChanged.emit()
        self._set_error("")
        self._set_status("Ready")
        return True

    @Property(str, notify=resultChanged)
    def resultPath(self):
        return self._result_path

    @Property(str, notify=resultChanged)
    def resultUrl(self):
        return QUrl.fromLocalFile(self._result_path).toString() if self._result_path else ""

    @Slot(str, result=bool)
    def startExport(self, run_path):
        if self.running:
            return False
        if not self.prepareExport(run_path):
            return False
        self._result_path = ""
        self.resultChanged.emit()
        arguments = ["tools/export_onnx.py", str(self._source_run)]
        return self._start_tool(arguments)

    def _handle_success(self, output):
        prefix = "Exported ONNX:"
        for line in reversed(output.splitlines()):
            if line.startswith(prefix):
                path = Path(line[len(prefix):].strip())
                if not path.is_absolute():
                    path = ROOT_DIR / path
                path = path.resolve(strict=True)
                if not (path / "model.onnx").is_file():
                    raise ValueError("ONNX export did not produce a complete output directory.")
                from pipeline.export.onnx_metadata import read_export_metadata
                if read_export_metadata(path / "model.onnx").get("verification", {}).get("status") != "passed":
                    raise ValueError("The ONNX file does not contain successful export verification metadata.")
                self._result_path = str(path)
                self.resultChanged.emit()
                return
        raise ValueError("The ONNX tool did not report an export directory.")
