"""Hauptfenster: Navigation, Raster, Betrachter und alle Aktionen."""

from __future__ import annotations

import logging
import os
import subprocess
import sys
import threading
import time
from collections import Counter
from collections.abc import Callable, Collection
from datetime import date, datetime
from importlib.metadata import version
from pathlib import Path

from PySide6.QtCore import (QDir, QFile, QFileSystemWatcher, QLocale, QModelIndex, QSettings, Qt, QTimer,
                            QSize, QUrl, Signal)
from PySide6.QtGui import (QAbstractFileIconProvider, QAction, QActionGroup, QDesktopServices,
                           QGuiApplication, QIcon, QKeySequence)
from PySide6.QtWidgets import (QCheckBox, QDialog, QDockWidget, QFileDialog, QFileSystemModel,
                               QHBoxLayout, QInputDialog, QLabel, QLineEdit, QMainWindow, QMenu,
                               QMessageBox, QProgressBar, QPushButton, QSizePolicy, QSlider, QStackedWidget,
                               QButtonGroup, QHeaderView, QTreeView,
                               QTreeWidgetItem, QTreeWidgetItemIterator, QVBoxLayout, QWidget, QToolButton)

from ..identity import APP_NAME, DIST_NAME, TAGLINE
from .. import (assets, backup, batch, catalog_folder, cleanup, duplicates, formats, geo, i18n, indexer, iptc, iptc_templates, keywords, metadata, ml, organize, query,
               sidecars, volumes)
from ..archive import rules, store as archive_store
from ..catalog import IGNORED, LABELS, Catalog, Person
from ..i18n import tr
from ..remediation import inbox, ingest, moves as safe_moves, sorting
from .backup_dialogs import BackupDialog, RestoreDialog
from .catalog_dialogs import CatalogFolderDialog
from .cloud_dialogs import RemotesDialog
from .common import Tasks
from .dialogs import DateDialog, DownloadDialog, LibraryDialog, LicenseDialog, RenameDialog
from .folder_drop import FolderDrop
from .organize_dialog import OrganizeDialog
from .export_dialog import ExportDialog
from .grid import ITEM_ROLE, SORTS, FileModel, FilterModel, GridView, make_items
from .map_view import MapPage, TileStore
from .panels import InfoPanel, PersonsPage, PersonsView
from .print_dialog import PrintView
from .review import ReviewPage
from .thumbs import Thumbnails
from .tags_page import TagsPage
from .theme import (CONTENT_MIN, CONTROL, DOCK_WIDTHS, FILMSTRIP_THUMB, GAP, PAD, ROW, TIGHT, draw_app_icon,
                    theme)
from .viewer import CompareView, ImageLoader, ImageView, Viewer
from .welcome import WelcomePage
from .workflow_page import WorkflowPage
from .xmp_sync import XmpSync
from .iptc_templates import PreviewDialog, TemplateDialog
from .widgets import (ElidedLabel, FittingComboBox, IconButton, SidebarTreeView, SidebarTreeWidget,
                      natural_scrolling, role)

log = logging.getLogger(__name__)

_MONTHS = (tr("Januar"), tr("Februar"), tr("März"), tr("April"), tr("Mai"), tr("Juni"), tr("Juli"), tr("August"),
           tr("September"), tr("Oktober"), tr("November"), tr("Dezember"))


def search_help() -> str:
    """Hilfe zur Suche mit Feldern, mit den Feldnamen der eingestellten Sprache."""
    english = i18n.language == "en"
    examples = ((0, ">3", tr("ab 4 Sternen; auch 3, <=2 oder 2..4")), (1, tr("rot"), tr("Farbmarkierung")),
                (2, "2026-04", tr("Monat; auch 2026, >2025 oder 2026-01..2026-03")),
                (3, "x-t3", tr("Kamera enthält den Text")), (4, "35", tr("Objektiv enthält den Text")),
                (5, "chrome", tr("Bildprofil von Fujifilm oder Nikon")), (6, tr("hund"), tr("genau dieses Schlagwort")),
                (7, '"Anna Muster"', tr("benannte Person")), (8, "hamburg", tr("Ort, Region oder Land")),
                (9, tr("sommer"), tr("Sammlung, deren Name das enthält, samt der darin liegenden")),
                (10, tr("video"), tr("foto, raw, video oder dokument")), (11, "dscf", tr("Dateiname enthält das")),
                (12, tr("urlaub"), tr("liegt in einem Ordner dieses Namens")),
                (13, tr("sammlung"), tr("sammlung, ort, schlagwort, person, sterne, farbe oder ein Bildtext")),
                (14, tr("unscharf"), tr("unscharf, augen-zu oder favorit")),
                (15, tr("hochzeit"), tr("Titel enthält das; ebenso beschreibung, copyright und anlass")),
                (16, '"Anna Muster"', tr("Ersteller in den Bildtexten")),
                (17, tr("hochzeit"), tr("irgendein Bildtext enthält das")))
    lines = [tr("Felder grenzen die Suche ein, mehrere gelten zusammen. Übrige Wörter suchen nach Bildinhalten."), ""]
    for number, value, text in examples:
        lines.append(f"{query.SHOWN[number][english]}:{value}   {text}")
    lines += ["", tr("Ein Minus davor schließt aus, etwa -typ:video. Anführungszeichen halten Wörter zusammen.")]
    return "\n".join(lines)


_VIEW_ICONS = {"all": "image", "favorites": "star", "today": "today", "persons": "people",
               "map": "map", "copies": "copies", "folders": "folder", "albums": "album", "places": "pin",
               "timeline": "clock", "tags": "tag", "cameras": "camera",
               "profiles": "film", "explore": "search", "cleanup": "eye",
               "import": "inbox"}


class _FolderIcons(QAbstractFileIconProvider):
    """Ein einheitliches Ordnersymbol; erspart auch die Abfrage auf Netzlaufwerken."""

    def icon(self, _info) -> QIcon:
        return theme.icon("folder", "muted")


class _FolderModel(QFileSystemModel):
    """Ordnerbaum, der Ordner der Bibliothek mit einem Häkchen im Symbol zeigt."""

    roots: tuple[str, ...] = ()

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if self.roots and index.column() == 0 and role in (
                Qt.ItemDataRole.DecorationRole, Qt.ItemDataRole.ToolTipRole,
                Qt.ItemDataRole.AccessibleDescriptionRole) and self._in_library(index):
            return theme.icon("folder-check") if role == Qt.ItemDataRole.DecorationRole else tr("In der Bibliothek")
        return super().data(index, role)

    def _in_library(self, index: QModelIndex) -> bool:
        if not volumes.within(self.filePath(index), self.roots):
            return False
        while index.isValid() and self.filePath(index) not in self.roots:
            if self.fileInfo(index).isSymLink():
                return False  # verknüpfte Ordner lässt der Abgleich aus
            index = index.parent()
        return True


_REVEAL = tr("Im Finder zeigen") if sys.platform == "darwin" else tr("Im Dateimanager zeigen")
_GROUPS = ("explore", "cleanup", "copies", "review", "folders", "drive", "above", "albums", "places",
           "cameras", "profiles", "timeline")  # klappen nur auf; „copies“ und „review“ gab es bis 0.20 noch
# Was die KI auswertet (`indexer.STEPS`). Gesichter zuerst: Vorschläge zu Personen stützen sich darauf
_AI_STEPS = {"faces": tr("Gesichter erkennen"), "tags": tr("Schlagwörter vorschlagen"),
             "clip": tr("Bildinhalte für die Suche")}
_ROOTLESS = ("album", "tags", "workflows")  # gibt es auch ohne Bibliotheksordner
_MOST_ABOVE = 3  # so viele Ordner über einem Bibliotheksordner zeigen, mehr Einrückung verdeckt die Namen
_MOST_FACES = 200  # so viele unbekannte Gesichter auf einmal zeigen


def _unreadable(folder: str) -> str:
    """Grund, warum ein Ordner nicht zu öffnen ist, sonst leer."""
    try:
        os.stat(folder)  # eine verwaiste Netzfreigabe listet sich leer, scheitert aber hier
        with os.scandir(folder) as entries:
            next(entries, None)
    except PermissionError:
        return tr("kein Zugriff")
    except OSError:
        return tr("nicht erreichbar")
    return ""


def _to_trash(path: str) -> bool:
    ok = QFile.moveToTrash(path)
    return ok[0] if isinstance(ok, tuple) else ok  # PySide liefert je nach Überladung bool oder (bool, neuer Pfad)


class MainWindow(QMainWindow):
    _index_progress = Signal(int, int, str, str)
    _compare_progress = Signal(object, int, int)

    def __init__(self, data_dir: Path, cache_dir: Path, catalog_dir: Path | None = None):
        """`catalog_dir` enthält Katalog und Miniaturen, ohne Angabe ist es der Datenordner."""
        super().__init__()
        self.setWindowTitle(APP_NAME)
        self.resize(1400, 880)
        data_dir.mkdir(parents=True, exist_ok=True)
        self.model_dir = data_dir / "models"
        self.data_dir = data_dir
        self.journal_dir = data_dir / "Journale"  # je Verschiebelauf eines, für Wiederanlauf und Rücknahme
        catalog_dir = catalog_dir or data_dir
        catalog_dir.mkdir(parents=True, exist_ok=True)
        self.catalog = Catalog(catalog_dir / catalog_folder.DB)
        self.settings = QSettings(str(data_dir / "settings.ini"), QSettings.Format.IniFormat)
        theme.install(self.settings.value("appearance", "system"))
        self.tasks = Tasks(self)
        self._index_tasks = Tasks(self, 1)
        self._count_tasks = Tasks(self, 1)  # neue Dateien zählen, ohne das Laden der Ordner aufzuhalten
        self._index_stop = threading.Event()
        self._indexing = False
        self._clean_after_index = False  # nach dem Abgleich nach der Bereinigung fragen
        self._index_again = False
        self._index_jobs: list[tuple] = []  # wartende Auswertungen: (Titel, Dateien, Schritte), siehe `analyze`
        self._index_job: tuple | None = None  # die laufende; None heißt Abgleich der ganzen Bibliothek
        self._index_halted = False  # „Anhalten“ gedrückt; der Lauf kann noch kurz brauchen, bis er endet
        self._restoring = False  # solange bleibt der Abgleich stehen
        self._compare_stop = threading.Event()  # gehört zur laufenden Suche nach Duplikaten
        self._identical: list[list[str]] = []
        self._clip: ml.ClipModel | None = None
        self.thumbs = Thumbnails(catalog_dir / catalog_folder.THUMBS, self, library_size=self.catalog.count_files)
        self.loader = ImageLoader(self)
        # Drehung aus dem Katalog; Miniaturen und Betrachter lesen in demselben Verzeichnis
        self.turns: dict[str, int] = self.catalog.turns()
        self.thumbs.turns = self.loader.turns = self.turns
        self._folder: str | None = None
        self._view: tuple = ()  # aktuelle Bibliotheksansicht, leer im Ordnermodus
        self._request = 0
        self._select_after: list[str] = []
        self._renaming = 0
        self._open_after = ""  # Datei, die nach dem Laden ihres Ordners gezeigt wird
        self._stale = False
        self._scroll_after: int | None = None  # Stelle im Raster, die das Nachführen erhält
        self._last_refresh = 0.0
        self._refresh_pause = 0.5  # Sekunden bis zum nächsten Nachführen von „Alle Medien“
        self._refreshed_count = -1  # Dateien im Katalog beim letzten Nachführen
        self._loading = 0  # Nummer der Anfrage, die gerade lädt
        self._tree_due = 0.0  # ab wann Ordner und Zeitleiste links beim Einlesen wieder nachgeführt werden
        self._tree_run = 0  # Nummer des Abgleichs: Zahlen aus einem früheren gelten nicht mehr
        self._new_request, self._new_folder = 0, ""  # zuletzt auf neue Dateien geprüfter Ordner
        self._folder_nodes: dict[str, QTreeWidgetItem] = {}  # Einträge der Bibliotheksordner und ihrer Unterordner
        self._docks_before_fullscreen: list[QDockWidget] | None = None

        self._watcher = QFileSystemWatcher(self)
        self._build_pages(cache_dir)
        self._build_docks()
        self._build_actions()
        self._build_status()
        self._refresh_timer = QTimer(self, singleShot=True, interval=600)
        self._refresh_timer.timeout.connect(self._folder_changed)
        self._watcher.directoryChanged.connect(lambda _: self._refresh_timer.start())
        self._index_progress.connect(self._show_index_progress)
        self._compare_progress.connect(self._show_compare_progress)

        if geometry := self.settings.value("geometry"):
            self.restoreGeometry(geometry)
        widths = [self.settings.value(key, default, type=int)
                  for key, default in zip(("navigation_width", "info_width"), DOCK_WIDTHS)]
        self.resizeDocks(self._docks, widths, Qt.Orientation.Horizontal)
        self._system_name = volumes.system_name()
        self._unreachable: set[str] = set()
        self._load_drives()
        self._load_library_tree()
        # Laufwerke kommen und gehen: den Baum dann nachführen
        self._volume_timer = QTimer(self, singleShot=True, interval=1000)
        self._volume_timer.timeout.connect(self._load_library_tree)
        self._volume_timer.timeout.connect(self._load_drives)
        self._volume_watcher = QFileSystemWatcher(self)
        if os.path.isdir("/Volumes"):
            self._volume_watcher.addPath("/Volumes")
        self._volume_watcher.directoryChanged.connect(lambda _: self._volume_timer.start())
        self._recover_moves()
        start = self.settings.value("folder", "")
        if not os.path.isdir(start):
            pictures = Path.home() / "Pictures"
            start = str(pictures if pictures.is_dir() else Path.home())
        self._set_folder(start)  # nur vormerken, gelesen wird er erst unter „Ordner“
        self._show_side(1)
        self.show_library(("all",))
        if self.catalog.roots() and self._index_at_start.isChecked():
            QTimer.singleShot(1500, self.start_index)

    # --- Aufbau ------------------------------------------------------------

    def _build_pages(self, cache_dir: Path) -> None:
        self.model = FileModel(self.catalog, self.thumbs, self)
        self.proxy = FilterModel(self)
        self.proxy.setSourceModel(self.model)
        self.proxy.sort(0)
        self.grid = GridView(self.thumbs, selection_checks=True)
        self.grid.setModel(self.proxy)
        self.grid.opened.connect(self.open_viewer)
        self.grid.rename_selection.connect(self.rename)
        self.grid.rename_requested.connect(self._rename_one)
        self.grid.selectionModel().selectionChanged.connect(lambda *_: self._selection_changed())
        self.grid.customContextMenuRequested.connect(self._grid_menu)

        self._filter = QLineEdit(placeholderText=tr("Name, Ort, Schlagwort"), clearButtonEnabled=True,
                                 toolTip=tr("Nur Dateien anzeigen, deren Name, Ort oder Schlagwort so beginnt"))
        self._filter.textChanged.connect(lambda t: self._apply_filter(text=t))
        self._filter.setMinimumWidth(96)
        self._filter.setMaximumWidth(300)
        self._rating = FittingComboBox()
        self._rating.addItem(tr("Bewertung"), 0)
        for value in range(1, 6):
            self._rating.addItem(f"ab {'★' * value}", value)
        self._rating.currentIndexChanged.connect(
            lambda: self._apply_filter(min_rating=self._rating.currentData()))
        self._label = FittingComboBox()
        self._label.addItem(tr("Farbe"), 0)
        for value, name in LABELS.items():
            self._label.addItem(tr(name), value)
        self._label.currentIndexChanged.connect(
            lambda: self._apply_filter(label=self._label.currentData()))
        self._kind = FittingComboBox()
        for name, value in ((tr("Typ"), ""), (tr("Bilder"), "image"), ("RAW", "raw"),
                            (tr("Videos"), "video"), ("PSD, TIFF, PDF", "doc")):
            self._kind.addItem(name, value)
        self._kind.currentIndexChanged.connect(
            lambda: self._apply_filter(kind=self._kind.currentData()))
        self._sort = FittingComboBox(toolTip=tr("Sortieren nach"))
        self._sort.addItems([tr(name) for name in SORTS])
        self._sort.setCurrentText(tr("Name"))
        self._sort.currentIndexChanged.connect(lambda i: self._apply_filter(sort_by=SORTS[i]))
        self._descending = IconButton("ascending", tr("Sortierrichtung umkehren"))
        self._descending.setCheckable(True)
        self._descending.toggled.connect(self._set_direction)
        self._recursive = QCheckBox(tr("Unterordner einbeziehen"))
        self._recursive.toggled.connect(self.reload)
        self._loose = QCheckBox(tr("Nur ohne Sammlung"))
        self._loose.setToolTip(tr("Nur Dateien anzeigen, die noch in keiner Sammlung liegen"))
        self._loose.toggled.connect(self._update_loose)
        size = QSlider(Qt.Orientation.Horizontal, minimum=96, maximum=360)
        size.setFixedWidth(120)
        size.setToolTip(tr("Größe der Miniaturen"))
        size.valueChanged.connect(self.grid.set_thumb_size)
        size.setValue(int(self.settings.value("thumb_size", 180)))
        self._size = size
        self._search = QLineEdit(clearButtonEnabled=True, placeholderText=
                                 tr("Suche, z. B. „Hund“ oder sterne:>3"))
        self._search.setToolTip(search_help())
        self._search.returnPressed.connect(self._search_content)
        self._search.textChanged.connect(lambda text: None if text else self._search_cleared())
        self._searched = ""  # Suchtext der gezeigten Trefferliste
        self._before_search: tuple = ()  # Ansicht, zu der „Zurück“ führt, leer für den Ordner
        # Aus einer Übersicht (Schlagwörter, Vorschläge, Personen) Geöffnetes und die Übersicht dazu
        self._from_overview: tuple = ()
        self._overview: tuple = ()
        self._sort_before_search = (tr("Name"), False)
        self._search_run = 0  # zählt hoch, wenn eine laufende Suche nicht mehr gilt
        self._search.setMinimumWidth(220)
        self._search.setMaximumWidth(420)
        self._line_icons = [(self._search, "search"), (self._filter, "filter")]
        self._line_icons = [(edit.addAction(theme.icon(icon, "muted"),
                                            QLineEdit.ActionPosition.LeadingPosition), icon)
                            for edit, icon in self._line_icons]
        self._heading = role(ElidedLabel(mode=Qt.TextElideMode.ElideRight), "title")
        self._heading_path = role(ElidedLabel(), "muted")
        headings = QVBoxLayout()
        headings.setSpacing(2)
        headings.addWidget(self._heading)
        headings.addWidget(self._heading_path)

        top = QHBoxLayout()
        top.setSpacing(GAP)
        top.addWidget(IconButton("sidebar", tr("Navigation ein- oder ausblenden"),
                                 lambda: self._docks[0].toggleViewAction().trigger(), 32))
        top.addSpacing(GAP)
        top.addLayout(headings, 1)
        top.addSpacing(PAD)
        self._mark_copies = QPushButton(tr("Kopien markieren"))
        self._mark_copies.setToolTip(tr("In jeder Gruppe alle Dateien außer der ersten auswählen"))
        self._mark_copies.clicked.connect(self._select_copies)
        self._mark_copies.hide()
        top.addWidget(self._mark_copies)
        self._compare_similar = QPushButton(tr("Gegenüberstellen"))
        self._compare_similar.setToolTip(tr("Gruppen nacheinander vergleichen und entscheiden, was bleibt"))
        self._compare_similar.clicked.connect(lambda: self.show_library(("duplicates",)))
        self._compare_similar.hide()
        top.addWidget(self._compare_similar)
        self._new_files = QPushButton()
        self._new_files.setToolTip(tr("Sie sind noch nicht in der Bibliothek. Ein Klick gleicht die Bibliothek neu ab."))
        self._new_files.clicked.connect(self._read_new)
        self._new_files.hide()
        top.addWidget(self._new_files)
        top.addWidget(self._search, 1)
        top.addSpacing(GAP)
        self._sort_in = QPushButton()
        self._sort_in.setDefault(True)
        self._sort_in.clicked.connect(self._sort_in_clicked)
        self._sort_in.hide()
        top.addWidget(self._sort_in)
        self._name_person = QPushButton(tr("Person benennen …"))
        self._name_person.clicked.connect(self._rename_shown_person)
        self._name_person.hide()
        top.addWidget(self._name_person)
        self._reject_shown = QPushButton()
        self._reject_shown.clicked.connect(lambda: self._settle_shown(False))
        self._accept_shown = QPushButton()
        self._accept_shown.clicked.connect(lambda: self._settle_shown(True))
        for button in (self._reject_shown, self._accept_shown):
            button.hide()
            top.addWidget(button)
        self._back = QPushButton(tr("Zurück"))
        self._back.clicked.connect(self._go_back)
        self._back.hide()
        top.addWidget(self._back)
        self._back_to_map = QPushButton(tr("Zurück zur Karte"))
        self._back_to_map.clicked.connect(lambda: self.show_library(("map", self._map_folder or "")))
        self._back_to_map.hide()
        top.addWidget(self._back_to_map)
        top.addWidget(IconButton("map", tr("Weltkarte mit allen Fotos der Bibliothek"), lambda: self.show_library(
            ("map", self._view[1] if self._view[:1] in (("folder",), ("import",)) else "")), 32))
        top.addWidget(IconButton("info", tr("Infos ein- oder ausblenden"),
                                 lambda: self._docks[1].toggleViewAction().trigger(), 32))
        bar = QHBoxLayout()
        bar.setSpacing(GAP)
        bar.addWidget(self._filter, 100)  # bekommt den freien Platz bis zu seiner Höchstbreite
        for widget in (self._rating, self._label, self._kind):
            bar.addWidget(widget)
        bar.addStretch(1)
        bar.addSpacing(GAP)
        for widget in (self._sort, self._descending):
            bar.addWidget(widget)
        for box in (self._rating, self._label, self._kind, self._sort):
            box.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
            box.view().setMinimumWidth(170)
        head = QWidget(objectName="bar")
        head.setProperty("edge", "top")
        head.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
        rows = QVBoxLayout(head)
        rows.setContentsMargins(PAD, ROW, PAD, ROW)
        rows.setSpacing(ROW)
        rows.addLayout(top)
        rows.addWidget(self._build_import_bar())
        rows.addWidget(self._build_card_rows())
        rows.addLayout(bar)
        browser = QWidget()
        layout = QVBoxLayout(browser)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(head)
        layout.addWidget(self.grid, 1)
        self._browser = browser

        self.viewer = Viewer(self.thumbs, self.loader)
        self.viewer.filmstrip_size_changed.connect(lambda size: self.settings.setValue("filmstrip_size", size))
        self.viewer.set_filmstrip_size(self.settings.value("filmstrip_size", FILMSTRIP_THUMB, type=int))
        self.viewer.set_volume(int(self.settings.value("volume", 100)),
                               self.settings.value("muted", False, type=bool))
        self.viewer.closed.connect(self.close_viewer)
        self.viewer.fullscreen_requested.connect(self.toggle_fullscreen)
        self.viewer.current_changed.connect(lambda p: self.info_panel.show_paths([p]))
        self.viewer.current_changed.connect(lambda _: self._show_faces())
        self.viewer.show_faces(self.settings.value("faces", True, type=bool))
        self.viewer.faces_toggled.connect(lambda on: self.settings.setValue("faces", on))
        self.viewer.peaking_toggled.connect(lambda on: self._set_view_style("focus_peaking", on))
        self.viewer.image.face_clicked.connect(lambda person, place: self._face_menu(person).popup(place))
        self.compare = CompareView(self.loader)
        self.compare.closed.connect(self.close_viewer)
        self.persons_page = PersonsPage(self.tasks)
        self.persons_page.opened.connect(lambda p: self._open_from_overview(
            ("person", p.id) if p.id else ("faces", p.faces)))
        self.persons_page.rename_requested.connect(self._rename_person)
        self.persons_page.customContextMenuRequested.connect(self._persons_menu)
        self.persons_page.itemSelectionChanged.connect(self._persons_selected)
        self.persons_view = PersonsView(self.persons_page)
        self.persons_view.selection.clicked.connect(self._ignore_selected)
        self.persons_view.everything.clicked.connect(self._ignore_all)
        self.persons_view.ignored.clicked.connect(lambda: self.show_library(
            ("ignored",) if self._view == ("strangers",) else ("strangers",)))
        self._persons_request, self._persons_kind = 0, ""
        self._shown_faces: list[Person] = []
        self.tags_page = TagsPage(self.thumbs)
        self.tags_page.opened.connect(lambda tag: self._open_from_overview(
            ("suggestion", keywords.KEYS.get(tag.casefold(), tag)) if self._view == ("suggestions",) else ("tag", tag)))
        self.tiles = TileStore(cache_dir / "tiles", self.settings.value("map_tiles", False, type=bool), self)
        self.tiles.permitted.connect(lambda: self.settings.setValue("map_tiles", True))
        self.map = MapPage(self.tiles, self.thumbs, self.tasks, find_place=self._find_place)
        self.map.placing_changed.connect(lambda _: self._fill_unlocated())
        # Im Filmstreifen ausgewählte Fotos zeigt der Info-Bereich wie in der Übersicht
        self.map.strip.itemSelectionChanged.connect(
            lambda: self.info_panel.show_paths(self.map.strip.selected_paths()))
        self.map.place.connect(self._place)
        self.map.undo.connect(self._undo_place)
        self._placed_last: list[tuple[list[str], dict]] = []  # zuletzt verortet und der Ort davor, für ⌘Z
        self._placing_again: list[str] = []
        self.map.map.picked.connect(lambda paths: self.show_library(("spot", tuple(paths))))
        self.map.folder_chosen.connect(lambda folder: self.show_library(("map", folder)))
        self.map.closed.connect(self._close_map)
        self._map_folder: str | None = None  # Ordner, dessen Fotos die Karte gerade zeigt
        self._before_map: tuple[tuple, QWidget] = ((), browser)
        self.review = ReviewPage(self.catalog, self.tasks, self.loader)
        self.review.overview.connect(lambda: self.show_library(("duplicates", "grid")))
        self.review.discarded.connect(self._discard_similar)
        self.review.kept.connect(self._keep_similar)
        self.welcome = WelcomePage()
        self.welcome.add.clicked.connect(self._add_first_folder)
        self.welcome.archive.clicked.connect(lambda: self._include_folder(self._offered))
        self.welcome.browse.clicked.connect(lambda: self._side_chosen(0))
        self._printing = None  # offene Druckansicht
        self.workflows = WorkflowPage(self.catalog, self.tasks, self.thumbs, self.settings)
        self.workflows.journal_dir = self.journal_dir
        self.workflows.applied.connect(self._workflow_applied)
        self.workflows.texts_applied.connect(self._texts_written)
        browser.setMinimumWidth(CONTENT_MIN)
        self.pages = QStackedWidget()
        for page in (browser, self.viewer, self.compare, self.persons_view, self.tags_page,
                     self.map, self.review, self.welcome, self.workflows):
            self.pages.addWidget(page)
        self.pages.currentChanged.connect(lambda _: self._update_loose())
        self.pages.currentChanged.connect(lambda _: self._left_print())
        self.setCentralWidget(self.pages)

    def _build_docks(self) -> None:
        self._folders = _FolderModel(self)
        self._folders.setFilter(QDir.Filter.Dirs | QDir.Filter.NoDotAndDotDot | QDir.Filter.Drives)
        self._folders.setRootPath("")
        self._folder_icons = _FolderIcons()
        self._folders.setIconProvider(self._folder_icons)
        self._folder_tree = SidebarTreeView(headerHidden=True)
        self._folder_tree.setModel(self._folders)
        for column in range(1, 4):
            self._folder_tree.hideColumn(column)
        self._folder_tree.clicked.connect(self._folder_clicked)
        self._folder_tree.activated.connect(self._folder_clicked)
        self._folder_tree.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self._folder_tree.customContextMenuRequested.connect(self._folder_menu)
        self._drives: list[volumes.Volume] = []
        self._drive_list = SidebarTreeWidget(headerHidden=True, rootIsDecorated=False)
        self._drive_list.setIndentation(0)
        self._drive_list.setIconSize(QSize(18, 18))
        self._drive_list.setFrameShape(QTreeView.Shape.NoFrame)
        natural_scrolling(self._drive_list)
        self._drive_list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._drive_list.itemClicked.connect(self._drive_clicked)
        self._drive_list.itemActivated.connect(self._drive_clicked)
        self._include = QPushButton()
        self._include.clicked.connect(lambda: self._include_folder(self._folder))
        self._library = SidebarTreeWidget(headerHidden=True, columnCount=2)
        self._library.header().setStretchLastSection(False)
        self._library.header().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self._library.header().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self._library.itemClicked.connect(self._library_clicked)
        self._library.itemActivated.connect(self._library_clicked)
        self._library.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self._library.customContextMenuRequested.connect(self._library_menu)
        # Fotos und Videos aus dem Raster auf einen Bibliotheksordner ziehen
        FolderDrop(self._library, self._library_folder_at, self._droppable, self.move_to_folder)
        FolderDrop(self._folder_tree, lambda index: self._folders.filePath(index), self._droppable,
                   self.move_to_folder)
        tabs = QStackedWidget()
        segment = QWidget(objectName="segment")
        segment.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
        choices = QHBoxLayout(segment)
        choices.setContentsMargins(3, 3, 3, 3)
        choices.setSpacing(3)
        group = QButtonGroup(self)
        for number, (tree, name) in enumerate(((self._folder_tree, tr("Ordner")),
                                               (self._library, tr("Bibliothek")),
                                               (None, tr("Workflows")))):
            if tree is not None:
                tree.setIndentation(16)
                tree.setIconSize(QSize(18, 18))
                tree.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
                tree.setFrameShape(QTreeView.Shape.NoFrame)
                natural_scrolling(tree)
            if tree is self._folder_tree:
                page = QWidget()
                page_layout = QVBoxLayout(page)
                page_layout.setContentsMargins(0, 0, 0, 0)
                page_layout.setSpacing(ROW)
                drives = QVBoxLayout()
                drives.setSpacing(TIGHT)
                drives.addWidget(role(QLabel(tr("Laufwerke")), "muted"))
                drives.addWidget(self._drive_list)
                folders = QVBoxLayout()
                folders.setSpacing(TIGHT)
                folders.addWidget(role(QLabel(tr("Ordner")), "muted"))
                folders.addWidget(tree, 1)
                page_layout.addLayout(drives)
                page_layout.addLayout(folders, 1)
                page_layout.addWidget(self._include)
                page_layout.addWidget(self._recursive)
                tabs.addWidget(page)
            elif tree is self._library:
                tree.setIndentation(24)
                tabs.addWidget(tree)
            else:
                tabs.addWidget(self.workflows.sidebar)
            button = QToolButton(text=name, toolTip=name, checkable=True, checked=not number)
            button.setMinimumWidth(button.sizeHint().width())
            button.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            group.addButton(button, number)
            choices.addWidget(button)
        group.idClicked.connect(self._side_chosen)
        group.idToggled.connect(self._side_toggled)
        self._side_choice = group
        self._tabs = tabs
        side = QWidget(objectName="sidebar")
        side.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
        side_layout = QVBoxLayout(side)
        side_layout.setContentsMargins(ROW, ROW, ROW, ROW)
        side_layout.setSpacing(ROW)
        side_layout.addWidget(segment)
        side_layout.addWidget(tabs, 1)
        side_layout.addWidget(self._loose)
        side.setMinimumWidth(max(220, side_layout.minimumSize().width()))
        left = QDockWidget(tr("Navigation"), self)
        left.setWidget(side)
        self.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, left)

        self.info_panel = InfoPanel(self.catalog, self.tasks, self.tiles)
        self.info_panel.rating_set.connect(self.set_rating)
        self.info_panel.label_set.connect(self.set_label)
        self.info_panel.tags_added.connect(self._add_tags)
        self.info_panel.text_set.connect(self._set_text)
        self.info_panel.tag_removed.connect(self._remove_tag)
        self.info_panel.suggestion_settled.connect(self._settle_suggestion)
        self.info_panel.reveal_requested.connect(self._reveal)
        self.info_panel.folder_requested.connect(self._open_containing_folder)
        self.info_panel.map_requested.connect(
            lambda path, lat, lon: self._show_map("", (path, lat, lon)))
        self.info_panel.face_named.connect(self._rename_person)
        self.info_panel.person_added.connect(self._add_person)
        self.info_panel.person_clicked.connect(lambda i: self.show_library(("person", i)))
        right = QDockWidget(tr("Infos"), self)
        right.setWidget(self.info_panel)
        self.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, right)
        self.info_panel.setMinimumWidth(260)
        self._docks = [left, right]
        for dock in self._docks:
            # Ohne „Closable“ schaltet Qt auch toggleViewAction ab.
            dock.setFeatures(QDockWidget.DockWidgetFeature.DockWidgetClosable)
            dock.setTitleBarWidget(QWidget())
        self._infos_before_workflows = None
        self.pages.currentChanged.connect(self._workflow_dock)
        theme.changed.connect(self._retheme)

    def _workflow_dock(self, _index: int) -> None:
        dock = self._docks[1]
        self._loose.setVisible(self.pages.currentWidget() is not self.workflows)
        if self.pages.currentWidget() is self.workflows:
            self._infos_before_workflows = not dock.isHidden()
            dock.hide()
        elif self._infos_before_workflows is not None:
            dock.setVisible(self._infos_before_workflows)
            self._infos_before_workflows = None

    def _workflow_applied(self, paths: list[str]) -> None:
        self._albums_changed(paths)
        if self.pages.currentWidget() is self.workflows:
            self._count.setText(tr("Workflows"))
        elif self._view:
            self.reload()

    def _retheme(self) -> None:
        """Symbole neu zeichnen, die Qt nicht selbst umfärbt."""
        for action, icon in self._line_icons:
            action.setIcon(theme.icon(icon, "muted"))
        self._folders.setIconProvider(self._folder_icons)
        self._load_drives()
        self._load_library_tree()
        self._people_changed()  # die Verweise auf Personen tragen ihre Farbe fest in sich

    def _set_appearance(self, mode: str) -> None:
        self.settings.setValue("appearance", mode)
        theme.install(mode)

    def _set_language(self, name: str) -> None:
        if self.settings.value("language", "system") == name:
            return
        self.settings.setValue("language", name)
        i18n.tell_mac(None if name == "system" else name)
        if name != i18n.language:
            QMessageBox.information(self, tr("Sprache"), tr("{app} wechselt die Sprache beim nächsten Start."))

    def _action(self, menu: QMenu, text: str, slot, *keys) -> QAction:
        action = QAction(text, self)
        action.setShortcuts([QKeySequence(k) for k in keys])
        action.triggered.connect(lambda _=False: slot())
        menu.addAction(action)
        self.addAction(action)  # bleibt auch bei ausgeblendeter Menüleiste aktiv
        return action

    def _build_actions(self) -> None:
        file_menu = self.menuBar().addMenu(tr("&Datei"))
        self._action(file_menu, tr("Ordner öffnen …"), self._choose_folder, "Ctrl+O")
        self._action(file_menu, tr("Bibliotheksordner …"), self.edit_library)
        self._action(file_menu, tr("Speicherkarte einlesen …"), self.ingest)
        self._action(file_menu, tr("Bibliothek neu abgleichen"), self.start_index)
        self._index_at_start = file_menu.addAction(tr("Bibliothek beim Start abgleichen"))
        self._index_at_start.setCheckable(True)
        self._index_at_start.setChecked(self.settings.value("index_at_start", True, type=bool))
        self._index_at_start.toggled.connect(lambda enabled: self.settings.setValue("index_at_start", enabled))
        ai_menu = file_menu.addMenu(tr("KI beim Abgleich"))
        self._index_steps = {}
        for step, text in _AI_STEPS.items():
            action = self._index_steps[step] = ai_menu.addAction(text)
            action.setCheckable(True)
            action.setChecked(self.settings.value(f"index_{step}", True, type=bool))
            action.toggled.connect(lambda enabled, step=step: self._toggle_step(step, enabled))
        self._action(file_menu, tr("Fehlende Dateien bereinigen …"), self.clean_up)
        self._action(file_menu, tr("KI-Modelle und Ortsdaten …"), self.manage_downloads)
        self._action(file_menu, tr("Ziele zum Hochladen …"), self.manage_remotes)
        file_menu.addSeparator()
        self._action(file_menu, tr("Katalog sichern …"), self.back_up)
        self._action(file_menu, tr("Katalog zurückspielen …"), self.restore)
        self._action(file_menu, tr("Daten übernehmen …"), self.take_over)
        self._action(file_menu, tr("Katalog verschieben …"), self.move_catalog)
        file_menu.addSeparator()
        self._print_action = self._action(file_menu, tr("Drucken …"), self.print_files, "Ctrl+P")
        file_menu.addSeparator()
        self._action(file_menu, tr("Über {app}"), self._about).setMenuRole(QAction.MenuRole.AboutRole)
        self._action(file_menu, tr("{app} beenden"), self.close, "Ctrl+Q").setMenuRole(
            QAction.MenuRole.QuitRole)

        # An ein Menü namens „Bearbeiten“ hängt macOS von selbst „Automatisch ausfüllen“, „Diktat
        # starten“ und „Emoji & Symbole“. Mit dem unsichtbaren Zeichen erkennt es den Namen nicht.
        edit = self.menuBar().addMenu(tr("&Bearbeiten\u200b"))
        self.xmp_sync = XmpSync(self)
        self._file_actions = [
            self._action(edit, tr("Exportieren …"), self.export, "Ctrl+E"),
            self._action(edit, tr("IPTC-Vorlagen …"), self.edit_iptc_templates),
            self._action(edit, tr("XMP-Begleitdateien schreiben …"), lambda: self.xmp_sync.start(self.targets())),
            self._action(edit, tr("XMP-Begleitdateien einlesen …"),
                         lambda: self.xmp_sync.start(self.targets(), reading=True)),
            self._action(edit, tr("Umbenennen …"), self.rename, "F2"),
            self._action(edit, tr("Datum aus Dateinamen schreiben …"), self.write_dates),
            self._action(edit, tr("Kopieren nach …"), lambda: self.transfer(False), "Ctrl+Shift+C"),
            self._action(edit, tr("Verschieben nach …"), lambda: self.transfer(True), "Ctrl+Shift+M"),
            self._action(edit, tr("Dateien organisieren …"), self.organize),
            self._action(edit, tr("In den Papierkorb"), self.trash, "Delete", "Ctrl+Backspace"),
        ]
        self._action(edit, tr("Letztes Verschieben zurücknehmen …"), self.undo_move)
        self._action(edit, tr("Archiv prüfen …"), lambda: self.check_archive())
        self._action(edit, tr("Ins Archiv einsortieren …"), lambda: self.sort_archive())
        self._action(edit, tr("Zeit und Ort prüfen …"), self.check_times)
        edit.addSeparator()
        self._auto_xmp = edit.addAction(tr("XMP bei Änderungen automatisch schreiben"))
        self._auto_xmp.setCheckable(True)
        self._auto_xmp.setChecked(self.settings.value("auto_xmp", False, type=bool))
        self._auto_xmp.toggled.connect(lambda enabled: self.settings.setValue("auto_xmp", enabled))
        self._action(edit, tr("Sammlungen exportieren …"), self.export_albums)
        edit.addSeparator()
        self._action(edit, tr("Nach rechts drehen"), lambda: self.turn("right"), "Ctrl+R")
        self._action(edit, tr("Nach links drehen"), lambda: self.turn("left"), "Ctrl+Alt+R")
        self._action(edit, tr("Spiegeln"), lambda: self.turn("mirror"))
        edit.addSeparator()
        rating = edit.addMenu(tr("Bewertung"))
        for value in range(6):
            self._action(rating, "★" * value or tr("Keine"), lambda v=value: self.set_rating(v), str(value))
        label = edit.addMenu(tr("Farbe"))
        for value, name in {0: "Keine", **LABELS}.items():
            self._action(label, tr(name), lambda v=value: self.set_label(v), f"Ctrl+{value}")

        view = self.menuBar().addMenu(tr("&Ansicht"))
        self._action(view, tr("Vergleichen (2 bis 4 Bilder)"), self.open_compare, "C")
        self._action(view, tr("Mit Schieberegler vergleichen (2 Bilder)"), lambda: self.open_compare(True), "Shift+C")
        self._action(view, tr("Ähnliche Bilder finden"), self.find_similar, "Ctrl+Shift+F")
        self._action(view, _REVEAL, self.reveal, "Ctrl+Shift+R")
        view.addSeparator()
        self._action(view, tr("Vollbild"), self.toggle_fullscreen, "F", "F11")
        self._action(view, tr("Diashow"), self._toggle_slideshow, "Ctrl+Shift+D")
        self._action(view, tr("Aktualisieren"), self.reload, "F5")
        self._back_action = self._action(view, tr("Zurück"), self._go_back, "Ctrl+[")  # wie im Finder
        self._back_action.setEnabled(False)
        view.addSeparator()
        backgrounds = view.addMenu(tr("Hintergrund im Betrachter"))
        self._backgrounds = QActionGroup(self)
        for key, name in (("dark", tr("Dunkel")), ("black", tr("Schwarz")), ("gray", tr("Dunkelgrau")),
                          ("checker", tr("Schachbrett unter dem Bild"))):
            action = self._action(backgrounds, name, lambda k=key: self._set_view_style("viewer_background", k))
            action.setCheckable(True)
            action.setData(key)
            self._backgrounds.addAction(action)
        self._pixel_grid = self._action(view, tr("Pixel beim Vergrößern scharf zeigen"),
                                        lambda: self._set_view_style("pixel_grid", self._pixel_grid.isChecked()))
        self._pixel_grid.setCheckable(True)
        self._peaking = self._action(view, tr("Scharfe Kanten zeigen"),
                                     lambda: self._set_view_style("focus_peaking", self._peaking.isChecked()), "K")
        self._peaking.setCheckable(True)
        self._apply_view_style()
        view.addSeparator()
        for dock in self._docks:
            action = dock.toggleViewAction()
            action.setText(tr("{title} anzeigen", title=dock.windowTitle()))
            view.addAction(action)
        appearance = view.addMenu(tr("Darstellung"))
        languages = QActionGroup(self)
        menu = view.addMenu(tr("Sprache"))
        for name, title in (("system", tr("Wie das System")), *i18n.LANGUAGES.items()):
            action = self._action(menu, title, lambda n=name: self._set_language(n))
            action.setCheckable(True)
            action.setChecked(self.settings.value("language", "system") == name)
            action.setData(name)
            languages.addAction(action)
        modes = QActionGroup(self)
        for mode, name in (("system", tr("Wie das System")), ("light", tr("Hell")), ("dark", tr("Dunkel"))):
            action = self._action(appearance, name, lambda m=mode: self._set_appearance(m))
            action.setCheckable(True)
            action.setChecked(self.settings.value("appearance", "system") == mode)
            action.setData(mode)
            modes.addAction(action)
        self._modes = modes

    def _set_view_style(self, key: str, value) -> None:
        self.settings.setValue(key, value)
        self._apply_view_style()

    def _apply_view_style(self) -> None:
        background = self.settings.value("viewer_background", "dark")
        pixels = self.settings.value("pixel_grid", True, type=bool)
        peaking = self.settings.value("focus_peaking", False, type=bool)
        ImageView.set_style(background, pixels, peaking)
        self._peaking.setChecked(peaking)
        for action in self._backgrounds.actions():
            action.setChecked(action.data() == background)
        self._pixel_grid.setChecked(pixels)

    def _about(self) -> None:
        box = QMessageBox(self)
        box.setWindowTitle(tr("Über {app}"))
        box.setIconPixmap(draw_app_icon(256).scaledToWidth(128, Qt.TransformationMode.SmoothTransformation))
        box.setText(f"<b>{APP_NAME} {version(DIST_NAME)}</b><br>{TAGLINE}")
        box.setInformativeText(tr("Bilder und Videos ansehen, sortieren und verarbeiten.\n\n"
                               "Ortsdaten: GeoNames (CC BY 4.0). Karten: OpenStreetMap-Mitwirkende.\n\n"
                               "Freie Software unter der GNU GPL, Version 3 oder neuer, ohne jede Gewährleistung."))
        licenses = box.addButton(tr("Lizenzen …"), QMessageBox.ButtonRole.ActionRole)
        box.setDefaultButton(box.addButton(QMessageBox.StandardButton.Ok))
        box.exec()
        if box.clickedButton() is licenses:
            LicenseDialog(self).exec()

    def _build_status(self) -> None:
        self._count = QLabel()
        self.statusBar().setContentsMargins(GAP, TIGHT, PAD, TIGHT)
        self.statusBar().setSizeGripEnabled(False)
        self.statusBar().addWidget(self._count, 1)
        self._progress = QProgressBar()
        self._progress.setFixedWidth(340)
        self._progress.hide()
        self._stop_button = QPushButton(tr("Anhalten"))
        self._stop_button.clicked.connect(self._stop_index)
        self._stop_button.hide()
        # Die Leiste hat feste Höhe (STATUS), damit „Anhalten“ beim Abgleich ganz zu sehen ist und nichts springt.
        # Der Behälter hält den Platz frei, auch wenn Fortschritt und Knopf verborgen sind.
        indexing = QWidget()
        indexing.setFixedHeight(CONTROL)
        row = QHBoxLayout(indexing)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(GAP)
        row.addWidget(self._progress)
        row.addWidget(self._stop_button)
        # Steckt eine Speicherkarte, bietet die Leiste das Einlesen an
        self._card_button = QPushButton()
        self._card_button.clicked.connect(self._card_clicked)
        self._card_button.hide()
        self.statusBar().addPermanentWidget(self._card_button)
        self.statusBar().addPermanentWidget(indexing)
        self.statusBar().addPermanentWidget(self._size)
        self.pages.currentChanged.connect(
            lambda _: self._size.setVisible(self.pages.currentWidget() is self._browser))

    # --- Ordner und Listen laden -------------------------------------------

    def _choose_folder(self) -> None:
        if folder := QFileDialog.getExistingDirectory(self, tr("Ordner öffnen"), self._folder or ""):
            self.open_folder(folder)

    def _folder_clicked(self, index: QModelIndex) -> None:
        self.open_folder(self._folders.filePath(index))

    def _show_side(self, number: int) -> None:
        self._tabs.setCurrentIndex(number)  # zuerst, daran erkennt `_side_toggled`, dass die App selbst umschaltet
        self._side_choice.button(number).setChecked(True)

    def _side_toggled(self, number: int, on: bool) -> None:
        """Die Bedienungshilfen schalten den Knopf nur um, ohne Klick. Ein Klick hat bis dahin schon gewechselt."""
        def follow() -> None:
            if self._side_choice.checkedId() == number != self._tabs.currentIndex():
                self._side_chosen(number)

        if on:
            QTimer.singleShot(0, self, follow)

    def _side_chosen(self, number: int) -> None:
        """Beim Wechsel zwischen „Ordner“ und „Bibliothek“ zeigt auch das Raster das Gewählte."""
        self._show_side(number)
        if number == 2:
            self.show_library(("workflows",))
        elif number == 0 and self._view:
            self.open_folder(self._folder)
        elif number == 1 and (not self._view or self._view == ("workflows",)):
            item = self._library.currentItem()
            view = tuple(item.data(0, Qt.ItemDataRole.UserRole)) if item else ("all",)
            known = self.catalog.roots() or view[0] in _ROOTLESS
            self.show_library(view if known and view[0] not in (*_GROUPS, "archive") else ("all",))

    def open_folder(self, folder: str) -> None:
        self._view = ()
        self._set_folder(folder)
        self.settings.setValue("folder", self._folder)
        self._show_side(0)
        if watched := self._watcher.directories():
            self._watcher.removePaths(watched)
        self._watcher.addPath(self._folder)
        self._recursive.setEnabled(True)
        if self._sort.currentText() == tr("Reihenfolge"):
            self._sort.setCurrentText(tr("Name"))
        self._load_folder()

    def _set_folder(self, folder: str) -> None:
        """Ordner in der Seitenleiste auswählen, ohne ihn zu laden."""
        self._folder = folder = str(Path(folder))
        self._show_drive_of(folder)
        self._update_include()
        index = self._folders.index(folder)
        self._folder_tree.setCurrentIndex(index)
        self._folder_tree.scrollTo(index)

    def _load_drives(self) -> None:
        """Liste der Laufwerke nachführen, wenn welche kommen oder gehen."""
        before = self._drive_of(self._folder) if self._drives and self._folder else None
        self._drives = volumes.drives(self._system_name)
        self._drive_list.clear()
        for volume in self._drives:
            item = QTreeWidgetItem(self._drive_list, [volume.name])
            item.setData(0, Qt.ItemDataRole.UserRole, volume.mount)
            item.setToolTip(0, f"{volume.mount}\n{volume.description}")
            item.setIcon(0, theme.icon("network" if volume.kind == "network" else "drive", "muted"))
        self._drive_list.setFixedHeight(28 * max(1, min(6, len(self._drives))))
        cards = self.cards()
        self._card_button.setText(tr("„{name}“ einlesen …", name=cards[0][0]) if cards else "")
        self._card_button.setVisible(bool(cards))
        if self._view[:1] == ("import",):
            self._count_cards()
        if before and before not in [v.mount for v in self._drives]:
            # Der geöffnete Ordner lag auf einem Laufwerk, das jetzt fehlt
            if self._view == () and self.pages.currentWidget() is self._browser:
                self.open_folder(str(Path.home()))
                return
            self._folder = str(Path.home())
        if before:
            self._show_drive_of(self._folder)

    def _drive_of(self, folder: str) -> str:
        """Einhängepunkt des Laufwerks; ohne Treffer das Startlaufwerk."""
        mounts = [v.mount for v in self._drives if v.mount != "/"]
        return next((m for m in sorted(mounts, key=len, reverse=True)
                     if folder == m or folder.startswith(m.rstrip(os.sep) + os.sep)), "/")

    def _show_drive_of(self, folder: str) -> None:
        mount = self._drive_of(folder)
        # Ohne setRootPath findet das Modell nichts unter /Volumes, weil macOS das versteckt
        self._folders.setRootPath(mount)
        self._folder_tree.setRootIndex(self._folders.index(mount))
        for row in range(self._drive_list.topLevelItemCount()):
            item = self._drive_list.topLevelItem(row)
            if item.data(0, Qt.ItemDataRole.UserRole) == mount:
                self._drive_list.setCurrentItem(item)

    def _drive_clicked(self, item: QTreeWidgetItem, _column: int = 0) -> None:
        mount = item.data(0, Qt.ItemDataRole.UserRole)
        name = item.text(0)
        # Auf dem Startlaufwerk liegen die Fotos im Benutzerordner
        folder = str(Path.home()) if mount == "/" else mount
        self._drive_request = folder

        def done(error: str) -> None:
            if self._drive_request != folder:
                return  # inzwischen etwas anderes angeklickt
            if error:
                self._show_drive_of(self._folder)
                self.statusBar().showMessage(tr("{name} lässt sich nicht öffnen: {error}", name=name, error=error),
                                             10000)
                return
            # Nicht gleich das ganze Laufwerk durchsuchen
            self._recursive.blockSignals(True)
            self._recursive.setChecked(False)
            self._recursive.blockSignals(False)
            self.open_folder(folder)

        self.statusBar().showMessage(tr("{name} wird geöffnet …", name=name), 10000)
        self.tasks.run(lambda: _unreadable(folder), lambda error: (self.statusBar().clearMessage(), done(error)))

    def _update_include(self) -> None:
        if not self._folder:
            return
        known = self.catalog.in_library(self._folder)
        self._include.setText(tr("In der Bibliothek") if known else tr("Zur Bibliothek hinzufügen"))
        self._include.setEnabled(not known and self._folder != "/")
        self._include.setToolTip(self._folder if known or self._folder == "/" else
                                 tr("{folder}\nmit allen Unterordnern aufnehmen", folder=self._folder))

    def _include_folder(self, folder: str) -> None:
        if (inner := self._add_to_library(folder, self)) is None:
            return
        self._roots_changed()
        text = tr("„{name}“ ist jetzt in der Bibliothek", name=os.path.basename(folder))
        if inner:
            text += tr(" und enthält ") + ", ".join(tr("„{name}“", name=os.path.basename(r)) for r in inner)
        self.statusBar().showMessage(text, 10000)

    def _add_to_library(self, folder: str, parent: QWidget) -> list[str] | None:
        """Ordner aufnehmen und fragen, ob er das Archiv ist. Liefert die darin aufgegangenen, None nach Abbruch.

        Gehört er schon zu einem Archiv oder enthält eines, ist die Frage beantwortet.
        """
        from .archive_dialog import AddDialog
        name = os.path.basename(folder) or folder
        if folder == "/":
            QMessageBox.information(parent, tr("Bibliothek"), tr("Das ganze Startlaufwerk kann nicht in die Bibliothek. "
                                    "Wähle einen Ordner mit deinen Bildern und Videos."))
            return None
        if self.catalog.in_library(folder):
            QMessageBox.information(parent, tr("Bibliothek"),
                                    tr("„{name}“ gehört schon zur Bibliothek.", name=name))
            return None
        if folder == str(Path.home()) or folder in [v.mount for v in self._drives]:
            if QMessageBox.question(
                    parent, tr("Bibliothek"),
                    tr("„{name}“ mit allen Unterordnern aufnehmen? Das Erfassen kann lange dauern.",
                       name=name)) != QMessageBox.StandardButton.Yes:
                return None
        known = archive_store.find(self.catalog, folder) or any(
            organize.inside(entry.root, [folder]) for entry in archive_store.archives(self.catalog))
        if known:
            return self.catalog.include_root(folder)
        dialog = AddDialog(folder, str(self.settings.value("organize/pattern", organize.DEFAULT) or organize.DEFAULT),
                           parent)
        dialog.detect(self.tasks)
        if not dialog.exec():
            return None
        inner = self.catalog.include_root(folder)
        if dialog.archive:
            self._register_archive(folder, dialog.order(), dialog.sorting(), dialog.names(), parent)
        return inner

    def _add_first_folder(self) -> None:
        pictures = Path.home() / "Pictures"
        folder = QFileDialog.getExistingDirectory(
            self, tr("Ordner zur Bibliothek hinzufügen"), str(pictures if pictures.is_dir() else Path.home()))
        if folder:
            self._include_folder(str(Path(folder)))

    def _roots_changed(self) -> None:
        self._load_library_tree()
        self._count_new()
        self.start_index()
        if self._view == ("all",):
            self.reload()
        elif self._view and self._view[0] not in _ROOTLESS and not self.catalog.roots():
            self.show_library(("all",))

    def _build_import_bar(self) -> QWidget:
        """Reiter der Import-Seite: Neu, Schon im Archiv, Zu klären."""
        self._import_tab = inbox.NEW
        self._import_split: inbox.Split | None = None  # zuletzt gezeigte Aufteilung, für den Wechsel der Reiter
        segment = QWidget(objectName="segment")
        segment.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
        choices = QHBoxLayout(segment)
        choices.setContentsMargins(3, 3, 3, 3)
        choices.setSpacing(3)
        group = QButtonGroup(self)
        self._import_tabs: dict[str, QToolButton] = {}
        for tab, tip in ((inbox.NEW, tr("Noch nicht im Archiv. Unter jedem Bild steht der Ordner, in den es käme.")),
                         (inbox.KNOWN, tr("Bitgleich mit einer Datei im Archiv. Unter jedem Bild steht deren Ordner.")),
                         (inbox.UNCLEAR, tr("Diese Dateien würde das Einsortieren liegen lassen. "
                                            "Unter jedem Bild steht der Grund."))):
            button = QToolButton(checkable=True, checked=tab == self._import_tab, toolTip=tip)
            button.setMinimumWidth(148)
            # `toggled` statt `clicked`: Die Bedienungshilfen schalten nur um
            button.toggled.connect(lambda on, tab=tab: self._show_import_tab(tab) if on else None)
            group.addButton(button)
            choices.addWidget(button)
            self._import_tabs[tab] = button
        self._import_note = role(ElidedLabel(mode=Qt.TextElideMode.ElideRight), "muted")
        # Einsortieren läuft im Hintergrund, die App bleibt bedienbar: "" nichts, "plan" nur lesend, "move" verschiebt,
        # "trash" legt Dubletten in den Papierkorb, "card" liest eine Speicherkarte in die Inbox ein
        self._sorting_in = ""
        self._sorting_stop = threading.Event()
        self._sorting_state = ("", 0, 0)
        self._sorting_timer = QTimer(self, interval=200)
        self._sorting_timer.timeout.connect(self._label_import_tabs)
        self._import_bar = QWidget()
        layout = QHBoxLayout(self._import_bar)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(PAD)
        layout.addWidget(segment)
        layout.addWidget(self._import_note, 1)
        self._import_bar.hide()
        self._label_import_tabs()
        return self._import_bar

    # --- Speicherkarten auf der Import-Seite ---------------------------------------------------------------------------

    def _build_card_rows(self) -> QWidget:
        """Je verbundener Karte eine Zeile: was darauf neu ist, und der Knopf zum Einlesen."""
        self._card_plans: dict[str, ingest.Plan | str] = {}  # Einhängepunkt → was einzulesen wäre, oder ein Hinweis
        self._card_request = 0
        self._card_stop = threading.Event()
        self._card_lines: dict[str, tuple[ElidedLabel, QPushButton]] = {}
        self._card_rows = QWidget()
        layout = QVBoxLayout(self._card_rows)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(GAP)
        self._card_rows.hide()
        return self._card_rows

    def _count_cards(self) -> None:
        """Zeilen neu aufbauen und im Hintergrund zählen, was auf den Karten neu ist."""
        self._card_stop.set()
        self._card_request += 1
        cards = self.cards() if self._view[:1] == ("import",) else []
        layout = self._card_rows.layout()
        while item := layout.takeAt(0):
            item.widget().hide()
            item.widget().deleteLater()
        self._card_lines, self._card_plans = {}, {}
        for name, mount in cards:
            line = QWidget()
            row = QHBoxLayout(line)
            row.setContentsMargins(0, 0, 0, 0)
            row.setSpacing(PAD)
            label = ElidedLabel(mode=Qt.TextElideMode.ElideRight)
            button = QPushButton(tr("Einlesen …"))
            button.setToolTip(tr("Die neuen Dateien der Karte in die Inbox kopieren. Vorher wird gefragt."))
            button.clicked.connect(lambda _=False, name=name, mount=mount: self._ingest_card(name, mount))
            row.addWidget(button)
            row.addWidget(label, 1)
            layout.addWidget(line)
            self._card_lines[mount] = label, button
        self._card_rows.setVisible(bool(cards))
        self._label_cards()
        if not cards or self._sorting_in == "card":
            return
        request, folder = self._card_request, self._view[1]
        self._card_stop = stop = threading.Event()
        entry = archive_store.find(self.catalog, self.catalog.inboxes()[folder])

        def count(name: str, mount: str) -> None:
            def done(result) -> None:
                if request == self._card_request and result is not None:
                    self._card_plans[mount] = result
                    self._label_cards()
            self.tasks.run(lambda: self._plan_card(entry.id, name, mount, stop.is_set), done,
                           lambda error: done(str(error.args[0] if error.args else error)))

        for name, mount in cards:
            count(name, mount)

    def _plan_card(self, archive_id: int, name: str, mount: str, cancelled) -> ingest.Plan | None:
        from .ingest_dialog import card_id
        return ingest.plan_inbox(self.catalog, archive_id, card_id(mount), mount, name, self._keep_apart(),
                                 cancelled=cancelled)

    def _label_cards(self) -> None:
        names = {mount: name for name, mount in self.cards()}
        for mount, (label, button) in self._card_lines.items():
            result, known = self._card_plans.get(mount), 0
            if isinstance(result, ingest.Plan):
                known = sum(row.reason in (ingest.IMPORTED, ingest.PRESENT) for row in result.rows)
                size = self.locale().formattedDataSize(sum(row.size for row in result.ready), 1,
                                                       QLocale.DataSizeFormat.DataSizeSIFormat)
                text = (tr("{n:n} neu, {size}", n=len(result.ready), size=size) if result.ready else tr("nichts Neues"))
                if known:
                    text += " · " + tr("{n:n} schon eingelesen", n=known)
                if unreadable := sum(row.reason == ingest.UNREADABLE for row in result.rows):
                    text += " · " + tr("{n:n} nicht lesbar", n=unreadable)
            else:
                text = result or (tr("wird eingelesen") if self._sorting_in == "card" else tr("wird gezählt …"))
            label.setText(tr("Karte „{name}“", name=names.get(mount, os.path.basename(mount))) + " · " + text)
            button.setEnabled(not self._sorting_in and isinstance(result, ingest.Plan) and bool(result.ready))

    def _ingest_card(self, name: str, mount: str) -> None:
        from .ingest_dialog import CardDialog
        result = self._card_plans.get(mount)
        if not isinstance(result, ingest.Plan) or not result.ready or self._wait_for_moves():
            return
        if CardDialog(name, result, self.settings, self).exec() != QDialog.DialogCode.Accepted or self._wait_for_moves():
            return
        self._sorting_stop = stop = threading.Event()
        self._sorting_step("card")

        def work() -> ingest.Outcome:
            outcome = ingest.run(self.catalog, result,
                                 lambda n, total: setattr(self, "_sorting_state", ("card", n, total)), stop.is_set)
            for _, target in outcome.done:  # gleich auf der Seite zeigen, eingelesen werden sie danach
                if os.path.exists(target):
                    self.catalog.ensure(target)
            return outcome

        def done(outcome: ingest.Outcome) -> None:
            self._import_tab = inbox.NEW
            self._import_tabs[inbox.NEW].setChecked(True)
            self._sorting_step("")
            self._after_sort_in()
            self.start_index()
            self._count_cards()
            text = tr("{done} von {total} eingelesen", done=len(outcome.done), total=len(result.ready))
            self.statusBar().showMessage(text, 10000)
            if outcome.errors:
                QMessageBox.warning(self, tr("Speicherkarte einlesen"), text + "\n\n" + "\n".join(
                    f"{os.path.basename(p)}: {why}" for p, why in outcome.errors[:10]) + "\n\n" + tr(
                    "Prüfe die Karte und klicke noch einmal auf „Einlesen …“. Die App setzt dort fort."))

        def failed(error: Exception) -> None:
            text = error.strerror if isinstance(error, OSError) and error.strerror else error
            self._sort_in_failed(Exception(str(text)), tr("Speicherkarte einlesen"))
            self._count_cards()

        self.tasks.run(work, done, failed)

    def _card_clicked(self) -> None:
        """Knopf in der Statusleiste: mit einer Inbox auf die Import-Seite, sonst das Fenster mit freiem Ziel."""
        if folders := list(self.catalog.inboxes()):
            self._show_side(1)
            self.show_library(("import", folders[0]))
        else:
            self.ingest()

    def _label_import_tabs(self) -> None:
        split = self._import_split
        for tab, name in ((inbox.NEW, tr("Neu")), (inbox.KNOWN, tr("Schon im Archiv")),
                          (inbox.UNCLEAR, tr("Zu klären"))):
            self._import_tabs[tab].setText(f"{name}  {len(split.tabs[tab]):n}" if split else name)
        if self._sorting_in:
            phase, done, total = self._sorting_state
            text = {"card": tr("Karte wird eingelesen: {done} von {total}", done=done, total=total),
                    "trash": tr("Vergleicht und räumt weg: {done} von {total}", done=done, total=total),
                    "hash": tr("Vergleich mit dem Archiv: {done} von {total}", done=done, total=total),
                    "move": tr("Verschiebt {done} von {total}", done=done, total=total)}.get(
                phase, tr("Karte wird eingelesen …") if self._sorting_in == "card" else
                tr("Aufnahmedaten werden gelesen …"))
        elif split is None:
            text = ""
        elif not split.compared:
            text = tr("Noch nicht mit dem Archiv verglichen")
        elif self._import_tab == inbox.NEW and (unread := split.count(inbox.UNREAD)):
            text = tr("{n:n} noch nicht eingelesen, Ziel offen", n=unread)
        else:
            text = {inbox.NEW: tr("Unter dem Bild: der künftige Ordner"),
                    inbox.KNOWN: tr("Unter dem Bild: der Ordner der Kopie"),
                    inbox.UNCLEAR: tr("Unter dem Bild: der Grund")}[self._import_tab]
        self._import_note.setText(text)
        self._import_note.setToolTip(self._import_tabs[self._import_tab].toolTip() if split is None or split.compared
                                     else tr("Dafür einmal „Archiv prüfen“ mit Prüfsummen laufen lassen."))

    def _show_import_tab(self, tab: str) -> None:
        if tab != self._import_tab and self._view[:1] == ("import",):
            self._import_tab = tab
            self._show_import(self._view[1], self._import_split)

    def _update_sort_in(self) -> None:
        """Knopf der Import-Seite: Auswahl oder alles Gezeigte einsortieren, während des Laufs abbrechen."""
        self._sort_in.setVisible(self._view[:1] == ("import",)
                                 and (self._import_tab != inbox.UNCLEAR or bool(self._sorting_in)))
        if self._sorting_in:
            self._sort_in.setText(tr("Abbrechen"))
            self._sort_in.setToolTip(tr("Was schon im Papierkorb liegt, bleibt dort") if self._sorting_in == "trash" else
                                     tr("Was schon kopiert ist, bleibt in der Inbox") if self._sorting_in == "card" else
                                     tr("Was schon einsortiert ist, bleibt im Archiv"))
            self._sort_in.setEnabled(not self._sorting_stop.is_set())
            return
        chosen = len(self.grid.selected_paths())
        if self._import_tab == inbox.KNOWN:
            self._sort_in.setText(tr("{n:n} in den Papierkorb …", n=chosen) if chosen else
                                  tr("Alle in den Papierkorb …"))
            self._sort_in.setToolTip(tr("Nur die Dateien in der Inbox, die im Archiv bleiben. Vorher wird gefragt."))
            self._sort_in.setEnabled(self.proxy.rowCount() > 0 and self._import_split is not None)
            return
        self._sort_in.setText(tr("{n:n} einsortieren …", n=chosen) if chosen else tr("Alle einsortieren …"))
        self._sort_in.setToolTip(tr("Die ausgewählten Dateien ins Archiv einsortieren, nach einer Zusammenfassung")
                                 if chosen else
                                 tr("Alle angezeigten Dateien ins Archiv einsortieren, nach einer Zusammenfassung"))
        self._sort_in.setEnabled(self.proxy.rowCount() > 0 and self._import_split is not None)

    def _sort_in_clicked(self) -> None:
        if self._sorting_in:
            self._sorting_stop.set()
            self._update_sort_in()
        elif self._import_split is None or self._wait_for_moves():
            return
        elif self._import_tab == inbox.KNOWN:
            chosen = set(self.grid.selected_paths() or self.grid.visible_paths())
            rows = [row for row in self._import_split.tabs[inbox.KNOWN] if row.path in chosen]
            if rows and self._confirm_discard(self._view[1], rows):
                self._discard_known(self._view[1], rows)
        else:
            self._sort_in_plan(self._view[1], inbox.whole_shots(
                self._import_split, self.grid.selected_paths() or self.grid.visible_paths()))

    def _wait_for_moves(self) -> bool:
        """Verschiebt gerade schon etwas im Hintergrund? Dann mit Hinweis warten lassen."""
        text = (tr("Warte, bis der Workflow fertig ist.") if self.workflows.running else
                tr("Warte, bis die Dubletten weggeräumt sind, oder brich auf der Seite „Import“ ab.")
                if self._sorting_in == "trash" else
                tr("Warte, bis die Karte eingelesen ist, oder brich auf der Seite „Import“ ab.")
                if self._sorting_in == "card" else
                tr("Warte, bis das Einsortieren fertig ist.") if self._sorting_in else "")
        if text:
            self.statusBar().showMessage(text, 5000)
        return bool(text)

    def _sorting_step(self, step: str) -> None:
        self._sorting_in, self._sorting_state = step, ("", 0, 0)
        if step:
            self._sorting_timer.start()
        else:
            self._sorting_timer.stop()
        self._label_import_tabs()
        self._update_sort_in()
        self._label_cards()

    def _sort_in_plan(self, folder: str, paths: list[str]) -> None:
        """Erst der verbindliche Plan, der die Dateien selbst liest, dann die Rückfrage."""
        entry = archive_store.find(self.catalog, self.catalog.inboxes()[folder])
        self._sorting_stop = stop = threading.Event()
        self._sorting_step("plan")

        def planned(plan: sorting.Plan | None) -> None:
            if plan is None or stop.is_set():
                self._sorting_step("")
            elif self._confirm_sort_in(plan):
                self._sort_in_run(plan, folder)
            else:
                self._sorting_step("")

        self.tasks.run(lambda: sorting.plan(self.catalog, entry.id, paths, self._keep_apart(),
                                            progress=lambda *state: setattr(self, "_sorting_state", state),
                                            cancelled=stop.is_set), planned, self._sort_in_failed)

    def _confirm_sort_in(self, plan: sorting.Plan) -> bool:
        title, moves = tr("Ins Archiv einsortieren"), plan.moves
        lines = []
        if moves:
            targets = Counter(os.path.relpath(os.path.dirname(target), plan.archive.root) for _, target in moves)
            shown = sorted(targets.items())
            lines += [f"{name}: {count:n}" for name, count in shown[:8]]
            if len(shown) > 8:
                lines.append(tr("und {n:n} weitere Ordner", n=len(shown) - 8))
            lines.append("")
        if staying := Counter(row.reason for row in plan.rows if row.reason != sorting.READY):
            lines += [tr("In der Inbox bleiben:")] + [
                f"{sorting.reason_label(reason)}: {count:n}" for reason, count in staying.most_common()] + [""]
        box = QMessageBox(QMessageBox.Icon.Question if moves else QMessageBox.Icon.Information, title,
                          tr("{n:n} Dateien ins Archiv einsortieren?", n=len(moves)) if moves else
                          tr("Davon lässt sich nichts einsortieren."),
                          QMessageBox.StandardButton.Cancel if moves else QMessageBox.StandardButton.Ok, self)
        if moves:
            lines.append(tr("Überschrieben wird nichts. Rückgängig geht es mit „Bearbeiten → Letztes Verschieben "
                            "zurücknehmen …“."))
        box.setInformativeText("\n".join(lines).strip())
        if not moves:
            box.exec()
            return False
        run = box.addButton(tr("Einsortieren"), QMessageBox.ButtonRole.AcceptRole)
        box.setDefaultButton(run)
        box.exec()
        return box.clickedButton() is run

    def _sort_in_run(self, plan: sorting.Plan, folder: str) -> None:
        stop = self._sorting_stop
        self._sorting_step("move")
        if self.pages.currentWidget() is self.viewer:
            self.viewer.stop()  # ein laufendes Video hält die Datei offen

        def done(outcome: sorting.Outcome) -> None:
            self._sorting_step("")
            self.statusBar().showMessage(tr("{done} von {total} einsortiert", done=len(outcome.done),
                                            total=len(plan.moves)), 10000)
            if self.pages.currentWidget() is self.viewer:
                for old, new in outcome.done:
                    self.viewer.replace_path(old, new)
            self._after_sort_in()
            if outcome.errors:
                QMessageBox.warning(self, tr("Ins Archiv einsortieren"),
                                    tr("{n} Dateien wurden nicht einsortiert:", n=len(outcome.errors)) + "\n\n"
                                    + "\n".join(f"{os.path.basename(p)}: {why}" for p, why in outcome.errors[:10]))

        self.tasks.run(lambda: sorting.run(plan, self.catalog.moved, self.journal_dir, folder, kind="inbox",
                                           progress=lambda n, total: setattr(self, "_sorting_state", ("move", n, total)),
                                           cancelled=stop.is_set), done, self._sort_in_failed)

    def _confirm_discard(self, folder: str, rows: list[inbox.Row]) -> bool:
        size = self.locale().formattedDataSize(sum(row.size for row in rows), 1,
                                               QLocale.DataSizeFormat.DataSizeSIFormat)
        lines = [tr("Zusammen {size}. Die Dateien im Archiv bleiben.", size=size), "",
                 tr("Vor jeder Datei liest die App sie und ihre Kopie im Archiv noch einmal ganz. Nur wenn beide gleich "
                    "sind, kommt die Datei aus der Inbox in den Papierkorb. Bei vielen Dateien dauert das Stunden, "
                    "abbrechen geht jederzeit."), "",
                 tr("Sterne, Farben, Schlagwörter und Sammlungen gehen auf die Datei im Archiv über.")]
        root = self.catalog.inboxes()[folder]
        if any(os.path.exists(os.path.join(place, ".stfolder")) for place in (folder, root, *map(str, Path(root).parents))):
            lines += ["", tr("Syncthing gleicht diesen Ordner ab und löscht die Dateien dann auch auf anderen Geräten.")]
        box = QMessageBox(QMessageBox.Icon.Question, tr("Papierkorb"),
                          tr("{n:n} Dateien aus der Inbox in den Papierkorb legen?", n=len(rows)),
                          QMessageBox.StandardButton.Cancel, self)
        box.setInformativeText("\n".join(lines))
        trash = box.addButton(tr("In den Papierkorb"), QMessageBox.ButtonRole.AcceptRole)
        box.setDefaultButton(box.button(QMessageBox.StandardButton.Cancel))
        box.exec()
        return box.clickedButton() is trash

    def _discard_known(self, folder: str, rows: list[inbox.Row]) -> None:
        entry = archive_store.find(self.catalog, self.catalog.inboxes()[folder])
        self._sorting_stop = stop = threading.Event()
        self._sorting_step("trash")
        if self.pages.currentWidget() is self.viewer:
            self.viewer.stop()  # ein laufendes Video hält die Datei offen

        def done(result: inbox.Discarded) -> None:
            self._sorting_step("")
            self._after_sort_in()
            text = tr("{n:n} Dateien in den Papierkorb gelegt", n=len(result.done))
            self.statusBar().showMessage(text, 10000)
            if result.stayed:
                reasons = Counter(reason for _, reason in result.stayed)
                QMessageBox.information(self, tr("Papierkorb"), text + "\n\n" + tr("In der Inbox bleiben:") + "\n" + "\n".join(
                    f"{inbox.reason_label(reason)}: {count:n}" for reason, count in reasons.most_common()))

        self.tasks.run(lambda: inbox.discard(
            self.catalog, entry.id, rows, self._keep_apart(), _to_trash,
            progress=lambda n, total: setattr(self, "_sorting_state", ("trash", n, total)),
            cancelled=stop.is_set), done, lambda error: self._sort_in_failed(error, tr("Papierkorb")))

    def _after_sort_in(self) -> None:
        self._load_library_tree()
        self._refresh_all()
        if self._view and self._view != ("all",) and self._view != ("workflows",):
            self.reload()
        if self._indexing:
            self.start_index()  # neu ansetzen: Der laufende Abgleich kennt noch die alten Orte

    def _sort_in_failed(self, error: Exception, title: str = "") -> None:
        self._sorting_step("")
        self._after_sort_in()
        QMessageBox.warning(self, title or tr("Ins Archiv einsortieren"), str(error.args[0] if error.args else error))

    def _show_import(self, folder: str, known: inbox.Split | None = None) -> None:
        """Die Inbox eines Archivs, aufgeteilt in das, was noch zu tun ist. `known` erspart das neue Aufteilen."""
        view, tab = ("import", folder), self._import_tab
        entry = archive_store.find(self.catalog, self.catalog.inboxes()[folder])
        fresh = view != self._view
        if view != self._view:
            self._import_split = None
            self._label_import_tabs()
            self._recursive.setEnabled(False)
            self._sort.setCurrentText(tr("Reihenfolge"))
            self._descending.setChecked(False)
        self._view = view

        def work():
            split = known or inbox.split(self.catalog, entry.id)
            rows = {row.path: row for row in split.tabs[tab]}
            items = make_items(list(rows))
            for item in items:
                item.note, item.hint = rows[item.path].note, rows[item.path].hint
            return split, items

        def ready(result):
            self._import_split, items = result
            self._label_import_tabs()
            return items

        self._load(work, tr("Import"), ready)
        self._heading_path.setText(folder)
        if fresh:
            self._count_cards()

    def _folder_menu(self, position) -> None:
        index = self._folder_tree.indexAt(position)
        if not index.isValid():
            return
        folder = str(Path(self._folders.filePath(index)))
        menu = QMenu(self)
        known = self.catalog.in_library(folder)
        menu.addAction(tr("In der Bibliothek") if known else tr("Zur Bibliothek hinzufügen"),
                       lambda: self._include_folder(folder)).setEnabled(not known and folder != "/")
        menu.addAction(tr("Im Finder zeigen") if sys.platform == "darwin" else _REVEAL,
                       lambda: self._reveal(folder))
        menu.exec(self._folder_tree.viewport().mapToGlobal(position))

    def open_path(self, path: str) -> None:
        """Ordner öffnen, bei einer Datei ihren Ordner und danach die Datei."""
        if os.path.isdir(path):
            self.open_folder(path)
        elif os.path.isfile(path) and formats.kind(path):
            self.open_folder(os.path.dirname(path))
            self._open_after = str(Path(path))
        self.raise_()
        self.activateWindow()

    def _load_folder(self) -> None:
        folder, recursive = self._folder, self._recursive.isChecked()
        self._load(lambda: make_items(list(indexer.scan(folder, recursive))), folder)

    def _show_paths(self, paths: list[str], title: str, view: tuple,
                    groups: dict[str, int] | None = None) -> None:
        self._view = view
        self._recursive.setEnabled(False)
        # „Alle Medien“ als Zeitleiste: neueste Monate oben
        self._sort.setCurrentText(tr("Aufnahmedatum") if view == ("all",) else tr("Reihenfolge"))
        self._descending.setChecked(view == ("all",))
        self._load(lambda: make_items(paths, groups), title)

    def _load(self, work, title: str, ready=lambda items: items) -> None:
        """Einträge im Hintergrund laden und zeigen. `ready` macht aus dem Ergebnis von `work` die Einträge."""
        self._compare_stop.set()
        self._name_person.setVisible(self._view[:1] in (("person",), ("faces",)))
        for button in (self._reject_shown, self._accept_shown):
            button.setVisible(self._view[:1] == ("suggestion",))
        self._search.setVisible(self._view[:1] not in (("suggestion",), ("import",)))  # sonst bleibt für den Titel kein Platz
        self._update_back()
        # Das Feld zeigt immer, wonach gesucht wurde. Halb Getipptes bleibt beim Neuladen stehen.
        searched = self._view[1] if self._view[:1] == ("search",) else ""
        if searched != self._searched:
            self._searched = searched
            self._search.setText(searched)
        self._back_to_map.setVisible(self._view[:1] == ("spot",))
        self._compare_similar.setVisible(self._view == ("duplicates", "grid"))
        self._mark_copies.setVisible(self._view == ("identical",) and bool(self._identical))
        self._import_bar.setVisible(self._view[:1] == ("import",))
        if self._view[:1] != ("import",):
            self._card_rows.hide()
        self._update_sort_in()
        self._count_new()
        self._open_after = ""
        self._scroll_after = None
        self._request += 1
        request = self._loading = self._request
        started = time.monotonic()
        self.thumbs.drop_pending()
        self._leave_viewer()
        self.pages.setCurrentWidget(self._browser)
        folder = os.path.isabs(title)
        self._heading.setText(os.path.basename(title) or title if folder else title)
        self._heading_path.setText(os.path.dirname(title) if folder else tr("Bibliothek"))
        self.grid.empty_text = tr("Lädt …")
        self._update_timeline()

        def loaded():
            # Eine große Bibliothek lädt länger. Nachführen soll höchstens ein Zwanzigstel der Zeit kosten.
            self._loading = 0
            self._last_refresh = time.monotonic()
            self._refresh_pause = max(3 if self.model.items else 0.5, 20 * (self._last_refresh - started))

        def done(items):
            if request != self._request:
                return
            self._update_loose()
            self.model.set_items(ready(items))
            self._update_empty_text()
            self._update_count()
            self._restore_selection()
            if self._scroll_after is not None:
                self.grid.doItemsLayout()
                self.grid.verticalScrollBar().setValue(self._scroll_after)
                self._scroll_after = None
            self._selection_changed()
            if path := self._open_after:
                self._open_after = ""
                self.open_viewer(path)
            loaded()

        def failed(error):
            if request == self._request:
                loaded()
                self.model.set_items([])
                self.grid.empty_text = tr("Dieser Ordner kann nicht geladen werden.")
                self._count.setText(tr("Kann nicht geladen werden: {error}", error=error))

        self.tasks.run(work, done, failed, priority=10)

    def _count_new(self) -> None:
        """Im geöffneten Ordner und seinen Unterordnern nach Dateien sehen, die der Bibliothek noch fehlen."""
        self._new_request += 1  # beendet auch eine Suche, die noch läuft
        request, folder = self._new_request, self._folder
        if self._view or not self.catalog.in_library(folder):
            self._new_files.hide()
            return
        if folder != self._new_folder:
            self._new_folder = folder
            self._new_files.hide()

        def show(count: int) -> None:
            if request != self._new_request:
                return
            if count:
                self._new_files.setText(tr("{n:n} neue Dateien aufnehmen", n=count))
            self._new_files.setVisible(bool(count) and not self._indexing)

        self._count_tasks.run(lambda: indexer.count_new(self.catalog, folder, lambda: request != self._new_request),
                              show, lambda _: show(0))

    def _read_new(self) -> None:
        self._new_files.hide()
        self.start_index()

    def _folder_changed(self) -> None:
        # Beim Umbenennen meldet der Ordner auch Zwischennamen. Erst nach dem Neuladen
        # und der Auswahl des endgültigen Namens wieder auf solche Meldungen reagieren.
        if self._renaming or self.grid.state() == self.grid.State.EditingState:
            self._refresh_timer.start()
            return
        if self._select_after and self.pages.currentWidget() is self._browser:
            return  # Die aktuelle Abfrage lädt den Ordner bereits neu.
        # In Gegenüberstellung und Karte bleibt die Stelle erhalten
        if self.pages.currentWidget() is self.workflows:
            self.workflows.update_preview()
        elif self.pages.currentWidget() not in (self.review, self.map):
            self.reload()

    def reload(self) -> None:
        if self.pages.currentWidget() in (self.viewer, self.compare):
            self._stale = True  # wird beim Schließen des Betrachters nachgeholt
            return
        self._select_after = self.grid.selected_paths()
        if self._view:
            order, descending = self._sort.currentText(), self._descending.isChecked()
            self.show_library(self._view)
            if self._view == ("all",):  # wird auch von selbst nachgeführt, die Sortierung bleibt dabei
                self._sort.setCurrentText(order)
                self._descending.setChecked(descending)
        elif self._folder:
            self._load_folder()

    def _restore_selection(self) -> None:
        wanted, self._select_after = self._select_after, []
        selection = self.grid.selectionModel()
        for path in wanted:
            row = self.model.row_of(path)
            if row is None:
                continue
            index = self.proxy.mapFromSource(self.model.index(row))
            if index.isValid():
                selection.select(index, selection.SelectionFlag.Select)
                self.grid.setCurrentIndex(index) if len(wanted) == 1 else None
                self.grid.scrollTo(index)

    def _update_timeline(self) -> None:
        """In „Alle Medien“ nach Aufnahmedatum: nach Monaten gegliedert, rechts die Jahresleiste."""
        self.grid.set_timeline(self._view == ("all",) and self.proxy.sort_by == "Aufnahmedatum")

    def _apply_filter(self, **values) -> None:
        self.proxy.update_filter(**values)
        self._update_timeline()
        for box in (self._rating, self._label, self._kind):
            active = box.currentIndex() > 0
            if bool(box.property("active")) != active:
                box.setProperty("active", active)
                box.style().polish(box)
        self._update_empty_text()
        self._update_count()

    def _update_loose(self, *_) -> None:
        """„Nur ohne Sammlung“ gilt überall im Raster, außer in einer Sammlung: Dort bliebe nichts übrig."""
        in_album = self._view[:1] == ("album",)
        self._loose.setEnabled(self.pages.currentWidget() is self._browser and not in_album)
        if self.proxy.without_album != (wanted := self._loose.isChecked() and not in_album):
            self._apply_filter(without_album=wanted)

    def _update_empty_text(self) -> None:
        nothing = tr("Hier sind keine Bilder oder Videos.")
        if self._view[:1] in (("identical",), ("duplicates",)):
            nothing = tr("Keine Duplikate gefunden.")
            if self._indexing:
                nothing += tr(" Die Bibliothek wird noch erfasst, bitte später erneut aufrufen.")
        elif self._view[:1] == ("album",):
            nothing = (tr("Diese Sammlung ist noch leer. Wähle in einer anderen Ansicht Bilder oder Videos aus, "
                       "klicke mit der rechten Maustaste darauf und dann auf „Zu Sammlung hinzufügen“."))
        elif self._view == ("all",) and self._indexing:
            nothing = tr("Die Bibliothek wird erfasst. Gleich erscheinen hier deine Bilder und Videos.")
        elif self._view == ("all",) and self.catalog.inboxes() and self.catalog.count_files():
            nothing = tr("Alles liegt noch in der Inbox deines Archivs. Sie steht links unter „Import“.")
        elif self._view[:1] == ("import",):
            nothing = {inbox.NEW: tr("Hier ist nichts Neues."),
                       inbox.KNOWN: tr("Nichts davon liegt schon im Archiv."),
                       inbox.UNCLEAR: tr("Hier ist nichts zu klären.")}[self._import_tab]
        if self.model.rowCount():
            nothing = tr("Keine Datei passt zu den Filtern.")
            if self.proxy.without_album:
                nothing += tr(" Links unten ist „Nur ohne Sammlung“ eingeschaltet.")
        self.grid.empty_text = nothing
        self.grid.viewport().update()

    def _set_direction(self, descending: bool) -> None:
        self._descending.set_icon("descending" if descending else "ascending")
        order = Qt.SortOrder.DescendingOrder if descending else Qt.SortOrder.AscendingOrder
        self.proxy.sort(0, order)

    def _update_count(self) -> None:
        shown, total = self.proxy.rowCount(), self.model.rowCount()
        text = tr("{n} Dateien", n=total) if shown == total else \
            tr("{shown} von {total} Dateien", shown=shown, total=total)
        if selected := len(self.grid.selectionModel().selectedIndexes()):
            text += tr(", {selected} ausgewählt", selected=selected)
        self._count.setText(text)
        self._update_suggestion_buttons()
        self._update_sort_in()

    def _update_suggestion_buttons(self) -> None:
        if self._view[:1] == ("suggestion",):
            chosen = len(self.grid.selected_paths())
            if chosen:
                texts = ((tr("{n:n} verwerfen", n=chosen), tr("Den Vorschlag für die ausgewählten Dateien verwerfen")),
                         (tr("{n:n} übernehmen", n=chosen),
                          tr("Den Vorschlag für die ausgewählten Dateien übernehmen")))
            else:
                texts = ((tr("Alle verwerfen"), tr("Den Vorschlag für alle angezeigten Dateien verwerfen")),
                         (tr("Alle übernehmen"), tr("Den Vorschlag für alle angezeigten Dateien übernehmen")))
            for button, (text, tip) in zip((self._reject_shown, self._accept_shown), texts):
                button.setText(text)
                button.setEnabled(self.proxy.rowCount() > 0)
                button.setToolTip(tip)

    def _selection_changed(self) -> None:
        if self.pages.currentWidget() is self._browser:
            self.info_panel.show_paths(self.grid.selected_paths())
        self._update_count()

    # --- Bibliothek --------------------------------------------------------

    def _load_library_tree(self, hierarchy: dict[str, dict[str, int]] | None = None,
                           months: list[tuple[str, int]] | None = None) -> None:
        """Baum neu aufbauen; schon im Hintergrund gezählte Ordner und Monate nicht noch einmal zählen."""
        def items():
            iterator = QTreeWidgetItemIterator(self._library)
            while item := iterator.value():
                yield item, tuple(item.data(0, Qt.ItemDataRole.UserRole))
                iterator += 1

        # Beim ersten Aufbau offen; danach bleibt, was auf- oder zugeklappt wurde.
        known = {view for _, view in items()}
        expanded = {view for item, view in items() if item.isExpanded()} \
            if self._library.topLevelItemCount() else \
            {("explore",), ("cleanup",), ("folders",), ("albums",)}
        current = self._library.currentItem()
        current = current and tuple(current.data(0, Qt.ItemDataRole.UserRole))
        scrolled = self._library.verticalScrollBar().value()
        self._library.clear()
        self._folder_nodes = {}

        add = self._add_to_tree
        hierarchy = self.catalog.folders() if hierarchy is None else hierarchy
        inboxes = self.catalog.inboxes()
        add(self._library, tr("Alle Medien"), ("all",))
        imports: dict[str, QTreeWidgetItem] = {}  # Ordner der Inbox -> ihr Abschnitt
        for folder, root in inboxes.items():
            name = tr("Import") if len(inboxes) == 1 else tr("Import: {name}", name=os.path.basename(root))
            count = next((counts[folder] for counts in hierarchy.values() if folder in counts), 0)
            imports[folder] = add(self._library, name, ("import", folder), count)
            imports[folder].setToolTip(0, tr("Inbox des Archivs: wartet auf das Einsortieren") + "\n" + folder)
        add(self._library, tr("Favoriten"), ("favorites",))
        add(self._library, tr("An diesem Tag"), ("today",))
        add(self._library, tr("Karte"), ("map",))
        albums = add(self._library, tr("Sammlungen"), ("albums",))
        collections: dict[int, QTreeWidgetItem] = {}
        for album in self.catalog.album_tree():  # übergeordnete kommen vor den darin liegenden
            collections[album.id] = add(collections.get(album.parent, albums), album.name,
                                        ("album", album.id, album.path), album.count)
        # Übersichten nach Personen, Orten, Schlagwörtern und Technik
        explore = add(self._library, tr("Erkunden"), ("explore",))
        persons = add(explore, tr("Personen"), ("persons",))
        add(persons, tr("Unbekannte"), ("strangers",), self.catalog.loose_count() or None)
        places = add(explore, tr("Orte"), ("places",))
        countries: dict[str, QTreeWidgetItem] = {}
        cities: dict[tuple[str, str], list[tuple[str, int]]] = {}
        for country, city, district, count in self.catalog.places():
            cities.setdefault((country, city), []).append((district, count))
        for (country, city), parts in sorted(cities.items(), key=lambda p: (i18n.country(p[0][0]), p[0][1])):
            if country not in countries:
                countries[country] = add(places, i18n.country(country), ("place", country, None))
            node = add(countries[country], city, ("place", country, city), sum(count for _, count in parts))
            for district, count in parts:
                if district:
                    add(node, district, ("place", country, city, district), count)
        if unlocated := len(self.catalog.unlocated()):
            add(places, tr("Ohne Ort"), ("unlocated",), unlocated).setToolTip(
                0, tr("Fotos und Videos ohne GPS. Rechtsklick → Auf der Karte verorten"))
        tags = add(explore, tr("Schlagwörter"), ("tags",))
        add(tags, tr("Vorschläge"), ("suggestions",), self.catalog.suggestion_number() or None)
        cameras = add(explore, tr("Kameras"), ("cameras",))
        models: dict[str, QTreeWidgetItem] = {}
        gear = self.catalog.gear()
        for camera, lens, count in gear:
            if camera not in models:
                total = sum(n for c, _, n in gear if c == camera)
                models[camera] = add(cameras, camera or tr("Ohne Kameraangabe"), ("camera", camera, None), total)
            # Objektive nur zeigen, wenn es etwas zu unterscheiden oder zu benennen gibt
            if any(name for c, name, _ in gear if c == camera):
                add(models[camera], i18n.lens(lens) or tr("Ohne Objektivangabe"), ("camera", camera, lens), count)
        if profiles := self.catalog.profiles():
            # Filmsimulation und Picture Control, wie an der Kamera eingestellt
            group = add(explore, tr("Bildprofile"), ("profiles",))
            for profile, count in profiles:
                add(group, profile, ("profile", profile), count)
        # Alles zum Aufräumen an einer Stelle: Duplikate, unscharfe Fotos, geschlossene Augen
        cleanup = add(self._library, tr("Aufräumen"), ("cleanup",))
        add(cleanup, tr("Bitgleiche Dateien"), ("identical",))
        add(cleanup, tr("Fast gleiche Bilder"), ("duplicates",))
        blurry, closed = self.catalog.review_counts()
        # Kurz, damit Name und Anzahl auch mit Scrollbalken nebeneinander passen; die Überschrift sagt es genau
        if blurry:
            add(cleanup, tr("Unscharf"), ("blurry",), blurry).setToolTip(0, tr("Vermutlich unscharf"))
        if closed:
            add(cleanup, tr("Augen zu"), ("closed_eyes",), closed).setToolTip(0, tr("Augen geschlossen"))
        folders = add(self._library, tr("Ordner"), ("folders",))
        archives = {entry.root: entry for entry in archive_store.archives(self.catalog)}
        # Nicht in der Bibliothek oder noch ohne erfasste Dateien: trotzdem von hier aus zu bedienen
        outside = [root for root in archives if not any(root in counts for counts in hierarchy.values())]
        mounts = volumes.mounted() if hierarchy or outside else {}
        drives: dict[str, QTreeWidgetItem] = {}

        def drive_of(root: str) -> volumes.Volume:
            volume = volumes.locate(root, mounts, self._system_name)
            if volume.mount not in drives:
                drive = drives[volume.mount] = add(
                    folders, volume.name + ("" if volume.connected else tr(" (nicht verbunden)")),
                    ("drive", volume.mount))
                drive.setToolTip(0, volume.description)
                drive.setIcon(0, theme.icon("network" if volume.kind == "network" else "drive", "muted"))
                if not volume.connected:
                    drive.setForeground(0, theme["muted"])
            return volume

        def mark_archive(node: QTreeWidgetItem, root: str) -> None:
            node.setIcon(0, theme.icon("archive", "muted"))
            pattern = rules.REVISOR_FOLDERS if archives[root].profile == "revisor" else archives[root].pattern
            node.setToolTip(0, tr("Archiv, geordnet nach „{pattern}“", pattern=batch.localize(pattern)) + "\n"
                            + node.toolTip(0))

        above: dict[str, QTreeWidgetItem] = {}  # gezeigte Ordner, die nicht in der Bibliothek sind

        def add_above(parent: QTreeWidgetItem, folder: str, name: str, volume: volumes.Volume) -> QTreeWidgetItem:
            node = above[folder] = add(parent, name, ("archive" if folder in outside else "above", folder))
            note = tr("Noch nichts erfasst") if self.catalog.in_library(folder) else \
                tr("Nicht in der Bibliothek, Rechtsklick zum Hinzufügen")
            node.setToolTip(0, f"{note}\n{folder}\n{volume.description}")
            node.setForeground(0, theme["muted"])
            if folder in outside:
                mark_archive(node, folder)
            return node

        def place(root: str, volume: volumes.Volume) -> tuple[QTreeWidgetItem, str]:
            """Eintrag darüber und was vor dem Namen steht: „…/“, wenn dazwischen Ordner fehlen."""
            parent, chain = drives[volume.mount], volumes.folders_above(root, volume.mount)
            if any(folder in hierarchy for folder in chain):  # Archiv in der Bibliothek, noch ohne erfasste Dateien
                return parent, volumes.SKIPPED
            depth = 0
            for number, folder in enumerate(chain, 1):
                if folder in above:  # beim nächsten schon gezeigten anknüpfen
                    parent, depth, rest = above[folder], depth + 1, chain[number:]
            if not depth:
                rest = chain
            room = max(0, _MOST_ABOVE - depth)
            for folder in rest[len(rest) - min(room, len(rest)):]:
                skipped = volumes.SKIPPED if len(rest) > room and folder == rest[-room] else ""
                parent = add_above(parent, folder, skipped + os.path.basename(folder), volume)
            return parent, volumes.SKIPPED if rest and not room else ""

        for root, counts in hierarchy.items():
            volume = drive_of(root)
            nodes: dict[str, QTreeWidgetItem] = {}
            for folder, count in counts.items():
                top = folder == root
                missing = not volume.connected or root in self._unreachable
                name = os.path.basename(folder) or folder
                if top and missing and volume.connected:
                    name += tr(" (nicht erreichbar)")
                if folder in imports:  # eigener Abschnitt, nicht noch einmal im Archiv
                    node = nodes[folder] = imports[folder]
                else:
                    parent, skipped = place(root, volume) if top else (nodes[os.path.dirname(folder)], "")
                    node = nodes[folder] = add(parent, skipped + name, ("folder", folder), count)
                    node.setToolTip(0, f"{folder}\n{volume.description}")
                self._folder_nodes[folder] = node
                if folder in archives:
                    mark_archive(node, folder)
                if missing:
                    node.setForeground(0, theme["muted"])
        for root in outside:
            if root not in above:
                volume = drive_of(root)
                parent, skipped = place(root, volume)
                add_above(parent, root, skipped + os.path.basename(root), volume)
        self._check_roots(list(hierarchy))
        self._update_include()
        self._folders.roots = tuple(self.catalog.roots())
        self._folder_tree.viewport().update()
        add(self._library, tr("Zeitleiste"), ("timeline",))
        self._fill_timeline(self.catalog.months() if months is None else months)
        def is_open(view: tuple) -> bool:
            return view in expanded or view[0] in ("drive", "above", "archive") and view not in known

        chosen = None
        for item, view in list(items()):  # erst alles aufklappen, solange Qt den Baum noch nicht ausgelegt hat
            if is_open(view):
                item.setExpanded(True)
            if view == current:
                chosen = item
        if chosen:
            self._library.setCurrentItem(chosen)  # klappt alles darüber auf, deshalb danach wieder zuklappen
            while chosen := chosen.parent():
                chosen.setExpanded(is_open(tuple(chosen.data(0, Qt.ItemDataRole.UserRole))))
        self._library.verticalScrollBar().setValue(scrolled)

    def _update_folder_counts(self, hierarchy: dict[str, dict[str, int]], months: list[tuple[str, int]]) -> None:
        """Zahlen der Ordner an Ort und Stelle nachführen. Kommt ein Ordner dazu, entsteht der Baum neu."""
        counts = {folder: count for inner in hierarchy.values() for folder, count in inner.items()}
        if counts.keys() != self._folder_nodes.keys():
            self._load_library_tree(hierarchy, months)
            return
        for folder, count in counts.items():
            self._folder_nodes[folder].setText(1, f"{count:n}")
        self._fill_timeline(months)

    def _add_to_tree(self, parent, text: str, view: tuple, count: int | None = None) -> QTreeWidgetItem:
        item = QTreeWidgetItem(parent, [text, "" if count is None else f"{count:n}"])
        item.setData(0, Qt.ItemDataRole.UserRole, view)
        item.setToolTip(0, text)
        item.setForeground(1, theme["muted"])
        item.setTextAlignment(1, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        if parent is self._library:
            item.setIcon(0, theme.icon(_VIEW_ICONS[view[0]], "muted"))
        return item

    def _fill_timeline(self, months: list[tuple[str, int]]) -> None:
        """Jahre und Monate an Ort und Stelle nachführen. Auswahl, Aufgeklapptes und Bildlauf bleiben."""
        def view_of(item: QTreeWidgetItem) -> tuple:
            return tuple(item.data(0, Qt.ItemDataRole.UserRole))

        def fill(parent: QTreeWidgetItem, entries: list[tuple[str, tuple, int | None]]) -> None:
            wanted = {view for _, view, _ in entries}
            for row in reversed(range(parent.childCount())):
                if view_of(parent.child(row)) not in wanted:
                    parent.takeChild(row)
            for row, (text, view, count) in enumerate(entries):  # beide Seiten neueste zuerst
                if row >= parent.childCount() or view_of(parent.child(row)) != view:
                    self._add_to_tree(parent, text, view, count)
                    parent.insertChild(row, parent.takeChild(parent.childCount() - 1))
                elif count is not None:
                    parent.child(row).setText(1, f"{count:n}")

        timeline = next((item for row in range(self._library.topLevelItemCount())
                         if view_of(item := self._library.topLevelItem(row)) == ("timeline",)), None)
        if timeline is None:
            return
        years: dict[str, list] = {}
        for month, count in months:
            year, number = month.split("-")
            years.setdefault(year, []).append((_MONTHS[int(number) - 1], ("period", month), count))
        fill(timeline, [(year, ("period", year), None) for year in years])
        for row, entries in enumerate(years.values()):
            fill(timeline.child(row), entries)

    def _check_roots(self, roots: list[str]) -> None:
        """Im Hintergrund prüfen, ob die Ordner da sind; Netzlaufwerke antworten oft langsam."""
        def done(missing):
            if missing != self._unreachable:
                self._unreachable = missing
                self._load_library_tree()

        if roots:
            self.tasks.run(lambda: {r for r in roots if not os.path.isdir(r)}, done)

    def _library_clicked(self, item: QTreeWidgetItem, _column: int = 0) -> None:
        view = tuple(item.data(0, Qt.ItemDataRole.UserRole))
        if view[0] in _GROUPS:
            item.setExpanded(True)
            return
        if view[0] == "archive":
            self._show_archive(view[1])
            return
        if not self.catalog.roots() and view[0] not in _ROOTLESS:
            view = ("all",)  # zeigt die Begrüßung
        self._from_overview = ()  # über die Seitenleiste gekommen: kein Zurück zur Übersicht
        self.show_library(view)

    def _open_from_overview(self, view: tuple) -> None:
        """Etwas aus einer Übersicht öffnen; „Zurück“ führt dann wieder zu ihr."""
        self._overview, self._from_overview = self._view, view
        self.show_library(view)

    def _update_back(self) -> None:
        """„Zurück“ nach einer Suche und bei allem, was aus einer Übersicht geöffnet wurde."""
        searching = self._view[:1] in (("search",), ("similar",))
        self._back.setVisible(searching or (bool(self._from_overview) and self._view == self._from_overview))
        self._back_action.setEnabled(not self._back.isHidden())
        self._back.setToolTip(tr("Suche beenden und wieder anzeigen, was vorher zu sehen war") if searching
                              else tr("Wieder die Übersicht anzeigen, von der du gekommen bist"))

    def _go_back(self) -> None:
        if self._view[:1] in (("search",), ("similar",)):
            self._end_search()
        elif self._from_overview and self._view == self._from_overview:
            self._from_overview = ()
            self.show_library(self._overview)

    def show_library(self, view: tuple) -> None:
        today = date.today()
        self._compare_stop.set()
        if view == ("all",):
            self._library.setCurrentItem(self._library.topLevelItem(0))
        self._request += 1  # Ergebnisse früherer Anfragen nicht mehr anzeigen
        if view != ("workflows",) and self._tabs.currentIndex() == 2:
            self._show_side(1)
        match view:
            case ("workflows",):
                if self.pages.currentWidget() is not self.workflows:
                    self.open_workflows(self.targets())
            case ("all",) if not self.catalog.roots():
                self._show_welcome()
            case ("all",):
                self._show_paths(self.catalog.gallery_paths(), tr("Alle Medien"), view)
            case ("favorites",):
                self._show_paths(self.catalog.library_paths("rating>=4"), tr("Favoriten"), view)
            case ("today",):
                paths = self.catalog.on_this_day(today.strftime("%m-%d"), today.strftime("%Y"))
                self._show_paths(paths, tr("Am {day}. {month} in früheren Jahren", day=today.day,
                                           month=_MONTHS[today.month - 1]), view)
            case ("period", prefix):
                title = prefix
                if "-" in prefix:
                    title = f"{_MONTHS[int(prefix[5:]) - 1]} {prefix[:4]}"
                self._show_paths(self.catalog.in_period(prefix), title, view)
            case ("import", folder) if folder not in self.catalog.inboxes():
                self.show_library(("folder", folder))  # kein Archiv mehr oder eine andere Inbox
            case ("import", folder):
                self._show_import(folder)
            case ("folder", folder):
                self._show_paths(self.catalog.in_folder(folder), folder, view)
            case ("place", country, city, *district):
                self._show_paths(self.catalog.at_place(country, city, *district),
                                 ", ".join(filter(None, (*district, city, i18n.country(country)))), view)
            case ("profile", profile):
                self._show_paths(self.catalog.with_profile(profile), profile, view)
            case ("unlocated",):
                self._show_paths(self.catalog.unlocated(), tr("Ohne Ort"), view)
            case ("blurry",):
                self._show_paths(self.catalog.blurry_paths(), tr("Vermutlich unscharf"), view)
            case ("closed_eyes",):
                self._show_paths(self.catalog.closed_eyes_paths(), tr("Augen geschlossen"), view)
            case ("camera", camera, lens):
                title = camera or tr("Ohne Kameraangabe")
                if lens is not None:
                    title += ", " + (i18n.lens(lens) or tr("ohne Objektivangabe"))
                self._show_paths(self.catalog.taken_with(camera, lens), title, view)
            case ("album", album_id, _) if album_id not in [a[0] for a in self.catalog.albums()]:
                self.show_library(("all",))  # inzwischen gelöscht
            case ("album", album_id, name):
                self._show_paths(self.catalog.album_paths(album_id), tr("Sammlung: {name}", name=name), view)
            case ("person", person_id):
                names = {p.id: p.name for p in self.catalog.persons()}
                self._show_paths(self.catalog.person_paths(person_id),
                                 tr("Person: {name}", name=names.get(person_id) or tr("Unbenannt")), view)
            case ("tag", tag):
                self._show_paths(self.catalog.tagged(tag), tr("Schlagwort: {tag}", tag=tag), view)
            case ("suggestion", key):
                if not (paths := self.catalog.suggested(key)):
                    self.show_library(("suggestions",))  # alles erledigt
                    return
                self._show_paths(paths, tr("Vorschlag: {name}", name=keywords.label(key)), view)
            case ("tags",) | ("suggestions",):
                self._view = view
                self._leave_viewer()
                self._show_tags()
            case ("faces", faces):
                self._show_paths(self.catalog.face_paths(faces), tr("Wer ist das?"), view)
            case ("persons",) | ("strangers",) | ("ignored",):
                self._view = view
                self._leave_viewer()
                self._show_persons()
            case ("map", *folder):
                self._show_map(folder[0] if folder else "")
            case ("spot", paths):
                self._show_paths(list(paths), tr("{n} Fotos von der Karte", n=len(paths)), view)
            case ("identical",):
                self._show_identical()
            case ("duplicates", *_):
                self._show_duplicates(view)
            case ("search", text):
                self._run_search(text)
            case ("similar", path):
                self._show_similar(path)
        self._update_back()

    def _show_welcome(self) -> None:
        """Noch kein Ordner in der Bibliothek: erklären, wie es losgeht."""
        self._view = ("all",)
        self._leave_viewer()
        self.model.set_items([])
        self.info_panel.show_paths([])
        # Schon registrierte Archive gleich anbieten
        entry = next(iter(archive_store.archives(self.catalog)), None)
        self.welcome.archive.setVisible(entry is not None)
        if entry:
            self.welcome.archive.setText(tr("Archiv „{name}“ hinzufügen", name=os.path.basename(entry.root)))
            self.welcome.archive.setToolTip(entry.root)
        self._offered = entry.root if entry else ""
        self.pages.setCurrentWidget(self.welcome)
        self._count.setText(tr("Noch kein Ordner in der Bibliothek"))

    def _refresh_all(self) -> None:
        """„Alle Medien“ nachführen, wenn der Abgleich etwas gefunden hat. Auswahl, Sortierung und Stelle bleiben."""
        if self._view != ("all",) or not self.catalog.roots():
            return
        paths = self.catalog.gallery_paths()
        if paths == [i.path for i in sorted(self.model.items, key=lambda i: i.order)]:
            self._update_empty_text()
            return
        self.reload()
        self._scroll_after = self.grid.verticalScrollBar().value()

    def _refresh_import(self) -> None:
        if self._view[:1] == ("import",):
            self.reload()
            self._scroll_after = self.grid.verticalScrollBar().value()

    def _show_map(self, folder: str, focus: tuple[str, float, float] | None = None) -> None:
        """Weltkarte zeigen. Der Ausschnitt bleibt, solange derselbe Ordner gewählt ist."""
        page = self.pages.currentWidget()
        if page is not self.map and self._view[:1] not in (("map",), ("spot",)):
            self._before_map = (self._view, self._browser if page is self.viewer else page)
        self._leave_viewer()
        self._view = ("map", folder)
        roots = [(os.path.basename(root) or root, root) for root in self.catalog.roots()]
        if folder and folder not in dict((r, n) for n, r in roots):
            roots.append((os.path.basename(folder), folder))
        self.map.set_folders(roots, folder)
        located = self.catalog.located(folder)
        if focus and all(path != focus[0] for path, *_ in located):
            located.append(focus)  # Datei außerhalb der Bibliothek
        self.pages.setCurrentWidget(self.map)
        self.map.map.set_points(located, fit=folder != self._map_folder, focus=focus[0] if focus else "")
        self._map_folder = folder
        self._count.setText(tr("Auf eine Gruppe klicken oder hineinzoomen, um sie auseinanderzuziehen"))
        self.map.setFocus()

    # --- Verorten ----------------------------------------------------------

    def _find_place(self, text: str) -> list:
        """Im Hintergrund: Orte nach Namen suchen, sofern die Ortsdaten geladen sind."""
        if not assets.available(self.model_dir, "geo"):
            raise RuntimeError(tr("Für die Suche fehlen die Ortsdaten. Du lädst sie im Menü Datei unter "
                                  "„KI-Modelle und Ortsdaten …“."))
        return geo.search(self.model_dir / "cities500.zip", self.model_dir / "admin1CodesASCII.txt", text,
                          language=i18n.language)

    def start_placing(self, paths: list[str] = ()) -> None:
        """Karte im Modus Verorten öffnen, die übergebenen Dateien im Filmstreifen schon ausgewählt."""
        self._placing_again = sorted(self.catalog.placed(list(paths)))  # schon von Hand gesetzt: zum Ändern
        self.show_library(("map", self._map_folder or ""))
        self.map.start_placing(paths)

    def _fill_unlocated(self) -> None:
        if self.map.placing():
            again = [p for p in self._placing_again if p in self.catalog.placed(self._placing_again)]
            self.map.set_unlocated(again + self.catalog.unlocated(self._map_folder or ""))
        else:
            self._placing_again = []

    def _place(self, paths: list[str], lat: float, lon: float) -> None:
        """Ort von Hand setzen. Dateien mit GPS aus der Kamera bleiben unverändert."""
        before = {path: self.catalog.location(path) for path in self.catalog.placed(paths)}
        if not (changed := self.catalog.set_location(paths, lat, lon)):
            self.statusBar().showMessage(tr("Diese Dateien haben schon einen Ort aus der Kamera."), 5000)
            return
        self._placed_last.append((changed, before))
        self._placing_again = [p for p in self._placing_again if p not in changed]
        self._after_placing(tr("Ort gesetzt für {n} Dateien.", n=len(changed)), focus=(changed[0], lat, lon))

    def _undo_place(self) -> None:
        if self._placed_last:
            changed, before = self._placed_last.pop()
            undone = self.catalog.clear_location([p for p in changed if p not in before])
            for path, spot in before.items():  # vorher schon von Hand gesetzt: den alten Ort zurück
                self.catalog.set_location([path], *spot)
                self._placing_again.append(path)
            self._after_placing(tr("Ort entfernt für {n} Dateien.", n=len(undone) + len(before)))

    def remove_place(self, paths: list[str]) -> None:
        """Von Hand gesetzte Orte entfernen, etwa über das Kontextmenü."""
        if removed := self.catalog.clear_location(paths):
            self._after_placing(tr("Ort entfernt für {n} Dateien.", n=len(removed)))

    def _after_placing(self, message: str, focus: tuple | None = None) -> None:
        self.statusBar().showMessage(message, 5000)
        self._load_library_tree()  # Zahl bei „Ohne Ort“
        if self.pages.currentWidget() is self.map:
            self.map.map.set_points(self.catalog.located(self._map_folder or ""), fit=False,
                                    focus=focus[0] if focus else "")
            self._fill_unlocated()
        self.info_panel.refresh_details()
        if assets.available(self.model_dir, "geo"):  # Ortsnamen für „Orte“ im Hintergrund nachtragen
            self.tasks.run(lambda: indexer.assign_places(self.catalog, self.model_dir, lambda: False, renew=False),
                           lambda _: self._load_library_tree())

    def _close_map(self) -> None:
        self._view, page = self._before_map
        self.pages.setCurrentWidget(page)
        if page is self._browser:
            self._selection_changed()
            self.grid.setFocus()
            if self._view[:1] == ("map",) or not self.model.rowCount():
                self.reload()
            else:
                self._count_new()  # auf der Karte war der Hinweis auf neue Dateien ausgeblendet

    def _show_tags(self) -> None:
        if self._view == ("suggestions",):
            found = [(keywords.label(key), count, cover) for key, count, cover in self.catalog.suggestion_counts()]
            self.tags_page.set_tags(found)
            self.pages.setCurrentWidget(self.tags_page)
            text = tr("Keine offenen Vorschläge.")
            if not assets.available(self.model_dir, "tags"):
                text = (tr("Für Vorschläge fehlt noch das Modell. Du lädst es im Menü Datei unter "
                        "„KI-Modelle und Ortsdaten …“."))
            elif self._indexing:
                text = tr("Noch keine Vorschläge, die Bibliothek wird gerade ausgewertet.")
            if (assets.available(self.model_dir, "tags") and not self._index_job
                    and not self._index_steps["tags"].isChecked()):
                text = tr("Vorschläge sind beim Abgleich ausgeschaltet. Klick rechts auf einen Ordner oder Monat und "
                          "wähle „Mit KI auswerten“.")
            self._count.setText(tr("{n:n} Vorschläge", n=len(found)) if found else text)
            return
        tags = self.catalog.tag_counts()
        self.tags_page.set_tags(tags)
        self.pages.setCurrentWidget(self.tags_page)
        self._count.setText(tr("{n:n} Schlagwörter", n=len(tags)) if tags else
                            tr("Noch keine Schlagwörter. Fotos auswählen und im Info-Bereich rechts eintragen."))

    def _show_persons(self) -> None:
        """Personen, unbekannte Gesichter oder ignorierte Fremde, je nach Ansicht."""
        kind = self._view[0]
        view = self.persons_view
        self._load_library_tree()
        view.title.setText({"persons": tr("Personen"), "strangers": tr("Unbekannte Gesichter"),
                            "ignored": tr("Ignorierte Gesichter")}[kind])
        for button in (view.selection, view.everything, view.ignored):
            button.setVisible(kind != "persons")
        view.everything.setVisible(kind == "strangers")
        ignored = self.catalog.ignored_count()
        view.ignored.setText(tr("Ignorierte ({ignored:n})",
                                ignored=ignored) if kind == "strangers" else tr("Zu den Unbekannten"))
        view.ignored.setEnabled(kind != "strangers" or ignored > 0)
        self._shown_faces: list[Person] = []
        if self.pages.currentWidget() is not view or self._persons_kind != kind:
            self.persons_page.set_persons([])
        self._persons_kind = kind
        self.info_panel.show_paths([])
        self.persons_page.set_choosing(kind != "persons")
        self.pages.setCurrentWidget(view)
        if kind == "persons":
            self._persons_ready(self.catalog.persons())
            return
        view.info.setText(tr("Gesichter werden verglichen …"))
        self._persons_selected()
        self._persons_request += 1
        request = self._persons_request

        def done(persons) -> None:
            if request == self._persons_request and self._view == (kind,):
                self._persons_ready(persons)

        self.tasks.run(self.catalog.loose_faces if kind == "strangers" else
                       lambda: self.catalog.persons(IGNORED), done)

    def _persons_ready(self, persons: list[Person]) -> None:
        kind, number = self._view[0], len(persons)
        self._shown_faces = persons
        self.persons_page.set_persons(persons if kind == "persons" else persons[:_MOST_FACES])
        self._persons_selected()
        if kind == "strangers":
            text = (tr("Stift zum Benennen. Fremde anklicken und ignorieren.") if number
                    else tr("Alle Gesichter sind benannt oder ignoriert."))
        elif kind == "ignored":
            text = tr("Bleiben ausgeblendet, auch auf neuen Fotos.") if number else tr("Niemand wird ignoriert.")
        elif number:
            text = tr("Stift zum Benennen, Rechtsklick zum Zusammenlegen und Ausblenden.")
        elif assets.available(self.model_dir, "faces") and not self._index_steps["faces"].isChecked():
            text = tr("Die Gesichtserkennung ist beim Abgleich ausgeschaltet. Klick rechts auf einen Ordner oder Monat "
                      "und wähle „Mit KI auswerten“.")
        elif assets.available(self.model_dir, "faces"):
            text = tr("Noch niemand gefunden. Von allein erscheint eine Person ab drei ähnlichen Gesichtern.")
        else:
            text = tr("Für die Personenerkennung fehlen noch die KI-Modelle.")
        if kind != "persons" and number > _MOST_FACES:
            text = tr("Die ersten {most_faces} von {number:n}. ", most_faces=_MOST_FACES, number=number) + text
        self.persons_view.info.setText(text)
        self.persons_view.info.setToolTip(text)
        self.persons_view.everything.setEnabled(bool(number))
        self._count.setText({"persons": tr("{n:n} Personen", n=number),
                             "strangers": tr("{number:n} Unbekannte", number=number),
                             "ignored": tr("{number:n} Ignorierte", number=number)}[kind])
        if kind == "persons" and not number and not assets.available(self.model_dir, "faces"):
            self._offer_download(tr("Für die Personenerkennung fehlen noch die KI-Modelle."))

    def _persons_selected(self) -> None:
        number = len(self.persons_page.selectedItems())
        button = self.persons_view.selection
        if self._view == ("strangers",):
            button.setText(tr("{n} ignorieren", n=number) if number else tr("Auswahl ignorieren"))
        else:
            button.setText(tr("{n} zurückholen", n=number) if number else tr("Auswahl zurückholen"))
        button.setEnabled(bool(number))

    def _ignore_selected(self) -> None:
        selected = self.persons_page.selected()
        if self._view == ("strangers",):
            self._ignore(selected)
        elif self._view == ("ignored",):
            self.catalog.unignore([p.id for p in selected])
            self._show_persons()

    def _ignore(self, persons: list[Person]) -> None:
        def done(number: int) -> None:
            self.statusBar().showMessage(tr("{n:n} Personen werden ignoriert", n=number), 8000)
            if self.pages.currentWidget() is self.persons_view:
                self._show_persons()
            elif self.pages.currentWidget() is self.viewer:
                self._load_library_tree()
                self.reload()
                self._people_changed()
                self._match_faces()  # ähnliche freie Gesichter gleich mit ignorieren

        if persons:
            self.tasks.run(lambda: self.catalog.ignore(persons), done)

    def _ignore_all(self) -> None:
        persons = self._shown_faces
        if persons and QMessageBox.question(
                self, tr("Alle ignorieren"),
                tr("Alle {n:n} Unbekannten ignorieren? Sie tauchen dann nicht mehr auf, auch nicht auf "
                   "neuen Fotos. Unter „Ignorierte“ kannst du sie zurückholen.\n\nBenenne vorher, wen du "
                   "kennst.",
                   n=len(persons))) == QMessageBox.StandardButton.Yes:
            self._ignore(persons)

    def _persons_menu(self, position) -> None:
        selected, kind = self.persons_page.selected(), self._view[0]
        menu = QMenu(self)
        if len(selected) == 1:
            menu.addAction(tr("Benennen …"), lambda: self._rename_person(selected[0]))
        if len(selected) > 1 and kind != "ignored":
            menu.addAction(tr("{n} Personen zusammenlegen", n=len(selected)), lambda: self._merge(selected))
        if selected and kind == "persons":
            menu.addAction(tr("Ausblenden"), lambda: self._hide_persons(selected))
        elif selected:
            menu.addAction(tr("Ignorieren") if kind == "strangers" else tr("Zurückholen"), self._ignore_selected)
        if kind == "persons":
            menu.addAction(tr("Ausgeblendete wieder zeigen"), self._unhide_persons)
        if not menu.isEmpty():
            menu.exec(self.persons_page.viewport().mapToGlobal(position))

    def _ask_name(self, current: str = "", skip: int = 0) -> str | None:
        names = sorted({p.name for p in self.catalog.persons() if p.name and p.id != skip}, key=str.casefold)
        name, ok = QInputDialog.getItem(
            self, tr("Person benennen"), tr("Name (ein vorhandener Name gehört zur selben Person):"),
            [current, *names], 0, True)
        return name.strip() if ok else None

    def _rename_person(self, person) -> None:
        name = self._ask_name(person.name, person.id)
        if name is None or not person.id and not name:
            return
        if not (number := self._person_id(person)):
            self.reload()  # inzwischen anderweitig zugeordnet
            return
        self.catalog.rename_person(number, name)
        page = self.pages.currentWidget()
        if page is self._browser and self._view[:1] in (("person",), ("faces",)):
            # Beim Zusammenlegen bleibt die Person, die den Namen schon hatte
            same = next((p.id for p in self.catalog.persons() if name and p.name == name), number)
            self.show_library(("person", same))
        elif page is self.persons_view:
            self._show_persons()
        elif page is self.viewer:
            self.reload()  # beim Schließen
        self._load_library_tree()
        self._people_changed()
        if not person.id:
            self._match_faces()

    def _match_faces(self) -> None:
        """Nach dem Benennen eines Gesichts ähnliche noch freie gleich mit zuordnen."""
        def done(number: int) -> None:
            if not number:
                return
            if self.pages.currentWidget() is self.persons_view:
                self._show_persons()
            elif self._view[:1] == ("person",):
                self.reload()
            self._load_library_tree()
            self._people_changed()
            self.statusBar().showMessage(tr("{n} weitere Gesichter zugeordnet", n=number), 8000)

        self.tasks.run(self.catalog.assign_persons, done)

    def _add_person(self, path: str) -> None:
        if name := self._ask_name():
            if self._guarded(lambda: self.catalog.add_person_to(path, name), tr("Person hinzufügen")):
                self._people_changed()

    def _people_changed(self) -> None:
        """Info-Bereich und Rahmen im Betrachter auffrischen."""
        self.info_panel.show_paths(self.targets())
        self._show_faces()

    def _show_faces(self) -> None:
        if self.pages.currentWidget() is self.viewer and self.viewer.path:
            self.viewer.set_faces(self.catalog.faces_in(self.viewer.path))

    def _face_menu(self, person: Person) -> QMenu:
        """Menü eines Rahmens im Betrachter."""
        menu = QMenu(self)
        menu.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        if person.name:
            menu.addAction(tr("Fotos von {name} zeigen", name=person.name),
                           lambda: self.show_library(("person", person.id)))
            menu.addAction(tr("Das ist nicht {name}", name=person.name), lambda: self._not_this_person(person))
        else:
            menu.addAction(tr("Benennen …"), lambda: self._rename_person(person))
            menu.addAction(tr("Ignorieren"), lambda: self._ignore([person]))
        return menu

    def _not_this_person(self, person: Person) -> None:
        self.catalog.reject_faces(person.id, [person.face_path])
        self._load_library_tree()
        self.reload()
        self._people_changed()

    def _rename_shown_person(self) -> None:
        if self._view[:1] == ("faces",):
            self._rename_person(Person(0, "", 0, "", (0, 0, 0, 0), self._view[1]))
            return
        person = next((p for p in self.catalog.persons() + self.catalog.persons(IGNORED)
                       if ("person", p.id) == self._view), None)
        if person:
            self._rename_person(person)

    def _person_id(self, person) -> int:
        """Nummer der Person; aus unbekannten Gesichtern entsteht dabei eine."""
        return person.id or self.catalog.create_person(person.faces)

    def _merge(self, persons) -> None:
        persons = sorted(persons, key=lambda p: (not p.name, not p.id))  # benannte zuerst
        numbers = [n for n in map(self._person_id, persons) if n]
        if numbers:
            self.catalog.merge_persons(numbers[0], numbers[1:])
        self._show_persons()

    def _hide_persons(self, persons) -> None:
        for person in persons:
            self.catalog.hide_person(self._person_id(person))
        self._show_persons()

    def _unhide_persons(self) -> None:
        self.catalog.show_all_persons()
        self._show_persons()

    def _show_identical(self) -> None:
        """Bitgleiche Dateien suchen. Schon gelesene Dateien werden nicht erneut gelesen."""
        view, title = ("identical",), tr("Bitgleiche Dateien")
        if self._view != view:
            self._identical = []
            self._show_paths([], title, view)
            self._request += 1  # das leere Raster nicht als Ergebnis melden
            self.model.set_items([])
        self.grid.empty_text = tr("Dateien werden verglichen …")
        self._count.setText(self.grid.empty_text)
        stop = self._compare_stop = threading.Event()
        request = self._request

        def done(result):
            if result is None or request != self._request:
                return
            self._identical = result.groups
            numbers = {path: n for n, group in enumerate(result.groups, 1) for path in group}
            self._show_paths(list(numbers), tr("Bitgleiche Dateien: {n} Gruppen", n=len(result.groups)), view, numbers)
            if result.unreadable:
                self.statusBar().showMessage(
                    tr("{n} Dateien konnten nicht gelesen werden", n=result.unreadable), 10000)

        def failed(error):
            if request == self._request:
                self.grid.empty_text = tr("Der Vergleich ist fehlgeschlagen.")
                self.grid.viewport().update()
                self._count.setText(tr("Vergleich fehlgeschlagen: {error}", error=error))

        self.tasks.run(lambda: duplicates.find_identical(
            self.catalog, lambda n, total: self._compare_progress.emit(stop, n, total),
            stop.is_set), done, failed)

    def _show_compare_progress(self, search, number: int, total: int) -> None:
        if search is self._compare_stop and not search.is_set():
            self._count.setText(tr("Dateien werden verglichen: {number} von {total}", number=number, total=total))

    def _select_copies(self) -> None:
        shown = set(self.model.paths())
        groups = [g for g in ([p for p in group if p in shown] for group in self._identical)
                  if len(g) > 1]
        copies, kept = duplicates.removable(self.catalog, groups)
        count = self.grid.select_paths(copies)
        self.grid.setFocus()
        text = tr("{count} Kopien markiert", count=count)
        if kept:
            text += (tr(". {kept} weitere nicht, weil sie eigene Bewertungen, Farben, Schlagwörter, Sammlungen oder Bildtexte haben",
                        kept=kept))
        self.statusBar().showMessage(text, 10000)

    def _show_duplicates(self, view: tuple) -> None:
        self._compare_stop.set()
        self._count.setText(tr("Suche fast gleiche Bilder …"))
        stop = self._compare_stop = threading.Event()
        request = self._request

        def work():
            return duplicates.find_similar(
                self.catalog, lambda n, total: self._compare_progress.emit(stop, n, total), stop.is_set)

        def failed(error):
            if request == self._request:
                self._count.setText(tr("Vergleich fehlgeschlagen: {error}", error=error))

        def done(groups):
            if groups is None or request != self._request:
                return
            if groups and view == ("duplicates",):
                self._view = view
                self._leave_viewer()
                self.info_panel.show_paths([])
                self.review.set_groups(groups)
                self.pages.setCurrentWidget(self.review)
                self.review.setFocus()
                self._count.setText(tr("{n} Gruppen fast gleicher Bilder", n=len(groups)))
                return
            numbers = {path: n for n, group in enumerate(groups, 1) for path in group}
            self._show_paths(list(numbers), tr("Fast gleiche Bilder: {n} Gruppen", n=len(groups)), view, numbers)

        self.tasks.run(work, done, failed)

    def _discard_similar(self, losers: list[str], winners: list[str]) -> None:
        winners = duplicates.keepers(winners, losers)
        if not winners:
            QMessageBox.warning(self, tr("Papierkorb"), tr(
                "Nichts wurde in den Papierkorb gelegt: Die behaltene Datei ist nicht mehr da oder dieselbe "
                "wie eine, die weg soll. Die Bilder werden neu verglichen."))
            self.show_library(("duplicates",))
            return
        done = self._move_to_trash(losers)
        if not done:
            return
        self._guarded(lambda: self.catalog.inherit_notes(winners[0], done), tr("Angaben übernehmen"))
        if len(done) == len(losers):
            if len(winners) > 1:
                self._keep_similar(winners)
            self.review.remove_files(done)
        else:
            self.show_library(("duplicates",))
        self._count.setText(tr("{moved} in den Papierkorb gelegt, noch {n} Gruppen", moved=len(done),
                               n=len(self.review.groups)))

    def _keep_similar(self, paths: list[str]) -> None:
        self._guarded(lambda: self.catalog.keep_all(paths), tr("Alle behalten"))

    def _clip_model(self) -> ml.ClipModel | None:
        if self._clip is None and assets.available(self.model_dir, "clip"):
            self._clip = ml.ClipModel(self.model_dir)
        return self._clip

    def _search_content(self) -> None:
        if text := self._search.text().strip():
            self._remember_view()
            self._run_search(text)

    def _remember_view(self) -> None:
        if self._view[:1] not in (("search",), ("similar",)):
            self._before_search = self._view
            self._sort_before_search = self._sort.currentText(), self._descending.isChecked()

    def _search_cleared(self) -> None:
        self._search_run += 1  # auch eine Suche beenden, die noch läuft
        if self._view[:1] == ("search",):
            self._end_search()
        elif self.pages.currentWidget() is self._browser:
            self._update_count()

    def _end_search(self) -> None:
        """Zurück zu dem, was vor der Suche zu sehen war."""
        if self._before_search:
            self.show_library(self._before_search)
        else:
            self.open_folder(self._folder)
        order, descending = self._sort_before_search
        self._sort.setCurrentText(order)
        self._descending.setChecked(descending)

    def _run_search(self, text: str) -> None:
        """Felder wie „sterne:>3“ grenzen ein, die übrigen Wörter suchen nach Bildinhalten."""
        wanted = query.parse(text)
        if wanted.problems:
            QMessageBox.information(self, tr("Suche"), tr("Das verstehe ich nicht: {parts}", parts=", ".join(
                wanted.problems)) + "\n\n" + search_help())
            return
        clip = self._clip_model() if wanted.words else None
        if wanted.words and clip is None:
            self._offer_download(tr("Für die Suche nach Bildinhalten fehlen noch die KI-Modelle."))
            return
        self._count.setText(tr("Suche läuft …"))
        self._search_run += 1
        start = self._search_run, self._view, self._folder, self.pages.currentWidget()

        def current() -> bool:  # inzwischen nichts anderes geöffnet und das Feld nicht geleert
            return start == (self._search_run, self._view, self._folder, self.pages.currentWidget())

        def done(paths):
            if current():
                self._show_paths(paths, tr("Suche: {text}", text=text), ("search", text))

        def failed(error):
            if current():
                self._update_count()
                QMessageBox.warning(self, tr("Suche"), str(error))
        def work() -> list[str]:
            among = self.catalog.find(wanted) if wanted.conditions else None
            if not wanted.words:
                return among
            return self.catalog.search_vector(clip.embed_text(wanted.words), among=among)
        self.tasks.run(work, done, failed)

    def find_similar(self) -> None:
        if paths := self.targets():
            self._remember_view()
            self._show_similar(paths[0])

    def _show_similar(self, path: str) -> None:
        vector = self.catalog.clip_vector(path)
        if vector is None:
            if not assets.available(self.model_dir, "clip"):
                self._offer_download(tr("Für die Ähnlichkeitssuche fehlen noch die KI-Modelle."))
            else:
                QMessageBox.information(self, tr("Ähnliche Bilder"),
                                        tr("Der Inhalt dieses Bildes ist noch nicht ausgewertet. Klick rechts auf "
                                           "seinen Ordner in der Bibliothek und wähle „Mit KI auswerten“.")
                                        if self.catalog.library_paths("path=?", (path,)) else
                                        tr("Dieses Bild ist noch nicht in der Bibliothek erfasst."))
            return
        self._show_paths(self.catalog.search_vector(vector, 60),
                         tr("Ähnlich wie {name}", name=os.path.basename(path)), ("similar", path))

    def _offer_download(self, text: str) -> None:
        if QMessageBox.question(self, tr("Zusatzdaten"), tr("{text} Auswahl öffnen?", text=text)) == \
                QMessageBox.StandardButton.Yes:
            self.manage_downloads()

    def manage_downloads(self) -> None:
        dialog = DownloadDialog(self.model_dir, self.tasks, self)
        dialog.exec()
        if dialog.changed:
            self.start_index()

    def manage_remotes(self) -> None:
        RemotesDialog(self.tasks, self).exec()

    def edit_library(self) -> None:
        before = self.catalog.roots()
        dialog = LibraryDialog(self.catalog, self)
        dialog.add = lambda folder: self._add_to_library(folder, dialog)
        dialog.exec()
        if self.catalog.roots() != before:
            self._roots_changed()

    def _keep_apart(self) -> list[str]:
        """Ordner der App, die kein Archiv enthalten darf."""
        return [str(self.data_dir), str(self.catalog.path.parent)]

    def _archives_changed(self) -> None:
        """Seitenleiste, „Alle Medien“ und „Import“ nachführen: Es kann eine andere Inbox geben oder neue Prüfsummen."""
        self._load_library_tree()
        self._refresh_all()
        self._refresh_import()

    def _show_archive(self, root: str) -> None:
        if entry := archive_store.find(self.catalog, root):
            self.check_archive(entry.id)

    def make_archive(self, folder: str) -> None:
        """Einen Ordner als Archiv führen, nach Rückfrage nach seiner Ordnung."""
        from .archive_dialog import ask_order
        if (dialog := ask_order(self.catalog, self.settings, self.tasks, folder, self)) is not None:
            self._register_archive(folder, dialog.order(), dialog.sorting(), dialog.names(), self)

    def _register_archive(self, folder: str, order: tuple[str, str], sorting: tuple[str, str],
                          names: bool, parent: QWidget) -> None:
        from ..archive import registry
        title = tr("Als Archiv führen")

        def done(found) -> None:
            status, volume, inode = found
            if not status.ok:
                QMessageBox.warning(parent, title, tr("Nicht registriert. {problems}", problems=status.problems()))
                return
            entry = archive_store.register(self.catalog, status.root, volume, inode, *order)
            archive_store.set_sorting(self.catalog, entry.id, *sorting)
            archive_store.check_names(self.catalog, entry.id, names)
            self._archives_changed()
            self.statusBar().showMessage(tr("„{name}“ ist jetzt ein Archiv", name=os.path.basename(folder)), 5000)

        self.tasks.run(lambda: registry.identify(folder, self._keep_apart()), done,
                       lambda error: QMessageBox.warning(parent, title, str(error)))

    def configure_archive(self, entry: archive_store.Archive) -> None:
        from .archive_dialog import configure
        if configure(self.catalog, entry, self):
            self._archives_changed()

    def forget_archive(self, entry: archive_store.Archive) -> None:
        from .archive_dialog import ask_forget
        if ask_forget(entry.root, self):  # viele Läufe zu löschen dauert, deshalb im Hintergrund
            self.tasks.run(lambda: archive_store.forget(self.catalog, entry.id), lambda _: self._archives_changed(),
                           lambda error: QMessageBox.warning(self, tr("Archiv entfernen"), str(error)))

    def check_archive(self, archive_id: int | None = None) -> None:
        from .archive_dialog import ArchiveDialog
        ArchiveDialog(self.catalog, self.settings, self.tasks, self._keep_apart(), self, sort=self.sort_archive,
                      archive_id=archive_id).exec()
        self._archives_changed()  # registriert, eingestellt oder entfernt

    def cards(self) -> list[tuple[str, str]]:
        """(Name, Einhängepunkt) der verbundenen Speicherkarten."""
        return [(v.name, v.mount) for v in self._drives
                if v.kind == "external" and v.connected and ingest.is_card(v.mount)]

    def ingest(self) -> None:
        from .ingest_dialog import IngestDialog
        if self._wait_for_moves():
            return
        roots = self.catalog.roots()
        default = roots[0] if roots else str(Path.home() / "Pictures")
        dialog = IngestDialog(self.cards(), self.catalog, self.tasks, self.settings, default, self)
        dialog.exec()
        if any(organize.inside(os.path.dirname(target), roots) for _, target in dialog.imported):
            self.start_index()
        if self._view[:1] == ("import",):
            self._count_cards()

    def check_times(self) -> None:
        """Für die Auswahl, ohne Auswahl für alle angezeigten Dateien."""
        from .time_dialog import TimeDialog
        paths = self.targets()
        if not paths and self.pages.currentWidget() is self._browser:
            paths = self.grid.visible_paths()
        if not paths:
            return
        if self.pages.currentWidget() is self.viewer:
            self.viewer.stop()  # ein laufendes Video hält die Datei offen
        dialog = TimeDialog(paths, self.catalog, self.tasks, self.settings, self.model_dir, self)
        dialog.exec()
        if dialog.changed:
            self._load_library_tree()
            self.info_panel.refresh_details()
            self.reload()

    def sort_archive(self, archive_id: int | None = None) -> None:
        from .sort_dialog import SortDialog
        if self._wait_for_moves():
            return
        dialog = SortDialog(self.catalog, self.tasks, self._keep_apart(),
                            str(self.journal_dir), self.catalog.moved, self, archive_id=archive_id)
        dialog.exec()
        self._load_library_tree()  # Zahl bei der Inbox, oder eine andere Inbox
        if dialog.done_moves:
            self._after_move(dict(dialog.done_moves))
        else:
            self._refresh_all()
            self._refresh_import()

    def back_up(self) -> None:
        BackupDialog(self.catalog, self.settings, self.tasks, self).exec()

    def restore(self) -> None:
        start = self.settings.value("backup_folder", "")
        path, _ = QFileDialog.getOpenFileName(self, tr("Katalog zurückspielen"), start if os.path.isdir(start) else
                                              str(Path.home() / "Documents"),
                                              tr("Sicherung von {app} ({pattern})", pattern=backup.PATTERN))
        if path:
            self.restore_from(path)

    def take_over(self) -> None:
        """Katalog von DIP Revisor und Daten von Revisor übernehmen (Phase 7)."""
        from ..migration import dip
        from .takeover_dialog import TakeoverDialog
        old = QSettings(str(dip.data_folder() / "settings.ini"), QSettings.Format.IniFormat)  # nur lesen
        dialog = TakeoverDialog(self.catalog, self.tasks, self.settings, self,
                                dip_folder=str(old.value(catalog_folder.KEY, "") or ""))
        dialog.exec()
        if dialog.package:
            self.restore_from(str(dialog.package), tr("Katalog von DIP Revisor übernehmen"))
            dialog.cleanup()

    def restore_from(self, path: str, title: str = "") -> None:
        # Während des Ersetzens darf niemand sonst in den Katalog schreiben.
        if self._wait_for_moves():
            return
        if not self.workflows.can_discard():
            return
        if self.xmp_sync.busy:
            self.statusBar().showMessage(tr("Warte mit dem Zurückspielen, bis der XMP-Abgleich fertig ist."), 5000)
            return
        self._restoring = True
        self._index_stop.set()
        self._compare_stop.set()
        dialog = RestoreDialog(path, self.catalog, self.settings, self.tasks, self._index_tasks, self, title=title)
        dialog.exec()
        self._restoring = False
        if dialog.restored:
            self._catalog_replaced()
        self.start_index()

    def move_catalog(self) -> None:
        if self._wait_for_moves():
            return
        if self.xmp_sync.busy:
            self.statusBar().showMessage(tr("Warte mit dem Verschieben, bis der XMP-Abgleich fertig ist."), 5000)
            return
        self._restoring = True  # hält den Abgleich an, bis der Katalog am neuen Ort liegt
        self._index_stop.set()
        self._compare_stop.set()
        dialog = CatalogFolderDialog(self.catalog, self._index_tasks, self)
        dialog.exec()
        self._restoring = False
        if dialog.moved:
            self.settings.setValue(catalog_folder.KEY, str(dialog.moved))
            self.settings.sync()
            self.thumbs.move_to(dialog.moved / catalog_folder.THUMBS)
            self.statusBar().showMessage(tr("Katalog verschoben nach {folder}", folder=dialog.moved), 10000)
        self.start_index()

    def _catalog_replaced(self) -> None:
        """Alles neu zeigen: Nummern von Personen und Alben gelten nicht mehr, Einstellungen sind andere."""
        self._auto_xmp.setChecked(self.settings.value("auto_xmp", False, type=bool))
        self._index_at_start.setChecked(self.settings.value("index_at_start", True, type=bool))
        for step, action in self._index_steps.items():
            action.setChecked(self.settings.value(f"index_{step}", True, type=bool))
        appearance = self.settings.value("appearance", "system")
        theme.install(appearance)
        for action in self._modes.actions():
            action.setChecked(action.data() == appearance)
        self._size.setValue(int(self.settings.value("thumb_size", 180)))
        self.viewer.set_filmstrip_size(self.settings.value("filmstrip_size", FILMSTRIP_THUMB, type=int))
        self.viewer.set_volume(int(self.settings.value("volume", 100)),
                               self.settings.value("muted", False, type=bool))
        self.viewer.show_faces(self.settings.value("faces", True, type=bool))
        self._apply_view_style()
        self.turns.clear()
        self.turns.update(self.catalog.turns())
        self._identical = []
        self.workflows.reset()
        self._leave_viewer()
        self._load_library_tree()
        self._show_side(1)
        self.show_library(("all",))
        self.statusBar().showMessage(tr("Katalog zurückgespielt"), 10000)

    def start_index(self) -> None:
        if self._restoring:
            return
        if self._indexing:
            self._index_again = True
            if not self._index_job:  # eine gezielte Auswertung läuft erst zu Ende
                self._index_stop.set()
        elif self._index_jobs:
            self._index_again = True
            self._run_index(self._index_jobs.pop(0))
        elif self.catalog.roots():
            self._run_index()

    def analyze(self, title: str, paths: Callable[[], list[str]], steps: Collection[str]) -> None:
        """Nur diese Dateien der Bibliothek mit der KI auswerten, auch wenn das beim Abgleich ausgeschaltet ist.

        Ein laufender Abgleich macht dafür Platz und danach weiter. `paths` wird erst beim Auswerten gefragt.
        """
        steps = [step for step in steps if assets.available(self.model_dir, step)]
        if not steps:
            self._offer_download(tr("Zum Auswerten fehlen noch die KI-Modelle."))
            return
        if self._restoring:
            return
        self._index_jobs.append((title, paths, steps))
        if not self._indexing:
            self._run_index(self._index_jobs.pop(0))
        elif self._index_job:
            self.statusBar().showMessage(tr("Kommt danach dran: {title}", title=title), 5000)
        else:
            self._index_again = self._index_again or not self._index_halted  # angehalten bleibt angehalten
            self._index_stop.set()

    def _analyze_menu(self, menu: QMenu, view: tuple) -> None:
        if view[0] == "period":
            title = view[1] if "-" not in view[1] else f"{_MONTHS[int(view[1][5:]) - 1]} {view[1][:4]}"
            paths = lambda: self.catalog.in_period(view[1])  # noqa: E731
        else:
            title = os.path.basename(view[1]) or view[1]
            paths = lambda: self.catalog.in_folder(view[1])  # noqa: E731
        choices = menu.addMenu(tr("Mit KI auswerten"))
        choices.addAction(tr("Alles"), lambda: self.analyze(title, paths, tuple(_AI_STEPS)))
        choices.addSeparator()
        for step, text in _AI_STEPS.items():
            choices.addAction(text, lambda step=step: self.analyze(title, paths, (step,)))

    def _toggle_step(self, step: str, enabled: bool) -> None:
        self.settings.setValue(f"index_{step}", enabled)
        if self._indexing and not self._index_job and not self._index_halted:
            self.start_index()  # neu ansetzen, damit die Auswahl gleich gilt
        elif enabled:
            self.statusBar().showMessage(tr("Gilt ab dem nächsten Abgleich."), 5000)

    def _stop_index(self) -> None:
        """„Anhalten“ beendet alles, auch was noch wartet."""
        self._index_jobs.clear()
        self._index_again = False
        self._index_halted = True
        self._index_stop.set()

    def _run_index(self, job: tuple | None = None) -> None:
        self._indexing, self._index_job, self._index_halted = True, job, False
        self._new_files.hide()  # wird gerade eingelesen, danach neu gezählt
        self._index_stop.clear()
        self._tree_due, self._tree_run = 0.0, self._tree_run + 1
        self._progress.setMaximum(0)
        self._progress.show()
        self._stop_button.show()
        only, steps = job[1:] if job else (None, [s for s, action in self._index_steps.items() if action.isChecked()])
        clip = self._clip_model() if "clip" in steps else None
        self._index_tasks.run(
            lambda: indexer.run(self.catalog, self.model_dir, self._index_progress.emit,
                                self._index_stop.is_set, clip, thumbnail=self.thumbs.prepare,
                                steps=steps, only=only),
            lambda complete: self._index_finished(complete=complete), self._index_finished)

    def _show_index_progress(self, number: int, total: int, path: str, stage: str) -> None:
        if stage == indexer.THUMBNAILS:
            self._progress.setRange(0, total)
            self._progress.setValue(number)
            self._progress.setFormat(tr("Miniaturen: {number} von {total}", number=self.locale().toString(number),
                                        total=self.locale().toString(total)))
            return
        if not total:  # erst prüfen, was zu tun ist
            self._progress.setRange(0, 1)
            self._progress.setValue(0)
            self._progress.setFormat(tr("Prüfe Bibliothek …"))
            self._refresh_tree()
            return
        self._progress.setRange(0, total)
        self._progress.setValue(number)
        text = (tr("Auswerten: {number} von {total}", number=self.locale().toString(number),
                   total=self.locale().toString(total)) if self._index_job else
                tr("Einlesen: {number} von {total}", number=self.locale().toString(number),
                   total=self.locale().toString(total)))
        self._progress.setFormat(text)
        self._refresh_tree()
        # Neue Dateien stehen nach dem Prüfen schon im Katalog: zeigen, aber nicht unter der Hand wegziehen
        if (self._view == ("all",) and self.pages.currentWidget() is self._browser
                and self._loading != self._request  # sonst bräche das Nachführen das laufende Laden ab
                and time.monotonic() - self._last_refresh > self._refresh_pause
                and not self.grid.verticalScrollBar().value() and not self.grid.selected_paths()):
            self._last_refresh = time.monotonic()
            count = self.catalog.count_gallery()  # selten fragen, das Zählen dauert bei vielen Dateien
            if len(self.model.items) < count != self._refreshed_count:
                self._refreshed_count = count
                self._refresh_all()

    def _refresh_tree(self) -> None:
        """Dateien kommen beim Prüfen in den Katalog, Aufnahmedaten beim Einlesen: links laufend nachführen."""
        if time.monotonic() >= self._tree_due:
            self._tree_due = float("inf")  # erst wieder, wenn dieses Ergebnis da ist
            run = self._tree_run
            self.tasks.run(self._count_tree, lambda result: self._show_tree_counts(result, run),
                           lambda error: self._show_tree_counts(None, run))

    def _count_tree(self) -> tuple:
        """Im Hintergrund: Zahlen für Ordner und Zeitleiste und wie lange das Zählen dauerte."""
        start = time.monotonic()
        return self.catalog.folders(), self.catalog.months(), time.monotonic() - start

    def _show_tree_counts(self, result: tuple | None, run: int) -> None:
        if run != self._tree_run:  # inzwischen läuft ein neuer Abgleich, der selbst zählt
            return
        # Bei großen Katalogen seltener zählen, das bremst sonst das Einlesen
        self._tree_due = time.monotonic() + max(3, 20 * result[2] if result else 0)
        # Nach dem Abgleich ist der Baum schon neu, das Ergebnis wäre älter. Bei gedrückter Maustaste, etwa beim
        # Ziehen auf einen Ordner, nicht unter dem Zeiger umbauen
        if result and self._indexing and QGuiApplication.mouseButtons() == Qt.MouseButton.NoButton:
            self._update_folder_counts(*result[:2])

    def _index_finished(self, error: Exception | None = None, complete: bool = False) -> None:
        self._indexing = False
        job, self._index_job = self._index_job, None
        if job and not complete and not error and not self._index_halted:
            self._index_jobs.insert(0, job)  # nur Zurückspielen und Umzug unterbrechen: Danach geht es weiter
        self.thumbs.prune()
        self._progress.hide()
        self._stop_button.hide()
        if error:
            self.statusBar().showMessage(tr("Abgleich abgebrochen: {error}", error=error), 10000)
        elif job and complete:
            self.statusBar().showMessage(tr("Ausgewertet: {title}", title=job[0]), 10000)
        self._load_library_tree()
        self.model.refresh_info([i.path for i in self.model.items])
        self._refresh_all()
        self._refresh_import()
        self._count_new()
        self.info_panel.refresh_details()
        self._show_faces()
        if self.pages.currentWidget() is self.persons_view:
            self._show_persons()
        if self.pages.currentWidget() is self.tags_page:
            self._show_tags()
        if self.pages.currentWidget() is self.map:
            self.map.map.set_points(self.catalog.located(self._map_folder or ""), fit=False)
        if self._index_jobs and not self._restoring:
            self._run_index(self._index_jobs.pop(0))
        elif self._index_again:
            self._index_again = False
            self.start_index()
        elif self._clean_after_index:
            self._clean_after_index = False
            if complete and not job:
                self._confirm_clean_up()
            else:
                self.statusBar().showMessage(tr("Nicht bereinigt: Der Abgleich lief nicht ganz durch."), 10000)

    def clean_up(self) -> None:
        """Erst abgleichen, damit verschobene Dateien nicht als gelöscht gelten."""
        if self.catalog.roots():
            self._clean_after_index = True
            if not self._indexing or self._index_job:
                self.start_index()
        else:
            self._confirm_clean_up()

    def _confirm_clean_up(self) -> None:
        self.tasks.run(lambda: cleanup.mark(self.catalog), self._ask_clean_up,
                       lambda error: QMessageBox.warning(self, tr("Bereinigen"), str(error)))

    def _ask_clean_up(self, result: cleanup.Result) -> None:
        self._load_library_tree()
        skipped = ""
        if result.unreachable:
            skipped = (tr("\n\nNicht geprüft, weil nicht verbunden, nicht lesbar oder leer:\n")
                       + "\n".join(result.unreachable[:10]))
            if len(result.unreachable) > 10:
                skipped += tr("\nund {n} weitere", n=len(result.unreachable) - 10)
        number = len(result.missing)
        if not number:
            QMessageBox.information(self, tr("Bereinigen"), tr("Es gibt keine Einträge gelöschter Dateien.") + skipped)
            return
        noted = sum(map(bool, self.catalog.notes(result.missing).values()))
        box = QMessageBox(QMessageBox.Icon.Question, tr("Bereinigen"),
                          tr("{n:n} Dateien gibt es nicht mehr.", n=number), parent=self)
        details = tr("Ihre Einträge werden endgültig aus der Datenbank gelöscht, samt Gesichtern.")
        if noted:
            details += (tr("\n\n{noted:n} davon mit Bewertung, Farbe, Schlagwörtern oder Sammlungen. Diese Angaben "
                           "gehen verloren.",
                           noted=noted))
        details += (tr("\n\nOhne Bereinigung bleiben sie ausgeblendet und werden {grace_days} Tage nach dem "
                       "Verschwinden gelöscht.",
                       grace_days=cleanup.GRACE_DAYS))
        box.setInformativeText(details + skipped)
        remove = box.addButton(tr("Einträge löschen"), QMessageBox.ButtonRole.DestructiveRole)
        box.setDefaultButton(box.addButton(tr("Abbrechen"), QMessageBox.ButtonRole.RejectRole))
        box.exec()
        if box.clickedButton() is remove:
            removed = self.catalog.forget(result.missing)
            self._load_library_tree()
            self.statusBar().showMessage(tr("{n:n} Einträge gelöscht", n=removed), 10000)

    def _library_menu(self, position) -> None:
        item = self._library.itemAt(position)
        view = tuple(item.data(0, Qt.ItemDataRole.UserRole)) if item else ()
        if view[:1] == ("import",):
            view = ("folder", view[1])  # dieselben Befehle wie für einen Ordner
        menu = QMenu(self)
        menu.addAction(tr("Neue Sammlung …"), lambda: self._new_album([]))
        if view and view[0] == "album":
            album_id = view[1]
            menu.addAction(tr("Neue Sammlung darin …"), lambda: self._new_album([], album_id))
            menu.addAction(tr("Umbenennen …"), lambda: self._rename_album(album_id))
            self._move_menu(menu.addMenu(tr("Verschieben nach")), album_id)
            menu.addSeparator()
            menu.addAction(tr("Workflow für diese Sammlung …"),
                           lambda: self.open_workflows(self.catalog.album_paths(album_id)))
            menu.addAction(tr("Dateien organisieren …"), lambda: self.organize(self.catalog.album_paths(album_id)))
            menu.addAction(tr("Sammlung exportieren …"), lambda: self.export_albums(album_id))
            menu.addAction(tr("Sammlung drucken …"), lambda: self._print_album(album_id))
            menu.addAction(tr("Sammlung löschen (Bilder bleiben)"), lambda: self._delete_album(album_id))
        if view and view[0] in ("folder", "archive"):
            self._archive_menu(menu, view[1])
        if view and view[0] in ("folder", "archive", "period"):
            self._analyze_menu(menu, view)
        if view and view[0] == "above":
            menu.addSeparator()
            menu.addAction(tr("Zur Bibliothek hinzufügen"), lambda: self._include_folder(view[1]))
        if view and view[0] in ("folders", "drive", "above", "folder"):
            menu.addAction(tr("Bibliotheksordner verwalten …"), self.edit_library)
        if view == ("unlocated",):
            menu.addAction(tr("Auf der Karte verorten …"), lambda: self.start_placing())
        if view and view[0] == "folder":
            menu.addSeparator()
            menu.addAction(tr("Workflow für diesen Ordner …"),
                           lambda: self.open_workflows(self.catalog.in_folder(view[1])))
            menu.addAction(tr("Dateien organisieren …"),
                           lambda: self.organize(self.catalog.in_folder(view[1]), view[1]))
            menu.addSeparator()
            menu.addAction(tr("Auf der Karte zeigen"), lambda: self.show_library(("map", view[1])))
            menu.addAction(tr("Im Finder zeigen") if sys.platform == "darwin" else
                           _REVEAL, lambda: self._reveal(view[1]))
        if view and view[0] in ("cleanup", "duplicates") and self.catalog.kept_pairs():
            menu.addAction(tr("Behaltene Gruppen wieder vorschlagen"), lambda: (
                self.catalog.forget_kept_pairs(), self.show_library(("duplicates",))))
        menu.exec(self._library.viewport().mapToGlobal(position))

    def _archive_menu(self, menu: QMenu, folder: str) -> None:
        """Befehle für ein Archiv, seine Inbox oder einen Ordner, der eines werden kann."""
        menu.addSeparator()
        entry = archive_store.find(self.catalog, folder)
        if entry is None:
            menu.addAction(tr("Als Archiv führen …"), lambda: self.make_archive(folder))
        elif folder == entry.root:
            menu.addAction(tr("Archiv prüfen …"), lambda: self.check_archive(entry.id))
            menu.addAction(tr("Ins Archiv einsortieren …"), lambda: self.sort_archive(entry.id))
            menu.addAction(tr("Archiv einstellen …"), lambda: self.configure_archive(entry))
            menu.addAction(tr("Nicht mehr als Archiv führen …"), lambda: self.forget_archive(entry))
            if not self.catalog.in_library(folder):
                menu.addSeparator()
                menu.addAction(tr("Zur Bibliothek hinzufügen"), lambda: self._include_folder(folder))
        elif os.path.relpath(folder, entry.root) == os.path.join(
                *archive_store.sorting(self.catalog, entry.id)[0].split("/")):
            menu.addAction(tr("Ins Archiv einsortieren …"), lambda: self.sort_archive(entry.id))
        menu.addSeparator()

    def open_workflows(self, selected: list[str]) -> None:
        """Workflows für diese Dateien, etwa aus dem Menü eines Ordners oder einer Sammlung."""
        if self.workflows.running:
            self.statusBar().showMessage(tr("Warte, bis der laufende Workflow fertig ist."), 5000)
            return
        if self._wait_for_moves():
            return
        fresh = self.pages.currentWidget() is not self.workflows
        if fresh:
            self._leave_viewer()
            self._view = ("workflows",)
            self._show_side(2)
            self.pages.setCurrentWidget(self.workflows)
        self.workflows.activate(selected, fresh)
        self._count.setText(tr("Workflows"))

    def _new_album(self, paths: list[str], parent: int | None = None) -> None:
        name, ok = QInputDialog.getText(self, tr("Neue Sammlung"), tr("Name:"))
        if ok and name.strip():
            self._add_to_album(self.catalog.create_album(name.strip(), parent), paths)

    def _rename_album(self, album_id: int) -> None:
        album = next(a for a in self.catalog.album_tree() if a.id == album_id)
        name, ok = QInputDialog.getText(self, tr("Sammlung umbenennen"), tr("Name:"), text=album.name)
        if not ok or not name.strip() or name.strip() == album.name:
            return
        if not self.catalog.rename_album(album_id, name.strip()):
            QMessageBox.information(self, tr("Sammlung umbenennen"),
                                    tr("Hier gibt es schon eine Sammlung „{name}“.", name=name.strip()))
            return
        self._albums_changed(self.catalog.album_paths(album_id))
        if self._view[:2] == ("album", album_id):
            self.show_library(self._view)

    def _move_menu(self, menu: QMenu, album_id: int) -> None:
        """Ziele zum Verschieben: ganz oben oder jede Sammlung außer ihr selbst und den darin liegenden."""
        tree = self.catalog.album_tree()
        inside, skip = {album_id}, None
        for album in tree:  # übergeordnete stehen vorn, so reicht ein Durchgang
            if album.parent in inside:
                inside.add(album.id)
            if album.id == album_id:
                skip = album.parent
        top = menu.addAction(tr("Oberste Ebene"), lambda: self._move_album(album_id, None))
        top.setEnabled(skip is not None)
        menu.addSeparator()
        for album in tree:
            if album.id not in inside:
                target = menu.addAction(album.path, lambda a=album.id: self._move_album(album_id, a))
                target.setEnabled(album.id != skip)

    def _move_album(self, album_id: int, parent: int | None) -> None:
        if not self.catalog.move_album(album_id, parent):
            name = next(a.name for a in self.catalog.album_tree() if a.id == album_id)
            QMessageBox.information(self, tr("Verschieben nach"),
                                    tr("Dort gibt es schon eine Sammlung „{name}“.", name=name))
            return
        self._albums_changed(self.catalog.album_paths(album_id))
        if self._view[:1] == ("album",):
            self.show_library(self._view)

    def _add_to_album(self, album_id: int, paths: list[str]) -> None:
        if self._guarded(lambda: self.catalog.add_to_album(album_id, paths), tr("Sammlung")):
            self._albums_changed(paths)

    def _delete_album(self, album_id: int) -> None:
        tree = self.catalog.album_tree()
        album = next(a for a in tree if a.id == album_id)
        inside = [a for a in tree if a.path.startswith(album.path + " › ")]
        if inside and QMessageBox.question(
                self, tr("Sammlung löschen"),
                tr("„{name}“ enthält {n:n} weitere Sammlungen. Sie werden mit gelöscht, die Bilder bleiben.",
                   name=album.name, n=len(inside))) != QMessageBox.StandardButton.Yes:
            return
        paths = self.catalog.album_paths(album_id)
        self.catalog.delete_album(album_id)
        self._albums_changed(paths)
        if self._view[:2] == ("album", album_id):
            self.show_library(self._view)

    def _albums_changed(self, paths: list[str]) -> None:
        self._load_library_tree()
        self.model.refresh_info(paths)
        self._update_empty_text()
        self._update_count()

    # --- Betrachter --------------------------------------------------------

    def open_viewer(self, path: str) -> None:
        self.pages.setCurrentWidget(self.viewer)
        paths = self.grid.visible_paths()
        self.viewer.open(paths if path in paths else [path], path)
        self.viewer.setFocus()

    def open_compare(self, slider: bool = False) -> None:
        paths = [p for p in self.grid.selected_paths() if self._is_image(p)]
        if self.pages.currentWidget() is not self._browser:
            return
        if slider and len(paths) != 2:
            self.statusBar().showMessage(tr("Für den Schieberegler genau 2 Bilder auswählen"), 5000)
            return
        if not 2 <= len(paths) <= 4:
            self.statusBar().showMessage(tr("Zum Vergleichen 2 bis 4 Bilder auswählen"), 5000)
            return
        self.pages.setCurrentWidget(self.compare)
        self.compare.open(paths, slider)
        self.compare.setFocus()

    @staticmethod
    def _is_image(path: str) -> bool:
        return formats.kind(path) != "video"

    def _leave_viewer(self) -> None:
        if self.pages.currentWidget() in (self.viewer, self.compare):
            self.viewer.stop()
            if self.isFullScreen():
                self.toggle_fullscreen()

    def close_viewer(self) -> None:
        if self.pages.currentWidget() is self.viewer and self.viewer.path:
            self._select_after = [self.viewer.path]
        self._leave_viewer()
        self.pages.setCurrentWidget(self._browser)
        self.grid.clearSelection() if self._select_after else None
        self._restore_selection()
        self._selection_changed()
        self.grid.setFocus()
        if self._stale:
            self._stale = False
            self.reload()

    def _toggle_slideshow(self) -> None:
        if self.pages.currentWidget() is self._browser:
            paths = self.grid.selected_paths() or self.grid.visible_paths()
            if not paths:
                return
            self.open_viewer(paths[0])
        if self.pages.currentWidget() is self.viewer:
            self.viewer.toggle_slideshow()

    def toggle_fullscreen(self) -> None:
        if self._docks_before_fullscreen is None:
            if self.pages.currentWidget() is self._browser:
                paths = self.grid.selected_paths()
                if not paths:
                    return
                self.open_viewer(paths[0])
            self._docks_before_fullscreen = [d for d in self._docks if d.isVisible()]
            for dock in self._docks:
                dock.hide()
            self.statusBar().hide()
            self.menuBar().hide()
            self.viewer.set_chrome_visible(False)
            self.showFullScreen()
        else:
            for dock in self._docks_before_fullscreen:
                dock.show()
            self._docks_before_fullscreen = None
            self.statusBar().show()
            self.menuBar().show()
            self.viewer.set_chrome_visible(True)
            self.showNormal()

    # --- Aktionen auf Dateien ----------------------------------------------

    def targets(self) -> list[str]:
        """Dateien, auf die eine Aktion wirkt."""
        page = self.pages.currentWidget()
        if page is self.viewer:
            return [self.viewer.path] if self.viewer.path else []
        if page is self.map:  # beim Verorten: was im Filmstreifen ausgewählt ist
            return self.map.strip.selected_paths() if self.map.placing() else []
        return self.grid.selected_paths() if page is self._browser else []

    def _changed(self, paths: list[str]) -> None:
        self.model.refresh_info(paths)
        self.info_panel.show_paths(self.targets())

    def _guarded(self, action, title: str) -> bool:
        try:
            action()
            return True
        except OSError as error:
            QMessageBox.warning(self, title, str(error))
            return False

    def edit_iptc_templates(self) -> None:
        paths = self.targets()
        dialog = TemplateDialog(self.settings, bool(paths), self)
        if not dialog.exec():
            return
        values = dialog.values()

        def failed(error):
            QMessageBox.warning(self, tr("IPTC-Vorlagen"), str(error))

        def preview(changes):
            if not changes:
                self.statusBar().showMessage(tr("Die Vorlage würde keine Angaben ändern."), 5000)
                return
            if PreviewDialog(changes, self).exec():
                self.tasks.run(lambda: self.catalog.apply_iptc_template(changes), lambda _: applied(changes), failed)

        def applied(changes):
            fields_by_path = {}
            for change in changes:
                fields_by_path.setdefault(change.path, []).append(change.field)
            self._changed(list(fields_by_path))
            self.statusBar().showMessage(tr("IPTC-Vorlage angewendet"), 5000)
            self._texts_written(fields_by_path)

        self.statusBar().showMessage(tr("IPTC-Vorschau wird vorbereitet …"), 5000)
        self.tasks.run(lambda: iptc_templates.plan(self.catalog, paths, values), preview, failed)

    def _texts_written(self, fields_by_path: dict) -> None:
        """Geänderte Bildtexte in die XMP-Dateien, gebündelt nach denselben Feldern."""
        paths_by_fields = {}
        for path, fields in fields_by_path.items():
            paths_by_fields.setdefault(tuple(fields), []).append(path)
        for fields, affected in paths_by_fields.items():
            self._write_xmp(affected, fields)

    def _write_xmp(self, paths, field):
        if self._auto_xmp.isChecked():
            self.xmp_sync.start(paths, field=field)

    def set_rating(self, rating: int) -> None:
        if paths := self.targets():
            if self._guarded(lambda: self.catalog.set_rating(paths, rating), tr("Bewertung")):
                self._write_xmp(paths, "imageRating")
            self._changed(paths)

    def turn(self, step: str) -> None:
        """Drehen oder spiegeln, nur im Katalog. Export und Druck übernehmen es, das Original bleibt."""
        paths = [p for p in self.targets() if formats.kind(p) != "video"]
        if not paths:
            return
        result: dict[str, int] = {}
        if not self._guarded(lambda: result.update(self.catalog.turn(paths, step)), tr("Drehen")):
            return
        for path, value in result.items():
            if value:
                self.turns[path] = value
            else:
                self.turns.pop(path, None)
            self.thumbs.invalidate(path)
        self.grid.viewport().update()
        if self.pages.currentWidget() is self.viewer and self.viewer.path in result:
            self.viewer.refresh()
        self._changed(paths)

    def _turn_of(self, path: str) -> int:
        return self.turns.get(path, 0)

    def set_label(self, label: int) -> None:
        if paths := self.targets():
            if self._guarded(lambda: self.catalog.set_label(paths, label), tr("Farbe")):
                self._write_xmp(paths, "label")
            self._changed(paths)

    def _add_tags(self, tags: list[str]) -> None:
        if paths := self.targets():
            if self._guarded(lambda: self.catalog.add_tags(paths, tags), tr("Schlagwörter")):
                self._write_xmp(paths, "keywords")
            self._changed(paths)

    def _set_text(self, key: str, value: str) -> None:
        """Bildtext für die Auswahl setzen. Stand bei mehreren vorher Verschiedenes, erst fragen."""
        if not (paths := self.targets()):
            return
        known = self.catalog.texts(paths)
        before = {known.get(p, {}).get(key, "") for p in paths}
        different = [p for p in paths if known.get(p, {}).get(key, "") not in ("", value)]
        name = tr(metadata.TEXTS[key])
        if len(before) > 1 and different:
            examples = list(dict.fromkeys(known[p][key] for p in different))
            answer = QMessageBox.question(
                self, tr("Bildtexte"),
                tr("Bei {n} von {total} Dateien steht unter „{field}“ schon etwas anderes, etwa „{example}“. "
                   "Für alle ersetzen?", n=len(different), total=len(paths), field=name, example=iptc.text_example(key, examples[0])))
            if answer != QMessageBox.StandardButton.Yes:
                self.info_panel.refresh_details()
                return
        if self._guarded(lambda: self.catalog.set_text(paths, key, value), name):
            self._write_xmp(paths, key)
        self._changed(paths)

    def _remove_tag(self, tag: str) -> None:
        if paths := self.targets():
            self.catalog.remove_tag(paths, tag)
            self._write_xmp(paths, "keywords")
            self._changed(paths)
            if self._view[:1] == ("tag",) and self._view[1].casefold() == tag.casefold():
                self.reload()  # die Fotos gehören nicht mehr in diese Ansicht

    def _settle_suggestion(self, key: str, accept: bool, paths: list[str] | None = None) -> None:
        """Einen Vorschlag übernehmen oder verwerfen, ohne Angabe für die ausgewählten Dateien."""
        if not (paths := paths or self.targets()):
            return
        settle = self.catalog.accept_suggestion if accept else self.catalog.reject_suggestion
        number = settle(paths, key)
        if accept and number:
            self._write_xmp(paths, "keywords")
        self._changed(paths)
        self._load_library_tree()
        name = keywords.label(key)
        self.statusBar().showMessage(tr("„{name}“ bei {n:n} Dateien übernommen", name=name, n=number) if accept else
                                     tr("„{name}“ bei {n:n} Dateien verworfen", name=name, n=number), 5000)
        if self._view == ("suggestion", key):
            self.reload()  # die erledigten Dateien gehören nicht mehr in diese Ansicht

    def _settle_shown(self, accept: bool) -> None:
        """Knöpfe über dem Raster: für die Auswahl, sonst für alle angezeigten Dateien."""
        key = self._view[1]
        paths = self.grid.selected_paths()
        if not paths:
            paths = [self.proxy.index(row, 0).data(ITEM_ROLE).path for row in range(self.proxy.rowCount())]
            text = tr("„{name}“ bei allen {n:n} angezeigten Dateien übernehmen?", name=keywords.label(key),
                      n=len(paths)) if accept else \
                tr("„{name}“ bei allen {n:n} angezeigten Dateien verwerfen?", name=keywords.label(key), n=len(paths))
            if len(paths) > 1 and QMessageBox.question(self, tr("Vorschlag"), text) != QMessageBox.StandardButton.Yes:
                return
        if paths:
            self._settle_suggestion(key, accept, paths)

    def export(self) -> None:
        """Für die Auswahl, in einer Sammlung ohne Auswahl für die ganze Sammlung."""
        if paths := self.targets():
            ExportDialog(self.tasks, self.settings, self, paths, model_dir=self.model_dir,
                         notes=self._export_notes, location=self._export_location, turn=self._turn_of).exec()
        elif self._view[:1] == ("album",) and self.pages.currentWidget() is self._browser:
            self.export_albums(self._view[1])

    def export_albums(self, album_id: int | None = None) -> None:
        """Fenster mit allen Alben, angehakt ist das übergebene oder das gerade geöffnete."""
        if not self.catalog.albums():
            QMessageBox.information(self, tr("Sammlungen exportieren"), tr("Es gibt noch keine Sammlung."))
            return
        if album_id is None and self._view[:1] == ("album",):
            album_id = self._view[1]
        ExportDialog(self.tasks, self.settings, self, catalog=self.catalog,
                     chosen=(album_id,) if album_id else (), model_dir=self.model_dir,
                     notes=self._export_notes, location=self._export_location, turn=self._turn_of).exec()

    def _export_notes(self, path: str) -> tuple[dict[str, str], list[str]]:
        """Bildtexte und Schlagwörter für eine exportierte Datei; läuft im Hintergrund.

        Was der Katalog (noch) nicht kennt, kommt aus der Datei, etwa vor dem ersten Abgleich.
        """
        info = self.catalog.info([path]).get(path)
        texts = {**metadata.read(path).texts, **self.catalog.texts([path]).get(path, {})}
        return texts, list(info.tags) if info else []

    def _export_location(self, path: str) -> tuple[float, float] | None:
        """Von Hand gesetzter Ort für eine exportierte Datei; GPS aus der Kamera steht schon in der Datei."""
        return self.catalog.location(path) if self.catalog.placed([path]) else None

    def print_files(self) -> None:
        """Für die Auswahl, in einer Sammlung ohne Auswahl für die ganze Sammlung."""
        if paths := self.targets():
            self._open_print(paths)
        elif self._view[:1] == ("album",) and self.pages.currentWidget() is self._browser:
            self._print_album(self._view[1])

    def _print_album(self, album_id: int) -> None:
        name = next(name for number, name, _ in self.catalog.albums() if number == album_id)
        if paths := self.catalog.album_paths(album_id):
            self._open_print(paths, name)
        else:
            QMessageBox.information(self, tr("Drucken"), tr("Die Sammlung ist leer."))

    def _open_print(self, paths: list[str], name: str = "") -> None:
        """Druckansicht statt der Bibliothek zeigen; Schließen kehrt zurück, wo du warst."""
        if self._printing is not None:
            self._printing.reject()
            if self._printing is not None:  # druckt gerade noch
                return
        page = self.pages.currentWidget()
        view = PrintView(paths, self.tasks, self.settings, self, name, dict(self.turns))
        self._printing = view
        self.pages.addWidget(view)
        view.closed.connect(lambda report: self._close_print(view, page, report))
        self.pages.setCurrentWidget(view)
        view.setFocus()

    def _left_print(self) -> None:
        """Über die Seitenleiste woandershin gewechselt: Die Druckansicht schließt, außer sie druckt gerade."""
        view = self._printing
        if view is not None and self.pages.currentWidget() is not view and not view._running:
            view.reject()

    def _close_print(self, view, page, report: str) -> None:
        self._printing = None
        if self.pages.currentWidget() is view:
            self.pages.setCurrentWidget(page)
        self.pages.removeWidget(view)
        view.deleteLater()
        if report:
            self.statusBar().showMessage(report, 10000)

    def rename(self) -> None:
        if self.pages.currentWidget() is self.persons_view:
            if len(selected := self.persons_page.selected()) == 1:
                self._rename_person(selected[0])
            return
        paths = self.targets()
        if not paths:
            return
        if len(paths) == 1 and self.pages.currentWidget() is self._browser:
            self.grid.start_rename()
            return
        dialog = RenameDialog(paths, self.tasks, self.settings, self)
        if dialog.exec() != RenameDialog.DialogCode.Accepted:
            return
        if self._guarded(lambda: batch.rename(dialog.plan, self.catalog.moved), tr("Umbenennen")):
            self._after_move(dict(dialog.plan))

    def _rename_one(self, path: str, stem: str) -> None:
        view = self._view, self._folder
        self._renaming += 1

        def done(target):
            self._renaming -= 1
            if target == path or view != (self._view, self._folder) or self.pages.currentWidget() is not self._browser:
                return
            selected = self._select_after or self.grid.selected_paths()
            self.reload()
            self._select_after = [target if old == path else old for old in selected]

        def failed(error):
            self._renaming -= 1
            QMessageBox.warning(self, tr("Umbenennen"), str(error))

        self.tasks.run(lambda: batch.rename_one(path, stem, self.catalog.moved), done, failed)

    def write_dates(self) -> None:
        """Für die Auswahl, ohne Auswahl für alle angezeigten Dateien."""
        paths = self.targets()
        if not paths and self.pages.currentWidget() is self._browser:
            paths = self.grid.visible_paths()
        if not paths:
            return
        if self.pages.currentWidget() is self.viewer:
            self.viewer.stop()  # ein laufendes Video hält die Datei offen
        dialog = DateDialog(paths, self.catalog, self.tasks, self)
        dialog.exec()
        if dialog.written:
            self._load_library_tree()
            self.info_panel.refresh_details()
            self.reload()

    def _after_move(self, plan: dict[str, str]) -> None:
        if self.pages.currentWidget() is self.viewer:
            for old, new in plan.items():
                self.viewer.replace_path(old, new)
            self.close_viewer()
        self.reload()
        self._select_after = list(plan.values())  # wird nach dem Laden gesetzt

    def transfer(self, move: bool) -> None:
        paths = self.targets()
        if not paths:
            return
        title = tr("Verschieben nach") if move else tr("Kopieren nach")
        start = self.settings.value("transfer_folder", self._folder or "")
        folder = QFileDialog.getExistingDirectory(self, title, start)
        if not folder:
            return
        self.settings.setValue("transfer_folder", folder)

        def done(results):
            self.statusBar().showMessage(
                tr("{n} Dateien verschoben", n=len(results)) if move else
                tr("{n} Dateien kopiert", n=len(results)), 5000)
            if move and self.pages.currentWidget() is self.viewer:
                self.viewer.remove_current()
            self.reload()

        def failed(error):
            QMessageBox.warning(self, title, str(error))
            self.reload()

        self.tasks.run(lambda: batch.transfer(paths, Path(folder), move, self.catalog.moved, self.journal_dir),
                       done, failed)

    def _library_folder_at(self, index: QModelIndex) -> str:
        view = index.data(Qt.ItemDataRole.UserRole)
        return view[1] if view and view[0] in ("folder", "import") else ""

    def _droppable(self, paths: list[str], folder: str) -> list[str]:
        return [] if self.workflows.running or self._sorting_in else organize.to_drop(paths, folder, self.catalog.roots())

    def move_to_folder(self, paths: list[str], folder: str) -> None:
        """Auf einen Ordner gezogene Fotos und Videos dorthin verschieben, nach Rückfrage."""
        name = os.path.basename(folder.rstrip("/")) or folder
        title = tr("Verschieben")
        box = QMessageBox(QMessageBox.Icon.Question, title,
                          tr("{n} Dateien nach „{folder}“ verschieben?", n=len(paths), folder=name),
                          QMessageBox.StandardButton.Cancel, self)
        box.setInformativeText(tr("Sterne, Schlagwörter, Sammlungen, XMP- und ART-Dateien und Sprachnotizen ziehen mit. "
                                  "Ein belegter Name bekommt eine Nummer, überschrieben wird nichts."))
        move = box.addButton(tr("Verschieben"), QMessageBox.ButtonRole.AcceptRole)
        box.setDefaultButton(move)
        box.exec()
        if box.clickedButton() is not move:
            return
        if self.pages.currentWidget() is self.viewer:
            self.viewer.stop()  # ein laufendes Video hält die Datei offen

        def done(results):
            self.statusBar().showMessage(tr("{n} Dateien verschoben", n=len(results)), 5000)
            self._load_library_tree()
            self.reload()

        def failed(error):
            QMessageBox.warning(self, title, str(error))
            self._load_library_tree()
            self.reload()

        self.tasks.run(lambda: batch.transfer(paths, Path(folder), True, self.catalog.moved, self.journal_dir),
                       done, failed)

    def _recover_moves(self) -> None:
        """Nach einem Absturz mitten im Verschieben: angekommene Schritte nachtragen, Unklares melden."""
        try:
            unclear = safe_moves.recover(self.journal_dir, self.catalog.moved)
        except Exception as error:  # ein kaputtes Journal darf den Start nicht verhindern
            log.warning("Journale nicht geprüft: %s", error)
            return
        if unclear:
            QTimer.singleShot(0, lambda: QMessageBox.warning(
                self, tr("Verschieben"),
                tr("Beim letzten Verschieben wurde die App unterbrochen. Bei {n} Dateien ist nicht eindeutig, wo sie "
                   "jetzt liegen. Sieh bitte am alten und am neuen Ort nach:", n=len(unclear)) + "\n\n"
                + "\n".join(unclear[:10])))

    def undo_move(self) -> None:
        """Das jüngste Verschieben zurücknehmen, nach Rückfrage. Was sich seitdem geändert hat, bleibt liegen."""
        if self._wait_for_moves():
            return
        title = tr("Verschieben zurücknehmen")
        journal = safe_moves.latest_undoable(self.journal_dir)
        if journal is None:
            self.statusBar().showMessage(tr("Es gibt nichts zurückzunehmen."), 5000)
            return
        plan = safe_moves.undo_plan(journal)
        files = [b for b in plan if b.op == "move"]  # Begleitdateien gehen mit, gefragt wird nach Fotos und Videos
        ready = [b for b in files if not b.problem]
        box = QMessageBox(QMessageBox.Icon.Question, title,
                          tr("{n} Dateien an ihren alten Ort zurückbringen?", n=len(ready)),
                          QMessageBox.StandardButton.Cancel, self)
        when = datetime.fromtimestamp(journal.stat().st_mtime)
        info = tr("Verschoben: {when}. Leere Ordner, die dabei entstanden sind, werden entfernt.",
                  when=i18n.when(when, seconds=False))
        if blocked := [b for b in files if b.problem]:
            info += "\n\n" + tr("{n} Dateien bleiben, wo sie sind:", n=len(blocked)) + "\n" + "\n".join(
                f"{os.path.basename(b.path)}: {b.problem}" for b in blocked[:10])
        box.setInformativeText(info)
        undo = box.addButton(tr("Zurücknehmen"), QMessageBox.ButtonRole.AcceptRole)
        undo.setEnabled(bool(ready))
        box.setDefaultButton(undo if ready else box.button(QMessageBox.StandardButton.Cancel))
        box.exec()
        if box.clickedButton() is not undo:
            return
        if self.pages.currentWidget() is self.viewer:
            self.viewer.stop()  # ein laufendes Video hält die Datei offen

        def done(result):
            restored, skipped = result
            self.statusBar().showMessage(tr("{n} Dateien zurückgebracht", n=len(restored)), 5000)
            self._load_library_tree()
            self._after_move({new: old for new, old in restored})
            files_left = [(p, why) for p, why in skipped if not os.path.isdir(p)]
            if files_left:
                QMessageBox.warning(self, title, tr("{n} Dateien wurden nicht zurückgebracht:", n=len(files_left))
                                    + "\n\n" + "\n".join(f"{os.path.basename(p)}: {why}" for p, why in files_left[:10]))

        def failed(error):
            QMessageBox.warning(self, title, str(error))
            self.reload()

        self.tasks.run(lambda: safe_moves.undo(journal, self.catalog.moved), done, failed)

    def organize(self, paths: list[str] | None = None, root: str = "") -> None:
        """Nach einem Ordnermuster verschieben: die Auswahl, ohne Auswahl alle angezeigten Dateien.

        Aus dem Menü eines Ordners oder einer Sammlung kommen deren Dateien mit, bei einem Ordner auch er als Ziel.
        """
        if self._wait_for_moves():
            return
        if paths is None:
            paths = self.targets()
            if not paths and self.pages.currentWidget() is self._browser:
                paths = self.grid.visible_paths()
        if not paths:
            self.statusBar().showMessage(tr("Hier gibt es keine Fotos oder Videos."), 5000)
            return
        dialog = OrganizeDialog(paths, self.catalog.roots(), self.tasks, self.settings, self, root,
                                corrected=self.catalog.corrected, catalog=self.catalog)
        if not dialog.exec() or not dialog.moves:
            return
        if self.pages.currentWidget() is self.viewer:
            self.viewer.stop()  # ein laufendes Video hält die Datei offen
        title = tr("Dateien organisieren")
        self.statusBar().showMessage(tr("{n} Dateien werden verschoben …", n=len(dialog.moves)))

        def done(result):
            moved, errors = result
            self.statusBar().showMessage(tr("{n} Dateien verschoben", n=len(moved)), 5000)
            self._load_library_tree()
            self._after_move(dict(moved))
            if errors:
                QMessageBox.warning(self, title, tr("{n} Dateien wurden nicht verschoben:", n=len(errors)) + "\n\n"
                                    + "\n".join(f"{os.path.basename(p)}: {e}" for p, e in errors[:10]))

        def failed(error):
            QMessageBox.warning(self, title, str(error))
            self.reload()

        self.tasks.run(lambda: organize.run(dialog.moves, self.catalog.moved, self.journal_dir), done, failed)

    def trash(self) -> None:
        if self.pages.currentWidget() is self.review:
            self.review.discard()
            return
        paths = self.targets()
        if not paths:
            return
        if len(paths) > 1 and QMessageBox.question(
                self, tr("Papierkorb"), tr("{n} Dateien in den Papierkorb legen?", n=len(paths))) != \
                QMessageBox.StandardButton.Yes:
            return
        if self._move_to_trash(paths) and self.pages.currentWidget() is self.viewer:
            self.viewer.remove_current()
        self.reload()

    def _move_to_trash(self, paths: list[str]) -> list[str]:
        """Liefert die Dateien, die im Papierkorb gelandet sind."""
        done = []
        failed = []
        for path in paths:
            (done if _to_trash(path) else failed).append(path)
        for companion in sidecars.orphaned(done):  # die sonst allein übrig blieben
            QFile.moveToTrash(companion)
        if done:
            self._guarded(lambda: self.catalog.set_missing(done), tr("Papierkorb"))
            self._load_library_tree()
        if failed:
            QMessageBox.warning(self, tr("Papierkorb"), tr("Nicht verschoben:\n") + "\n".join(failed[:10]))
        return done

    def reveal(self) -> None:
        if paths := self.targets():
            self._reveal(paths[0])

    def _reveal(self, path: str) -> None:
        if not os.path.exists(path):
            QMessageBox.warning(self, tr("Speicherort"), tr("Die Datei ist nicht mehr dort oder das "
                                "Laufwerk ist nicht verbunden."))
        elif sys.platform == "darwin":
            subprocess.Popen(["open", "-R", path])
        elif sys.platform == "win32":
            subprocess.Popen(f'explorer /select,"{path}"')
        else:
            QDesktopServices.openUrl(QUrl.fromLocalFile(os.path.dirname(path)))

    def _open_containing_folder(self, path: str) -> None:
        """Ordner der Datei in der App zeigen, die Datei bleibt ausgewählt."""
        folder = os.path.dirname(path)
        if not os.path.isdir(folder):
            QMessageBox.warning(self, tr("Speicherort"), tr("Der Ordner ist nicht erreichbar."))
            return
        self.open_folder(folder)
        self._select_after = [path]

    def _grid_menu(self, position) -> None:
        paths = self.grid.selected_paths()
        if not paths:
            return
        menu = QMenu(self)
        menu.addAction(tr("Öffnen"), lambda: self.open_viewer(paths[0]))
        menu.addSeparator()
        menu.addActions(self._file_actions)
        menu.addAction(self._print_action)
        menu.addSeparator()
        albums = menu.addMenu(tr("Zu Sammlung hinzufügen"))
        for album_id, name, _ in self.catalog.albums():
            albums.addAction(name, lambda a=album_id: self._add_to_album(a, paths))
        albums.addAction(tr("Neue Sammlung …"), lambda: self._new_album(paths))
        if self._view[:1] == ("album",):
            album_id = self._view[1]
            menu.addAction(tr("Aus Sammlung entfernen"), lambda: (
                self.catalog.remove_from_album(album_id, paths), self._load_library_tree(), self.reload()))
        if self._view[:1] == ("person",):
            person_id = self._view[1]
            menu.addAction(tr("Das ist nicht diese Person"), lambda: (
                self.catalog.reject_faces(person_id, paths), self._load_library_tree(), self.reload()))
        menu.addAction(tr("Auf der Karte verorten …"), lambda: self.start_placing(paths))
        if self.catalog.placed(paths):
            menu.addAction(tr("Gesetzten Ort entfernen"), lambda: self.remove_place(paths))
        menu.addAction(tr("Ähnliche Bilder finden"), self.find_similar)
        menu.addAction(_REVEAL, self.reveal)
        menu.exec(self.grid.viewport().mapToGlobal(position))

    def closeEvent(self, event) -> None:
        if self.workflows.running or self._sorting_in in ("move", "trash", "card"):
            event.ignore()
            self._wait_for_moves()
            return
        self._sorting_stop.set()  # eine Vorschau liest nur und darf enden
        self._card_stop.set()
        if not self.workflows.can_discard():
            event.ignore()
            return
        if self.xmp_sync.busy:
            event.ignore()
            self.statusBar().showMessage(tr("Warte mit dem Beenden, bis der XMP-Abgleich fertig ist."), 5000)
            return
        theme.changed.disconnect(self._retheme)
        self._volume_watcher.blockSignals(True)
        self._watcher.blockSignals(True)
        self._volume_timer.stop()
        self._refresh_timer.stop()
        self._stop_index()
        self._compare_stop.set()
        self._new_request += 1  # beendet das Zählen neuer Dateien
        self.viewer.stop()
        if self._docks_before_fullscreen is None:
            self.settings.setValue("geometry", self.saveGeometry())
        # Qt behält beim Ausblenden die letzte Breite des Docks.
        for key, dock in zip(("navigation_width", "info_width"), self._docks):
            self.settings.setValue(key, dock.width())
        self.settings.setValue("thumb_size", self._size.value())
        volume, muted = self.viewer.volume
        self.settings.setValue("volume", volume)
        self.settings.setValue("muted", muted)
        self.thumbs.shutdown()
        self.loader.shutdown()
        self.tasks.shutdown()
        self._count_tasks.shutdown()
        self._index_tasks.shutdown()
        self.catalog.close()
        super().closeEvent(event)
