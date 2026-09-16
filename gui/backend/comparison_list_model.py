from datetime import datetime
import os
from pathlib import Path

from PySide6.QtCore import QAbstractListModel, QModelIndex, Property, Qt, Signal, Slot

from config.sys_config import COMPARISONS_ROOT


ROOT_DIR = Path(__file__).resolve().parents[2]


class ComparisonListModel(QAbstractListModel):
    NameRole = Qt.UserRole + 1
    PathRole = Qt.UserRole + 2
    ModifiedRole = Qt.UserRole + 3
    SizeRole = Qt.UserRole + 4
    SelectedRole = Qt.UserRole + 5

    countChanged = Signal()
    selectionChanged = Signal()
    operationMessageChanged = Signal()

    def __init__(self, root=COMPARISONS_ROOT, parent=None):
        super().__init__(parent)
        root_path = Path(root)
        self._root = (
            root_path.resolve()
            if root_path.is_absolute()
            else (ROOT_DIR / root_path).resolve()
        )
        self._items = []
        self._operation_message = ""
        self.refresh()

    def roleNames(self):
        return {
            self.NameRole: b"name",
            self.PathRole: b"reportPath",
            self.ModifiedRole: b"modified",
            self.SizeRole: b"fileSize",
            self.SelectedRole: b"selected",
        }

    def rowCount(self, parent=QModelIndex()):
        return 0 if parent.isValid() else len(self._items)

    def data(self, index, role=Qt.DisplayRole):
        if not index.isValid() or not 0 <= index.row() < len(self._items):
            return None
        item = self._items[index.row()]
        return {
            self.NameRole: item["name"],
            self.PathRole: item["path"],
            self.ModifiedRole: item["modified"],
            self.SizeRole: item["size"],
            self.SelectedRole: item["selected"],
        }.get(role)

    @Property(int, notify=countChanged)
    def count(self):
        return len(self._items)

    @Property(int, notify=selectionChanged)
    def selectedCount(self):
        return sum(item["selected"] for item in self._items)

    @Property("QVariantList", notify=selectionChanged)
    def selectedPaths(self):
        return [item["path"] for item in self._items if item["selected"]]

    @Property(str, notify=operationMessageChanged)
    def operationMessage(self):
        return self._operation_message

    def _set_operation_message(self, value):
        if value == self._operation_message:
            return
        self._operation_message = value
        self.operationMessageChanged.emit()

    @Slot()
    def refresh(self):
        selected_paths = {
            item["path"] for item in self._items if item.get("selected", False)
        }
        items = []
        if self._root.is_dir():
            paths = sorted(
                (
                    path for path in self._root.iterdir()
                    if path.is_file()
                    and not path.is_symlink()
                    and path.suffix.lower() == ".md"
                ),
                key=lambda path: path.stat().st_mtime,
                reverse=True,
            )
            for path in paths:
                stat = path.stat()
                resolved_path = os.path.normpath(str(path.resolve()))
                items.append({
                    "name": path.stem,
                    "path": resolved_path,
                    "modified": datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M"),
                    "size": self._format_size(stat.st_size),
                    "selected": resolved_path in selected_paths,
                })
        self.beginResetModel()
        self._items = items
        self.endResetModel()
        self.countChanged.emit()
        self.selectionChanged.emit()

    @Slot(int)
    def toggleSelected(self, row):
        if not 0 <= row < len(self._items):
            return
        self._items[row]["selected"] = not self._items[row]["selected"]
        model_index = self.index(row, 0)
        self.dataChanged.emit(model_index, model_index, [self.SelectedRole])
        self.selectionChanged.emit()

    @Slot()
    def clearSelection(self):
        changed_rows = []
        for row, item in enumerate(self._items):
            if item["selected"]:
                item["selected"] = False
                changed_rows.append(row)
        for row in changed_rows:
            model_index = self.index(row, 0)
            self.dataChanged.emit(model_index, model_index, [self.SelectedRole])
        if changed_rows:
            self.selectionChanged.emit()

    def _delete_paths(self, paths):
        deleted = 0
        errors = []
        for value in list(paths):
            path = Path(value)
            try:
                resolved = path.resolve(strict=True)
                if (
                    resolved.parent != self._root
                    or not resolved.is_file()
                    or resolved.suffix.lower() != ".md"
                    or path.is_symlink()
                ):
                    raise ValueError("path is not a direct comparison report")
                resolved.unlink()
                deleted += 1
            except (OSError, ValueError) as error:
                errors.append(f"{path.name}: {error}")

        self.refresh()
        if errors:
            self._set_operation_message(
                f"Deleted {deleted} report(s); {len(errors)} could not be deleted."
            )
        else:
            self._set_operation_message(f"Deleted {deleted} report(s).")
        return deleted

    @Slot(result=int)
    def deleteSelected(self):
        return self._delete_paths(
            item["path"] for item in self._items if item["selected"]
        )

    @Slot(result=int)
    def deleteAll(self):
        return self._delete_paths(item["path"] for item in self._items)

    @Slot(str, result=bool)
    def containsPath(self, value):
        if not value:
            return False
        normalized = os.path.normpath(str(Path(value).resolve()))
        return any(item["path"] == normalized for item in self._items)

    @staticmethod
    def _format_size(byte_count):
        if byte_count < 1024:
            return f"{byte_count} B"
        if byte_count < 1024 * 1024:
            return f"{byte_count / 1024:.1f} KB"
        return f"{byte_count / (1024 * 1024):.1f} MB"
