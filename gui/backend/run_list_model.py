from datetime import datetime
import json
from pathlib import Path
import shutil

from PySide6.QtCore import QAbstractListModel, QModelIndex, Property, Qt, Signal, Slot

from config.sys_config import RUNS_ROOT, SUMMARY_FILENAME


class RunListModel(QAbstractListModel):
    NameRole = Qt.UserRole + 1
    PathRole = Qt.UserRole + 2
    ModelRole = Qt.UserRole + 3
    DiceRole = Qt.UserRole + 4
    ModifiedRole = Qt.UserRole + 5
    SelectedRole = Qt.UserRole + 6

    countChanged = Signal()
    selectionChanged = Signal()
    operationMessageChanged = Signal()

    def __init__(self, root=RUNS_ROOT, parent=None):
        super().__init__(parent)
        self._root = Path(root).resolve()
        self._items = []
        self._operation_message = ""
        self.refresh()

    def roleNames(self):
        return {
            self.NameRole: b"name",
            self.PathRole: b"runPath",
            self.ModelRole: b"modelName",
            self.DiceRole: b"dice",
            self.ModifiedRole: b"modified",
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
            self.ModelRole: item["model"],
            self.DiceRole: item["dice"],
            self.ModifiedRole: item["modified"],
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
            directories = sorted(
                (
                    path for path in self._root.iterdir()
                    if path.is_dir() and not path.is_symlink()
                ),
                key=lambda path: path.stat().st_mtime,
                reverse=True,
            )
            for path in directories:
                summary = {}
                summary_path = path / SUMMARY_FILENAME
                if summary_path.is_file():
                    try:
                        summary = json.loads(summary_path.read_text(encoding="utf-8"))
                    except (OSError, json.JSONDecodeError):
                        summary = {}
                dice_value = summary.get("eval_dice_mean", summary.get("dice_mean", ""))
                try:
                    dice = f"{float(dice_value):.4f}"
                except (TypeError, ValueError):
                    dice = "—"
                resolved_path = str(path.resolve())
                items.append({
                    "name": path.name,
                    "path": resolved_path,
                    "model": summary.get("model", "—"),
                    "dice": dice,
                    "modified": datetime.fromtimestamp(path.stat().st_mtime).strftime("%Y-%m-%d %H:%M"),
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
                    or not resolved.is_dir()
                    or resolved.is_symlink()
                ):
                    raise ValueError("path is not a direct run directory")
                shutil.rmtree(resolved)
                deleted += 1
            except (OSError, ValueError) as error:
                errors.append(f"{path.name}: {error}")

        self.refresh()
        if errors:
            self._set_operation_message(
                f"Deleted {deleted} run(s); {len(errors)} could not be deleted.\n"
                + "\n".join(errors)
            )
        else:
            self._set_operation_message(f"Deleted {deleted} run(s).")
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
        normalized = str(Path(value).resolve())
        return any(item["path"] == normalized for item in self._items)
