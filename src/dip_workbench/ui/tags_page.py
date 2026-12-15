"""Übersicht der Schlagwörter als Kacheln mit Vorschaubild und Anzahl."""

from __future__ import annotations

from PySide6.QtCore import QRect, QRectF, QSize, Qt, Signal
from PySide6.QtGui import QFont, QFontMetrics, QPainter, QPainterPath
from PySide6.QtWidgets import QListWidget, QListWidgetItem, QStyle, QStyledItemDelegate

from ..i18n import tr
from .theme import GAP, PAD, SMALL, TEXT, theme
from .thumbs import Thumbnails
from .widgets import natural_scrolling

_WIDTH, _HEIGHT = 184, 124  # Vorschaubild
_INSET = 10  # Rand zwischen Kachel und Bild
_CELL = QSize(_WIDTH + 2 * _INSET + GAP, _HEIGHT + 2 * _INSET + GAP + 48)


def files(count: int) -> str:
    return tr("{n:n} Dateien", n=count)


class _TagDelegate(QStyledItemDelegate):
    def __init__(self, thumbs: Thumbnails, parent=None):
        super().__init__(parent)
        self._thumbs = thumbs

    def sizeHint(self, option, index) -> QSize:
        return _CELL

    def paint(self, painter: QPainter, option, index) -> None:
        tag, count, cover = index.data(Qt.ItemDataRole.UserRole)
        tile = option.rect.adjusted(GAP // 2, GAP // 2, -GAP // 2, -GAP // 2)
        selected = bool(option.state & QStyle.StateFlag.State_Selected)
        hovered = bool(option.state & QStyle.StateFlag.State_MouseOver)
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(theme["select" if selected else "hover" if hovered else "raised"])
        painter.drawRoundedRect(tile, 8, 8)
        area = QRect(tile.x() + _INSET, tile.y() + _INSET, tile.width() - 2 * _INSET, _HEIGHT)
        self._paint_cover(painter, area, cover)

        font = QFont(option.font)
        font.setPixelSize(TEXT)
        font.setWeight(QFont.Weight.DemiBold)
        painter.setFont(font)
        painter.setPen(theme["text"])
        line = QRect(area.x(), area.bottom() + 1 + GAP, area.width(), 18)
        painter.drawText(line, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                         QFontMetrics(font).elidedText(tag, Qt.TextElideMode.ElideRight, line.width()))
        font.setPixelSize(SMALL)
        font.setWeight(QFont.Weight.Normal)
        painter.setFont(font)
        painter.setPen(theme["muted"])
        painter.drawText(line.translated(0, 20), Qt.AlignmentFlag.AlignLeft
                         | Qt.AlignmentFlag.AlignVCenter, files(count))
        painter.restore()

    def _paint_cover(self, painter: QPainter, area: QRect, path: str) -> None:
        shape = QPainterPath()
        shape.addRoundedRect(QRectF(area), 5, 5)
        pixmap = self._thumbs.get(path)
        if not pixmap:
            painter.fillPath(shape, theme["hover"])
            return
        # Ausschnitt im Seitenverhältnis der Kachel; bei Hochformaten weiter oben, wo Köpfe sind
        part = area.size().scaled(pixmap.size(), Qt.AspectRatioMode.KeepAspectRatio)
        source = QRect((pixmap.width() - part.width()) // 2, (pixmap.height() - part.height()) // 5,
                       part.width(), part.height())
        painter.save()
        painter.setClipPath(shape)
        painter.drawPixmap(area, pixmap, source)
        painter.restore()


class TagsPage(QListWidget):
    opened = Signal(str)

    def __init__(self, thumbs: Thumbnails, parent=None):
        super().__init__(parent)
        self.setViewMode(QListWidget.ViewMode.IconMode)
        self.setResizeMode(QListWidget.ResizeMode.Adjust)
        self.setMovement(QListWidget.Movement.Static)
        self.setGridSize(_CELL)
        self.setViewportMargins(PAD - GAP // 2, PAD - GAP // 2, 0, 0)
        natural_scrolling(self)
        self.setMouseTracking(True)
        self.setItemDelegate(_TagDelegate(thumbs, self))
        self.itemClicked.connect(self._open)
        thumbs.ready.connect(lambda _: self.viewport().update() if self.isVisible() else None)

    def set_tags(self, tags: list[tuple[str, int, str]]) -> None:
        current = self.currentItem().text() if self.currentItem() else ""
        self.clear()
        for tag, count, cover in tags:
            item = QListWidgetItem(tag)  # auch für Tippen zum Springen und Bedienhilfen
            item.setData(Qt.ItemDataRole.UserRole, (tag, count, cover))
            item.setData(Qt.ItemDataRole.AccessibleTextRole, f"{tag}, {files(count)}")
            item.setToolTip(f"{tag}: {files(count)}")
            self.addItem(item)
            if tag == current:
                self.setCurrentItem(item)

    def _open(self, item: QListWidgetItem) -> None:
        self.opened.emit(item.text())

    def keyPressEvent(self, event) -> None:
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter) and self.currentItem():
            self._open(self.currentItem())
        else:
            super().keyPressEvent(event)
