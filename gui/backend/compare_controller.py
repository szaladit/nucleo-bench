import os
from pathlib import Path
import sys

from PySide6.QtCore import Property, QProcess, QObject, Signal, Slot

from config.sys_config import COMPARISONS_ROOT, RUNS_ROOT


ROOT_DIR = Path(__file__).resolve().parents[2]


class CompareController(QObject):
    runningChanged = Signal()
    stateChanged = Signal()
    comparisonCompleted = Signal()

    def __init__(self, runs_root=RUNS_ROOT, output_root=COMPARISONS_ROOT, parent=None):
        super().__init__(parent)
        self._runs_root = (ROOT_DIR / runs_root).resolve()
        self._output_root = (ROOT_DIR / output_root).resolve()
        self._running = False
        self._status = "No comparison"
        self._report_text = ""
        self._report_html = ""
        self._report_path = ""
        self._error_message = ""
        self._baseline_name = ""
        self._candidate_name = ""
        self._display_title = "No comparison selected"
        self._output_buffer = ""
        self._process = QProcess(self)
        self._process.setProcessChannelMode(QProcess.MergedChannels)
        self._process.readyReadStandardOutput.connect(self._read_output)
        self._process.finished.connect(self._on_finished)
        self._process.errorOccurred.connect(self._on_error)

    @Property(bool, notify=runningChanged)
    def running(self):
        return self._running

    @Property(str, notify=stateChanged)
    def status(self):
        return self._status

    @Property(str, notify=stateChanged)
    def reportText(self):
        return self._report_text

    @Property(str, notify=stateChanged)
    def reportHtml(self):
        return self._report_html

    @Property(str, notify=stateChanged)
    def reportPath(self):
        return self._report_path

    @Property(str, notify=stateChanged)
    def errorMessage(self):
        return self._error_message

    @Property(str, notify=stateChanged)
    def comparisonTitle(self):
        return self._display_title

    def _set_running(self, value):
        value = bool(value)
        if value == self._running:
            return
        self._running = value
        self.runningChanged.emit()

    def _emit_state(self):
        self.stateChanged.emit()

    def _validated_run_paths(self, values):
        paths = []
        for value in values:
            path = Path(value)
            resolved = path.resolve(strict=True)
            if (
                resolved.parent != self._runs_root
                or not resolved.is_dir()
                or path.is_symlink()
            ):
                raise ValueError(f"Invalid run directory: {path}")
            paths.append(resolved)
        return paths

    @Slot("QVariantList", result=bool)
    def startComparison(self, run_paths):
        if self._running:
            return False
        run_paths = list(run_paths or [])
        if len(run_paths) != 2:
            self._error_message = "Select exactly two runs to compare."
            self._status = "Invalid selection"
            self._emit_state()
            return False
        try:
            baseline, candidate = self._validated_run_paths(run_paths)
        except (OSError, ValueError) as error:
            self._error_message = str(error)
            self._status = "Invalid selection"
            self._emit_state()
            return False

        self._baseline_name = baseline.name
        self._candidate_name = candidate.name
        self._display_title = f"{baseline.name} vs {candidate.name}"
        self._report_text = ""
        self._report_html = ""
        self._report_path = ""
        self._error_message = ""
        self._output_buffer = ""
        self._status = "Comparing"
        self._set_running(True)
        self._emit_state()

        self._process.setWorkingDirectory(str(ROOT_DIR))
        self._process.start(
            sys.executable,
            self._comparison_arguments(baseline, candidate),
        )
        return True

    def _comparison_arguments(self, baseline, candidate):
        arguments = [
            "tools/compare_runs.py",
            str(baseline),
            str(candidate),
        ]
        default_output_root = (ROOT_DIR / COMPARISONS_ROOT).resolve()
        if self._output_root != default_output_root:
            arguments.extend(["--output-dir", str(self._output_root)])
        return arguments

    def _reported_output_path(self):
        prefix = "Created comparison report:"
        for line in reversed(self._output_buffer.splitlines()):
            if not line.startswith(prefix):
                continue
            path = Path(line[len(prefix):].strip())
            if not path.is_absolute():
                path = ROOT_DIR / path
            resolved = path.resolve(strict=True)
            if (
                resolved.parent != self._output_root
                or resolved.suffix.lower() != ".md"
                or not resolved.is_file()
            ):
                raise ValueError(f"Invalid comparison report: {path}")
            return resolved
        raise ValueError("The comparison tool did not report an output file.")

    @staticmethod
    def _report_text_for_display(report_text):
        from gui.backend.comparison_report import normalize_report
        return normalize_report(report_text)

    @Slot(str, result=bool)
    def openReport(self, value):
        if self._running:
            return False
        path = Path(value)
        try:
            resolved = path.resolve(strict=True)
            if (
                resolved.parent != self._output_root
                or resolved.suffix.lower() != ".md"
                or not resolved.is_file()
                or path.is_symlink()
            ):
                raise ValueError(f"Invalid comparison report: {path}")
            report_text = self._report_text_for_display(
                resolved.read_text(encoding="utf-8")
            )
        except (OSError, ValueError) as error:
            self._status = "Open failed"
            self._error_message = str(error)
            self._emit_state()
            return False

        self._report_text = report_text
        self._report_html = self._markdown_to_html(report_text)
        self._report_path = os.path.normpath(str(resolved))
        self._display_title = resolved.stem
        self._error_message = ""
        self._status = "Opened"
        self._emit_state()
        return True

    @Slot()
    def closeReport(self):
        if self._running:
            return
        self._report_text = ""
        self._report_html = ""
        self._report_path = ""
        self._display_title = "No comparison selected"
        self._error_message = ""
        self._status = "No comparison selected"
        self._emit_state()

    def _read_output(self):
        value = bytes(self._process.readAllStandardOutput()).decode("utf-8", errors="replace")
        if value:
            self._output_buffer += value

    def _on_finished(self, exit_code, _exit_status):
        self._read_output()
        self._set_running(False)
        if exit_code == 0:
            try:
                output_path = self._reported_output_path()
                self._report_text = self._report_text_for_display(
                    output_path.read_text(encoding="utf-8")
                )
                self._report_html = self._markdown_to_html(self._report_text)
            except (OSError, ValueError) as error:
                self._status = "Failed"
                self._error_message = str(error)
            else:
                self._status = "Completed"
                self._report_path = os.path.normpath(str(output_path))
                self._error_message = ""
                self._emit_state()
                self.comparisonCompleted.emit()
                return
        else:
            self._status = "Failed"
            self._error_message = self._output_buffer.strip() or f"Comparison exited with code {exit_code}."
        self._emit_state()

    @staticmethod
    def _markdown_to_html(markdown_text):
        from gui.backend.comparison_report import render_report_html
        return render_report_html(markdown_text)

    def _on_error(self, process_error):
        if self._process.state() == QProcess.NotRunning:
            self._set_running(False)
            self._status = "Process error"
            self._error_message = str(process_error)
            self._emit_state()

    @Slot()
    def shutdown(self):
        if self._process.state() == QProcess.NotRunning:
            return
        self._process.terminate()
        if not self._process.waitForFinished(2000):
            self._process.kill()
            self._process.waitForFinished(2000)
