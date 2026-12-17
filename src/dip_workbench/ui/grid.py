"""Rasteransicht: Modell, Filter/Sortierung und Darstellung der Miniaturen."""

from __future__ import annotations

import os
import re
import unicodedata
from dataclasses import dataclass, field
from datetime import datetime

from bisect import bisect_right

from PySide6.QtCore import (QAbstractListModel, QItemSelection, QItemSelectionModel, QMimeData,
                            QModelIndex, QPoint, QRect, QSize, QSortFilterProxyModel, Qt, QTimer, QUrl, Signal)
from PySide6.QtGui import (QColor, QFont, QFontMetrics, QKeySequence, QPainter, QPen, QPixmap,
                           QPixmapCache, QRegion, QShortcut)
from PySide6.QtWidgets import (QAbstractItemView, QApplication, QLineEdit, QListView, QStyle, QStyledItemDelegate,
                               QStyleOptionButton, QStyleOptionViewItem, QWidget)

from .. import formats, metadata
from ..catalog import Catalog, Info
from ..i18n import tr
from .theme import CONTROL, GAP, LABEL_COLORS, PAD, SMALL, TEXT, TIGHT, theme
from .thumbs import Thumbnails
from .widgets import natural_scrolling

ITEM_ROLE = Qt.ItemDataRole.UserRole
SORTS = ("Reihenfolge", "Name", "Aufnahmedatum", "Änderungsdatum", "Größe", "Bewertung", "Typ")
_INSET = 10  # Rand zwischen Kachel und Bild
_TEXT = 46  # Höhe für Name und Bewertung
_HEADER = CONTROL + GAP  # Monatsüberschrift in der Zeitleiste
_MONTHS = (tr("Januar"), tr("Februar"), tr("März"), tr("April"), tr("Mai"), tr("Juni"), tr("Juli"), tr("August"),
           tr("September"), tr("Oktober"), tr("November"), tr("Dezember"))


def month_title(key: str) -> str:
    """„2026-04“ → „April 2026“."""
    year, month = key.split("-")
    return f"{_MONTHS[int(month) - 1]} {year}"


@dataclass
class Section:
    """Ein Monat in der Zeitleiste: Zeilen start bis start + count - 1 der Ansicht, oben bei top."""
    key: str
    start: int
    count: int
    top: int = 0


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

    def set_items(self, items: list[Item], *, load_info: bool = True) -> None:
        if load_info:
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
        return flags | Qt.ItemFlag.ItemIsDragEnabled | Qt.ItemFlag.ItemIsEditable if index.isValid() else flags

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
    rename_requested = Signal(str, str)

    def name_rect(self, rect: QRect) -> QRect:
        tile = rect.adjusted(GAP // 2, GAP // 2, -GAP // 2, -GAP // 2)
        return QRect(tile.x() + _INSET, tile.top() + _INSET + self.size + GAP, tile.width() - 2 * _INSET, PAD)

    def createEditor(self, parent, option, index):
        edit = QLineEdit(parent)
        edit.setAccessibleName(tr("Dateiname"))
        edit.setAlignment(Qt.AlignmentFlag.AlignCenter)
        edit.setFixedHeight(CONTROL)
        return edit

    def updateEditorGeometry(self, editor, option, index):
        line = self.name_rect(self.parent().visualRect(index))
        line.setHeight(CONTROL)
        editor.setGeometry(line)

    def setEditorData(self, editor, index):
        # Auch eine nachgeladene Vorschau löst dataChanged aus. Den Entwurf dann stehen lassen.
        if editor.property("path"):
            return
        item = index.data(ITEM_ROLE)
        editor.setProperty("path", item.path)
        editor.setText(os.path.splitext(item.name)[0])
        editor.setToolTip(item.name)
        editor.textEdited.connect(lambda name: editor.setToolTip(name + os.path.splitext(item.name)[1]))
        editor.selectAll()

    def setModelData(self, editor, model, index):
        path = editor.property("path")
        if index.isValid() and path == index.data(ITEM_ROLE).path and editor.isModified():
            self.rename_requested.emit(path, editor.text())

    def __init__(self, thumbs: Thumbnails, parent=None):
        super().__init__(parent)
        self._thumbs = thumbs
        self.size = 180
        self.cell = self.size + 2 * _INSET + GAP

    def sizeHint(self, option, index) -> QSize:
        return QSize(self.cell, self.size + 2 * _INSET + _TEXT + GAP)

    @staticmethod
    def check_rect(rect: QRect) -> QRect:
        tile = rect.adjusted(GAP // 2, GAP // 2, -GAP // 2, -GAP // 2)
        return QRect(tile.left() + TIGHT, tile.top() + TIGHT, CONTROL, CONTROL)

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
        grid = self.parent()
        checked = index.data(Qt.ItemDataRole.CheckStateRole)
        if grid.selection_checks or checked is not None:
            marked = selected if checked is None else checked == Qt.CheckState.Checked
            mark = QStyleOptionButton()
            mark.initFrom(grid)
            mark.rect = self.check_rect(option.rect)
            mark.state |= QStyle.StateFlag.State_On if marked else QStyle.StateFlag.State_Off
            style = grid.style()
            mark.rect = style.subElementRect(QStyle.SubElement.SE_CheckBoxIndicator, mark, grid)
            style.drawPrimitive(QStyle.PrimitiveElement.PE_IndicatorCheckBox, mark, painter, grid)
        if selected and grid.state() == QAbstractItemView.State.EditingState and grid.currentIndex() == index:
            painter.restore()  # Das Eingabefeld belegt die Zeilen für Dateiname und Bewertung.
            return

        font = QFont(option.font)
        font.setPixelSize(SMALL)
        font.setWeight(QFont.Weight.DemiBold if selected else QFont.Weight.Normal)
        painter.setFont(font)
        painter.setPen(theme["text"])
        line = self.name_rect(option.rect)
        painter.drawText(line, Qt.AlignmentFlag.AlignCenter, QFontMetrics(font).elidedText(
            item.name, Qt.TextElideMode.ElideMiddle, line.width()))
        self._paint_marks(painter, line.translated(0, 20), item.info)
        painter.restore()

    def _paint_image(self, painter: QPainter, area: QRect, item: Item) -> QRect:
        pixmap = self._thumbs.lookup(item.path)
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
    rename_selection = Signal()
    rename_requested = Signal(str, str)

    def __init__(self, thumbs: Thumbnails, parent=None, *, selection_checks=False):
        self._thumbs = thumbs
        self._scroll_top = 0
        self._direction = 1
        self._requested_range = None
        self.selection_checks = selection_checks
        self._pressed_check = None
        # Zeitleiste: Monatsüberschriften und rechts die Jahresleiste statt des Scrollbalkens.
        # Vor allem anderen, Qt ruft die überschriebenen Methoden schon beim Aufbau auf.
        self._timeline = False
        self.sections: list[Section] = []
        self._tops: list[int] = []
        self._starts: list[int] = []
        self._columns = 1
        self.total = 0  # Höhe des ganzen Inhalts
        self._press = QPoint()
        self._band = QRect()
        self._months: list[Section] | None = None
        super().__init__(parent)
        self._delegate = ThumbDelegate(thumbs, self)
        self.setItemDelegate(self._delegate)
        self.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self._delegate.rename_requested.connect(self.rename_requested)
        self._name_click = QTimer(self, singleShot=True)
        self._name_click.timeout.connect(self._rename_clicked)
        self._clicked_path = None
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
        self.scrubber = TimeScrubber(self)
        self.scrubber.hide()
        self.verticalScrollBar().valueChanged.connect(self.scrubber.update)
        QPixmapCache.setCacheLimit(256 * 1024)
        theme.changed.connect(self.viewport().update)
        self.setDragDropMode(QAbstractItemView.DragDropMode.DragOnly)
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.doubleClicked.connect(self._double_clicked)
        for key in ("Return", "Enter", "Space"):
            shortcut = QShortcut(QKeySequence(key), self)
            shortcut.setContext(Qt.ShortcutContext.WidgetShortcut)
            shortcut.activated.connect(self._open_current if key == "Space" else self.rename_selection.emit)

    def _double_clicked(self, index):
        self._name_click.stop()
        self._clicked_path = None
        self.opened.emit(index.data(ITEM_ROLE).path)

    def _rename_clicked(self):
        if self.hasFocus() and self.selected_paths() == [self._clicked_path]:
            self.start_rename()

    def start_rename(self):
        self._name_click.stop()
        indexes = self.selectionModel().selectedIndexes()
        if len(indexes) != 1 or self.state() == QAbstractItemView.State.EditingState:
            return
        index = indexes[0]
        self.setCurrentIndex(index)
        self.scrollTo(index)
        self.edit(index)

    def _open_current(self) -> None:
        if self.currentIndex().isValid():
            self.opened.emit(self.currentIndex().data(ITEM_ROLE).path)

    def set_thumb_size(self, size: int) -> None:
        self._delegate.size = size
        self._fit_columns()

    def setModel(self, model) -> None:
        super().setModel(model)
        for signal in (model.modelReset, model.layoutChanged, model.rowsInserted, model.rowsRemoved):
            signal.connect(self._contents_changed)

    def _contents_changed(self, *_) -> None:
        self._name_click.stop()
        self._requested_range = None
        self._months = None  # Monate beim nächsten Anordnen neu bilden
        self._fit_columns()

    def _fit_columns(self, *_) -> None:
        """Kacheln über die ganze Breite verteilen, Scrollbalken nur bei Bedarf.

        Ob er nötig ist, wird aus der Breite ohne Balken berechnet. Mit „AsNeeded“ könnte er
        flackern, weil er selbst die Zahl der Spalten verändert.
        """
        margins = self.viewportMargins()
        area = self.contentsRect().marginsRemoved(margins)
        smallest = self._delegate.size + 2 * _INSET + GAP
        width = area.width() - 2
        if self._timeline:
            # Die Jahresleiste steht immer da, einen Scrollbalken gibt es nicht
            self._delegate.cell = max(smallest, width // max(1, width // smallest))
            self._columns = max(1, width // self._delegate.cell)
            self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
            self._place_sections()
            self.scheduleDelayedItemsLayout()
            return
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
        area = self.contentsRect()
        width = self.scrubber.sizeHint().width()
        self.scrubber.setGeometry(area.right() + 1 - width, area.top() + GAP, width, area.height() - GAP)

    # --- Zeitleiste --------------------------------------------------------

    def set_timeline(self, on: bool) -> None:
        """Nach Monaten gegliedert mit Jahresleiste, wie in „Alle Medien“. Aus: gewöhnliches Raster."""
        if on == self._timeline:
            return
        self._timeline = on
        self.scrubber.setVisible(on)
        self.setViewportMargins(PAD - GAP // 2, GAP, self.scrubber.sizeHint().width() if on else 0, 0)
        self._months = None
        if not on:
            self.sections, self._tops, self._starts, self.total = [], [], [], 0
        self._fit_columns()
        self.viewport().update()

    def timeline(self) -> bool:
        return self._timeline

    def _place_sections(self) -> None:
        """Monate aus der angezeigten Reihenfolge bilden, nur wenn sich die Dateien geändert haben, dann anordnen."""
        if self._months is None:
            self._months = self._find_months()
        sections = self._months
        height, top = self._delegate.sizeHint(None, None).height(), 0
        for section in sections:
            section.top = top
            top += _HEADER + -(-section.count // self._columns) * height
        self.sections, self._tops, self.total = sections, [x.top for x in sections], top
        self._starts = [x.start for x in sections]
        self.scrubber.update()

    def _find_months(self) -> list[Section]:
        """Jeder zusammenhängende Lauf von Dateien desselben Monats wird ein Abschnitt."""
        model = self.model()
        sections: list[Section] = []
        if model is not None:
            source = model.sourceModel()
            for row in range(model.rowCount()):
                key = source.items[model.mapToSource(model.index(row, 0)).row()].date[:7]
                if sections and sections[-1].key == key:
                    sections[-1].count += 1
                else:
                    sections.append(Section(key, row, 1))
        return sections

    def _section_of_row(self, row: int) -> int:
        return bisect_right(self._starts, row) - 1

    def section_at(self, y: int) -> Section | None:
        """Abschnitt an dieser Höhe des ganzen Inhalts."""
        number = bisect_right(self._tops, y) - 1
        return self.sections[number] if 0 <= number < len(self.sections) else None

    def _content_rect(self, row: int) -> QRect:
        section = self.sections[self._section_of_row(row)]
        place, height = row - section.start, self._delegate.sizeHint(None, None).height()
        return QRect((place % self._columns) * self._delegate.cell,
                     section.top + _HEADER + place // self._columns * height, self._delegate.cell, height)

    def visualRect(self, index) -> QRect:
        if not self._timeline or not index.isValid() or not self.sections:
            return super().visualRect(index)
        return self._content_rect(index.row()).translated(0, -self.verticalScrollBar().value())

    def indexAt(self, point) -> QModelIndex:
        if not self._timeline:
            return super().indexAt(point)
        y = point.y() + self.verticalScrollBar().value()
        section = self.section_at(y)
        if section is None or y < section.top + _HEADER or point.x() < 0:
            return QModelIndex()
        column = point.x() // self._delegate.cell
        place = (y - section.top - _HEADER) // self._delegate.sizeHint(None, None).height() * self._columns + column
        if column >= self._columns or place >= section.count:
            return QModelIndex()
        return self.model().index(section.start + place, 0)

    def verticalOffset(self) -> int:
        return self.verticalScrollBar().value() if self._timeline else super().verticalOffset()

    def horizontalOffset(self) -> int:
        return 0 if self._timeline else super().horizontalOffset()

    def updateGeometries(self) -> None:
        super().updateGeometries()
        if self._timeline:
            bar = self.verticalScrollBar()
            bar.setRange(0, max(0, self.total - self.viewport().height()))
            bar.setPageStep(self.viewport().height())

    def scrollTo(self, index, hint=QAbstractItemView.ScrollHint.EnsureVisible) -> None:
        if not self._timeline:
            return super().scrollTo(index, hint)
        if not index.isValid() or not self.sections:
            return
        bar, rect, height = self.verticalScrollBar(), self.visualRect(index), self.viewport().height()
        section = self.sections[self._section_of_row(index.row())]
        if index.row() - section.start < self._columns:
            rect.setTop(rect.top() - _HEADER)  # in der ersten Zeile eines Monats die Überschrift mitzeigen
        Hint = QAbstractItemView.ScrollHint
        if hint == Hint.PositionAtTop or hint == Hint.EnsureVisible and rect.top() < 0:
            bar.setValue(bar.value() + rect.top())
        elif hint == Hint.PositionAtBottom or hint == Hint.EnsureVisible and rect.bottom() > height:
            bar.setValue(bar.value() + rect.bottom() - height)
        elif hint == Hint.PositionAtCenter:
            bar.setValue(bar.value() + rect.center().y() - height // 2)

    def moveCursor(self, action, modifiers) -> QModelIndex:
        if not self._timeline or not self.sections:
            return super().moveCursor(action, modifiers)
        count, current = self.model().rowCount(), self.currentIndex()
        if not count:
            return QModelIndex()
        row = current.row() if current.isValid() else 0
        Move = QAbstractItemView.CursorAction
        columns = self._columns
        if action in (Move.MoveLeft, Move.MovePrevious):
            row -= 1
        elif action in (Move.MoveRight, Move.MoveNext):
            row += 1
        elif action == Move.MoveHome:
            row = 0
        elif action == Move.MoveEnd:
            row = count - 1
        elif action in (Move.MoveUp, Move.MoveDown):
            number = self._section_of_row(row)
            section = self.sections[number]
            place = row - section.start
            line, column = divmod(place, columns)
            last_line = (section.count - 1) // columns
            if action == Move.MoveDown and line < last_line:
                row = section.start + min(place + columns, section.count - 1)
            elif action == Move.MoveDown and number + 1 < len(self.sections):
                below = self.sections[number + 1]
                row = below.start + min(column, below.count - 1)  # erste Zeile des nächsten Monats
            elif action == Move.MoveUp and line > 0:
                row -= columns
            elif action == Move.MoveUp and number > 0:
                above = self.sections[number - 1]
                row = above.start + min((above.count - 1) // columns * columns + column, above.count - 1)
        elif action in (Move.MovePageUp, Move.MovePageDown):
            rect = self._content_rect(row)
            step = self.viewport().height() * (1 if action == Move.MovePageDown else -1)
            y = min(max(0, rect.center().y() + step), max(0, self.total - 1))
            section = self.section_at(y)
            line = max(0, (y - section.top - _HEADER)) // self._delegate.sizeHint(None, None).height()
            row = section.start + min(line * columns + rect.x() // self._delegate.cell, section.count - 1)
        return self.model().index(min(max(row, 0), count - 1), 0)

    def _visible_rows(self) -> tuple[int, int]:
        """Erste und letzte Zeile der Ansicht, die gerade zu sehen sind, ungefähr auf den Monat genau."""
        top = self.verticalScrollBar().value()
        first, last = self.section_at(top), self.section_at(top + self.viewport().height())
        if first is None:
            return 0, -1
        return first.start, last.start + last.count - 1

    def setSelection(self, rect, command) -> None:
        if not self._timeline:
            return super().setSelection(rect, command)
        area = rect.normalized().translated(0, self.verticalScrollBar().value())
        height, columns, cell = self._delegate.sizeHint(None, None).height(), self._columns, self._delegate.cell
        first = max(0, area.left() // cell)
        last = min(columns - 1, area.right() // cell)
        selection, model = QItemSelection(), self.model()
        number = max(0, bisect_right(self._tops, area.top()) - 1)
        while number < len(self.sections) and self.sections[number].top <= area.bottom():
            section = self.sections[number]
            body = section.top + _HEADER
            lines = -(-section.count // columns)
            top_line = max(0, (area.top() - body) // height)
            bottom_line = min(lines - 1, (area.bottom() - body) // height)
            for line in range(top_line, bottom_line + 1):
                start = section.start + line * columns + first
                end = min(section.start + line * columns + last, section.start + section.count - 1)
                if first <= last and start <= end:
                    selection.select(model.index(start, 0), model.index(end, 0))
            number += 1
        self.selectionModel().select(selection, command)

    def visualRegionForSelection(self, selection) -> QRegion:
        if not self._timeline:
            return super().visualRegionForSelection(selection)
        region, (low, high) = QRegion(), self._visible_rows()
        for part in selection:
            for row in range(max(part.top(), low), min(part.bottom(), high) + 1):
                region += self.visualRect(self.model().index(row, 0))
        return region

    def _selection_check_at(self, event):
        if not self.selection_checks or event.button() != Qt.MouseButton.LeftButton:
            return QModelIndex()
        point = event.position().toPoint()
        index = self.indexAt(point)
        if index.isValid() and self._delegate.check_rect(self.visualRect(index)).contains(point):
            return index
        return QModelIndex()

    def mouseDoubleClickEvent(self, event) -> None:
        if self._selection_check_at(event).isValid():
            event.accept()
        else:
            super().mouseDoubleClickEvent(event)

    def mousePressEvent(self, event) -> None:
        self._name_click.stop()
        self._clicked_path = None
        check = self._selection_check_at(event)
        if check.isValid():
            self._pressed_check = check.data(ITEM_ROLE).path
            event.accept()
            return
        point = event.position().toPoint()
        index = self.indexAt(point)
        if (event.button() == Qt.MouseButton.LeftButton and not event.modifiers() and index.isValid()
                and self.selectionModel().isSelected(index) and self._delegate.name_rect(self.visualRect(index)).contains(point)
                and len(self.selectionModel().selectedIndexes()) == 1):
            self._clicked_path = index.data(ITEM_ROLE).path
        self._press = point + QPoint(0, self.verticalOffset())
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event) -> None:
        super().mouseMoveEvent(event)
        if self._timeline and self.state() == QAbstractItemView.State.DragSelectingState:
            self._band = QRect(self._press, event.position().toPoint() + QPoint(0, self.verticalOffset())).normalized()
            self.viewport().update()

    def mouseReleaseEvent(self, event) -> None:
        if self._pressed_check is not None and event.button() == Qt.MouseButton.LeftButton:
            path, self._pressed_check = self._pressed_check, None
            check = self._selection_check_at(event)
            if check.isValid() and check.data(ITEM_ROLE).path == path:
                self.selectionModel().setCurrentIndex(check, QItemSelectionModel.SelectionFlag.Toggle)
            event.accept()
            return
        super().mouseReleaseEvent(event)
        point = event.position().toPoint() + QPoint(0, self.verticalOffset())
        if (self._clicked_path and event.button() == Qt.MouseButton.LeftButton
                and (point - self._press).manhattanLength() < QApplication.startDragDistance()):
            self._name_click.start(QApplication.doubleClickInterval())
        if not self._band.isNull():
            self._band = QRect()
            self.viewport().update()

    def _paint_timeline(self, event) -> None:
        painter = QPainter(self.viewport())
        offset, area = self.verticalScrollBar().value(), event.rect()
        option = QStyleOptionViewItem()
        self.initViewItemOption(option)
        hovered = self.indexAt(self.viewport().mapFromGlobal(self.cursor().pos())) \
            if self.viewport().underMouse() else QModelIndex()
        selection, model = self.selectionModel(), self.model()
        font = QFont(self.font())
        font.setPixelSize(TEXT)
        font.setWeight(QFont.Weight.DemiBold)
        height = self._delegate.sizeHint(None, None).height()
        number = max(0, bisect_right(self._tops, area.top() + offset) - 1)
        while number < len(self.sections) and self.sections[number].top <= area.bottom() + offset:
            section = self.sections[number]
            header = QRect(GAP // 2, section.top - offset, self.viewport().width() - GAP, _HEADER)
            if header.intersects(area):
                painter.setFont(font)
                painter.setPen(theme["text"])
                painter.drawText(header.adjusted(0, 0, 0, -TIGHT), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignBottom,
                                 month_title(section.key))
            body = section.top + _HEADER
            first = max(0, (area.top() + offset - body) // height)
            last = min(-(-section.count // self._columns) - 1, (area.bottom() + offset - body) // height)
            for place in range(first * self._columns, min(section.count, (last + 1) * self._columns)):
                index = model.index(section.start + place, 0)
                option.rect = self.visualRect(index)
                option.state = QStyle.StateFlag.State_Enabled
                if selection.isSelected(index):
                    option.state |= QStyle.StateFlag.State_Selected
                if index == hovered:
                    option.state |= QStyle.StateFlag.State_MouseOver
                self._delegate.paint(painter, option, index)
            number += 1
        if not self._band.isNull():
            band = self._band.translated(0, -offset)
            painter.setPen(QPen(theme["muted"], 1))
            fill = QColor(theme["select"])
            fill.setAlpha(120)
            painter.setBrush(fill)
            painter.drawRect(band)
        if (y := self.scrubber.hover_y) is not None and (title := self.scrubber.hover_title()):
            # Monat an der Stelle, auf die die Maus in der Jahresleiste zeigt
            painter.setFont(font)
            metrics = QFontMetrics(font)
            box = QRect(0, 0, metrics.horizontalAdvance(title) + 2 * PAD, CONTROL)
            box.moveTopRight(QPoint(self.viewport().width() - GAP, min(max(0, y - CONTROL // 2),
                                                                         self.viewport().height() - CONTROL)))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(theme["ink"])
            painter.drawRoundedRect(box, 8, 8)
            painter.setPen(theme["on_ink"])
            painter.drawText(box, Qt.AlignmentFlag.AlignCenter, title)

    def _request_thumbnails(self):
        model = self.model()
        count = model.rowCount() if model else 0
        top = self.verticalScrollBar().value()
        if top != self._scroll_top:
            self._direction = 1 if top > self._scroll_top else -1
            self._scroll_top = top
        height = self.viewport().height()

        # Die Kacheln sind auch in der Zeitleiste nach ihrer Höhe im Raster geordnet.
        def first_at(y):
            return bisect_right(range(count), y - 1, key=lambda row: self.visualRect(model.index(row, 0)).bottom())

        def end_at(y):
            return bisect_right(range(count), y - 1, key=lambda row: self.visualRect(model.index(row, 0)).top())

        first, end = first_at(0), end_at(height)
        ahead = (range(end, end_at(3 * height)) if self._direction > 0 else
                 range(first - 1, first_at(-2 * height) - 1, -1))
        visible = [model.index(row, 0).data(ITEM_ROLE).path for row in range(first, end)]
        upcoming = [model.index(row, 0).data(ITEM_ROLE).path for row in ahead]
        # Nach Pfaden vergleichen: Ein neuer Ordner kann dieselben Zeilen belegen.
        requested = visible, upcoming, self._thumbs.revision
        if requested != self._requested_range:
            self._requested_range = requested
            self._thumbs.request_grid(visible, upcoming)

    def hideEvent(self, event):
        self._requested_range = None
        self._thumbs.request_grid([], [])
        super().hideEvent(event)

    def paintEvent(self, event) -> None:
        self._request_thumbnails()
        if self._timeline and self.sections:
            self._paint_timeline(event)
            return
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


class TimeScrubber(QWidget):
    """Jahresleiste rechts neben der Zeitleiste: zeigt, wo die Jahre liegen; Klicken und Ziehen springt hin."""

    def __init__(self, grid: GridView):
        super().__init__(grid)
        self._grid = grid
        self.hover_y: int | None = None
        self.setMouseTracking(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setToolTip(tr("Zum Springen klicken oder ziehen"))
        theme.changed.connect(self.update)

    def _font(self) -> QFont:
        font = QFont(self.font())
        font.setPixelSize(SMALL)
        return font

    def sizeHint(self) -> QSize:
        return QSize(QFontMetrics(self._font()).horizontalAdvance("0000") + 2 * GAP, 0)

    def _content_y(self, y: int) -> int:
        """Höhe in der Leiste → Höhe im ganzen Inhalt."""
        return int(min(max(0.0, y / max(1, self.height())), 1.0) * self._grid.total)

    def hover_title(self) -> str:
        if self.hover_y is None:
            return ""
        section = self._grid.section_at(min(self._content_y(self.hover_y), max(0, self._grid.total - 1)))
        return month_title(section.key) if section else ""

    def paintEvent(self, event) -> None:
        grid, height = self._grid, self.height()
        if not grid.sections or not grid.total:
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setFont(self._font())
        line = QFontMetrics(painter.font()).height()
        scale = height / grid.total
        middle = self.width() / 2
        # Wo jedes Jahr beginnt; das nächste begrenzt, wie weit eine zu eng stehende Zahl nach unten rücken darf
        years = [(int(x.top * scale), x.key[:4]) for n, x in enumerate(grid.sections)
                 if n == 0 or x.key[:4] != grid.sections[n - 1].key[:4]]
        label_bottom, labels = -line, []
        for number, (y, year) in enumerate(years):
            limit = years[number + 1][0] if number + 1 < len(years) else height
            if max(y, label_bottom) + line <= max(limit, y + line):
                y = max(y, label_bottom)
                painter.setPen(theme["muted"])
                painter.drawText(QRect(0, y, self.width(), line), Qt.AlignmentFlag.AlignCenter, year)
                label_bottom = y + line
                labels.append(y)
        # Monate als Punkte, wo keine Jahreszahl steht
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(theme["muted"])
        last = -line
        for section in grid.sections:
            y = int(section.top * scale) + TIGHT
            if y - last >= TIGHT and not any(top <= y < top + line for top in labels):
                painter.drawEllipse(QPoint(int(middle), y), 1, 1)
                last = y
        # Wo man gerade ist
        top = int(grid.verticalScrollBar().value() * scale)
        painter.setPen(QPen(theme["text"], 2))
        painter.drawLine(GAP, top + 1, self.width() - GAP, top + 1)
        if self.hover_y is not None:
            painter.setPen(QPen(theme["ink"], 2))
            painter.drawLine(0, self.hover_y, self.width(), self.hover_y)

    def _jump(self, y: int) -> None:
        self._grid.verticalScrollBar().setValue(self._content_y(y))

    def mousePressEvent(self, event) -> None:
        self._jump(int(event.position().y()))

    def mouseMoveEvent(self, event) -> None:
        self.hover_y = int(event.position().y())
        if event.buttons() & Qt.MouseButton.LeftButton:
            self._jump(self.hover_y)
        self.update()
        self._grid.viewport().update()

    def leaveEvent(self, event) -> None:
        self.hover_y = None
        self.update()
        self._grid.viewport().update()
