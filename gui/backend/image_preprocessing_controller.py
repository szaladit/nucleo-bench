"""Transactional filter editor and asynchronous, full-resolution sample preview."""

from copy import deepcopy
from pathlib import Path

from PySide6.QtCore import (
    QAbstractListModel, QModelIndex, QObject, Property, QRunnable, QSize,
    Qt, QThreadPool, QTimer, QUrl, Signal, Slot,
)
from PySide6.QtGui import QImage
from PySide6.QtQuick import QQuickImageProvider

from pipeline.image_processing.settings import (
    PREPROCESSING_FILTERS, PARAMETER_KEYS, preprocessing_definition,
    processing_config_fields, processing_settings, step_config, validate_preprocessing_steps,
)


class EditorListModel(QAbstractListModel):
    def __init__(self, names, parent=None):
        super().__init__(parent)
        self.names = names
        self.rows = []

    def roleNames(self):
        return {Qt.UserRole + i: name.encode() for i, name in enumerate(self.names)}

    def rowCount(self, parent=QModelIndex()):
        return 0 if parent.isValid() else len(self.rows)

    def data(self, index, role):
        position = role - Qt.UserRole
        if index.isValid() and 0 <= position < len(self.names):
            return self.rows[index.row()].get(self.names[position])
        return None

    def reset_rows(self, rows):
        self.beginResetModel()
        self.rows = rows
        self.endResetModel()

    def update_value(self, row, name, value):
        self.rows[row][name] = value
        index = self.index(row, 0)
        self.dataChanged.emit(index, index, [Qt.UserRole + self.names.index(name)])


class PreviewImageProvider(QQuickImageProvider):
    def __init__(self):
        super().__init__(QQuickImageProvider.Image)
        self.images = {}

    def requestImage(self, image_id, size, requested_size):
        key = image_id.split("/", 1)[-1]
        image = self.images.get(key, QImage()).copy()
        if size is not None:
            size.setWidth(image.width())
            size.setHeight(image.height())
        return image


class RenderSignals(QObject):
    finished = Signal(int, object, str)


class RenderJob(QRunnable):
    def __init__(self, generation, paths, steps, cache):
        super().__init__()
        self.generation, self.paths, self.steps, self.cache = generation, paths, steps, cache
        self.signals = RenderSignals()

    def run(self):
        try:
            import numpy as np
            from PIL import Image, ImageOps
            from pipeline.image_processing.rgb import apply_image_processing

            result = {}
            for index, path in enumerate(self.paths):
                source = Path(path)
                stat = source.stat()
                key = (path, stat.st_mtime_ns, stat.st_size)
                if key not in self.cache:
                    with Image.open(source) as image:
                        self.cache[key] = np.asarray(ImageOps.exif_transpose(image).convert("RGB")).copy()
                original = self.cache[key]
                processed = apply_image_processing(original, {
                    "image_preprocessing_enabled": True, "image_preprocessing_steps": self.steps,
                })
                for kind, array in (("original", original), ("processed", processed)):
                    array = np.ascontiguousarray(array)
                    height, width = array.shape[:2]
                    result[f"{kind}/{index}"] = QImage(
                        array.data, width, height, array.strides[0], QImage.Format_RGB888,
                    ).copy()
            self.signals.finished.emit(self.generation, result, "")
        except Exception as error:
            self.signals.finished.emit(self.generation, {}, str(error))


class ImagePreprocessingController(QObject):
    stateChanged = Signal()
    previewsChanged = Signal()
    applied = Signal(str, object)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._filters = EditorListModel(["algorithm", "title", "amount", "parameters"], self)
        self.provider = PreviewImageProvider()
        self._pool = QThreadPool(self)
        self._pool.setMaxThreadCount(1)
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.setInterval(150)
        self._timer.timeout.connect(self._render)
        self._steps, self._baseline, self._paths = [], [], []
        self._cache = {}
        self._generation = 0
        self._display_generation = 0
        self._running = False
        self._pending = False
        self._active = False
        self._error = ""
        self._tab_id = ""
        self._job = None

    @Property(QObject, constant=True)
    def filters(self):
        return self._filters

    @Property(bool, notify=stateChanged)
    def busy(self):
        return self._running or self._timer.isActive() or self._pending

    @Property(str, notify=stateChanged)
    def errorMessage(self):
        return self._error

    @Property("QVariantList", notify=previewsChanged)
    def previews(self):
        rows = []
        for index in range(4):
            path = self._paths[index] if index < len(self._paths) else ""
            prefix = f"image://imagepreprocessing/{self._display_generation}"
            rows.append(dict(name=Path(path).name if path else f"Sample {index + 1}",
                             original=f"{prefix}/original/{index}" if f"original/{index}" in self.provider.images else "",
                             processed=f"{prefix}/processed/{index}" if f"processed/{index}" in self.provider.images else ""))
        return rows

    def open(self, tab_id, config):
        self._tab_id = tab_id
        selected = preprocessing_definition(config)
        existing = {step["algorithm"]: step for step in selected}
        order = [*existing, *(name for name in PREPROCESSING_FILTERS[1:] if name not in existing)]
        self._steps = []
        for name in order:
            settings = processing_settings({"preprocessing_filter": name})
            parameters = {key: value for key, value in settings.items() if key != "method"}
            if name == "gamma":
                parameters["gamma"] = 0.8
            self._steps.append(deepcopy(existing.get(name, dict(algorithm=name, amount=0.0, parameters=parameters))))
        self._baseline = deepcopy(self._steps)
        self._active = True
        self._error = ""
        self._rebuild()
        self._schedule()

    def _rebuild(self):
        for row in self._filters.rows:
            row["parameters"].deleteLater()
        rows = []
        titles = {"clahe": "CLAHE", "average": "Averaging", "equalize": "Histogram equalization", "logarithmic": "Logarithmic"}
        for step in self._steps:
            parameters = EditorListModel(["key", "label", "parameterValue", "minimum", "maximum", "step"], self)
            inverse = {value: key for key, value in PARAMETER_KEYS.get(step["algorithm"], {}).items()}
            fields = []
            for field in processing_config_fields(step_config(step), "preprocessing"):
                if field["key"] not in inverse:
                    continue
                key = inverse[field["key"]]
                integer = field["value_type"] == "integer"
                limits = {"gamma": (0.2, 3.0), "sigma": (0.1, 5.0), "clip_limit": (0.1, 8.0), "coefficient": (1.0, 100.0)}
                low, high = limits.get(key, (field["minimum"], field["maximum"]))
                current = step["parameters"][key]
                fields.append(dict(key=key, label=field["label"], parameterValue=step["parameters"][key],
                                   minimum=min(low, current), maximum=max(high, current),
                                   step=field["step"] if integer else 0.05, integer=integer))
            parameters.reset_rows(fields)
            rows.append(dict(algorithm=step["algorithm"], title=titles.get(step["algorithm"], step["algorithm"].capitalize()),
                             amount=step["amount"], parameters=parameters))
        self._filters.reset_rows(rows)
        self.stateChanged.emit()

    @Slot(str, float)
    def setAmount(self, algorithm, amount):
        for index, step in enumerate(self._steps):
            if step["algorithm"] == algorithm:
                candidate = dict(step, amount=amount)
                try:
                    normalized = validate_preprocessing_steps([candidate])[0]
                except ValueError as error:
                    self._error = str(error)
                    self.stateChanged.emit()
                    return
                self._steps[index] = normalized
                self._filters.update_value(index, "amount", normalized["amount"])
                self._schedule()
                return

    @Slot(str, str, float)
    def setParameter(self, algorithm, key, value):
        for index, step in enumerate(self._steps):
            if step["algorithm"] != algorithm:
                continue
            model = self._filters.rows[index]["parameters"]
            position = next((i for i, row in enumerate(model.rows) if row["key"] == key), None)
            if position is None:
                return
            if model.rows[position]["integer"]:
                value = int(round(value))
            candidate = deepcopy(step)
            candidate["parameters"][key] = value
            try:
                normalized = validate_preprocessing_steps([candidate])[0]
            except ValueError as error:
                self._error = str(error)
                self.stateChanged.emit()
                return
            self._steps[index] = normalized
            model.update_value(position, "parameterValue", normalized["parameters"][key])
            self._schedule()
            return

    @Slot("QVariantList", result=bool)
    def setImages(self, values):
        try:
            if len(values) > 4:
                raise ValueError("Select at most four sample images.")
            paths = []
            for value in values:
                url = value if isinstance(value, QUrl) else QUrl(str(value))
                path = Path(url.toLocalFile() if url.isLocalFile() else str(value)).resolve(strict=True)
                if not path.is_file():
                    raise ValueError("Sample images must be files.")
                paths.append(str(path))
        except (OSError, ValueError) as error:
            self._error = str(error)
            self.stateChanged.emit()
            return False
        self._paths = paths
        self.provider.images = {}
        self.previewsChanged.emit()
        self._schedule()
        return True

    def _schedule(self):
        self._generation += 1
        self._error = ""
        if self._active and self._paths:
            self._timer.start()
        self.stateChanged.emit()

    def _render(self):
        if not self._active or not self._paths:
            return
        if self._running:
            self._pending = True
            self.stateChanged.emit()
            return
        self._pending = False
        self._timer.stop()
        self._running = True
        self._job = RenderJob(self._generation, list(self._paths), deepcopy(self._steps), self._cache)
        self._job.signals.finished.connect(self._rendered)
        self._pool.start(self._job)
        self.stateChanged.emit()

    @Slot(int, object, str)
    def _rendered(self, generation, images, error):
        self._running = False
        self._job = None
        if self._active and generation == self._generation:
            self.provider.images = images
            self._display_generation = generation
            self._error = error
            self.previewsChanged.emit()
        if self._active and (self._pending or generation != self._generation):
            self._render()
        self.stateChanged.emit()

    @Slot(result=bool)
    def apply(self):
        try:
            steps = validate_preprocessing_steps(self._steps)
        except ValueError as error:
            self._error = str(error)
            self.stateChanged.emit()
            return False
        self._baseline = deepcopy(steps)
        self.applied.emit(self._tab_id, steps)
        return True

    @Slot()
    def discard(self):
        self._steps = deepcopy(self._baseline)
        self._active = False
        self._generation += 1
        self._pending = False
        self._timer.stop()
        self.stateChanged.emit()

    @Slot()
    def resetAll(self):
        for step in self._steps:
            step["amount"] = 0.0
        self._rebuild()
        self._schedule()

    @Slot()
    def shutdown(self):
        self.discard()
        self._pool.waitForDone()
