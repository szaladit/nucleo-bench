import os
import json
from pathlib import Path
import re

from PySide6.QtCore import Property, Signal, Slot

from config.sys_config import (
    CHECKPOINT_FILENAME,
    CONFIG_SNAPSHOT_FILENAME,
    DATASET_ROOT,
    RUNS_ROOT,
    SUMMARY_FILENAME,
)
from gui.backend.tool_process_controller import ROOT_DIR, ToolProcessController
from pipeline.image_processing.settings import uses_otsu
from pipeline.postprocessing.postprocessor import resolve_postprocessing_name


class TestController(ToolProcessController):
    resultChanged = Signal()
    sourceChanged = Signal()
    stageStatesChanged = Signal()

    _DATASET_DIRECTORIES = {
        "consep": "ConSep",
        "monuseg": "MoNuSeg",
        "monusac": "MoNuSAC",
        "cpm17": "cpm17",
        "pannuke": "PanNuke",
        "lizard": "Lizard",
        "nuinsseg": "NuInsSeg",
    }

    def __init__(self, runs_root=RUNS_ROOT, dataset_root=DATASET_ROOT, parent=None):
        super().__init__(parent)
        root = Path(runs_root)
        self._runs_root = root.resolve() if root.is_absolute() else (ROOT_DIR / root).resolve()
        datasets = Path(dataset_root)
        self._dataset_root = (
            datasets.resolve() if datasets.is_absolute() else (ROOT_DIR / datasets).resolve()
        )
        self._result_path = ""
        self._source_path = ""
        self._source_details = {}
        self._source_readiness = {}
        self._source_ready = False
        self._source_message = "Select an evaluated run."
        self._prior_test_count = 0
        self._stage_states = {
            "prepare": "pending",
            "inference": "pending",
            "output": "pending",
        }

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

    @Property(int, notify=sourceChanged)
    def priorTestCount(self):
        return self._prior_test_count

    @Property(str, notify=stageStatesChanged)
    def preparationStageState(self):
        return self._stage_states["prepare"]

    @Property(str, notify=stageStatesChanged)
    def inferenceStageState(self):
        return self._stage_states["inference"]

    @Property(str, notify=stageStatesChanged)
    def outputStageState(self):
        return self._stage_states["output"]

    @staticmethod
    def _read_json(path):
        with open(path, encoding="utf-8") as json_file:
            value = json.load(json_file)
        if not isinstance(value, dict):
            raise ValueError(f"Expected a JSON object in: {path}")
        return value

    def _dataset_available(self, dataset_name):
        name = str(dataset_name or "").lower()
        if name == "all_dataset":
            return all(
                (self._dataset_root / directory).is_dir()
                for directory in self._DATASET_DIRECTORIES.values()
            )
        directory = self._DATASET_DIRECTORIES.get(name)
        return bool(directory and (self._dataset_root / directory).is_dir())

    def _count_prior_tests(self, source_name):
        count = 0
        if not self._runs_root.is_dir():
            return count
        for run_dir in self._runs_root.iterdir():
            summary_path = run_dir / SUMMARY_FILENAME
            if not run_dir.is_dir() or run_dir.is_symlink() or not summary_path.is_file():
                continue
            try:
                summary = self._read_json(summary_path)
            except (OSError, ValueError, json.JSONDecodeError):
                continue
            if summary.get("tested_from_run") == source_name:
                count += 1
        return count

    def _clear_source(self, message):
        self._source_path = ""
        self._source_details = {}
        self._source_readiness = {
            "config": False,
            "checkpoint": False,
            "threshold": False,
            "dataset": False,
        }
        self._source_ready = False
        self._source_message = message
        self._prior_test_count = 0
        self.sourceChanged.emit()

    @Slot(str)
    def inspectSource(self, run_path):
        if not str(run_path or "").strip():
            self._clear_source("Select an evaluated run.")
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
        summary = {}
        config = {}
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
        try:
            threshold_text = f"{float(threshold):.4f}"
            threshold_ready = True
        except (TypeError, ValueError):
            threshold_text = "Unavailable"
            threshold_ready = False
        if uses_otsu(config, resolve_postprocessing_name(config)):
            threshold_text = "Otsu per image"
        dataset_name = config.get("eval_dataset", "")
        dataset_ready = config_ready and self._dataset_available(dataset_name)
        use_tiling = bool(config.get("use_tiling", False))
        tiling = "Disabled"
        if use_tiling:
            tiling = (
                f"{config.get('tiling_strategy', 'overlap_average')} / "
                f"{config.get('tile_size', '?')} px input / "
                f"{config.get('tile_output_size', config.get('tile_size', '?'))} px output / "
                f"{config.get('tile_stride', '?')} px stride"
            )

        readiness = {
            "config": config_ready,
            "checkpoint": checkpoint_ready,
            "threshold": threshold_ready,
            "dataset": dataset_ready,
        }
        self._source_path = str(run)
        self._source_details = {
            "name": run.name,
            "model": config.get("model", summary.get("model", "Unavailable")),
            "dataset": dataset_name or "Unavailable",
            "threshold": threshold_text,
            "postprocessing": config.get("postprocessing", "Automatic"),
            "tiling": tiling,
            "splitStrategy": config.get("split_strategy", "official"),
        }
        self._source_readiness = readiness
        self._source_ready = all(readiness.values())
        self._prior_test_count = self._count_prior_tests(run.name)
        if errors:
            self._source_message = errors[0]
        elif self._source_ready:
            self._source_message = "Ready for final test."
        elif not dataset_ready and dataset_name:
            self._source_message = f"Raw dataset is unavailable: {dataset_name}"
        else:
            self._source_message = "The selected run is missing required test artifacts."
        self.sourceChanged.emit()

    def _reset_stage_states(self):
        changed = any(value != "pending" for value in self._stage_states.values())
        self._stage_states = {"prepare": "pending", "inference": "pending", "output": "pending"}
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
            active = ["output"]
        for stage in active:
            self._set_stage_state(stage, state)

    def _consume_progress_line(self, line):
        marker = re.match(
            r"^TEST_STAGE\|(prepare|inference|output)\|(started|completed)$",
            line.strip(),
        )
        if marker:
            stage, event = marker.groups()
            self._set_stage_state(stage, "running" if event == "started" else "complete")
            return True
        return super()._consume_progress_line(line)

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
        self.inspectSource(run_path)
        if not self._source_ready:
            return self._validation_error(self._source_message)
        run = Path(self._source_path)
        self._result_path = ""
        self.resultChanged.emit()
        self._reset_stage_states()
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
                self.inspectSource(self._source_path)
                return
        raise ValueError("The test tool did not report the created run directory.")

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
