import codecs
import os
from pathlib import Path
import re
import subprocess
import sys

from PySide6.QtCore import (
    Property,
    QProcess,
    QProcessEnvironment,
    QTimer,
    QObject,
    Signal,
    Slot,
)


ROOT_DIR = Path(__file__).resolve().parents[2]
PROGRESS_PATTERN = re.compile(
    r"^(?P<label>.*?)\s+\[[#-]+\]\s+"
    r"(?P<percent>\d+(?:\.\d+)?)%\s+"
    r"\((?P<current>\d+)/(?P<total>\d+)\)"
    r"(?:\s+\|\s+(?P<detail>.*))?$"
)


class ToolProcessController(QObject):
    runningChanged = Signal()
    statusChanged = Signal()
    outputChanged = Signal()
    progressChanged = Signal()
    errorChanged = Signal()
    executionCompleted = Signal(bool)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._running = False
        self._status = "Idle"
        self._output_text = ""
        self._progress_label = "Ready"
        self._progress_detail = "0 / 0 | Elapsed Time: --"
        self._progress_value = 0.0
        self._error_message = ""
        self._output_buffer = ""
        self._raw_output = ""
        self._stop_requested = False
        self._tree_killer = None
        self._decoder = codecs.getincrementaldecoder("utf-8")(errors="replace")
        self._process = QProcess(self)
        self._process.setProcessChannelMode(QProcess.MergedChannels)
        environment = QProcessEnvironment.systemEnvironment()
        environment.insert("PYTHONUNBUFFERED", "1")
        self._process.setProcessEnvironment(environment)
        self._process.readyReadStandardOutput.connect(self._read_output)
        self._process.started.connect(lambda: self._set_status("Running"))
        self._process.finished.connect(self._on_finished)
        self._process.errorOccurred.connect(self._on_error)

    @Property(bool, notify=runningChanged)
    def running(self):
        return self._running

    @Property(str, notify=statusChanged)
    def status(self):
        return self._status

    @Property(str, notify=outputChanged)
    def outputText(self):
        return self._output_text

    @Property(str, notify=progressChanged)
    def progressLabel(self):
        return self._progress_label

    @Property(str, notify=progressChanged)
    def progressDetail(self):
        return self._progress_detail

    @Property(float, notify=progressChanged)
    def progressValue(self):
        return self._progress_value

    @Property(str, notify=errorChanged)
    def errorMessage(self):
        return self._error_message

    def _set_running(self, value):
        value = bool(value)
        if value == self._running:
            return
        self._running = value
        self.runningChanged.emit()

    def _set_status(self, value):
        if value == self._status:
            return
        self._status = value
        self.statusChanged.emit()

    def _set_error(self, value):
        if value == self._error_message:
            return
        self._error_message = value
        self.errorChanged.emit()

    def _set_progress(self, label, detail, value):
        self._progress_label = label
        self._progress_detail = detail
        self._progress_value = max(0.0, min(1.0, float(value)))
        self.progressChanged.emit()

    def _append_output(self, value):
        if not value:
            return
        self._output_text += value
        self.outputChanged.emit()

    def _validation_error(self, message):
        self._set_error(message)
        self._set_status("Invalid input")
        return False

    def _start_tool(self, arguments):
        if self._running:
            return False
        self._output_text = ""
        self.outputChanged.emit()
        self._output_buffer = ""
        self._raw_output = ""
        self._decoder.reset()
        self._stop_requested = False
        self._set_error("")
        self._set_progress("Starting", "Preparing execution", 0.0)
        self._set_status("Starting")
        self._set_running(True)
        self._process.setWorkingDirectory(str(ROOT_DIR))
        self._process.start(sys.executable, list(arguments))
        return True

    def _read_output(self):
        output = self._decoder.decode(bytes(self._process.readAllStandardOutput()))
        if output:
            self._raw_output += output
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
                    log_parts.append(line + ("\n" if separator else ""))
            elif separator == "\n":
                log_parts.append("\n")
            start = match.end()
        self._output_buffer = self._output_buffer[start:]
        if self._output_buffer:
            self._consume_progress_line(self._output_buffer)
        if final and self._output_buffer:
            if not self._consume_progress_line(self._output_buffer):
                log_parts.append(self._output_buffer)
            self._output_buffer = ""
        if log_parts:
            self._append_output("".join(log_parts))

    def _consume_progress_line(self, line):
        match = PROGRESS_PATTERN.match(line.strip())
        if match is None:
            return False
        current = int(match.group("current"))
        total = int(match.group("total"))
        detail = f"{current} / {total}"
        if match.group("detail"):
            detail += f" | {match.group('detail')}"
        self._set_progress(
            match.group("label").strip(),
            detail,
            float(match.group("percent")) / 100.0,
        )
        return True

    def _handle_success(self, _output):
        return None

    def _on_finished(self, exit_code, _exit_status):
        self._read_output()
        remaining = self._decoder.decode(b"", final=True)
        if remaining:
            self._raw_output += remaining
        self._consume_output(remaining, final=True)
        self._set_running(False)
        succeeded = not self._stop_requested and exit_code == 0
        if self._stop_requested:
            self._set_status("Stopped")
            self._set_progress("Stopped", "Execution was stopped by the user", 0.0)
        elif exit_code == 0:
            try:
                self._handle_success(self._raw_output)
            except (OSError, ValueError) as error:
                succeeded = False
                self._set_error(str(error))
                self._set_status("Failed")
            else:
                self._set_status("Completed")
                self._set_progress(
                    self._progress_label,
                    self._progress_detail,
                    1.0,
                )
        else:
            message = self._output_text.strip() or f"Process exited with code {exit_code}."
            self._set_error(message)
            self._set_status(f"Failed ({exit_code})")
        self.executionCompleted.emit(succeeded)

    def _on_error(self, process_error):
        if self._process.state() != QProcess.NotRunning:
            return
        self._set_running(False)
        self._set_error(str(process_error))
        self._set_status("Process error")

    @Slot()
    def clearOutput(self):
        self._output_text = ""
        self.outputChanged.emit()

    @Slot()
    def stop(self):
        if not self._running or self._stop_requested:
            return
        self._stop_requested = True
        self._set_status("Stopping")
        self._terminate_process_tree(asynchronous=True)
        QTimer.singleShot(1500, self._force_stop)

    def _terminate_process_tree(self, asynchronous):
        process_id = self._process.processId()
        if os.name == "nt" and process_id:
            command = ["taskkill", "/PID", str(process_id), "/T", "/F"]
            options = {
                "stdout": subprocess.DEVNULL,
                "stderr": subprocess.DEVNULL,
                "creationflags": getattr(subprocess, "CREATE_NO_WINDOW", 0),
            }
            try:
                if asynchronous:
                    self._tree_killer = subprocess.Popen(command, **options)
                else:
                    subprocess.run(command, check=False, timeout=10, **options)
            except (OSError, subprocess.TimeoutExpired):
                self._process.kill()
        else:
            self._process.terminate()

    def _force_stop(self):
        if self._stop_requested and self._process.state() != QProcess.NotRunning:
            self._process.kill()

    @Slot()
    def shutdown(self):
        if self._process.state() == QProcess.NotRunning:
            return
        self._stop_requested = True
        self._terminate_process_tree(asynchronous=False)
        if not self._process.waitForFinished(3000):
            self._process.kill()
            self._process.waitForFinished(3000)
