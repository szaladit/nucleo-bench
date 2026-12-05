import os
import json
from pathlib import Path
import re

from PySide6.QtCore import Property, QUrl, Signal, Slot
from PySide6.QtGui import QDesktopServices

from config.sys_config import (
    CHECKPOINT_FILENAME,
    CONFIG_SNAPSHOT_FILENAME,
    PREDICTIONS_ROOT,
    RUNS_ROOT,
    SUMMARY_FILENAME,
)
from gui.backend.tool_process_controller import ROOT_DIR, ToolProcessController
from pipeline.postprocessing.postprocessor import resolve_postprocessing_name
from pipeline.image_processing.settings import uses_otsu


class PredictionController(ToolProcessController):
    resultChanged = Signal()
    sourceChanged = Signal()
    inputChanged = Signal()
    stageStatesChanged = Signal()

    _SUPPORTED_IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp"}

    def __init__(self, runs_root=RUNS_ROOT, predictions_root=PREDICTIONS_ROOT, parent=None):
        super().__init__(parent)
        runs = Path(runs_root)
        predictions = Path(predictions_root)
        self._runs_root = runs.resolve() if runs.is_absolute() else (ROOT_DIR / runs).resolve()
        self._predictions_root = predictions.resolve() if predictions.is_absolute() else (ROOT_DIR / predictions).resolve()
        self._result_path = ""
        self._source_path = ""
        self._source_details = {}
        self._source_readiness = {}
        self._source_ready = False
        self._source_message = "Select a saved run."
        self._input_ready = False
        self._input_kind = "none"
        self._input_image_count = 0
        self._input_message = "Select an image or folder."
        self._stage_states = {"load": "pending", "predict": "pending", "export": "pending"}

    @Property(str, notify=resultChanged)
    def resultPath(self):
        return self._result_path

    @Property("QVariantMap", notify=sourceChanged)
    def sourceDetails(self):
        return self._source_details

    @Property("QVariantMap", notify=sourceChanged)
    def sourceReadiness(self):
        return self._source_readiness

    @Property(bool, notify=sourceChanged)
    def sourceReady(self):
        return self._source_ready

    @Property(str, notify=sourceChanged)
    def sourceMessage(self):
        return self._source_message

    @Property(bool, notify=inputChanged)
    def inputReady(self):
        return self._input_ready

    @Property(str, notify=inputChanged)
    def inputKind(self):
        return self._input_kind

    @Property(int, notify=inputChanged)
    def inputImageCount(self):
        return self._input_image_count

    @Property(str, notify=inputChanged)
    def inputMessage(self):
        return self._input_message

    @Property(str, constant=True)
    def defaultOutputLocation(self):
        return str(self._predictions_root)

    @Property(str, notify=stageStatesChanged)
    def loadStageState(self):
        return self._stage_states["load"]

    @Property(str, notify=stageStatesChanged)
    def predictionStageState(self):
        return self._stage_states["predict"]

    @Property(str, notify=stageStatesChanged)
    def exportStageState(self):
        return self._stage_states["export"]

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

    @staticmethod
    def _read_json(path):
        with open(path, encoding="utf-8") as json_file:
            value = json.load(json_file)
        if not isinstance(value, dict):
            raise ValueError(f"Expected a JSON object in: {path}")
        return value

    def _clear_source(self, message):
        self._source_path = ""
        self._source_details = {}
        self._source_readiness = {"config": False, "checkpoint": False}
        self._source_ready = False
        self._source_message = message
        self.sourceChanged.emit()

    @Slot(str)
    def inspectSource(self, run_path):
        if not str(run_path or "").strip():
            self._clear_source("Select a saved run.")
            return
        try:
            run = self._validated_run(run_path)
        except (OSError, ValueError) as error:
            self._clear_source(str(error))
            return

        config_path = run / CONFIG_SNAPSHOT_FILENAME
        checkpoint_path = run / CHECKPOINT_FILENAME
        summary_path = run / SUMMARY_FILENAME
        config_ready = config_path.is_file()
        checkpoint_ready = checkpoint_path.is_file()
        config = {}
        summary = {}
        errors = []
        if config_ready:
            try:
                config = self._read_json(config_path)
            except (OSError, ValueError, json.JSONDecodeError) as error:
                config_ready = False
                errors.append(str(error))
        if summary_path.is_file():
            try:
                summary = self._read_json(summary_path)
            except (OSError, ValueError, json.JSONDecodeError) as error:
                errors.append(str(error))

        threshold = summary.get(
            "eval_prediction_threshold",
            summary.get("prediction_threshold", ""),
        )
        threshold_source = "Saved evaluation threshold"
        try:
            threshold_text = f"{float(threshold):.4f}"
        except (TypeError, ValueError):
            threshold_text = "0.5000"
            threshold_source = "Default threshold"
        use_tiling = bool(config.get("use_tiling", False))
        tiling = "Disabled"
        if use_tiling:
            tiling = (
                f"{config.get('tiling_strategy', 'overlap_average')} / "
                f"{config.get('tile_size', '?')} px input / "
                f"{config.get('tile_output_size', config.get('tile_size', '?'))} px output / "
                f"{config.get('tile_stride', '?')} px stride"
            )
        postprocessing = "Unavailable"
        if config_ready:
            postprocessing = resolve_postprocessing_name(config)
        automatic_threshold = uses_otsu(config, postprocessing)
        if automatic_threshold:
            threshold_text = "Per image"
            threshold_source = "Otsu"

        self._source_path = str(run)
        self._source_details = {
            "name": run.name,
            "model": config.get("model", summary.get("model", "Unavailable")),
            "threshold": threshold_text,
            "thresholdSource": threshold_source,
            "automaticThreshold": automatic_threshold,
            "postprocessing": postprocessing,
            "tiling": tiling,
        }
        self._source_readiness = {
            "config": config_ready,
            "checkpoint": checkpoint_ready,
        }
        self._source_ready = config_ready and checkpoint_ready
        if errors:
            self._source_message = errors[0]
        elif self._source_ready:
            self._source_message = "Ready for prediction."
        else:
            self._source_message = "The selected run is missing its config or checkpoint."
        self.sourceChanged.emit()

    def _clear_input(self, message):
        self._input_ready = False
        self._input_kind = "none"
        self._input_image_count = 0
        self._input_message = message
        self.inputChanged.emit()

    @Slot(str, bool)
    def inspectInput(self, input_path, recursive=False):
        if not str(input_path or "").strip():
            self._clear_input("Select an image or folder.")
            return
        try:
            path = self._local_path(input_path).resolve(strict=True)
        except (OSError, ValueError) as error:
            self._clear_input(str(error))
            return
        if path.is_file():
            count = int(path.suffix.lower() in self._SUPPORTED_IMAGE_EXTENSIONS)
            kind = "file"
        elif path.is_dir():
            iterator = path.rglob("*") if recursive else path.iterdir()
            count = sum(
                1 for candidate in iterator
                if candidate.is_file()
                and candidate.suffix.lower() in self._SUPPORTED_IMAGE_EXTENSIONS
            )
            kind = "folder"
        else:
            self._clear_input(f"Invalid prediction input: {path}")
            return
        self._input_kind = kind
        self._input_image_count = count
        self._input_ready = count > 0
        self._input_message = (
            f"{count} supported image{'s' if count != 1 else ''} found."
            if count
            else "No supported images found."
        )
        self.inputChanged.emit()

    def _reset_stage_states(self):
        changed = any(value != "pending" for value in self._stage_states.values())
        self._stage_states = {"load": "pending", "predict": "pending", "export": "pending"}
        if changed:
            self.stageStatesChanged.emit()

    def _set_stage_state(self, stage, state):
        if self._stage_states.get(stage) == state:
            return
        self._stage_states[stage] = state
        self.stageStatesChanged.emit()

    def _mark_active_stage(self, state):
        active = [key for key, value in self._stage_states.items() if value == "running"]
        if not active:
            active = [
                key for key, value in self._stage_states.items()
                if value != "complete"
            ][:1]
        if not active:
            active = ["export"]
        for stage in active:
            self._set_stage_state(stage, state)

    def _consume_progress_line(self, line):
        marker = re.match(
            r"^PREDICTION_STAGE\|(load|predict|export)\|(started|completed)$",
            line.strip(),
        )
        if marker:
            stage, event = marker.groups()
            self._set_stage_state(stage, "running" if event == "started" else "complete")
            return True
        return super()._consume_progress_line(line)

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
        self.inspectSource(run_path)
        self.inspectInput(input_path, recursive)
        if not self._source_ready:
            return self._validation_error(self._source_message)
        if not self._input_ready:
            return self._validation_error(self._input_message)
        try:
            run = Path(self._source_path)
            input_value = self._local_path(input_path).resolve(strict=True)
            if not input_value.is_file() and not input_value.is_dir():
                raise ValueError(f"Invalid prediction input: {input_value}")
            threshold = None
            if str(threshold_text).strip():
                if self._source_details.get("automaticThreshold"):
                    raise ValueError("Otsu uses automatic thresholds per image; a fixed override is unavailable.")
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
        if normalized_device and normalized_device not in {"auto", "default"}:
            arguments.extend(["--device", normalized_device])
        if recursive:
            arguments.append("--recursive")
        if disable_tiling:
            arguments.append("--no-tiling")

        self._result_path = ""
        self.resultChanged.emit()
        self._reset_stage_states()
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

    def _on_finished(self, exit_code, exit_status):
        stopped = self._stop_requested
        super()._on_finished(exit_code, exit_status)
        if self.status == "Completed":
            for stage in self._stage_states:
                self._set_stage_state(stage, "complete")
        elif stopped:
            self._mark_active_stage("stopped")
        else:
            self._mark_active_stage("failed")

    def _on_error(self, process_error):
        super()._on_error(process_error)
        if not self.running:
            self._mark_active_stage("failed")

    @Slot(result=bool)
    def openResultFolder(self):
        if not self._result_path:
            return False
        path = Path(self._result_path)
        return bool(path.is_dir() and QDesktopServices.openUrl(QUrl.fromLocalFile(str(path))))
