"""Rasteransicht: Modell, Filter/Sortierung und Darstellung der Miniaturen."""

from __future__ import annotations

import os
import re
import unicodedata
from dataclasses import dataclass, field
from datetime import datetime

from PySide6.QtCore import (QAbstractListModel, QItemSelection, QItemSelectionModel, QMimeData,
                            QModelIndex, QRect, QSize, QSortFilterProxyModel, Qt, QUrl, Signal)
from PySide6.QtGui import (QColor, QFont, QFontMetrics, QKeySequence, QPainter, QPen, QPixmap,
                           QPixmapCache, QShortcut)
from PySide6.QtWidgets import (QAbstractItemView, QListView, QStyle, QStyledItemDelegate)

from .. import formats, metadata
from ..catalog import Catalog, Info
from .theme import GAP, LABEL_COLORS, PAD, SMALL, theme
from .thumbs import Thumbnails
from .widgets import natural_scrolling

ITEM_ROLE = Qt.ItemDataRole.UserRole
SORTS = ("Reihenfolge", "Name", "Aufnahmedatum", "Änderungsdatum", "Größe", "Bewertung", "Typ")
_INSET = 10  # Rand zwischen Kachel und Bild
_TEXT = 46  # Höhe für Name und Bewertung


@dataclass
class Item:
    path: str
    order: int
    size: int
    mtime: float
    info: Info = field(default_factory=Info)
    group: int = 0  # Duplikatgruppe, 0 = keine

    def __post_init__(self):
        self.name = os.path.basename(self.path)
        self.kind = formats.kind(self.path)
        # „Bild 2“ vor „Bild 10“
        self.name_key = [(0, int(p), "") if p.isdigit() else (1, 0, p)
                         for p in re.split(r"([0-9]+)", self.name.casefold()) if p]

    @property
    def date(self) -> str:
        if self.info.taken:
            return self.info.taken
        found = metadata.date_from_name(self.name)
        taken = found[0] if found else datetime.fromtimestamp(self.mtime)
        return taken.isoformat(" ", "seconds")


def make_items(paths: list[str], groups: dict[str, int] | None = None) -> list[Item]:
    """Einträge für vorhandene Dateien (im Hintergrund aufrufbar)."""
    items = []
    for path in paths:
        try:
            stat = os.stat(path)
        except OSError:
            continue  # gelöscht oder Laufwerk nicht verbunden
        items.append(Item(path, len(items), stat.st_size, stat.st_mtime,
                          group=(groups or {}).get(path, 0)))
    return items


class FileModel(QAbstractListModel):
    def __init__(self, catalog: Catalog, thumbs: Thumbnails, parent=None):
        super().__init__(parent)
        self._catalog, self._thumbs = catalog, thumbs
        self.items: list[Item] = []
        self._rows: dict[str, int] = {}
        thumbs.ready.connect(self._thumb_ready)

    def set_items(self, items: list[Item]) -> None:
        info = self._catalog.info([i.path for i in items])
        for item in items:
            item.info = info.get(item.path, item.info)
        self.beginResetModel()
        self.items = items
        self._rows = {item.path: row for row, item in enumerate(items)}
        self.endResetModel()

    def refresh_info(self, paths: list[str]) -> None:
        info = self._catalog.info(paths)
        for path in paths:
            if (row := self._rows.get(path)) is not None:
                self.items[row].info = info.get(path, Info())
                index = self.index(row)
                self.dataChanged.emit(index, index)

    def paths(self) -> list[str]:
        return [item.path for item in self.items]

    def row_of(self, path: str) -> int | None:
        return self._rows.get(path)

    def _thumb_ready(self, path: str) -> None:
        if (row := self._rows.get(path)) is not None:
            index = self.index(row)
            self.dataChanged.emit(index, index, [Qt.ItemDataRole.DecorationRole])

    def rowCount(self, parent=QModelIndex()) -> int:
        return 0 if parent.isValid() else len(self.items)

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid():
            return None
        item = self.items[index.row()]
        if role == Qt.ItemDataRole.DisplayRole:
            return item.name
        if role == ITEM_ROLE:
            return item
        if role == Qt.ItemDataRole.ToolTipRole:
            parts = [item.path, item.info.place, ", ".join(item.info.tags)]
            return "\n".join(p for p in parts if p)
        return None

    def flags(self, index):
        flags = super().flags(index)
        return flags | Qt.ItemFlag.ItemIsDragEnabled if index.isValid() else flags

    def mimeData(self, indexes) -> QMimeData:
        data = QMimeData()
        data.setUrls([QUrl.fromLocalFile(self.items[i.row()].path) for i in indexes])
        return data


# Wortanfang: nach Leer- und Satzzeichen oder Unterstrich, dazu zwischen Buchstaben und Ziffern wie in DSCF1234
_START = r"(?:(?<![^\W_])|(?<=[^\W\d_])(?=\d)|(?<=\d)(?=[^\W\d_]))0*"


def _plain(text: str) -> str:
    # macOS zerlegt Umlaute in Dateinamen in Buchstabe und Punkte
    return unicodedata.normalize("NFC", text).casefold()


def text_filter(text: str):
    """Prüft (Dateiname, weitere Texte): Jedes getippte Wort muss am Anfang eines Wortes stehen.

    Die Dateiendung zählt nur mit Punkt davor („.jpg“), sonst träfe „j“ jedes JPG."""
    whole = _plain(text).strip()
    words = whole.split()
    # Beginnt die Eingabe mit einem Zeichen wie „_“, steht der Anfang schon fest
    patterns = [re.compile((_START if word[0].isalnum() else "") + re.escape(word)) for word in words]

    def matches(name: str, *others: str) -> bool:
        full = _plain(name)
        stem, extension = os.path.splitext(full)
        haystack = "\n".join((stem, *map(_plain, others)))
        return whole == full or all(word == full or word[0] == "." and extension.startswith(word)
                                    or pattern.search(haystack) for word, pattern in zip(words, patterns))
    return matches


class FilterModel(QSortFilterProxyModel):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.text, self.min_rating, self.label, self.kind = "", 0, 0, ""
        self.without_album = False
        self._matches = text_filter("")
        self.sort_by = "Name"

    def update_filter(self, **values) -> None:
        for name, value in values.items():
            setattr(self, name, value)
        self._matches = text_filter(self.text)
        self.invalidate()

    def filterAcceptsRow(self, row, parent) -> bool:
        item = self.sourceModel().items[row]
        info = item.info
        if info.rating < self.min_rating or (self.label and info.label != self.label):
            return False
        if self.kind and item.kind != self.kind:
            return False
        if self.without_album and info.in_album:
            return False
        return not self.text or self._matches(item.name, info.place, *info.tags)

    def lessThan(self, left, right) -> bool:
        items = self.sourceModel().items
        a, b = items[left.row()], items[right.row()]
        match self.sort_by:
            case "Aufnahmedatum":
                ka, kb = a.date, b.date
            case "Änderungsdatum":
                ka, kb = a.mtime, b.mtime
            case "Größe":
                ka, kb = a.size, b.size
            case "Bewertung":
                ka, kb = a.info.rating, b.info.rating
            case "Typ":
                ka, kb = os.path.splitext(a.name)[1].lower(), os.path.splitext(b.name)[1].lower()
            case "Name":
                ka = kb = 0
            case _:
                return a.order < b.order
        return (ka, a.name_key, a.path) < (kb, b.name_key, b.path)


class ThumbDelegate(QStyledItemDelegate):
    def __init__(self, thumbs: Thumbnails, parent=None):
        super().__init__(parent)
        self._thumbs = thumbs
        self.size = 180
        self.cell = self.size + 2 * _INSET + GAP

    def sizeHint(self, option, index) -> QSize:
        return QSize(self.cell, self.size + 2 * _INSET + _TEXT + GAP)

    def paint(self, painter: QPainter, option, index) -> None:
        item: Item = index.data(ITEM_ROLE)
        tile = option.rect.adjusted(GAP // 2, GAP // 2, -GAP // 2, -GAP // 2)
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        selected = bool(option.state & QStyle.StateFlag.State_Selected)
        hovered = bool(option.state & QStyle.StateFlag.State_MouseOver)
        if selected or hovered or item.group:
            # Benachbarte Duplikatgruppen abwechselnd tönen
            tone = "select" if selected else "hover" if hovered or item.group % 2 else "chrome"
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(theme[tone])
            painter.drawRoundedRect(tile, 8, 8)

        area = QRect(0, 0, self.size, self.size)
        area.moveCenter(tile.center())
        area.moveTop(tile.top() + _INSET)
        target = self._paint_image(painter, area, item)
        if selected:
            painter.setPen(QPen(theme["ink"], 2))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRect(target.adjusted(-2, -2, 2, 2))
        self._paint_badge(painter, target, item)

        font = QFont(option.font)
        font.setPixelSize(SMALL)
        font.setWeight(QFont.Weight.DemiBold if selected else QFont.Weight.Normal)
        painter.setFont(font)
        painter.setPen(theme["text"])
        line = QRect(tile.x() + _INSET, area.bottom() + 1 + GAP, tile.width() - 2 * _INSET, 16)
        painter.drawText(line, Qt.AlignmentFlag.AlignCenter, QFontMetrics(font).elidedText(
            item.name, Qt.TextElideMode.ElideMiddle, line.width()))
        self._paint_marks(painter, line.translated(0, 20), item.info)
        painter.restore()

    def _paint_image(self, painter: QPainter, area: QRect, item: Item) -> QRect:
        pixmap = self._thumbs.get(item.path)
        if not pixmap:
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(theme["hover"])
            painter.drawRect(area)
            if self._thumbs.failed(item.path):
                icon = theme.pixmap("broken", "muted", 28, painter.device().devicePixelRatioF())
                painter.drawPixmap(area.center().x() - 14, area.center().y() - 14, icon)
            return area
        size = pixmap.size().scaled(area.size(), Qt.AspectRatioMode.KeepAspectRatio)
        size = size.expandedTo(QSize(1, 1))
        target = QRect(0, 0, size.width(), size.height())
        target.moveCenter(area.center())
        target.moveBottom(area.bottom())  # gemeinsame Grundlinie, Name immer gleich nah am Bild
        painter.drawPixmap(target.topLeft(), _scaled(pixmap, size, painter.device().devicePixelRatioF()))
        return target

    @staticmethod
    def _paint_badge(painter: QPainter, target: QRect, item: Item) -> None:
        if item.kind not in ("raw", "video"):
            return
        box = QRect(target.right() - 6 - (36 if item.kind == "raw" else 24), target.top() + 7,
                    36 if item.kind == "raw" else 24, 18)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(0, 0, 0, 170))
        painter.drawRoundedRect(box, 4, 4)
        if item.kind == "video":
            icon = theme.pixmap("play", "white", 12, painter.device().devicePixelRatioF())
            painter.drawPixmap(box.center().x() - 5, box.center().y() - 5, icon)
            return
        font = QFont(painter.font())
        font.setPixelSize(SMALL)
        font.setWeight(QFont.Weight.DemiBold)
        painter.setFont(font)
        painter.setPen(Qt.GlobalColor.white)
        painter.drawText(box, Qt.AlignmentFlag.AlignCenter, "RAW")

    @staticmethod
    def _paint_marks(painter: QPainter, line: QRect, info: Info) -> None:
        """Farbpunkt, Sterne und Schlagwortsymbol als mittig gesetzte Gruppe."""
        ratio = painter.device().devicePixelRatioF()
        widths = ([10] if info.label else []) + ([info.rating * 14] if info.rating else []) \
            + ([13] if info.tags else [])
        x = line.center().x() - (sum(widths) + GAP * (len(widths) - 1)) // 2
        if info.label:
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(LABEL_COLORS[info.label]))
            painter.drawEllipse(x, line.y() + 2, 10, 10)
            x += 10 + GAP
        for _ in range(info.rating):
            painter.drawPixmap(x, line.y(), theme.pixmap("star-filled", "star", 13, ratio))
            x += 14
        if info.tags:
            painter.drawPixmap(x + (GAP if info.rating else 0), line.y(),
                               theme.pixmap("tag", "muted", 13, ratio))


def _scaled(pixmap: QPixmap, size: QSize, ratio: float) -> QPixmap:
    """Auf die Bildpunkte des Bildschirms gerechnet, damit Miniaturen scharf bleiben."""
    key = f"{pixmap.cacheKey()}:{size.width()}x{size.height()}@{ratio}"
    if found := QPixmapCache.find(key):
        if not found.isNull():
            return found
    result = pixmap.scaled(size * ratio, Qt.AspectRatioMode.IgnoreAspectRatio,
                           Qt.TransformationMode.SmoothTransformation)
    result.setDevicePixelRatio(ratio)
    QPixmapCache.insert(key, result)
    return result


class GridView(QListView):
    opened = Signal(str)

    def __init__(self, thumbs: Thumbnails, parent=None):
        super().__init__(parent)
        self._delegate = ThumbDelegate(thumbs, self)
        self.setItemDelegate(self._delegate)
        self.setViewMode(QListView.ViewMode.IconMode)
        self.setResizeMode(QListView.ResizeMode.Adjust)
        self.setMovement(QListView.Movement.Static)
        self.setUniformItemSizes(True)
        self.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        natural_scrolling(self)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setFrameShape(QListView.Shape.NoFrame)
        self.setViewportMargins(PAD - GAP // 2, GAP, 0, 0)
        self.setMouseTracking(True)
        self.setDragEnabled(True)
        self.empty_text = ""
        QPixmapCache.setCacheLimit(256 * 1024)
        theme.changed.connect(self.viewport().update)
        self.setDragDropMode(QAbstractItemView.DragDropMode.DragOnly)
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.doubleClicked.connect(lambda index: self.opened.emit(index.data(ITEM_ROLE).path))
        for key in ("Return", "Enter", "Space"):
            shortcut = QShortcut(QKeySequence(key), self)
            shortcut.setContext(Qt.ShortcutContext.WidgetShortcut)
            shortcut.activated.connect(self._open_current)

    def _open_current(self) -> None:
        if self.currentIndex().isValid():
            self.opened.emit(self.currentIndex().data(ITEM_ROLE).path)

    def set_thumb_size(self, size: int) -> None:
        self._delegate.size = size
        self._fit_columns()

    def setModel(self, model) -> None:
        super().setModel(model)
        for signal in (model.modelReset, model.layoutChanged, model.rowsInserted, model.rowsRemoved):
            signal.connect(self._fit_columns)

    def _fit_columns(self, *_) -> None:
        """Kacheln über die ganze Breite verteilen, Scrollbalken nur bei Bedarf.

        Ob er nötig ist, wird aus der Breite ohne Balken berechnet. Mit „AsNeeded“ könnte er
        flackern, weil er selbst die Zahl der Spalten verändert.
        """
        margins = self.viewportMargins()
        area = self.contentsRect().marginsRemoved(margins)
        smallest = self._delegate.size + 2 * _INSET + GAP
        width = area.width() - 2
        columns = max(1, width // smallest)
        rows = -(-(self.model().rowCount() if self.model() else 0) // columns)
        row_height = self._delegate.sizeHint(None, None).height()
        if needed := rows * row_height > area.height():
            width -= self.verticalScrollBar().sizeHint().width()
        self._delegate.cell = max(smallest, width // max(1, width // smallest))
        policy = (Qt.ScrollBarPolicy.ScrollBarAlwaysOn if needed
                  else Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        if policy != self.verticalScrollBarPolicy():
            self.setVerticalScrollBarPolicy(policy)
        self.scheduleDelayedItemsLayout()

    def resizeEvent(self, event) -> None:
        self._fit_columns()
        super().resizeEvent(event)

    def paintEvent(self, event) -> None:
        super().paintEvent(event)
        if self.empty_text and not self.model().rowCount():
            painter = QPainter(self.viewport())
            painter.setPen(theme["muted"])
            area = self.viewport().rect().adjusted(PAD, PAD, -PAD, -PAD)
            if area.width() > 460:  # lange Hinweise in lesbarer Breite umbrechen
                area.adjust((area.width() - 460) // 2, 0, -(area.width() - 460) // 2, 0)
            painter.drawText(area, Qt.AlignmentFlag.AlignCenter | Qt.TextFlag.TextWordWrap, self.empty_text)

    def selected_paths(self) -> list[str]:
        indexes = sorted(self.selectionModel().selectedIndexes(), key=lambda i: i.row())
        return [i.data(ITEM_ROLE).path for i in indexes]

    def select_paths(self, paths: list[str]) -> int:
        """Genau diese Dateien auswählen, soweit sichtbar; liefert ihre Anzahl."""
        wanted, model, selection = set(paths), self.model(), QItemSelection()
        rows = [r for r in range(model.rowCount())
                if model.index(r, 0).data(ITEM_ROLE).path in wanted]
        for row in rows:
            selection.select(model.index(row, 0), model.index(row, 0))
        self.selectionModel().select(selection, QItemSelectionModel.SelectionFlag.ClearAndSelect)
        return len(rows)

    def visible_paths(self) -> list[str]:
        model = self.model()
        return [model.index(r, 0).data(ITEM_ROLE).path for r in range(model.rowCount())]
