"""Gemeinsamer Filmstreifen für Betrachter und Karte."""

from PySide6.QtCore import QMimeData, QRect, QSize, Qt, QUrl, Signal
from PySide6.QtGui import QColor, QIcon, QPainter, QPixmap
from PySide6.QtWidgets import (QAbstractItemView, QApplication, QHBoxLayout, QListView, QListWidget, QListWidgetItem,
                               QStyle, QStyledItemDelegate, QStyleOptionViewItem, QWidget)

from .. import formats
from ..i18n import tr
from .theme import FILMSTRIP_GRIP_WIDTH, FILMSTRIP_THUMB, GAP, ROW, TIGHT, theme
from .thumbs import Thumbnails
from .widgets import natural_scrolling


class ThumbnailDelegate(QStyledItemDelegate):
    def __init__(self, thumbs, parent):
        super().__init__(parent)
        self._thumbs = thumbs

    def sizeHint(self, option, index):
        return self.parent().gridSize()

    def paint(self, painter, option, index):
        # Vorschauen nur für sichtbare Kacheln anfordern, auch bei einer großen Bibliothek.
        styled = QStyleOptionViewItem(option)
        self.initStyleOption(styled, index)
        path = index.data(Qt.ItemDataRole.UserRole)
        size = self.parent().iconSize()
        video = formats.kind(path) == "video"
        if pixmap := self._thumbs.get(path):
            styled.icon = _square(pixmap, size.width())
        else:
            kind = "film" if video else "image"
            if self._thumbs.failed(path):
                kind = "broken"
            styled.icon = theme.icon(kind, "muted")
        styled.features |= QStyleOptionViewItem.ViewItemFeature.HasDecoration
        styled.decorationSize = size
        style = styled.widget.style()
        style.drawControl(QStyle.ControlElement.CE_ItemViewItem, styled, painter, styled.widget)
        if video and pixmap:  # ohne Vorschau steht schon das Filmsymbol da
            area = style.subElementRect(QStyle.SubElement.SE_ItemViewItemDecoration, styled, styled.widget)
            _paint_play(painter, _fitted(pixmap, area))


def _fitted(pixmap: QPixmap, area: QRect) -> QRect:
    """Wo die Vorschau im Quadrat liegt, wie _square sie setzt."""
    ratio = pixmap.devicePixelRatio() or 1
    width, height = pixmap.width() / ratio, pixmap.height() / ratio
    scale = min(area.width() / width, area.height() / height) if width and height else 1
    image = QRect(0, 0, round(width * scale), round(height * scale))
    image.moveCenter(area.center())
    return image


def _paint_play(painter: QPainter, image: QRect) -> None:
    """Abzeichen mit Wiedergabe-Dreieck oben rechts, wie im Raster; bei kleinen Vorschauen kleiner."""
    small = image.width() < 72
    width, height, icon = (18, 14, 10) if small else (24, 18, 12)
    box = QRect(image.right() - TIGHT - width, image.top() + TIGHT, width, height)
    painter.save()
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(0, 0, 0, 170))  # Layout: wie das Abzeichen im Raster, auf hellen und dunklen Bildern lesbar
    painter.drawRoundedRect(box, 4, 4)
    play = theme.pixmap("play", "white", icon, painter.device().devicePixelRatioF())
    painter.drawPixmap(box.center().x() - icon // 2 + 1, box.center().y() - icon // 2 + 1, play)
    painter.restore()


def _square(pixmap: QPixmap, size: int) -> QIcon:
    """Vorschau mittig in ein Quadrat, damit Hoch- und Querformate im Streifen auf einer Linie stehen."""
    ratio = pixmap.devicePixelRatio() or 1
    side = round(size * ratio)
    scaled = pixmap.scaled(side, side, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
    canvas = QPixmap(side, side)
    canvas.fill(Qt.GlobalColor.transparent)
    painter = QPainter(canvas)
    painter.drawPixmap((side - scaled.width()) // 2, (side - scaled.height()) // 2, scaled)
    painter.end()
    canvas.setDevicePixelRatio(ratio)
    return QIcon(canvas)


class FilmStrip(QListWidget):
    """Fotos und Videos im Filmstreifen. Auf der Karte ist Mehrfachauswahl mit Ziehen möglich."""

    def __init__(self, thumbs: Thumbnails, parent=None, *, navigation=False):
        super().__init__(parent)
        self.setObjectName("filmstrip")
        self._items: dict[str, QListWidgetItem] = {}
        self.setViewMode(QListView.ViewMode.IconMode)
        self.setFlow(QListView.Flow.LeftToRight)
        self.setWrapping(False)
        self.setMovement(QListView.Movement.Static)
        self.set_thumbnail_size(FILMSTRIP_THUMB)
        self.setSpacing(0)
        if navigation:
            self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        else:
            self.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
            self.setDragEnabled(True)
            self.setDragDropMode(QAbstractItemView.DragDropMode.DragOnly)
        self.setUniformItemSizes(True)
        self.setMouseTracking(True)
        self.setItemDelegate(ThumbnailDelegate(thumbs, self))
        natural_scrolling(self)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        thumbs.ready.connect(self._ready)

    def set_thumbnail_size(self, size: int) -> None:
        if self.iconSize().width() == size:
            return
        self.setIconSize(QSize(size, size))
        cell = size + GAP
        self.setGridSize(QSize(cell, cell))
        self.setFixedHeight(cell + ROW)

    def set_paths(self, paths: list[str]) -> None:
        """Neu befüllen; was ausgewählt war und noch da ist, bleibt ausgewählt."""
        chosen = set(self.selected_paths())
        self.clear()
        self._items = {}
        for path in paths:
            name = path.rsplit("/", 1)[-1]
            item = QListWidgetItem()
            item.setData(Qt.ItemDataRole.UserRole, path)
            item.setData(Qt.ItemDataRole.AccessibleTextRole, name)
            item.setToolTip(name)
            self.addItem(item)
            self._items[path] = item
            item.setSelected(path in chosen)

    def select_path(self, path: str) -> None:
        if item := self._items.get(path):
            self.setCurrentItem(item)
            self.scrollToItem(item)

    def wheelEvent(self, event) -> None:
        # Ein Mausrad ohne horizontale Achse kann den Streifen ebenfalls bewegen.
        delta = event.pixelDelta() if not event.pixelDelta().isNull() else event.angleDelta()
        if delta.x() or not delta.y():
            super().wheelEvent(event)
            return
        steps = QApplication.wheelScrollLines()
        bar = self.horizontalScrollBar()
        distance = delta.y() if not event.pixelDelta().isNull() else delta.y() * steps * bar.singleStep() // 120
        bar.setValue(bar.value() - distance)
        event.accept()

    def selected_paths(self) -> list[str]:
        return [item.data(Qt.ItemDataRole.UserRole) for item in self.selectedItems()]

    def _ready(self, path: str) -> None:
        if item := self._items.get(path):
            self.update(self.indexFromItem(item))

    def mimeData(self, items) -> QMimeData:
        data = QMimeData()
        data.setUrls([QUrl.fromLocalFile(item.data(Qt.ItemDataRole.UserRole)) for item in items])
        return data


class FilmStripGrip(QWidget):
    """Ziehgriff für die Höhe des Filmstreifens im Betrachter."""

    moved = Signal(int)

    def __init__(self, parent=None):
        super().__init__(parent, objectName="filmstripGrip")
        self.setFixedHeight(ROW)
        self.setCursor(Qt.CursorShape.SizeVerCursor)
        self.setFocusPolicy(Qt.FocusPolicy.TabFocus)
        self.setAccessibleName(tr("Größe des Filmstreifens"))
        self.setToolTip(tr("Nach oben ziehen zum Vergrößern, nach unten zum Verkleinern. Auch mit Pfeiltasten bedienbar."))
        self._position = None
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        line = QWidget(objectName="filmstripGripLine")
        line.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
        line.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        line.setFixedSize(FILMSTRIP_GRIP_WIDTH, TIGHT)
        layout.addWidget(line, alignment=Qt.AlignmentFlag.AlignCenter)

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self._position = event.globalPosition().y()
            event.accept()
        else:
            super().mousePressEvent(event)

    def mouseMoveEvent(self, event) -> None:
        if self._position is None:
            super().mouseMoveEvent(event)
            return
        position = event.globalPosition().y()
        delta = round(self._position - position)
        self._position = position
        if delta:
            self.moved.emit(delta)
        event.accept()

    def mouseReleaseEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton and self._position is not None:
            self._position = None
            event.accept()
        else:
            super().mouseReleaseEvent(event)

    def keyPressEvent(self, event) -> None:
        match event.key():
            case Qt.Key.Key_Up | Qt.Key.Key_Plus | Qt.Key.Key_Equal:
                self.moved.emit(GAP)
            case Qt.Key.Key_Down | Qt.Key.Key_Minus:
                self.moved.emit(-GAP)
            case _:
                super().keyPressEvent(event)
                return
        event.accept()
