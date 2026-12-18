import codecs
import os
import re
import subprocess
import sys
import time
from pathlib import Path

from PySide6.QtCore import Property, QProcess, QTimer, QObject, Signal, Slot
from gui.backend.progress_timing import ProgressTiming


ROOT_DIR = Path(__file__).resolve().parents[2]
PROGRESS_PATTERN = re.compile(
    r"^(?P<label>.*?)\s+\[[#-]+\]\s+"
    r"(?P<percent>\d+(?:\.\d+)?)%\s+"
    r"\((?P<current>\d+)/(?P<total>\d+)\)"
    r"(?:\s+\|\s+(?P<detail>.*))?$"
)


class QueueController(QObject):
    runningChanged = Signal()
    statusChanged = Signal()
    progressChanged = Signal()
    estimatedTimeChanged = Signal()
    stageStatesChanged = Signal()
    configurationStatesChanged = Signal()

    def __init__(self, config_controller, log_model, parent=None):
        super().__init__(parent)
        self._config_controller = config_controller
        self._log_model = log_model
        self._running = False
        self._status = "Idle"
        self._progress_label = "Ready"
        self._progress_detail = "0 / 0 | Elapsed Time: --"
        self._progress_value = 0.0
        self._overall_progress_detail = "0 / 0"
        self._overall_progress_value = 0.0
        self._estimated_time_remaining = "--"
        self._stage_states = {
            "preprocess": "pending",
            "train": "pending",
            "eval": "pending",
        }
        self._stage_run_index = 0
        self._queue_started_at = None
        self._run_plans = []
        self._configuration_states = {}
        self._configuration_keys = {}
        config_controller.currentConfigChanged.connect(self._invalidate_changed_configurations)
        config_controller.tabsChanged.connect(self._invalidate_changed_configurations)
        self._run_index = 0
        self._current_epoch = 1
        self._epoch_run_index = -1
        self._completed_epochs = 0
        self._total_epochs = 0
        self._epoch_started = False
        self._row_timing = {key: ProgressTiming() for key in ("preprocess", "train", "epoch", "eval")}
        self._preprocess_operation = None
        self._active_progress_stage = None
        self._stage_progress = self._empty_stage_progress()
        self._output_buffer = ""
        self._output_decoder = codecs.getincrementaldecoder("utf-8")(errors="replace")
        self._stop_requested = False
        self._tree_killer = None
        self._eta_timer = QTimer(self)
        self._eta_timer.setInterval(1000)
        self._eta_timer.timeout.connect(self._update_estimated_time)
        self._eta_timer.timeout.connect(self.progressChanged.emit)
        self._process = QProcess(self)
        self._process.setProcessChannelMode(QProcess.MergedChannels)
        self._process.readyReadStandardOutput.connect(self._read_output)
        self._process.started.connect(self._on_started)
        self._process.finished.connect(self._on_finished)
        self._process.errorOccurred.connect(self._on_error)

    @Property(bool, notify=runningChanged)
    def running(self):
        return self._running

    @Property("QVariantMap", notify=configurationStatesChanged)
    def configurationStates(self):
        return dict(self._configuration_states)

    def _invalidate_changed_configurations(self):
        if self._running:
            return
        current = {plan["id"]: plan["configuration_key"]
                   for plan in self._config_controller.enabled_run_plans()}
        stale = [key for key in self._configuration_states
                 if current.get(key) != self._configuration_keys.get(key)]
        for key in stale:
            self._configuration_states.pop(key, None)
            self._configuration_keys.pop(key, None)
        if stale:
            self.configurationStatesChanged.emit()

    def _set_current_configuration_state(self, state):
        if self._run_index >= len(self._run_plans):
            return
        key = self._run_plans[self._run_index].get("id")
        if key is not None and self._configuration_states.get(key) != state:
            self._configuration_states[key] = state
            self.configurationStatesChanged.emit()

    @Property(str, notify=statusChanged)
    def status(self):
        return self._status

    @Property(str, notify=progressChanged)
    def progressLabel(self):
        return self._progress_label

    @Property(str, notify=progressChanged)
    def progressDetail(self):
        return self._progress_detail

    @Property(float, notify=progressChanged)
    def progressValue(self):
        return self._progress_value

    @Property(str, notify=progressChanged)
    def overallProgressDetail(self):
        return self._overall_progress_detail

    @Property(float, notify=progressChanged)
    def overallProgressValue(self):
        return self._overall_progress_value

    @Property(str, notify=progressChanged)
    def epochProgressDetail(self):
        if not self._total_epochs or not self._epoch_started:
            return "Waiting"
        return f"{self._completed_epochs} / {self._total_epochs}"

    @Property(float, notify=progressChanged)
    def epochProgressValue(self):
        return self._completed_epochs / self._total_epochs if self._total_epochs else 0.0

    @staticmethod
    def _empty_stage_progress():
        return {stage: {"detail": "Waiting", "value": 0.0}
                for stage in ("preprocess", "train", "eval")}

    @Property("QVariantMap", notify=progressChanged)
    def stageProgress(self):
        return {stage: {**progress, **self._row_timing[stage].snapshot()}
                for stage, progress in self._stage_progress.items()}

    @Property("QVariantMap", notify=progressChanged)
    def epochProgressTiming(self):
        return self._row_timing["epoch"].snapshot()

    def _set_stage_progress(self, stage, detail, value):
        self._stage_progress[stage] = {"detail": detail, "value": value}
        self.progressChanged.emit()

    def _sync_epoch_progress(self, completed=None):
        if self._run_index >= len(self._run_plans):
            return
        plan = self._run_plans[self._run_index]
        total = plan["epochs"] if "train" in plan["modes"] else 0
        if self._epoch_run_index != self._run_index:
            self._epoch_run_index = self._run_index
            self._completed_epochs = 0
        self._total_epochs = total
        if completed is not None:
            self._completed_epochs = max(self._completed_epochs, min(total, completed))
        self.progressChanged.emit()

    @Property(str, notify=estimatedTimeChanged)
    def estimatedTimeRemaining(self):
        return self._estimated_time_remaining

    @Property(str, notify=stageStatesChanged)
    def preprocessStageState(self):
        return self._stage_states["preprocess"]

    @Property(str, notify=stageStatesChanged)
    def trainingStageState(self):
        return self._stage_states["train"]

    @Property(str, notify=stageStatesChanged)
    def evaluationStageState(self):
        return self._stage_states["eval"]

    def _reset_stage_states(self, run_index=0):
        self._epoch_started = False
        self._row_timing = {key: ProgressTiming() for key in ("preprocess", "train", "epoch", "eval")}
        self._preprocess_operation = None
        self._stage_progress = self._empty_stage_progress()
        self._active_progress_stage = None
        if run_index < len(self._run_plans):
            for stage in self._stage_progress:
                if stage not in self._run_plans[run_index]["modes"]:
                    self._stage_progress[stage]["detail"] = "Not enabled"
        self.progressChanged.emit()
        changed = any(state != "pending" for state in self._stage_states.values())
        self._stage_states = {
            "preprocess": "pending",
            "train": "pending",
            "eval": "pending",
        }
        self._stage_run_index = run_index
        if changed:
            self.stageStatesChanged.emit()

    def _set_stage_states(self, updates):
        changed = False
        for stage, state in updates.items():
            if self._stage_states.get(stage) != state:
                self._stage_states[stage] = state
                changed = True
        if changed:
            self.stageStatesChanged.emit()

    def _set_active_stage(self, stage, local_value):
        if self._run_index >= len(self._run_plans):
            return
        if self._stage_run_index != self._run_index:
            self._reset_stage_states(self._run_index)
        modes = self._run_plans[self._run_index]["modes"]
        if stage not in modes:
            return
        stage_index = modes.index(stage)
        updates = {mode: "complete" for mode in modes[:stage_index]}
        updates[stage] = "complete" if local_value >= 1.0 else "running"
        self._set_stage_states(updates)

    def _complete_current_run_stages(self):
        if self._run_index >= len(self._run_plans):
            return
        self._set_stage_states({
            stage: "complete"
            for stage in self._run_plans[self._run_index]["modes"]
        })

    def _mark_active_stage_terminal(self, terminal_state):
        for timing in self._row_timing.values():
            timing.finish(completed=False)
        active = [
            stage for stage, state in self._stage_states.items()
            if state == "running"
        ]
        if not active and self._run_index < len(self._run_plans):
            modes = self._run_plans[self._run_index]["modes"]
            active = [
                stage for stage in modes
                if self._stage_states.get(stage) != "complete"
            ][:1]
            if not active and modes:
                active = [modes[-1]]
        self._set_stage_states({stage: terminal_state for stage in active})

    def _set_running(self, running):
        if running == self._running:
            return
        self._running = running
        self.runningChanged.emit()

    def _set_status(self, status):
        if status == self._status:
            return
        self._status = status
        self.statusChanged.emit()

    def _set_progress(self, label, detail, value):
        value = max(0.0, min(1.0, float(value)))
        if (
            label == self._progress_label
            and detail == self._progress_detail
            and value == self._progress_value
        ):
            return
        self._progress_label = label
        self._progress_detail = detail
        self._progress_value = value
        self.progressChanged.emit()

    def _set_overall_progress(self, detail, value, allow_decrease=False):
        value = max(0.0, min(1.0, float(value)))
        if not allow_decrease:
            value = max(self._overall_progress_value, value)
        if detail == self._overall_progress_detail and value == self._overall_progress_value:
            return
        self._overall_progress_detail = detail
        self._overall_progress_value = value
        self.progressChanged.emit()
        self._update_estimated_time()

    def _reset_overall_progress(self):
        self._set_overall_progress("0 / 0", 0.0, allow_decrease=True)

    def _set_estimated_time(self, value):
        if value == self._estimated_time_remaining:
            return
        self._estimated_time_remaining = value
        self.estimatedTimeChanged.emit()

    @staticmethod
    def _format_duration(seconds):
        seconds = max(0, int(round(seconds)))
        hours, remainder = divmod(seconds, 3600)
        minutes, seconds = divmod(remainder, 60)
        if hours:
            return f"~ {hours} h {minutes} m"
        if minutes:
            return f"~ {minutes} m {seconds} s"
        return f"~ {seconds} s"

    def _update_estimated_time(self):
        if not self._running or self._queue_started_at is None:
            return
        if self._overall_progress_value >= 1.0:
            self._set_estimated_time("~ 0s")
            return
        if self._overall_progress_value <= 0.001:
            self._set_estimated_time("Calculating...")
            return
        elapsed = time.monotonic() - self._queue_started_at
        remaining = elapsed * (
            (1.0 - self._overall_progress_value) / self._overall_progress_value
        )
        self._set_estimated_time(self._format_duration(remaining))

    def _total_stage_count(self):
        return sum(len(plan["modes"]) for plan in self._run_plans)

    def _completed_stages_before_current_run(self):
        return sum(len(plan["modes"]) for plan in self._run_plans[:self._run_index])

    @Slot(result=bool)
    def startQueue(self):
        if self._running:
            return False
        paths = self._config_controller.enabled_config_paths()
        if not paths:
            self._set_status("No enabled runs")
            return False
        self._log_model.append("\nStarting queue: " + ", ".join(Path(path).stem for path in paths) + "\n")
        self._output_buffer = ""
        self._output_decoder.reset()
        self._stop_requested = False
        self._run_plans = self._config_controller.enabled_run_plans()
        self._configuration_states = {plan["id"]: "queued" for plan in self._run_plans}
        self._configuration_keys = {plan["id"]: plan["configuration_key"] for plan in self._run_plans}
        self.configurationStatesChanged.emit()
        self._run_index = 0
        self._reset_stage_states()
        self._current_epoch = 1
        self._epoch_run_index = -1
        self._sync_epoch_progress()
        self._queue_started_at = time.monotonic()
        self._set_estimated_time("Calculating...")
        total_stages = self._total_stage_count()
        self._set_overall_progress(
            f"0 / {total_stages}",
            0.0,
            allow_decrease=True,
        )
        self._set_progress("Starting", "Preparing enabled configurations", 0.0)
        self._set_status("Starting")
        self._set_running(True)
        self._eta_timer.start()
        self._process.setWorkingDirectory(str(ROOT_DIR))
        self._process.start(sys.executable, ["tools/run_queue.py", *paths])
        return True

    @Slot()
    def stopQueue(self):
        if not self._running:
            return
        if self._stop_requested:
            return
        self._stop_requested = True
        for timing in self._row_timing.values():
            timing.finish(completed=False)
        self._set_status("Stopping")
        self._set_progress("Stopping", "Terminating the active run", self._progress_value)
        self._reset_overall_progress()
        self._log_model.append("\nStop requested.\n")
        if os.name == "nt" and self._process.processId():
            try:
                self._tree_killer = subprocess.Popen(
                    ["taskkill", "/PID", str(self._process.processId()), "/T", "/F"],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                )
            except OSError:
                self._process.terminate()
        else:
            self._process.terminate()
        QTimer.singleShot(1500, self._force_stop)

    def _force_stop(self):
        if self._stop_requested and self._process.state() != QProcess.NotRunning:
            self._process.kill()

    @Slot()
    def shutdown(self):
        """Synchronously stop the complete queue process tree before GUI exit."""
        if self._process.state() == QProcess.NotRunning:
            return

        self._stop_requested = True
        self._eta_timer.stop()
        process_id = self._process.processId()
        if os.name == "nt" and process_id:
            creation_flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
            try:
                subprocess.run(
                    ["taskkill", "/PID", str(process_id), "/T", "/F"],
                    check=False,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    timeout=10,
                    creationflags=creation_flags,
                )
            except (OSError, subprocess.TimeoutExpired):
                self._process.kill()
        else:
            self._process.terminate()

        if not self._process.waitForFinished(3000):
            self._process.kill()
            self._process.waitForFinished(3000)

    def _read_output(self):
        output = self._output_decoder.decode(bytes(self._process.readAllStandardOutput()))
        if output:
            self._consume_output(output)

    def _consume_output(self, output, final=False):
        self._output_buffer += output
        log_parts = []
        start = 0
        for match in re.finditer(r"\r\n|\r|\n", self._output_buffer):
            line = self._output_buffer[start:match.start()]
            separator = match.group(0)
            if line:
                if not self._consume_progress_line(line):
                    if not self._consume_status_line(line):
                        log_parts.append(line + ("\n" if separator else ""))
            elif separator == "\n":
                log_parts.append("\n")
            start = match.end()
        self._output_buffer = self._output_buffer[start:]

        # Progress output is flushed without a newline. Preview the pending
        # record so the GUI updates immediately while retaining it until the
        # next carriage return completes the record.
        if self._output_buffer:
            self._consume_progress_line(self._output_buffer)

        if final and self._output_buffer:
            if not self._consume_progress_line(self._output_buffer):
                if not self._consume_status_line(self._output_buffer):
                    log_parts.append(self._output_buffer)
            self._output_buffer = ""
        if log_parts:
            self._log_model.append("".join(log_parts))

    def _consume_progress_line(self, line):
        match = PROGRESS_PATTERN.match(line.strip())
        if match is None:
            return False
        current = int(match.group("current"))
        total = int(match.group("total"))
        percent = float(match.group("percent"))
        detail_parts = [f"{current} / {total}"]
        if match.group("detail"):
            detail_parts.append(match.group("detail"))
        self._set_progress(
            match.group("label").strip(),
            " | ".join(detail_parts),
            percent / 100.0,
        )
        label = match.group("label").strip()
        stage = self._active_progress_stage
        if label == "Training batches":
            stage = "train"
        elif label in {"Evaluation", "Threshold search", "Final metrics"}:
            stage = "eval"
        elif label.startswith("Preprocessing "):
            stage = "preprocess"
        self._update_overall_progress(match.group("label").strip(), percent / 100.0)
        if stage is not None:
            value = current / total if total else 1.0
            if stage == "eval" and label in {"Evaluation", "Threshold search", "Final metrics"}:
                value = (("Evaluation", "Threshold search", "Final metrics").index(label) + value) / 3
            elapsed_match = re.search(r"Elapsed Time:\s*(?:(\d+)h\s*)?(?:(\d+)m\s*)?([\d.]+)s", match.group("detail") or "")
            elapsed = None
            if elapsed_match:
                hours, minutes, seconds = elapsed_match.groups()
                elapsed = int(hours or 0) * 3600 + int(minutes or 0) * 60 + float(seconds)
            detail = f"{current} / {total}"
            if stage == "preprocess":
                operation = re.sub(r"^Preprocessing\s*", "", label).strip()
                detail = f"{operation} | {detail}" if operation else detail
                if label != self._preprocess_operation or value < self._row_timing[stage].fraction:
                    self._row_timing[stage].start(elapsed or 0.0)
                    self._preprocess_operation = label
            elif stage == "eval" and label != "Evaluation":
                detail = f"{label} | {detail}"
            self._row_timing[stage].update(value, elapsed if stage != "eval" else None)
            if stage == "train":
                self._epoch_started = True
                epoch_fraction = ((self._current_epoch - 1) + current / total) / self._total_epochs if total and self._total_epochs else 0.0
                self._row_timing["epoch"].update(epoch_fraction)
            self._set_stage_progress(stage, detail, value)
        return True

    def _consume_status_line(self, line):
        stripped = line.strip()
        stage_match = re.match(
            r"^PIPELINE_STAGE\|(preprocess|train|eval)\|(started|completed)$",
            stripped,
        )
        if stage_match:
            stage, event = stage_match.groups()
            if self._stage_run_index != self._run_index:
                self._reset_stage_states(self._run_index)
            self._sync_epoch_progress()
            if event == "started":
                self._set_current_configuration_state("running")
                self._row_timing[stage].start()
                if stage == "train":
                    self._epoch_started = True
                    self._row_timing["epoch"].start()
                self._active_progress_stage = stage
                self._set_stage_progress(stage, "Starting", 0.0)
                self._set_active_stage(stage, 0.0)
            else:
                self._row_timing[stage].finish()
                if stage == "train":
                    self._row_timing["epoch"].finish()
                self._set_stage_progress(stage, "Completed", 1.0)
                self._active_progress_stage = None
                self._set_stage_states({stage: "complete"})
                if stage == "train":
                    self._sync_epoch_progress(self._total_epochs)
            return True
        epoch_match = re.match(r"^Epoch:\s+(\d+)$", stripped)
        if epoch_match:
            self._epoch_started = True
            self._row_timing["train"].start()
            if self._row_timing["epoch"].started_at is None:
                self._row_timing["epoch"].start()
            self._current_epoch = max(1, int(epoch_match.group(1)))
            self._sync_epoch_progress(self._current_epoch - 1)
        elif stripped == "End of run.":
            if self._run_index < len(self._run_plans):
                self._set_current_configuration_state("completed")
                self._complete_current_run_stages()
                completed = (
                    self._completed_stages_before_current_run()
                    + len(self._run_plans[self._run_index]["modes"])
                )
                total = self._total_stage_count()
                self._set_overall_progress(
                    f"{completed} / {total}",
                    completed / total if total else 1.0,
                )
                self._run_index += 1
                self._current_epoch = 1
        return False

    def _update_overall_progress(self, label, local_value):
        if self._run_index >= len(self._run_plans):
            return
        if label == "Training batches":
            self._sync_epoch_progress(
                self._current_epoch - 1 + int(local_value >= 1.0)
            )
        plan = self._run_plans[self._run_index]
        modes = plan["modes"]
        if label == "Training batches":
            stage = "train"
            local_value = (
                (self._current_epoch - 1) + local_value
            ) / plan["epochs"]
        elif label in {"Evaluation", "Threshold search", "Final metrics"}:
            stage = "eval"
            phase_index = {
                "Evaluation": 0,
                "Threshold search": 1,
                "Final metrics": 2,
            }[label]
            local_value = (phase_index + local_value) / 3.0
        elif label.startswith("Preprocessing ") and label.endswith(" Dataset"):
            stage = "preprocess"
        else:
            return

        if stage not in modes:
            return
        self._set_active_stage(stage, local_value)
        stage_number = self._completed_stages_before_current_run() + modes.index(stage)
        total = self._total_stage_count()
        overall_value = (stage_number + local_value) / total if total else 1.0
        self._set_overall_progress(
            f"{stage_number + 1} / {total}",
            overall_value,
        )

    def _on_started(self):
        self._set_current_configuration_state("running")
        self._set_status("Running")

    def _on_finished(self, exit_code, _exit_status):
        self._read_output()
        remaining_output = self._output_decoder.decode(b"", final=True)
        self._consume_output(remaining_output, final=True)
        self._eta_timer.stop()
        self._set_running(False)
        if self._stop_requested:
            self._set_current_configuration_state("stopped")
            self._mark_active_stage_terminal("stopped")
            self._set_status("Stopped")
            self._set_progress("Stopped", "Execution was stopped by the user", 0.0)
            self._reset_overall_progress()
            self._set_estimated_time("--")
        elif exit_code == 0:
            for timing in self._row_timing.values():
                timing.finish()
            self._set_status("Completed")
            total = self._total_stage_count()
            self._set_overall_progress(
                f"{total} / {total}",
                1.0,
            )
            self._set_estimated_time("~ 0s")
        else:
            self._set_current_configuration_state("failed")
            self._mark_active_stage_terminal("failed")
            self._set_status(f"Failed ({exit_code})")
            self._set_progress("Failed", f"Process exited with code {exit_code}", self._progress_value)
            self._set_estimated_time("--")

    def _on_error(self, process_error):
        self._log_model.append(f"\nProcess error: {process_error}\n")
        if self._process.state() == QProcess.NotRunning:
            self._set_current_configuration_state("stopped" if self._stop_requested else "failed")
            self._mark_active_stage_terminal("failed")
            self._eta_timer.stop()
            self._set_running(False)
            self._set_status("Process error")
            self._set_progress("Process error", str(process_error), self._progress_value)
            self._set_estimated_time("--")
