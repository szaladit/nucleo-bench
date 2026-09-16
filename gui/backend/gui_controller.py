from PySide6.QtCore import Property, QObject, Signal, Slot

from config.sys_config import (
    PROJECT_AUTHOR,
    PROJECT_BUILD_DATE,
    PROJECT_NAME,
    PROJECT_VERSION,
)


class GuiController(QObject):
    currentPageChanged = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._current_page = 0

    @Property(int, notify=currentPageChanged)
    def currentPage(self):
        return self._current_page

    @Slot(int)
    def navigate(self, page_index):
        if page_index == self._current_page:
            return
        self._current_page = page_index
        self.currentPageChanged.emit()

    @Property(str, constant=True)
    def applicationName(self):
        return PROJECT_NAME

    @Property(str, constant=True)
    def applicationVersion(self):
        return PROJECT_VERSION

    @Property(str, constant=True)
    def applicationAuthor(self):
        return PROJECT_AUTHOR

    @Property(str, constant=True)
    def applicationBuildDate(self):
        return PROJECT_BUILD_DATE
