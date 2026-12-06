"""Normalize historical mixed reports and render a consistent Qt document."""

from html.parser import HTMLParser
import re

from PySide6.QtCore import Qt
from PySide6.QtGui import (
    QColor, QFont, QTextCharFormat, QTextCursor, QTextDocument, QTextLength,
    QTextTable, QTextTableCellFormat,
)


class LegacyReportParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.output, self.tables = [], []
        self.rows, self.row, self.cell = [], [], None
        self.heading, self.title = None, []

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            layout = "data-layout" in dict(attrs)
            self.tables.append(layout)
            if not layout:
                self.rows = []
        elif tag in {"h1", "h2", "h3", "h4", "h5", "h6"}:
            self.heading, self.title = int(tag[1]), []
        elif self.tables and not self.tables[-1]:
            if tag == "tr":
                self.row = []
            elif tag in {"td", "th"}:
                self.cell = []
        elif tag in {"p", "div", "br"}:
            self.output.append("\n\n")

    def handle_data(self, data):
        if self.heading:
            self.title.append(data)
        elif self.cell is not None:
            self.cell.append(data)
        elif data.strip(" \n\r\t\xa0"):
            self.output.append(data)
        elif "\xa0" not in data:
            self.output.append(data)

    def handle_endtag(self, tag):
        if tag in {"h1", "h2", "h3", "h4", "h5", "h6"} and self.heading:
            self.output.append("\n\n" + "#" * self.heading + " " + "".join(self.title).strip() + "\n\n")
            self.heading = None
        elif tag == "table" and self.tables:
            layout = self.tables.pop()
            if not layout and self.rows:
                self.output.append("\n\n")
                for index, row in enumerate(self.rows):
                    self.output.append("| " + " | ".join(row) + " |\n")
                    if index == 0:
                        self.output.append("| " + " | ".join("---" for _ in row) + " |\n")
                self.output.append("\n\n")
                self.rows = []
        elif self.tables and not self.tables[-1]:
            if tag in {"td", "th"} and self.cell is not None:
                self.row.append(" ".join("".join(self.cell).split()).replace("|", "\\|"))
                self.cell = None
            elif tag == "tr" and self.row:
                self.rows.append(self.row)
        elif tag in {"p", "div"}:
            self.output.append("\n\n")


def normalize_report(source):
    parser = LegacyReportParser()
    parser.feed(source)
    parser.close()
    return re.sub(r"\n{3,}", "\n\n", "".join(parser.output)).strip() + "\n"


def render_report_html(source):
    document = QTextDocument()
    document.setDefaultFont(QFont("Segoe UI", 10))
    document.setMarkdown(normalize_report(source))
    block = document.begin()
    while block.isValid():
        cursor = QTextCursor(block)
        level = block.blockFormat().headingLevel()
        fmt = block.blockFormat()
        fmt.setTopMargin(36 if level == 2 else 18 if level else 4)
        fmt.setBottomMargin(12 if level else 7)
        cursor.setBlockFormat(fmt)
        if level:
            cursor.select(QTextCursor.BlockUnderCursor)
            char = QTextCharFormat()
            char.setFontPointSize({1: 20, 2: 14, 3: 12, 4: 10.5}.get(level, 10))
            char.setFontWeight(QFont.DemiBold)
            char.setForeground(QColor("#f5f7ff"))
            cursor.mergeCharFormat(char)
        block = block.next()

    for frame in document.rootFrame().childFrames():
        if not isinstance(frame, QTextTable):
            continue
        fmt = frame.format()
        fmt.setBorder(0)
        fmt.setCellPadding(7)
        fmt.setCellSpacing(0)
        fmt.setHeaderRowCount(1)
        fmt.setWidth(QTextLength(QTextLength.PercentageLength, 100))
        frame.setFormat(fmt)
        for row in range(frame.rows()):
            for col in range(frame.columns()):
                cell = frame.cellAt(row, col)
                style = QTextTableCellFormat()
                style.setBackground(QColor("#29314a" if row == 0 else "#1c2338" if row % 2 else "#171d31"))
                cell.setFormat(style)
                cursor = cell.firstCursorPosition()
                cursor.setPosition(cell.lastCursorPosition().position(), QTextCursor.KeepAnchor)
                text = cursor.selectedText().strip()
                char = QTextCharFormat()
                char.setForeground(QColor({"better": "#34d399", "worse": "#fb7185", "same": "#98a2bd"}.get(text, "#c4b5fd" if row == 0 else "#f5f7ff")))
                if row == 0:
                    char.setFontWeight(QFont.DemiBold)
                cursor.mergeCharFormat(char)
                if row and re.fullmatch(r"[+-]?\d+(?:\.\d+)?(?:e[+-]?\d+)?%?", text):
                    block_fmt = cursor.blockFormat()
                    block_fmt.setAlignment(Qt.AlignRight)
                    cursor.mergeBlockFormat(block_fmt)
    return document.toHtml()
