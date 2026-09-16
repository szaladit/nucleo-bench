from PySide6.QtCore import Property, QObject, Signal, Slot


class LogModel(QObject):
    textChanged = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._text = "NucleoBench GUI ready.\n"

    @Property(str, notify=textChanged)
    def text(self):
        return self._text

    def append(self, value):
        self._text += str(value)
        self.textChanged.emit()

    @Slot()
    def clear(self):
        self._text = ""
        self.textChanged.emit()
