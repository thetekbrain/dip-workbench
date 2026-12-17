"""Druckansicht: Seiten mit Vorschau aufteilen, Fotos einzeln zuschneiden und drehen, Vorlagen sichern,
an den Druckdialog des Systems geben oder als PDF speichern."""

from __future__ import annotations

import json
import os
import re
import uuid
from dataclasses import dataclass, replace
from pathlib import Path

from PySide6.QtCore import QMarginsF, QPointF, QRectF, QSizeF, Qt, Signal
from PySide6.QtGui import (QColorSpace, QFont, QFontMetricsF, QImage, QKeySequence, QPageLayout, QPageSize, QPainter,
                           QPen, QShortcut)
from PySide6.QtPrintSupport import QPrintDialog, QPrinter, QPrinterInfo
from PySide6.QtWidgets import (QCheckBox, QComboBox, QDialogButtonBox, QDoubleSpinBox, QFileDialog, QHBoxLayout,
                               QInputDialog, QLabel, QMessageBox, QProgressBar, QPushButton, QScrollArea, QSizePolicy,
                               QSlider, QSpinBox, QVBoxLayout, QWidget)

from .. import formats, printing
from ..i18n import tr
from .common import Tasks, for_screen, to_qimage
from .dialogs import _button_box, _form
from .theme import CONTROL, GAP, GROUP, PAD, ROW, theme
from .widgets import IconButton, role

_SIDE = 400  # Breite der Vorschau
_FIELDS = 300  # Breite der Felder rechts
_THUMBS = 80  # so viele Vorschaubilder bleiben im Speicher
_ZOOM = 400  # stärkster Zuschnitt in Prozent
_PHOTO = {"3.5x5": "9 × 13 cm", "4x6": "10 × 15 cm", "5x7": "13 × 18 cm",
          "7x10": "18 × 25 cm", "8x10": "20 × 25 cm"}
_SIZES = ((9, 13), (10, 15), (13, 18), (15, 20), (20, 30))
_MM = QPageSize.Unit.Millimeter


@dataclass
class Paper:
    label: str
    size: QPageSize
    least: printing.Box  # Rand, den der Drucker braucht, im Hochformat
    borderless: QPageSize | None = None


def default_paper() -> tuple[str, tuple[float, float]] | None:
    """Name des Standarddruckers und sein größtes Papier in Millimetern, oder None ohne Drucker."""
    info = QPrinterInfo.defaultPrinter()
    if info.isNull():
        return None
    sizes = [s.size(_MM) for s in info.supportedPageSizes() if not s.key().startswith("Env")]
    if not sizes:
        return None
    largest = max(sizes, key=lambda s: s.width() * s.height())
    return printer_label(info), (largest.width(), largest.height())


def printer_label(info: QPrinterInfo) -> str:
    """Lesbarer Name: die Beschreibung, außer sie ist nur eine Netzadresse, dann das Modell."""
    text = info.description()
    if not text or re.fullmatch(r"[\d.]+|[\da-fA-F]*:[\da-fA-F:.]*", text):
        text = re.sub(r"-AirPrint$", "", info.makeAndModel()) or text or info.printerName()
    return text


def printer_names() -> list[str]:
    return QPrinterInfo.availablePrinterNames()


def papers(printer: QPrinter) -> list[Paper]:
    """Papiergrößen des eingestellten Druckers, randlose Fassungen mit der gewöhnlichen zusammengefasst."""
    info = QPrinterInfo.printerInfo(printer.printerName())
    sizes = [] if info.isNull() else [s for s in info.supportedPageSizes() if not s.key().startswith("Env")]
    if not sizes:
        standard = QPageSize.PageSizeId
        sizes = [QPageSize(s) for s in (standard.A4, standard.A3, standard.A5, standard.A6, standard.Letter)]
        sizes += [QPageSize(QSizeF(10 * w, 10 * h), _MM, f"{w} × {h} cm", QPageSize.SizeMatchPolicy.ExactMatch)
                  for w, h in _SIZES[:-1]]
        return [Paper(_label(s), s, (0, 0, 0, 0), s) for s in sizes]
    found: dict[str, Paper] = {}
    for size in sizes:
        printer.setPageSize(size)
        least = _least(printer)
        key = _base(size)
        paper = found.setdefault(key, Paper(_label(size), size, least))
        if not any(least):
            paper.borderless = size
        elif not any(paper.least):
            paper.size, paper.least = size, least
    return list(found.values())


def _least(printer: QPrinter) -> printing.Box:
    margins = QPageLayout(printer.pageLayout())
    margins.setUnits(QPageLayout.Unit.Millimeter)
    margins = margins.minimumMargins()
    return margins.left(), margins.top(), margins.right(), margins.bottom()


def _base(size: QPageSize) -> str:
    """Kennung ohne den Zusatz der randlosen Fassung, etwa „3.5x5“ statt „3.5x5.Fullbleed“."""
    return re.sub(r"\.[A-Za-z]+$", "", size.key())


def _label(size: QPageSize) -> str:
    key = _base(size)
    if key in _PHOTO:
        return f"{_PHOTO[key]} ({key.replace('x', ' × ')}″)"
    area = size.size(_MM)
    dimensions = f"{area.width():.0f} × {area.height():.0f} mm"
    name = size.name()
    if "cm" in name:
        return name
    return dimensions if re.match(r"[\d.]+ ?x ?[\d.]+", name) else f"{name} ({dimensions})"


def draw_page(painter: QPainter, scale: float, entries: list, setup: printing.Setup) -> None:
    """Eine Seite malen, `scale` sind Punkte je Millimeter.

    `entries` sind (Feld, Bild, Anordnung, Bilddaten oder None).
    """
    for cell, item, placement, image in entries:
        x, y, width, height = (value * scale for value in placement.box)
        if image is None:
            painter.fillRect(QRectF(x, y, width, height), Qt.GlobalColor.lightGray)
        else:
            left, top, part, high = placement.crop
            if placement.crop != (0, 0, 1, 1):
                image = image.copy(round(left * image.width()), round(top * image.height()),
                                   max(1, round(part * image.width())), max(1, round(high * image.height())))
            painter.save()
            painter.translate(x, y)
            if placement.turned:
                painter.translate(width, 0)
                painter.rotate(90)
                width, height = height, width
            painter.drawImage(QRectF(0, 0, width, height), image)
            painter.restore()
        if setup.mode == printing.CONTACT:
            size = max(1, round(2.8 * scale))
            font = QFont(painter.font())
            font.setPixelSize(size)
            painter.setFont(font)
            painter.setPen(Qt.GlobalColor.black)
            line = QRectF(cell[0] * scale, (cell[1] + cell[3] - printing.NAME_HEIGHT) * scale,
                          cell[2] * scale, printing.NAME_HEIGHT * scale)
            # Mit dem Maß des Malgeräts messen, sonst ist der Name auf dem Drucker zu lang
            metrics = QFontMetricsF(font, painter.device())
            name = metrics.elidedText(os.path.basename(item.path), Qt.TextElideMode.ElideMiddle, line.width())
            painter.drawText(line, Qt.AlignmentFlag.AlignCenter, name)


class PageView(QWidget):
    """Vorschau einer Seite. Ein Klick wählt ein Foto; fällt etwas weg, lässt sich der Ausschnitt ziehen oder mit
    den Pfeiltasten verschieben."""

    shifted = Signal(object, float, float)  # Bild, Verschiebung in Millimetern auf dem Papier
    chosen = Signal(object)  # gewähltes Bild oder None

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setMinimumSize(_SIDE, _SIDE)
        self.setMouseTracking(True)
        self.setAccessibleName(tr("Vorschau"))
        self.text = ""
        self._setup = printing.Setup()
        self._entries: list = []
        self._chosen = 0
        self._last: QPointF | None = None

    def show_page(self, setup: printing.Setup, entries: list, text: str = "") -> None:
        before = self.chosen_item()
        self._setup, self._entries, self.text = setup, entries, text
        self._chosen = min(self._chosen, max(0, len(entries) - 1))
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus if entries else Qt.FocusPolicy.NoFocus)
        self.update()
        if self.chosen_item() != before:
            self.chosen.emit(self.chosen_item())

    def chosen_item(self):
        return self._entries[self._chosen][1] if self._chosen < len(self._entries) else None

    @staticmethod
    def _movable(entry) -> bool:
        return min(entry[2].crop[2:]) < 0.999

    def _sheet(self) -> tuple[QRectF, float]:
        width, height = self._setup.page
        scale = min((self.width() - 2 * PAD) / width, (self.height() - 2 * PAD) / height)
        return QRectF((self.width() - width * scale) / 2, (self.height() - height * scale) / 2,
                      width * scale, height * scale), scale

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.fillRect(self.rect(), theme["canvas"])
        sheet, scale = self._sheet()
        painter.fillRect(sheet, Qt.GlobalColor.white)
        painter.setPen(QPen(theme["border"], 1))
        painter.drawRect(sheet)
        if self.text:
            painter.setPen(Qt.GlobalColor.black)
            painter.drawText(sheet.adjusted(PAD, PAD, -PAD, -PAD),
                             Qt.AlignmentFlag.AlignCenter | Qt.TextFlag.TextWordWrap, self.text)
            return
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        painter.save()
        painter.translate(sheet.topLeft())
        draw_page(painter, scale, self._entries, self._setup)
        painter.restore()
        if self._setup.borderless:
            # Was außerhalb der Linie liegt, druckt der Drucker über das Papier hinaus
            edge = printing.OVERSPRAY * scale
            pen = QPen(Qt.GlobalColor.white, 1, Qt.PenStyle.DashLine)
            painter.setPen(QPen(Qt.GlobalColor.black, 3))
            painter.drawRect(sheet.adjusted(edge, edge, -edge, -edge))
            painter.setPen(pen)
            painter.drawRect(sheet.adjusted(edge, edge, -edge, -edge))
        if len(self._entries) > 1 or self.hasFocus() and self._entries:
            frame = self._area(self._entries[self._chosen])
            painter.setPen(QPen(Qt.GlobalColor.black, 3))  # dunkel um hell bleibt auf jedem Foto sichtbar
            painter.drawRect(frame)
            painter.setPen(QPen(Qt.GlobalColor.white, 1))
            painter.drawRect(frame)

    def _area(self, entry) -> QRectF:
        sheet, scale = self._sheet()
        x, y, width, height = (value * scale for value in entry[2].box)
        return QRectF(sheet.x() + x, sheet.y() + y, width, height)

    def _hit(self, position: QPointF) -> int | None:
        return next((i for i, entry in enumerate(self._entries) if self._area(entry).contains(position)), None)

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton and (hit := self._hit(event.position())) is not None:
            changed = hit != self._chosen
            self._chosen = hit
            self._last = event.position() if self._movable(self._entries[hit]) else None
            self.update()
            if changed:
                self.chosen.emit(self.chosen_item())

    def mouseMoveEvent(self, event) -> None:
        if self._last is None:
            hit = self._hit(event.position())
            self.setCursor(Qt.CursorShape.SizeAllCursor if hit is not None and self._movable(self._entries[hit])
                           else Qt.CursorShape.ArrowCursor)
            return
        way, scale = event.position() - self._last, self._sheet()[1]
        self._last = event.position()
        self._move(way.x() / scale, way.y() / scale)

    def mouseReleaseEvent(self, event) -> None:
        self._last = None

    def _move(self, x: float, y: float) -> None:
        if self._chosen < len(self._entries):
            self.shifted.emit(self._entries[self._chosen][1], x, y)

    def keyPressEvent(self, event) -> None:
        keys = {Qt.Key.Key_Left: (-1, 0), Qt.Key.Key_Right: (1, 0), Qt.Key.Key_Up: (0, -1), Qt.Key.Key_Down: (0, 1)}
        if event.key() in keys and self._entries and self._movable(self._entries[self._chosen]):
            self._move(*keys[event.key()])
        else:
            super().keyPressEvent(event)

    def focusInEvent(self, event) -> None:
        self.update()

    def focusOutEvent(self, event) -> None:
        self.update()


def _templates() -> list[tuple[str, dict]]:
    """Mitgelieferte Vorlagen: (Name, Einstellungen wie in `PrintView.values`)."""
    return [
        (tr("10 × 15 cm randlos"), dict(paper="4x6", landscape=False, borderless=True, mode=printing.SINGLE,
                                        fill=True)),
        (tr("A4 randlos"), dict(paper="A4", landscape=False, borderless=True, mode=printing.SINGLE, fill=True)),
        (tr("2 × 10 × 15 cm auf A4"), dict(paper="A4", borderless=False, margin=10, mode=printing.FIXED,
                                           size="10x15", gap=5, fill=True)),
        (tr("4 × 9 × 13 cm auf A4"), dict(paper="A4", borderless=False, margin=10, mode=printing.FIXED,
                                          size="9x13", gap=5, fill=True)),
        (tr("Kontaktabzug auf A4"), dict(paper="A4", landscape=False, borderless=False, margin=10,
                                         mode=printing.CONTACT, contact_columns=4, contact_rows=5, gap=5)),
    ]


class PrintView(QWidget):
    """Druckansicht im Hauptfenster für ausgewählte Dateien. `closed` meldet am Ende, was geschehen ist."""

    closed = Signal(str)

    def __init__(self, paths: list[str], tasks: Tasks, settings, parent=None, name: str = "",
                 turns: dict[str, int] | None = None):
        super().__init__(parent)
        self.report = ""
        turns = turns or {}
        self._paths = paths
        self._name = name or (Path(paths[0]).stem if len(paths) == 1 else "DIP Workbench")
        self._tasks, self._settings = tasks, settings
        self._open, self._running, self._stop = True, False, False
        self._files: list[list[printing.Item]] | None = None  # bis sie geprüft sind
        self._unreadable: list[str] = []
        self._adjust: dict[printing.Item, printing.Adjust] = {}
        self._problem = ""  # Hinweis zur zuletzt gewählten Vorlage
        self._template_values: dict | None = None  # Stand beim Wählen der Vorlage
        self._thumbs: dict[tuple, QImage | None] = {}
        self._loading: set[tuple] = set()
        self._number = 0
        self._videos = sum(formats.kind(p) == "video" for p in paths)
        self._printer = QPrinter(QPrinter.PrinterMode.HighResolution)
        self._printer.setFullPage(True)
        self._papers: list[Paper] = []

        def saved(key, fallback):
            return settings.value(f"print/{key}", fallback)

        self._device = QComboBox()
        for printer in printer_names():
            self._device.addItem(printer_label(QPrinterInfo.printerInfo(printer)), printer)
        wanted = self._device.findData(saved("printer", QPrinterInfo.defaultPrinterName()))
        self._device.setCurrentIndex(max(0, wanted))
        if not self._device.count():
            self._device.addItem(tr("Kein Drucker eingerichtet"), "")
            self._device.setEnabled(False)
        self._paper = QComboBox()
        for box in (self._device, self._paper):
            box.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
            box.setMinimumContentsLength(10)
        self._direction = QComboBox()
        self._direction.addItem(tr("Hochformat"), False)
        self._direction.addItem(tr("Querformat"), True)
        self._borderless = QCheckBox(tr("Randlos"), checked=saved("borderless", "false") == "true")
        self._margin = QDoubleSpinBox(minimum=0, maximum=100, value=float(saved("margin", 10)), decimals=0,
                                      suffix=" mm")
        self._mode = QComboBox()
        for text, value in ((tr("Ein Foto je Seite"), printing.SINGLE), (tr("Mehrere je Seite"), printing.GRID),
                            (tr("Feste Größe"), printing.FIXED),
                            (tr("Kontaktabzug mit Dateinamen"), printing.CONTACT)):
            self._mode.addItem(text, value)
        self._mode.setCurrentIndex(max(0, self._mode.findData(saved("mode", printing.SINGLE))))
        self._columns = QSpinBox(minimum=1, maximum=12, value=2)
        self._rows = QSpinBox(minimum=1, maximum=20, value=2)
        self._columns.setToolTip(tr("Nebeneinander"))
        self._rows.setToolTip(tr("Untereinander"))
        self._grids = {mode: [int(saved(f"{mode}_columns", columns)), int(saved(f"{mode}_rows", rows))]
                       for mode, columns, rows in ((printing.GRID, 2, 2), (printing.CONTACT, 4, 5))}
        self._size = QComboBox()
        for size in _SIZES:
            self._size.addItem("{} × {} cm".format(*size), f"{size[0]}x{size[1]}")
        self._size.addItem(tr("Eigene Größe"), "own")
        self._size.setCurrentIndex(max(0, self._size.findData(saved("size", "10x15"))))
        self._width = QDoubleSpinBox(minimum=1, maximum=120, value=float(saved("width", 10)), decimals=1,
                                     suffix=" cm")
        self._height = QDoubleSpinBox(minimum=1, maximum=120, value=float(saved("height", 10)), decimals=1,
                                     suffix=" cm")
        self._width.setToolTip(tr("Fotobreite"))
        self._height.setToolTip(tr("Fotohöhe"))
        self._gap = QDoubleSpinBox(minimum=0, maximum=50, value=float(saved("gap", 5)), decimals=0, suffix=" mm")
        self._fill = QComboBox()
        self._fill.addItem(tr("Ganzes Foto zeigen"), False)
        self._fill.addItem(tr("Fläche füllen"), True)
        self._fill.setToolTip(tr("Beim Füllen fällt weg, was übersteht. Den Ausschnitt verschiebst du "
                                 "in der Vorschau."))
        self._turn = QCheckBox(tr("Fotos drehen, wenn sie so größer werden"), checked=True)
        self._pages = QCheckBox(tr("Alle Seiten von PDF und TIFF"))

        self._template = QComboBox()
        self._store = QPushButton(tr("Als Vorlage sichern …"), autoDefault=False)
        self._store.setToolTip(tr("Die jetzigen Einstellungen als Vorlage sichern"))
        self._drop = QPushButton(tr("Löschen"), autoDefault=False)
        self._drop.setToolTip(tr("Die gewählte eigene Vorlage löschen"))
        self._fill_templates()

        form = _form()
        form.addRow(tr("Vorlage"), self._template)
        form.addRow("", self._row(self._store, self._drop, None))
        form.addRow(tr("Drucker"), self._device)
        form.addRow(tr("Papier"), self._paper)
        form.addRow(tr("Ausrichtung"), self._direction)
        form.addRow(tr("Rand"), self._row(self._margin, self._borderless, None))
        form.addRow(tr("Aufteilung"), self._mode)
        self._times = QLabel("×")
        self._times.setMinimumHeight(CONTROL)
        self._detail = QLabel()
        self._detail.setMinimumHeight(CONTROL)
        form.addRow(self._detail, self._row(self._size, self._columns, self._times, self._rows, None))
        self._own = self._row(self._width, QLabel("×"), self._height, None)
        self._own_row = QWidget()
        self._own_row.setLayout(self._own)
        self._own.setContentsMargins(0, 0, 0, 0)
        form.addRow("", self._own_row)
        form.addRow(tr("Abstand"), self._row(self._gap, None))
        form.addRow(tr("Darstellung"), self._fill)
        form.addRow("", self._turn)
        if any(p.lower().endswith((".pdf", ".tif", ".tiff")) for p in paths):
            form.addRow("", self._pages)
        self._form = form
        for box in (self._device, self._paper, self._template):
            box.setMinimumWidth(_FIELDS)

        # Werkzeuge für das in der Vorschau gewählte Foto, gleich unter der Vorschau
        self._rotate = IconButton("rotate", tr("Das gewählte Foto im Feld um 90 Grad drehen"))
        self._zoom = QSlider(Qt.Orientation.Horizontal, minimum=100, maximum=_ZOOM, singleStep=5, pageStep=25)
        self._zoom.setToolTip(tr("Das gewählte Foto weiter zuschneiden; den Ausschnitt verschiebst du in der "
                                 "Vorschau"))
        self._zoom.setAccessibleName(tr("Zuschnitt"))
        self._zoom_text = QLabel("100 %")
        self._zoom_text.setMinimumWidth(QFontMetricsF(self._zoom_text.font()).horizontalAdvance("400 %") + GAP)
        self._reset = QPushButton(tr("Zurücksetzen"), autoDefault=False)
        self._reset.setToolTip(tr("Drehung, Zuschnitt und Ausschnitt des gewählten Fotos wieder automatisch"))

        self._view = PageView()
        self._view.shifted.connect(self._shift)
        self._view.chosen.connect(lambda _: self._show_photo())
        self._back = IconButton("previous", tr("Vorherige Seite"), lambda: self._turn_to(self._number - 1))
        self._next = IconButton("next", tr("Nächste Seite"), lambda: self._turn_to(self._number + 1))
        self._where = role(QLabel(" "), "muted")
        self._quality = role(QLabel(" "), "muted")
        side = QVBoxLayout()
        side.setSpacing(ROW)
        side.addWidget(self._view, 1)
        side.addLayout(self._row(self._back, self._next, self._where, None, self._quality))
        side.addLayout(self._row(self._rotate, self._zoom, self._zoom_text, self._reset))
        right = QVBoxLayout()
        right.setContentsMargins(0, 0, PAD, 0)
        right.setSpacing(ROW)
        right.addWidget(role(QLabel(tr("Seite")), "section"))
        right.addLayout(form)
        right.addStretch(1)
        holder = QWidget()
        holder.setLayout(right)
        scroll = QScrollArea()
        scroll.setWidget(holder)
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setMinimumWidth(holder.sizeHint().width() + PAD)
        columns = QHBoxLayout()
        columns.setSpacing(GROUP)
        columns.addLayout(side, 1)
        columns.addWidget(scroll)

        self._note = role(QLabel(wordWrap=True), "muted")
        self._bar = QProgressBar()
        self._bar.hide()
        self._buttons = _button_box()
        self._save = self._buttons.addButton(tr("Als PDF speichern …"), QDialogButtonBox.ButtonRole.ActionRole)
        self._start = self._buttons.addButton(tr("Drucken …"), QDialogButtonBox.ButtonRole.AcceptRole)
        self._close = self._buttons.addButton(tr("Schließen"), QDialogButtonBox.ButtonRole.RejectRole)
        for button in (self._save, self._close):
            button.setAutoDefault(False)
        self._start.setDefault(True)
        self._save.clicked.connect(self._save_pdf)
        self._buttons.accepted.connect(self._print)
        self._buttons.rejected.connect(self.reject)
        heading = QHBoxLayout()
        heading.setSpacing(GAP)
        heading.addWidget(IconButton("back", tr("Zurück (Esc)"), self.reject, CONTROL))
        titles = QVBoxLayout()
        titles.setSpacing(0)
        titles.addWidget(role(QLabel(tr("Drucken")), "title"))
        count = tr("{n} Dateien", n=len(paths)) + (f" · {name}" if name else "")
        titles.addWidget(role(QLabel(count), "muted"))
        heading.addLayout(titles)
        heading.addStretch(1)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(PAD, ROW, PAD, PAD)
        layout.setSpacing(PAD)
        layout.addLayout(heading)
        layout.addLayout(columns, 1)
        layout.addWidget(self._note)
        layout.addWidget(self._bar)
        layout.addWidget(self._buttons)
        escape = QShortcut(QKeySequence(Qt.Key.Key_Escape), self, self.reject)
        escape.setContext(Qt.ShortcutContext.WidgetWithChildrenShortcut)  # nur, solange die Druckansicht zu sehen ist

        self._load_papers(saved("paper", ""))
        self._mode_changed()
        self._device.currentIndexChanged.connect(lambda _: self._load_papers(self._paper_key()))
        self._mode.currentIndexChanged.connect(self._mode_changed)
        for signal in (self._paper.currentIndexChanged, self._direction.currentIndexChanged, self._borderless.toggled,
                       self._margin.valueChanged, self._size.currentIndexChanged, self._width.valueChanged,
                       self._height.valueChanged, self._gap.valueChanged, self._fill.currentIndexChanged,
                       self._turn.toggled, self._pages.toggled, self._columns.valueChanged, self._rows.valueChanged):
            signal.connect(lambda *_: self._update())
        self._template.activated.connect(self._choose_template)
        self._store.clicked.connect(self._store_template)
        self._drop.clicked.connect(self._drop_template)
        self._rotate.clicked.connect(self._rotate_photo)
        self._zoom.valueChanged.connect(self._zoom_photo)
        self._reset.clicked.connect(self._reset_photo)
        self._show_photo()
        self._tasks.run(lambda: printing.probe(paths, lambda: not self._open, turns), self._probed)

    @staticmethod
    def _row(*parts) -> QHBoxLayout:
        row = QHBoxLayout()
        row.setSpacing(GAP)
        for part in parts:
            row.addStretch(1) if part is None else row.addWidget(part)
        return row

    # --- Einstellungen -----------------------------------------------------

    def _paper_key(self) -> str:
        index = self._paper.currentIndex()
        return self._papers[index].size.key() if 0 <= index < len(self._papers) else ""

    def _load_papers(self, wanted: str) -> None:
        """Papiergrößen des gewählten Druckers; das bisherige Papier bleibt, wenn auch er es kennt."""
        info = QPrinterInfo.printerInfo(self._device.currentData() or "")
        if not info.isNull():
            self._printer.setPrinterName(info.printerName())
        self._papers = papers(self._printer)
        keys = [p.size.key() for p in self._papers]
        usual = "" if info.isNull() else info.defaultPageSize().key()
        choice = next((key for key in (wanted, usual, "A4") if key in keys), keys[0])
        self._paper.blockSignals(True)
        self._paper.clear()
        self._paper.addItems([p.label for p in self._papers])
        self._paper.setCurrentIndex(keys.index(choice))
        self._paper.blockSignals(False)
        self._update()

    def _mode_changed(self, *_) -> None:
        mode = self._mode.currentData()
        for box, number in zip((self._columns, self._rows), self._grids.get(mode, (1, 1))):
            box.blockSignals(True)
            box.setValue(number)
            box.blockSignals(False)
        self._fill.blockSignals(True)
        self._fill.setCurrentIndex(1 if mode == printing.FIXED else 0)  # 10 × 15 soll auch 10 × 15 werden
        self._fill.blockSignals(False)
        self._update()

    def setup(self) -> printing.Setup:
        paper, mode = self._papers[self._paper.currentIndex()], self._mode.currentData()
        landscape = self._direction.currentData()
        borderless = self._borderless.isChecked() and paper.borderless is not None
        area = (paper.borderless if borderless else paper.size).size(_MM)
        size = (self._width.value(), self._height.value()) if self._size.currentData() == "own" else \
            tuple(map(float, self._size.currentData().split("x")))
        return printing.Setup(
            paper=(area.width(), area.height()), landscape=landscape,
            margins=(0, 0, 0, 0) if borderless else
            printing.safe_margins(self._margin.value(), paper.least, landscape),
            mode=mode, gap=self._gap.value(), columns=self._columns.value(), rows=self._rows.value(),
            size=(size[0] * 10, size[1] * 10), fill=self._fill.currentData(), turn=self._turn.isChecked(),
            borderless=borderless)

    def items(self) -> list[printing.Item]:
        return [item for pages in self._files or () for item in (pages if self._pages.isChecked() else pages[:1])]

    def entries(self, number: int, setup: printing.Setup) -> list[tuple]:
        """Was auf Seite `number` liegt: (Feld, Bild, Anordnung)."""
        cells = printing.cells(setup)
        return [(cell, item, self._place(item, cell, setup))
                for cell, item in zip(cells, self.items()[number * len(cells):])]

    def _place(self, item: printing.Item, cell: printing.Box, setup: printing.Setup) -> printing.Placement:
        adjust = self._adjust.get(item, printing.Adjust())
        return printing.place(item.size, cell, setup, adjust.focus, adjust.zoom, adjust.turned)

    # --- Vorschau ----------------------------------------------------------

    def _probed(self, result) -> None:
        if self._open:
            self._files, self._unreadable = result
            self._update()

    def _turn_to(self, number: int) -> None:
        self._number = number
        self._update()

    def _shift(self, item: printing.Item, x: float, y: float) -> None:
        """Das Foto folgt dem Zeiger, also wandert der Ausschnitt in die Gegenrichtung."""
        placement = next(p for _, i, p in self.entries(self._number, self.setup()) if i == item)
        if placement.turned:
            x, y = y, -x
        adjust = self._adjust.get(item, printing.Adjust())
        whole, focus = printing.full_size(placement), list(adjust.focus)
        for axis, way in enumerate((x, y)):
            spare = whole[axis] * (1 - placement.crop[2 + axis])
            if spare > 0.01:
                focus[axis] = min(1, max(0, focus[axis] - way / spare))
        self._adjust[item] = replace(adjust, focus=tuple(focus))
        self._update()

    # --- Einzelnes Foto ----------------------------------------------------

    def _chosen_entry(self):
        item = self._view.chosen_item()
        return next(((cell, i, p) for cell, i, p in self.entries(self._number, self.setup()) if i == item), None) \
            if item is not None and self._files is not None and printing.cells(self.setup()) else None

    def _show_photo(self) -> None:
        """Werkzeuge auf das gewählte Foto einstellen."""
        entry = self._chosen_entry()
        contact = self._mode.currentData() == printing.CONTACT
        for widget in (self._rotate, self._zoom, self._reset):
            widget.setEnabled(entry is not None and not contact and not self._running)
        if entry is None:
            return
        item = entry[1]
        zoom = round(self._adjust.get(item, printing.Adjust()).zoom * 100)
        self._zoom.blockSignals(True)
        self._zoom.setValue(zoom)
        self._zoom.blockSignals(False)
        self._zoom_text.setText(f"{zoom} %")
        self._reset.setEnabled(self._reset.isEnabled() and item in self._adjust)

    def _rotate_photo(self) -> None:
        if entry := self._chosen_entry():
            item, placement = entry[1], entry[2]
            adjust = self._adjust.get(item, printing.Adjust())
            self._adjust[item] = replace(adjust, turned=not placement.turned, focus=(0.5, 0.5))
            self._update()

    def _zoom_photo(self, value: int) -> None:
        self._zoom_text.setText(f"{value} %")
        if entry := self._chosen_entry():
            adjust = self._adjust.get(entry[1], printing.Adjust())
            self._adjust[entry[1]] = replace(adjust, zoom=value / 100)
            self._update()

    def _reset_photo(self) -> None:
        if entry := self._chosen_entry():
            self._adjust.pop(entry[1], None)
            self._update()

    # --- Vorlagen ----------------------------------------------------------

    def _own_templates(self) -> list[dict]:
        try:
            found = json.loads(self._settings.value("print/templates", "[]") or "[]")
        except ValueError:
            return []
        return [t for t in found if isinstance(t, dict) and isinstance(t.get("name"), str)
                and isinstance(t.get("values"), dict)]

    def _fill_templates(self, chosen: str = "") -> None:
        self._template.blockSignals(True)
        self._template.clear()
        self._template.addItem(tr("Eigene Einstellungen"), None)
        for name, values in _templates():
            self._template.addItem(name, ("builtin", values))
        own = self._own_templates()
        if own:
            self._template.insertSeparator(self._template.count())
        for template in own:
            self._template.addItem(template["name"], ("own", template["values"]))
        index = next((i for i in range(self._template.count() - 1, 0, -1)
                      if chosen and self._template.itemText(i) == chosen), 0)  # eigene stehen hinten
        self._template.setCurrentIndex(index)
        self._template_values = self.values() if index else None
        self._template.blockSignals(False)
        self._drop.setEnabled((self._template.currentData() or ("",))[0] == "own")

    def values(self) -> dict:
        """Die Einstellungen der Seite, ohne Drucker: so werden sie gemerkt und als Vorlage gesichert."""
        paper = self._papers[self._paper.currentIndex()] if self._papers else None
        values = dict(paper=_base(paper.size) if paper else "", landscape=bool(self._direction.currentData()),
                      borderless=self._borderless.isChecked(), margin=self._margin.value(),
                      mode=self._mode.currentData(), gap=self._gap.value(), size=self._size.currentData(),
                      width=self._width.value(), height=self._height.value(), fill=bool(self._fill.currentData()),
                      turn=self._turn.isChecked())
        for mode, (columns, rows) in self._grids.items():
            values |= {f"{mode}_columns": columns, f"{mode}_rows": rows}
        return values

    def apply(self, values: dict) -> None:
        """Einstellungen übernehmen; was fehlt, bleibt, wie es ist."""
        self._problem = ""
        if "paper" in values:
            keys = [_base(p.size) for p in self._papers]
            if values["paper"] in keys:
                self._paper.setCurrentIndex(keys.index(values["paper"]))
            else:
                self._problem = tr("Der gewählte Drucker kennt das Papier dieser Vorlage nicht.")
        for mode in self._grids:
            for side, key in enumerate(("columns", "rows")):
                if f"{mode}_{key}" in values:
                    self._grids[mode][side] = int(values[f"{mode}_{key}"])
        for box, key in ((self._direction, "landscape"), (self._mode, "mode"), (self._size, "size"),
                         (self._fill, "fill")):
            if key in values and (index := box.findData(values[key])) >= 0:
                box.setCurrentIndex(index)
        for box, key in ((self._margin, "margin"), (self._gap, "gap"), (self._width, "width"),
                         (self._height, "height")):
            if key in values:
                box.setValue(float(values[key]))
        for box, key in ((self._borderless, "borderless"), (self._turn, "turn")):
            if key in values:
                box.setChecked(bool(values[key]))
        self._mode_changed()
        if "fill" in values:  # das Umschalten der Aufteilung setzt die Darstellung zurück
            self._fill.setCurrentIndex(max(0, self._fill.findData(values["fill"])))
        self._update()

    def _choose_template(self, index: int) -> None:
        data = self._template.itemData(index)
        self._drop.setEnabled(bool(data) and data[0] == "own")
        if data:
            self._template_values = None
            self.apply(data[1])
            self._template.setCurrentIndex(index)
            self._template_values = self.values()  # weicht ein Feld davon ab, gilt die Vorlage nicht mehr

    def _store_template(self) -> None:
        name, ok = QInputDialog.getText(self, tr("Vorlage sichern"), tr("Name der Vorlage:"))
        name = name.strip()
        if not ok or not name:
            return
        own = [t for t in self._own_templates() if t["name"] != name]
        own.append({"name": name, "values": self.values()})
        self._settings.setValue("print/templates", json.dumps(own, ensure_ascii=False))
        self._fill_templates(name)

    def _drop_template(self) -> None:
        name = self._template.currentText()
        if QMessageBox.question(self, tr("Vorlage löschen"), tr("Die Vorlage „{name}“ löschen?", name=name)) != \
                QMessageBox.StandardButton.Yes:
            return
        own = [t for t in self._own_templates() if t["name"] != name]
        self._settings.setValue("print/templates", json.dumps(own, ensure_ascii=False))
        self._fill_templates()

    def _update(self) -> None:
        if not self._open or self._running:
            return
        if self._template_values is not None and self.values() != self._template_values:
            self._template_values = None
            self._template.setCurrentIndex(0)
            self._drop.setEnabled(False)
        mode, paper = self._mode.currentData(), self._papers[self._paper.currentIndex()]
        grid, fixed = mode in self._grids, mode == printing.FIXED
        if grid:
            self._grids[mode] = [self._columns.value(), self._rows.value()]
        self._detail.setText(tr("Raster") if grid else tr("Fotogröße"))
        self._form.setRowVisible(self._form.getWidgetPosition(self._detail)[0], grid or fixed)
        # Erst danach, denn eine eingeblendete Zeile zeigt zunächst alles
        for widget in (self._columns, self._times, self._rows):
            widget.setVisible(grid)
        self._size.setVisible(fixed)
        self._form.setRowVisible(self._own_row, fixed and self._size.currentData() == "own")
        self._borderless.setEnabled(paper.borderless is not None)
        self._borderless.setToolTip("" if paper.borderless else tr("Der Drucker bietet dieses Papier nicht randlos an"))
        borderless = self._borderless.isChecked() and paper.borderless is not None
        self._margin.setEnabled(not borderless)
        self._gap.setEnabled(mode != printing.SINGLE)
        self._fill.setEnabled(mode != printing.CONTACT)
        self._turn.setEnabled(mode != printing.CONTACT)

        setup, items = self.setup(), self.items()
        pages = printing.page_count(len(items), setup)
        self._number = min(max(0, self._number), max(0, pages - 1))
        text, entries = "", []
        if self._files is None:
            text = tr("Fotos werden geladen …")
        elif not items:
            text = tr("Keine der Dateien lässt sich drucken.")
        elif not pages:
            text = tr("Das passt nicht auf dieses Papier. Wähle eine kleinere Größe, weniger Fotos je Seite oder "
                      "einen schmaleren Rand.")
        else:
            entries = self.entries(self._number, setup)
            entries = [(*entry, self._thumb(entry[1], len(entries))) for entry in entries]
        self._view.show_page(setup, entries, text)
        self._back.setEnabled(self._number > 0)
        self._next.setEnabled(self._number < pages - 1)
        self._where.setText(tr("Seite {page} von {pages}", page=self._number + 1, pages=pages) if pages else " ")
        self._start.setEnabled(bool(pages and self._device.currentData()))
        self._save.setEnabled(bool(pages))
        self._describe(entries, setup, items, pages)
        self._show_photo()

    def _describe(self, entries: list, setup: printing.Setup, items: list, pages: int) -> None:
        values = [value for _, item, placement, _ in entries if (value := printing.dpi(item, placement))]
        self._quality.setText(tr("{dpi} Punkte je Zoll", dpi=min(values)) if values else " ")
        lines = []
        if pages:
            cell = printing.cells(setup)[0]
            low = sum((value := printing.dpi(item, self._place(item, cell, setup))) is not None and
                      value < printing.TOO_LOW for item in items)
            if low:
                lines.append(tr("{n} Fotos haben für diese Größe zu wenig Auflösung und werden unscharf "
                                "(unter {dpi} Punkte je Zoll).", n=low, dpi=printing.TOO_LOW))
        if self._unreadable:
            names = [os.path.basename(p) for p in self._unreadable]
            rest = [tr("und {n} weitere", n=len(names) - 3)] if len(names) > 3 else []
            lines.append(tr("{n} Dateien fehlen oder lassen sich nicht lesen: {names}", n=len(names),
                            names=", ".join(names[:3] + rest)))
        if self._videos:
            lines.append(tr("Von Videos wird ein Standbild gedruckt."))
        if setup.margins != (0, 0, 0, 0) and self._margin.value() < max(setup.margins) - 0.5:
            lines.append(tr("Der Drucker braucht auf diesem Papier einen breiteren Rand als eingestellt."))
        if setup.borderless:
            lines.append(tr("Randlos druckt der Drucker etwas über das Papier hinaus. Was außerhalb der gestrichelten "
                            "Linie liegt, etwa {mm} mm, fällt weg.", mm=f"{printing.OVERSPRAY:.0f}"))
        if self._problem:
            lines.append(self._problem)
        lines.append(tr("Papiersorte, Qualität und Farbprofil wählst du im nächsten Fenster beim Drucker."))
        self._note.setText("\n".join(lines))

    def _thumb(self, item: printing.Item, number: int) -> QImage | None:
        """Vorschaubild, falls schon da; sonst wird es geladen und die Seite danach neu gezeigt."""
        key = item, 1000 if number <= 2 else 400
        if key in self._thumbs or key in self._loading:
            return self._thumbs.get(key)
        self._loading.add(key)

        def finish(image):
            self._loading.discard(key)
            if not self._open:
                return
            while len(self._thumbs) >= max(_THUMBS, 2 * number):
                self._thumbs.pop(next(iter(self._thumbs)))
            self._thumbs[key] = image
            self._update()
        self._tasks.run(lambda: for_screen(to_qimage(printing.load(item, key[1]))), finish,
                        lambda error: finish(None))
        return None

    # --- Drucken -----------------------------------------------------------

    def _remember(self) -> None:
        values = self.values() | dict(printer=self._device.currentData(), paper=self._paper_key(),
                                      borderless="true" if self._borderless.isChecked() else "false")
        for key in ("landscape", "fill", "turn"):
            values.pop(key)
        for key, value in values.items():
            self._settings.setValue(f"print/{key}", value)

    def _prepare(self, printer: QPrinter) -> None:
        """Papier, Ausrichtung und Name aus dem Fenster an den Drucker geben."""
        paper = self._papers[self._paper.currentIndex()]
        borderless = self._borderless.isChecked() and paper.borderless is not None
        printer.setFullPage(True)
        printer.setPageSize(paper.borderless if borderless else paper.size)
        printer.setPageOrientation(QPageLayout.Orientation.Landscape if self._direction.currentData() else
                                   QPageLayout.Orientation.Portrait)
        printer.setPageMargins(QMarginsF(0, 0, 0, 0))
        printer.setDocName(self._name)
        printer.setCreator("DIP Workbench")

    def _state(self) -> tuple:
        """Woran sich zeigt, dass im Druckfenster des Systems Drucker oder Papier gewechselt wurden."""
        layout = self._printer.pageLayout()
        least = tuple(round(side, 1) for side in _least(self._printer))
        return self._printer.printerName(), layout.pageSize().key(), layout.orientation(), least

    def _print(self) -> None:
        self._printer.setPrinterName(self._device.currentData())  # ein früherer Versuch kann ihn gewechselt haben
        self._prepare(self._printer)
        before = self._state()
        dialog = QPrintDialog(self._printer, self)
        for option in (QPrintDialog.PrintDialogOption.PrintPageRange, QPrintDialog.PrintDialogOption.PrintSelection,
                       QPrintDialog.PrintDialogOption.PrintCurrentPage):
            dialog.setOption(option, False)
        if dialog.exec() != QPrintDialog.DialogCode.Accepted:
            return
        setup = self.setup()
        if self._state() != before:
            setup = self._adopt(setup)
        if not printing.cells(setup):
            QMessageBox.warning(self, tr("Drucken"), tr("Das passt nicht auf das im Druckfenster gewählte Papier."))
            return
        self._remember()
        self._run(self._printer, setup)

    def _adopt(self, setup: printing.Setup) -> printing.Setup:
        """Im Druckfenster des Systems wurde anderes Papier gewählt: die Aufteilung dafür neu rechnen."""
        layout = self._printer.pageLayout()
        area, least = layout.pageSize().size(_MM), _least(self._printer)
        landscape = layout.orientation() == QPageLayout.Orientation.Landscape
        wanted = 0 if setup.margins == (0, 0, 0, 0) else self._margin.value()
        return replace(setup, paper=(area.width(), area.height()), landscape=landscape,
                       margins=printing.safe_margins(wanted, least, landscape))

    def _save_pdf(self) -> None:
        folder = self._settings.value("print/folder", str(Path.home() / "Documents"))
        name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", self._name)
        target, _ = QFileDialog.getSaveFileName(self, tr("Als PDF speichern"), os.path.join(folder, f"{name}.pdf"),
                                                "PDF (*.pdf)")
        if not target:
            return
        target = Path(target if target.lower().endswith(".pdf") else f"{target}.pdf")
        self._settings.setValue("print/folder", str(target.parent))
        self._remember()
        printer = QPrinter(QPrinter.PrinterMode.HighResolution)
        printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
        printer.setPdfVersion(QPrinter.PdfVersion.PdfVersion_A1b)  # nennt sRGB als Farbraum der Datei
        printer.setResolution(printing.RESOLUTION)
        self._prepare(printer)
        # Erst unter einem Zwischennamen, damit nie eine halbe Datei liegen bleibt
        printer.setOutputFileName(str(target.with_name(f".{uuid.uuid4().hex}.pdf")))
        self._run(printer, self.setup(), target)

    def _run(self, printer: QPrinter, setup: printing.Setup, target: Path | None = None) -> None:
        """Seite für Seite: Bilder im Hintergrund laden, hier zeichnen."""
        pages = printing.page_count(len(self.items()), setup)
        sheets = [self.entries(number, setup) for number in range(pages)]
        self._running, self._stop, errors = True, False, []
        for widget in (self._start, self._save, *self._inputs()):
            widget.setEnabled(False)
        self._bar.setMaximum(pages)
        self._bar.setValue(0)
        self._bar.show()
        painter = QPainter()
        temporary = Path(printer.outputFileName()) if target else None

        def end(problem: str = "") -> None:
            stopped = self._stop or bool(problem)
            if stopped and painter.isActive():
                printer.abort()
            if painter.isActive():
                painter.end()
            self._running = False
            self._bar.hide()
            if target:
                try:
                    if stopped:
                        temporary.unlink(missing_ok=True)
                    else:
                        os.replace(temporary, target)
                except OSError as error:
                    problem, stopped = str(error), True
            for widget in self._inputs():
                widget.setEnabled(True)
            self._device.setEnabled(bool(self._device.currentData()))
            self._drop.setEnabled((self._template.currentData() or ("",))[0] == "own")
            self._show_photo()
            if problem:
                QMessageBox.critical(self, tr("Drucken"), problem)
            if stopped:
                self._update()
                return
            if errors:
                box = QMessageBox(QMessageBox.Icon.Warning, tr("Drucken"),
                                  tr("{n} Fotos konnten nicht geladen werden, ihre Felder bleiben leer.",
                                     n=len(errors)),
                                  parent=self)
                box.setDetailedText("\n".join(errors))
                box.exec()
            self.report = tr("„{name}“ gespeichert", name=target.name) if target else \
                tr("{n} Seiten an den Drucker geschickt", n=pages)
            self._finish(self.report)

        def step(number: int) -> None:
            if self._stop or number == pages:
                end()
                return
            self._bar.setValue(number)
            self._bar.setFormat(tr("Seite {page} von {pages}", page=number + 1, pages=pages))
            resolution = min(printing.RESOLUTION, max(printer.resolution(), 300))

            def work():
                images = []
                for _, item, placement in sheets[number]:
                    if self._stop:
                        break
                    try:
                        images.append(to_qimage(printing.load(item, printing.pixels(placement, resolution))))
                    except Exception as error:
                        images.append(None)
                        errors.append(f"{os.path.basename(item.path)}: {error}")
                return images

            def draw(images):
                if self._stop:
                    end()
                    return
                if not (painter.begin(printer) if number == 0 else printer.newPage()):
                    end(tr("Der Druck ließ sich nicht starten."))
                    return
                painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
                entries = []
                for entry, image in zip(sheets[number], images):
                    if image is not None:
                        image.setColorSpace(QColorSpace(QColorSpace.NamedColorSpace.SRgb))
                        entries.append((*entry, image))
                draw_page(painter, printer.resolution() / printing.INCH, entries, setup)
                step(number + 1)
            self._tasks.run(work, draw, lambda error: end(str(error)))
        step(0)

    def _inputs(self) -> list[QWidget]:
        boxes = [w for kind in (QComboBox, QSpinBox, QDoubleSpinBox, QCheckBox) for w in self.findChildren(kind)]
        return [*boxes, self._zoom, self._view, self._back, self._next, self._rotate, self._reset, self._store,
                self._drop]

    def reject(self) -> None:
        if self._running:
            self._stop = True  # _run räumt auf, danach ist die Ansicht wieder bedienbar
        else:
            self._finish("")

    def _finish(self, report: str) -> None:
        if not self._open:
            return
        self._open = False
        self._thumbs.clear()
        self.closed.emit(report)
