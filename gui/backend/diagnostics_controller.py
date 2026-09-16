import re

from PySide6.QtCore import Property, Signal, Slot

from gui.backend.tool_process_controller import ToolProcessController


STATUS_PATTERN = re.compile(
    r"^(?P<label>[^:]+):\s+(?P<status>OK|WARNING|ERROR|MISSING|missing|error)"
    r"(?:\s+-\s+(?P<detail>.*))?$",
    re.IGNORECASE,
)
SYSTEM_INFO_PATTERN = re.compile(
    r"^SYSTEM_INFO\|(?P<label>[^|]+)\|(?P<value>.*)$"
)


class DiagnosticsController(ToolProcessController):
    diagnosticsChanged = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._items = []
        self._system_info = []
        self._overall_status = "Not checked"

    @Property("QVariantList", notify=diagnosticsChanged)
    def items(self):
        return self._items

    @Property(str, notify=diagnosticsChanged)
    def overallStatus(self):
        return self._overall_status

    @Property("QVariantList", notify=diagnosticsChanged)
    def systemInfo(self):
        return self._system_info

    @Slot(result=bool)
    def startDiagnostics(self):
        self._items = []
        self._system_info = []
        self._overall_status = "Checking"
        self.diagnosticsChanged.emit()
        return self._start_tool(["tools/system_check.py"])

    def _handle_success(self, output):
        items = []
        system_info = []
        for line in output.splitlines():
            stripped = line.strip()
            system_match = SYSTEM_INFO_PATTERN.match(stripped)
            if system_match:
                system_info.append({
                    "label": system_match.group("label").strip(),
                    "value": system_match.group("value").strip(),
                })
                continue
            match = STATUS_PATTERN.match(stripped)
            if not match:
                continue
            status = match.group("status").upper()
            if status == "MISSING":
                status = "ERROR"
            items.append({
                "label": match.group("label").strip(),
                "status": status,
                "detail": (match.group("detail") or "").strip(),
            })
        self._items = items
        self._system_info = system_info
        statuses = {item["status"] for item in items}
        if "ERROR" in statuses:
            self._overall_status = "Issues found"
        elif "WARNING" in statuses:
            self._overall_status = "Warnings"
        else:
            self._overall_status = "Healthy"
        self.diagnosticsChanged.emit()
