"""Gestaltung: Farben, Stylesheet und Symbole für helle und dunkle Darstellung.

Die Oberfläche selbst ist farblos, damit sie die Farbwirkung der Fotos nicht verschiebt.
Farbe tragen nur Bewertungen, Farbmarkierungen und Fehlermeldungen.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from string import Template

from PySide6.QtCore import QByteArray, QObject, QRectF, Qt, Signal
from PySide6.QtGui import QColor, QIcon, QPainter, QPalette, QPixmap
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import QApplication

# canvas: Bildfläche, chrome: Leisten, raised: Felder und Knöpfe, ink: Auswahl und Hauptknopf
LIGHT = dict(canvas="#f3f3f3", chrome="#fcfcfc", raised="#ffffff", hover="#ebebeb", select="#dedede",
             line="#dddddd", border="#c8c8c8", text="#1b1b1b", muted="#686868", ink="#1b1b1b",
             on_ink="#ffffff", star="#b57a00", error="#c4323a", scroll="#b8b8b8", check="light")
DARK = dict(canvas="#171717", chrome="#202020", raised="#2b2b2b", hover="#303030", select="#3d3d3d",
            line="#343434", border="#484848", text="#ececec", muted="#a0a0a0", ink="#f0f0f0",
            on_ink="#171717", star="#efb432", error="#ff7b80", scroll="#555555", check="dark")
# Maße, Regeln dazu in docs/layout-regeln.md. Andere Werte prüft tests/test_layout.py.
TIGHT, GAP, ROW, PAD, GROUP = 4, 8, 12, 16, 24  # Symbol zu Text, in einer Gruppe, Zeilen, Rand, Abschnitte
DOCK_WIDTHS = (270, 300)  # Navigation links, Infos rechts
# Mindestbreite der mittleren Spalte: Bei 1280 geben die Seitenleisten nach, und Suche und Filter bleiben lesbar
CONTENT_MIN = 758
CONTROL = 32  # Höhe von Knöpfen, Feldern und Symbolknöpfen
FILMSTRIP_THUMB = 96
FILMSTRIP_MIN = 48
FILMSTRIP_MAX = 240
FILMSTRIP_GRIP_WIDTH = 48
WORKFLOW_THUMB = 112
IPTC_SIZE = (560, 520)
IPTC_TERMS_HEIGHT = 64
STATUS = 44  # Statusleiste ohne Rahmenlinie: ein Knopf, darüber und darunter je 6 frei
RADII = dict(r_field=8, r_button=10, r_card=12)
TITLE, TEXT, SMALL = 17, 13, 12  # Schriftgrößen; kleiner wird nichts
LABEL_COLORS = {1: "#e5484d", 2: "#f5b800", 3: "#30a46c", 4: "#3b82f6", 5: "#8e4ec6"}
# Auf Kartenbildern, die in beiden Darstellungen hell sind
MAP = dict(ink="#1b1b1b", line="#8a8a8a", empty="#d8d8d8", text="#333333")
VIEWER = "#171717"  # Bildhintergrund im Betrachter, in beiden Darstellungen dunkel
# Wählbare Hintergründe im Betrachter. Das Schachbrett liegt nur unter dem Bild und zeigt Transparenz.
VIEWER_BACKGROUNDS = dict(dark=VIEWER, black="#000000", gray="#3a3a3a", checker=VIEWER)
CHECKER = ("#3a3a3a", "#5a5a5a")
SPLIT = ("#ffffff", "#0000006e")  # Trennlinie beim Vergleich mit Schieberegler und ihr dunkler Rand
# Scharfe Kanten (Focus Peaking). Pink kommt in Fotos selten vor und steht auf hellem wie dunklem Grund heraus
PEAKING = "#ff00c8"
PIXEL_GRID = "#80808080"  # Linien zwischen den Pixeln bei starker Vergrößerung, halb durchsichtig

_STAR = "M12 3.4l2.65 5.5 6 .8-4.4 4.15 1.1 5.95L12 16.9l-5.35 2.9 1.1-5.95L3.35 9.7l6-.8z"
# 24er-Raster; „!“ am Anfang heißt gefüllt statt als Linie
_ICONS = {
    "archive": "M4.5 8.5h15v10a1 1 0 0 1-1 1h-13a1 1 0 0 1-1-1zM3.5 4.5h17v4h-17zM10 12.5h4",
    "inbox": "M4 13.5l2.5-8h11l2.5 8v5a1 1 0 0 1-1 1h-14a1 1 0 0 1-1-1zM4 13.5h4.5l1.5 2.5h4l1.5-2.5h4.5",
    "folder": "M3.5 6.5a1 1 0 0 1 1-1h5l2 2.5h8a1 1 0 0 1 1 1v9a1 1 0 0 1-1 1h-15a1 1 0 0 1-1-1z",
    "folder-check": "M3.5 6.5a1 1 0 0 1 1-1h5l2 2.5h8a1 1 0 0 1 1 1v9a1 1 0 0 1-1 1h-15a1 1 0 0 1-1-1z"
                    "M8.5 13.6l2.5 2.5 4.5-4.600",
    "image": "M4.5 4.5h15v15h-15zM4.5 16l4.5-4.5 8 8M14 12.5l1.5-1.5 4 4M14.5 8.2h.01",
    "star": _STAR,
    "star-filled": "!" + _STAR,
    "today": "M4.5 6h15v13.5h-15zM4.5 10h15M8.5 3.5V7M15.5 3.5V7M12 14.7h.01",
    "people": "M9 11a3.2 3.2 0 1 0 0-6.4A3.2 3.2 0 0 0 9 11zM3 19.5c0-3.3 2.7-5.5 6-5.5s6 2.2 6 5.5"
              "M15.5 4.9a3.2 3.2 0 0 1 0 5.8M17.5 14.4c2.1.7 3.5 2.6 3.5 5.1",
    "pin": "M12 20.5s-6.5-5.7-6.5-10.6a6.5 6.5 0 0 1 13 0c0 4.900-6.500 10.600-6.500 10.600z"
           "M12 12a2.200 2.200 0 1 0 0-4.400 2.200 2.200 0 0 0 0 4.400z",
    "map": "M3.500 6.500l5.500-2 6 2.500 5.500-2v12.500l-5.500 2-6-2.500-5.500 2zM9 4.500V17M15 7v12.500",
    "copies": "M8.500 8.500h11v11h-11zM15.500 8.500v-4h-11v11h4",
    "album": "M4.500 8.500h15v11h-15zM6.500 5.500h11M8.500 2.800h7",
    "film": "M5 4h14v16h-14zM8.500 4v16M15.500 4v16M5 8h3.500M5 12h3.500M5 16h3.500M15.500 8h3.500M15.500 12h3.500M15.500 16h3.500",
    "camera": "M4 7.500h3.500l1.500-2.500h6l1.500 2.500h3.500v11.500h-16z"
              "M12 16.200a3.400 3.400 0 1 0 0-6.800 3.400 3.400 0 0 0 0 6.800z",
    "pencil": "M5 19l1-4.200 10.500-10.500a1.700 1.700 0 0 1 2.400 0l.8.800a1.700 1.700 0 0 1 0 2.400L9.200 18z"
              "M14.500 6.300l3.200 3.200",
    "clock": "M12 20a8 8 0 1 0 0-16 8 8 0 0 0 0 16zM12 7.500V12l3 2",
    "search": "M10.500 17a6.500 6.500 0 1 0 0-13 6.500 6.500 0 0 0 0 13zM15.300 15.300l4.700 4.700",
    "filter": "M4 7h16M7 12h10M10 17h4",
    "close": "M7 7l10 10M17 7L7 17",
    "back": "M19.500 12h-15M10.500 6l-6 6 6 6",
    "previous": "M14.500 6l-6 6 6 6",
    "next": "M9.500 6l6 6-6 6",
    "plus": "M12 5.500v13M5.500 12h13",
    "minus": "M5.500 12h13",
    "fit": "M4.500 9V4.500H9M15 4.500h4.500V9M19.500 15v4.500H15M9 19.500H4.500V15M9 9.500h6v5H9z",
    "fullscreen": "M13.500 10.500l6-6M14.500 4.500h5v5M10.500 13.500l-6 6M9.500 19.500h-5v-5",
    "slideshow": "M4 5h16v11.500H4zM10.300 8.300v5l4-2.500zM8.500 20h7",
    "play": "!M7.500 4.800v14.400L19 12z",
    "pause": "!M7 5h3.500v14H7zM13.500 5H17v14h-3.500z",
    "volume": "M4.500 9.500H8l4.500-4v13L8 14.500H4.500zM15.500 9.300a4 4 0 0 1 0 5.400M17.800 6.800a7.500 7.500 0 0 1 0 10.400",
    "muted": "M4.500 9.500H8l4.500-4v13L8 14.500H4.500zM15.500 9.700l4.600 4.600M20.100 9.700l-4.600 4.600",
    "drive": "M5.500 5h13l2 9v5h-17v-5zM3.500 14h17M16.500 16.500h.01",
    "network": "M4 4.500h16v6.500H4zM12 11v5M4 18.500h5M15 18.500h5M9 16h6v5H9zM7.500 7.800h.01",
    "sidebar": "M4 5h16v14H4zM9.500 5v14",
    "info": "M4 5h16v14H4zM14.500 5v14",
    "ascending": "M12 19V5M6.500 10.500L12 5l5.500 5.500",
    "descending": "M12 5v14M6.500 13.500L12 19l5.500-5.500",
    "tag": "M4.500 4.500h7.500l8 8-7.500 7.500-8-8zM8.500 8.500h.01",
    "peaking": "M3 19l6.500-12 4 7 2.500-3.500 5 8.500zM9.500 2.500v1.500M4.500 5l1 1M14.500 5l-1 1",
    "eye": "M2.500 12s3.500-6.500 9.500-6.500 9.500 6.500 9.500 6.500-3.500 6.500-9.500 6.500S2.500 12 2.500 12z"
           "M12 14.800a2.800 2.800 0 1 0 0-5.600 2.800 2.800 0 0 0 0 5.600z",
    "broken": "M4.500 4.500h15v15h-15zM9 9l6 6M15 9l-6 6",
    "rotate": "M19.500 12a7.500 7.500 0 1 1-2.200-5.300M19.500 4.500v4h-4",
}

_QSS = Template("""
* { font-size: 13px; }
QMainWindow, QDialog, QMessageBox, #bar, #sidebar, #panel, #panel > QWidget > QWidget { background: $chrome; }
QWidget { color: $text; }
QWidget:disabled { color: $muted; }
QToolTip { background: $raised; color: $text; border: 1px solid $border; padding: 4px 6px; }
QLabel[role="title"] { font-size: ${title}px; font-weight: 600; }
QLabel[role="section"] { font-size: ${small}px; font-weight: 600; }
QLabel[role="muted"] { font-size: ${small}px; color: $muted; }
QLabel[role="error"] { color: $error; }
QLabel[role="best"] { font-weight: 600; }
QLabel[role="badge"] { font-size: ${small}px; font-weight: 600; background: $ink; color: $on_ink; border-radius: 9px; padding: 2px 8px; }
#canvas { background: $canvas; }

QMainWindow::separator { background: $chrome; width: 5px; height: 5px; }
QMainWindow::separator:hover { background: $select; }
#sidebar { border-right: 1px solid $line; }
#panel { border: none; border-left: 1px solid $line; }
#bar[edge="top"] { border-bottom: 1px solid $line; }
#bar[edge="bottom"] { border-top: 1px solid $line; }
#rule { background: $line; }
#card { background: $chrome; border: 1px solid $border; border-radius: ${r_card}px; }
#card[image="true"] { border-top-left-radius: 0; border-top-right-radius: 0; }
#message { background: $viewer; color: #c8c8c8; }
#overlay { background: rgba(0, 0, 0, 170); color: white; border-radius: ${r_field}px; padding: 4px 8px; }
#caption { background: $chrome; padding: 6px; }
QStatusBar { background: $chrome; border-top: 1px solid $line; min-height: ${status}px; max-height: ${status}px; }
QStatusBar::item { border: none; }
QStatusBar QLabel { color: $muted; font-size: ${small}px; padding-left: 8px; }

QPushButton { background: $raised; border: 1px solid $border; border-radius: ${r_button}px; padding: 4px 14px; min-height: 22px; }
QDialogButtonBox { button-layout: 1; }
QPushButton:hover { background: $hover; }
QPushButton:pressed, QPushButton:checked { background: $select; }
QPushButton:focus { border-color: $ink; }
QPushButton:default { background: $ink; border-color: $ink; color: $on_ink; }
QPushButton:default:hover { background: $muted; border-color: $muted; }
QPushButton:disabled, QPushButton:default:disabled { background: transparent; border-color: $line; color: $muted; }
QToolButton { background: transparent; border: none; border-radius: ${r_button}px; padding: 0; }
QToolButton:hover { background: $hover; }
QToolButton:pressed, QToolButton:checked { background: $select; }
QToolButton[wide="true"] { padding: 0 12px; }

QLineEdit, QAbstractSpinBox, QComboBox { background: $raised; border: 1px solid $border; border-radius: ${r_field}px;
  padding: 4px 10px; min-height: 22px; selection-background-color: $ink; selection-color: $on_ink; }
QLineEdit:focus, QAbstractSpinBox:focus, QComboBox:focus { border-color: $ink; }
QPlainTextEdit[iptc="true"] { background: $raised; border: 1px solid $border; border-radius: ${r_field}px;
  padding: 8px; selection-background-color: $ink; selection-color: $on_ink; }
QPlainTextEdit[iptc="true"]:focus { border-color: $ink; }
QLineEdit:disabled, QAbstractSpinBox:disabled, QComboBox:disabled { background: transparent; border-color: $line; }
QComboBox { padding-right: 12px; }
QComboBox:hover { background: $hover; }
QComboBox[active="true"] { border-color: $ink; font-weight: 600; }
QComboBox::drop-down { border: none; width: 20px; }
QComboBox::down-arrow { image: url("$icons/down.svg"); width: 12px; height: 12px; }
QComboBox QAbstractItemView { background: $raised; border: 1px solid $border; outline: none; padding: 4px;
  selection-background-color: $select; selection-color: $text; }
QAbstractSpinBox { padding: 0 20px 0 8px; min-height: 30px; max-height: 30px; }
QAbstractSpinBox::up-button, QAbstractSpinBox::down-button { border: none; background: transparent; width: 18px; }
QAbstractSpinBox::up-arrow { image: url("$icons/up.svg"); width: 10px; height: 10px; }
QAbstractSpinBox::down-arrow { image: url("$icons/down.svg"); width: 10px; height: 10px; }

QCheckBox { spacing: 8px; }
QCheckBox::indicator, QGroupBox::indicator, QListView::indicator, QTreeView::indicator { width: 14px; height: 14px; border: 1px solid $border;
  border-radius: 4px; background: $raised; }
QCheckBox::indicator:hover, QGroupBox::indicator:hover, QListView::indicator:hover, QTreeView::indicator:hover,
  QCheckBox:focus::indicator { border-color: $ink; }
QCheckBox::indicator:checked, QGroupBox::indicator:checked, QListView::indicator:checked, QTreeView::indicator:checked {
  background: $ink; border-color: $ink; image: url("$icons/check-$check.svg"); }
QTreeView::indicator:indeterminate { background: $ink; border-color: $ink; image: url("$icons/partial-$check.svg"); }
QCheckBox::indicator:disabled { background: $hover; border-color: $line; }
QCheckBox::indicator:checked:disabled { background: $muted; border-color: $muted; }
QGroupBox { border: 1px solid $line; border-radius: ${r_card}px; margin-top: 12px; padding: 14px 8px 6px 8px; }
QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 2px 6px; background: $chrome; }

QSlider::groove:horizontal { height: 3px; border-radius: 1px; background: $border; }
QSlider::sub-page:horizontal { height: 3px; border-radius: 1px; background: $muted; }
QSlider::handle:horizontal { width: 12px; height: 12px; margin: -5px 0; border-radius: 6px; background: $ink; }
QProgressBar { background: $hover; border: none; border-radius: 4px; min-height: 18px; text-align: center; font-size: ${small}px; }
QProgressBar::chunk { background: $border; border-radius: 4px; }

QTreeView, QListView { background: $canvas; border: none; outline: none; }
QDialog QListView { border: 1px solid $border; border-radius: ${r_field}px; background: $raised; padding: 4px; }
QDialog QListView::item { padding: 4px 6px; }
QDialog QTreeView { border: 1px solid $border; border-radius: ${r_field}px; background: $raised; padding: 4px; }
#sidebar QTreeView { background: transparent; }
#filmstrip { background: transparent; }
#filmstrip::item:selected { border: 1px solid $ink; }
#filmstripGripLine { background: $muted; border-radius: 2px; }
#filmstripGrip:hover #filmstripGripLine, #filmstripGrip:focus #filmstripGripLine { background: $ink; }
#sidebar QTreeView::item { padding-right: ${gap}px; }
QTreeView::item { height: 28px; border: none; }
QTreeView::item:hover { background: $hover; }
QTreeView::item:selected { background: $select; color: $text; }
QTreeView::branch { background: transparent; }
QTreeView::branch:hover { background: $hover; }
QTreeView::branch:selected { background: $select; }
QTreeView::branch:has-children:closed { image: url("$icons/right.svg"); padding: 8px 3px; }
QTreeView::branch:has-children:open { image: url("$icons/down.svg"); padding: 8px 3px; }
QListView::item:selected { background: $select; color: $text; border-radius: ${r_field}px; }
QListView::item:hover:!selected { background: $hover; border-radius: ${r_field}px; }
QHeaderView { background: transparent; }
QHeaderView::section { background: transparent; color: $muted; border: none; border-bottom: 1px solid $border;
    padding: 4px ${gap}px; font-size: ${small}px; font-weight: 600; }

#segment { background: $hover; border-radius: ${r_button}px; }
#segment QToolButton { border-radius: 7px; padding: 4px 0; color: $muted; }
#segment QToolButton:checked { background: $raised; color: $text; font-weight: 600; border: 1px solid $border; }
#chip { background: $hover; border-radius: ${r_field}px; }
#suggestion { background: transparent; border: 1px solid $border; border-radius: ${r_field}px; }

QScrollArea { border: none; }
QScrollBar:vertical { background: transparent; width: 12px; margin: 0; }
QScrollBar:horizontal { background: transparent; height: 12px; margin: 0; }
QScrollBar::handle { background: $scroll; border-radius: 3px; margin: 3px; }
QScrollBar::handle:vertical { min-height: 36px; }
QScrollBar::handle:horizontal { min-width: 36px; }
QScrollBar::handle:hover { background: $muted; }
QScrollBar::add-line, QScrollBar::sub-line { width: 0; height: 0; }
QScrollBar::add-page, QScrollBar::sub-page { background: transparent; }
QMenu { background: $raised; border: 1px solid $border; padding: 5px; }
QMenu { min-width: 168px; }
QMenu::item { padding: 6px 26px 6px 12px; border-radius: 4px; }
QMenu::item:selected { background: $select; }
QMenu::item:disabled { color: $muted; }
QMenu::separator { height: 1px; background: $line; margin: 5px 8px; }
""")


class Theme(QObject):
    changed = Signal()
    MODES = {"system": Qt.ColorScheme.Unknown, "light": Qt.ColorScheme.Light,
             "dark": Qt.ColorScheme.Dark}

    def __init__(self):
        super().__init__()
        self.colors = LIGHT
        self._installed = False
        self._mode = "system"

    def __getitem__(self, name: str) -> QColor:
        return QColor(self.colors[name])

    def install(self, mode: str) -> None:
        """Darstellung setzen: „system“, „light“ oder „dark“."""
        self._mode = mode
        hints = QApplication.styleHints()
        if not self._installed:
            self._installed = True
            QApplication.setStyle("Fusion")  # gleiche Grundlage auf allen Systemen
            hints.colorSchemeChanged.connect(lambda _: self._apply())
        hints.setColorScheme(self.MODES.get(mode, Qt.ColorScheme.Unknown))
        self._apply()

    def _apply(self) -> None:
        # Nicht jede Plattform übernimmt setColorScheme, eine feste Wahl gilt trotzdem
        dark = self._mode == "dark" or (
            self._mode != "light" and QApplication.styleHints().colorScheme() == Qt.ColorScheme.Dark)
        self.colors = DARK if dark else LIGHT
        palette = QPalette()
        role = QPalette.ColorRole
        for name, roles in {
                "chrome": (role.Window,), "raised": (role.Base, role.Button, role.ToolTipBase),
                "hover": (role.AlternateBase,), "text": (role.WindowText, role.Text, role.ButtonText,
                                                         role.ToolTipText),
                "select": (role.Highlight,), "muted": (role.PlaceholderText,), "ink": (role.Link,)}.items():
            for r in roles:
                palette.setColor(r, self[name])
        palette.setColor(role.HighlightedText, self["text"])
        for r in (role.WindowText, role.Text, role.ButtonText):
            palette.setColor(QPalette.ColorGroup.Disabled, r, self["muted"])
        app = QApplication.instance()
        app.setPalette(palette)
        app.setStyleSheet(_QSS.substitute(
            self.colors, **RADII, title=TITLE, small=SMALL, gap=GAP, status=STATUS, viewer=VIEWER, icons=(Path(__file__).parent / "icons").as_posix()))
        self.changed.emit()

    def pixmap(self, name: str, color: str = "text", size: int = 18, ratio: float = 2.0) -> QPixmap:
        """Symbol in einer Farbe der Darstellung (oder einem Farbwert)."""
        return _draw(name, self.colors.get(color, color), size, ratio)

    def icon(self, name: str, color: str = "text", size: int = 18) -> QIcon:
        icon = QIcon()
        for ratio in (1.0, 2.0, 3.0):
            icon.addPixmap(self.pixmap(name, color, size, ratio))
            icon.addPixmap(self.pixmap(name, "border", size, ratio), QIcon.Mode.Disabled)
            # Sonst tönt Qt Symbole in markierten Zeilen um
            icon.addPixmap(self.pixmap(name, color, size, ratio), QIcon.Mode.Selected)
        return icon


@lru_cache(maxsize=512)
def _draw(name: str, color: str, size: int, ratio: float) -> QPixmap:
    path = _ICONS[name]
    paint = (f'fill="{color}" stroke="{color}" stroke-width="1"' if path.startswith("!") else
             f'fill="none" stroke="{color}" stroke-width="1.7"')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path d="{path.lstrip("!")}" '
           f'{paint} stroke-linecap="round" stroke-linejoin="round"/></svg>')
    pixmap = QPixmap(round(size * ratio), round(size * ratio))
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    QSvgRenderer(QByteArray(svg.encode())).render(painter, QRectF(pixmap.rect()))
    painter.end()
    pixmap.setDevicePixelRatio(ratio)
    return pixmap


def draw_app_icon(size: int) -> QPixmap:
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    QSvgRenderer(str(Path(__file__).parent / "icons" / "app.svg")).render(painter, QRectF(pixmap.rect()))
    painter.end()
    return pixmap


theme = Theme()
