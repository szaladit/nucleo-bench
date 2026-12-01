"""Browse completed exports without depending on the source run still existing."""

from datetime import datetime
import json
from pathlib import Path

from PySide6.QtCore import QAbstractListModel, QModelIndex, Property, Qt, QUrl, Signal, Slot

from config.sys_config import EXPORTED_RUNS_ROOT

ROOT_DIR = Path(__file__).resolve().parents[2]


class ExportedRunListModel(QAbstractListModel):
    FIELDS = ("exportName", "exportPath", "modelName", "sourceRun", "inputShape",
              "verification", "modified", "fileSize", "folderUrl", "detailsText")
    countChanged = Signal()

    def __init__(self, root=EXPORTED_RUNS_ROOT, parent=None, auto_refresh=True):
        super().__init__(parent)
        root = Path(root)
        self._root = (root if root.is_absolute() else ROOT_DIR / root).resolve()
        self._items = []
        if auto_refresh:
            self.refresh()

    def roleNames(self):
        return {Qt.UserRole + i + 1: field.encode() for i, field in enumerate(self.FIELDS)}

    def rowCount(self, parent=QModelIndex()):
        return 0 if parent.isValid() else len(self._items)

    def data(self, index, role=Qt.DisplayRole):
        if not index.isValid() or not 0 <= index.row() < len(self._items):
            return None
        field = self.roleNames().get(role)
        return self._items[index.row()].get(field.decode()) if field else None

    @Property(int, notify=countChanged)
    def count(self):
        return len(self._items)

    @Property(str, constant=True)
    def rootUrl(self):
        return QUrl.fromLocalFile(str(self._root)).toString()

    @Slot()
    def refresh(self):
        items = []
        if self._root.is_dir():
            for path in self._root.iterdir():
                if path.is_symlink() or not path.is_dir() or not path.name.endswith("_ONNX"):
                    continue
                model = path / "model.onnx"
                metadata = path / "metadata.json"
                if not model.is_file():
                    continue
                try:
                    if metadata.is_file():
                        # Existing multi-file exports remain browsable without migration.
                        details = json.loads(metadata.read_text(encoding="utf-8"))
                    else:
                        from pipeline.export.onnx_metadata import read_export_metadata
                        try:
                            details = read_export_metadata(model)
                        except (OSError, ValueError, ImportError):
                            continue
                    if not isinstance(details, dict):
                        raise ValueError("Metadata must be an object")
                    shape = details.get("input", {}).get("shape", [])
                    verification = details.get("verification", {}).get("status", "Unknown")
                    model_name = str(details.get("model", "Unknown"))
                    source_run = str(details.get("source_run", "Unknown"))
                    details_text = json.dumps(details, ensure_ascii=False, indent=2)
                except (OSError, ValueError, TypeError, AttributeError, ImportError) as error:
                    shape, verification, model_name, source_run = [], "Invalid metadata", "Unknown", "Unknown"
                    details_text = f"Could not read export metadata: {error}"
                try:
                    stat = model.stat()
                except OSError:
                    continue
                items.append({
                    "exportName": path.name, "exportPath": str(path.resolve()),
                    "modelName": model_name, "sourceRun": source_run,
                    "inputShape": " × ".join(map(str, shape)) if isinstance(shape, list) else "Unknown",
                    "verification": str(verification),
                    "modified": datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M"),
                    "fileSize": f"{stat.st_size / (1024 * 1024):.1f} MB",
                    "folderUrl": QUrl.fromLocalFile(str(path.resolve())).toString(),
                    "detailsText": details_text,
                    "timestamp": stat.st_mtime_ns,
                })
        items.sort(key=lambda item: (item["timestamp"], item["exportName"]), reverse=True)
        self.beginResetModel()
        self._items = items
        self.endResetModel()
        self.countChanged.emit()
