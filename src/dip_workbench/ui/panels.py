"""Infobereich für die Auswahl und Übersicht der erkannten Personen."""

from __future__ import annotations

import json
import os
import sys

from PySide6.QtCore import QEvent, QLocale, QPointF, QRect, QSize, Qt, Signal
from PySide6.QtGui import QIcon, QPainter, QPainterPath, QPen, QPixmap
from PySide6.QtWidgets import (QAbstractItemView, QCompleter, QFormLayout, QHBoxLayout, QLabel,
                               QLineEdit, QListWidget, QListWidgetItem, QPushButton, QScrollArea,
                               QSizePolicy, QStyledItemDelegate, QToolTip, QVBoxLayout, QWidget)

from .. import formats, i18n, iptc, keywords, metadata, printing
from ..catalog import LABELS, Catalog, Person
from ..i18n import tr
from .common import Tasks, for_screen, to_qimage
from .iptc_editor import RecordButton, text_input
from .map_view import MiniMap, TileStore
from .print_dialog import default_paper
from .theme import CONTROL, GAP, LABEL_COLORS, PAD, ROW, TIGHT, theme
from .widgets import Chip, FlowLayout, IconButton, SuggestionChip, Swatch, natural_scrolling, role, rule

_CTRL = "⌘" if sys.platform == "darwin" else tr("Strg+")
_FACE = 112
_MOST_SUGGESTIONS = 12  # bei mehreren Dateien; eine einzelne hat höchstens zehn
_PENCIL = 30  # Durchmesser des Knopfs zum Benennen


class InfoPanel(QScrollArea):
    rating_set = Signal(int)
    label_set = Signal(int)
    tags_added = Signal(list)
    text_set = Signal(str, str)  # Bildtext: Feld, neuer Wert
    tag_removed = Signal(str)
    suggestion_settled = Signal(str, bool)  # Schlüssel, übernommen oder verworfen
    person_clicked = Signal(int)
    face_named = Signal(object)  # Person aus einem noch unbekannten Gesicht
    person_added = Signal(str)  # Person von Hand in dieses Foto eintragen
    reveal_requested = Signal(str)  # im Dateimanager zeigen
    folder_requested = Signal(str)  # Ordner dieser Datei in DIP Workbench öffnen

    map_requested = Signal(str, float, float)  # Datei auf der großen Karte zeigen

    def __init__(self, catalog: Catalog, tasks: Tasks, tiles: TileStore, parent=None):
        super().__init__(parent)
        self._catalog, self._tasks, self._tiles = catalog, tasks, tiles
        self._paths: list[str] = []
        self.setWidgetResizable(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setObjectName("panel")
        body = QWidget()
        self.setWidget(body)
        body.installEventFilter(self)
        layout = QVBoxLayout(body)
        layout.setContentsMargins(PAD, PAD, PAD, PAD)
        layout.setSpacing(PAD)
        self._title = role(QLabel(wordWrap=True), "title")
        layout.addWidget(self._title)

        stars = QHBoxLayout()
        stars.setSpacing(2)
        stars.addSpacing(-6)  # Layout: Symbol statt Knopfrand an die Textkante
        self._stars = []
        for value in range(1, 6):
            button = IconButton("star", tr("{n} Sterne (Taste {n})", n=value),
                                lambda v=value: self.rating_set.emit(0 if v == self._rating else v),
                                size=28, color="star")
            self._stars.append(button)
            stars.addWidget(button)
        stars.addStretch(1)
        self._mixed_rating = False
        self._rating = self._label = 0

        labels = QHBoxLayout()
        labels.setSpacing(TIGHT)
        labels.addSpacing(-6)  # Layout: Punkt statt Knopfrand an die Textkante
        self._labels = {}
        for value, name in LABELS.items():
            button = Swatch(LABEL_COLORS[value], f"{tr(name)} ({_CTRL}{value})")
            button.clicked.connect(lambda _=False, v=value: self.label_set.emit(
                0 if v == self._label else v))
            self._labels[value] = button
            labels.addWidget(button)
        labels.addStretch(1)
        marks = QVBoxLayout()
        marks.setSpacing(GAP)
        marks.addLayout(stars)
        marks.addLayout(labels)
        layout.addLayout(marks)

        self._chips = QWidget()
        self._chip_flow = FlowLayout(6)
        self._chips.setLayout(self._chip_flow)
        self._chips.hide()
        self._tags: list[str] = []
        self._tag_input = QLineEdit(placeholderText=tr("Neue, mit Komma getrennt"))
        self._tag_input.returnPressed.connect(self._add_tags)
        self._adopt = QPushButton()
        self._adopt.clicked.connect(lambda: self.tags_added.emit(self._embedded))
        self._adopt.hide()
        self._embedded: list[str] = []
        self._suggestion_title = role(QLabel(tr("Vorschläge")), "muted")
        self._suggestions = QWidget()
        self._suggestion_flow = FlowLayout(6)
        self._suggestions.setLayout(self._suggestion_flow)
        self.suggestion_chips: list[SuggestionChip] = []
        self._section(layout, tr("Schlagwörter"), self._chips, self._tag_input, self._adopt,
                      self._suggestion_title, self._suggestions)

        texts = QWidget()
        form = QFormLayout(texts)
        form.setContentsMargins(0, 0, 0, 0)
        form.setHorizontalSpacing(GAP)
        form.setVerticalSpacing(GAP)
        form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
        form.setLabelAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        self.text_fields: dict[str, QLineEdit | RecordButton] = {}
        basic = ("title", "headline", "description", "creator", "copyright", "event")
        for key in basic:
            edit = text_input(iptc.FIELDS[key])
            edit.editingFinished.connect(lambda k=key: self._finish_text(k))
            self.text_fields[key] = edit
            label = role(QLabel(tr(metadata.TEXTS[key])), "muted")
            label.setMinimumHeight(CONTROL)
            form.addRow(label, edit)
        for title, schema in ((tr("IPTC Core"), iptc.CORE), (tr("IPTC Extension"), iptc.EXTENSION)):
            toggle = QPushButton(title, checkable=True)
            group = QWidget()
            rows = QVBoxLayout(group)
            rows.setContentsMargins(0, 0, 0, 0)
            rows.setSpacing(GAP)
            for key, spec in sorted(schema.items(), key=lambda pair: tr(pair[1].label).casefold()):
                if key in basic:
                    continue
                rows.addWidget(role(QLabel(tr(spec.label), wordWrap=True), "muted"))
                if spec.kind in iptc.STRUCTURES:
                    edit = RecordButton(spec, [])
                    edit.clicked.connect(lambda checked=False, k=key: self._edit_records(k))
                else:
                    edit = text_input(spec)
                    edit.editingFinished.connect(lambda k=key: self._finish_text(k))
                self.text_fields[key] = edit
                rows.addWidget(edit)
            group.hide()
            toggle.toggled.connect(group.setVisible)
            form.addRow(toggle)
            form.addRow(group)
        self._texts_shown: dict[str, str] = {}
        self._section(layout, tr("Bildtexte"), texts)

        self._persons = QLabel(wordWrap=True)
        self._persons.linkActivated.connect(lambda link: self.person_clicked.emit(int(link)))
        self._loose = QWidget()
        self._loose_rows = QVBoxLayout(self._loose)
        self._loose_rows.setContentsMargins(0, 0, 0, 0)
        self._loose_rows.setSpacing(GAP)
        self.loose_buttons: list[QPushButton] = []
        self._face_request = 0
        self.add_person = QPushButton(tr("Person hinzufügen …"))
        self.add_person.setToolTip(tr("Jemanden eintragen, dessen Gesicht nicht erkannt wurde"))
        self.add_person.clicked.connect(lambda: self.person_added.emit(self._paths[0]))
        self._person_section = self._section(layout, tr("Personen"), self._persons, self._loose, self.add_person)
        self._folder = QLabel(wordWrap=True)
        self._folder.setTextFormat(Qt.TextFormat.PlainText)
        self._folder.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        # Lange Ordnernamen dürfen den Bereich nicht breiter machen
        self._folder.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        reveal = QPushButton(tr("Im Finder") if sys.platform == "darwin" else tr("Dateimanager"))
        reveal.setToolTip(tr("Ordner im Finder öffnen und die Datei markieren") if sys.platform == "darwin" else
                          tr("Ordner im Dateimanager öffnen und die Datei markieren"))
        reveal.clicked.connect(lambda: self.reveal_requested.emit(self._paths[0]))
        browse = QPushButton(tr("In DIP Workbench"))
        browse.setToolTip(tr("Alle Dateien dieses Ordners in DIP Workbench anzeigen"))
        browse.clicked.connect(lambda: self.folder_requested.emit(self._paths[0]))
        self.folder_buttons = (reveal, browse)
        actions = QHBoxLayout()
        actions.setContentsMargins(0, 0, 0, 0)
        actions.setSpacing(GAP)
        actions.addWidget(reveal)
        actions.addWidget(browse)
        buttons = QWidget()
        buttons.setLayout(actions)
        self._folder_section = self._section(layout, tr("Speicherort"), self._folder, buttons)
        self._details = QWidget()
        self._form = QFormLayout(self._details)
        self._form.setContentsMargins(0, 0, 0, 0)
        self._form.setHorizontalSpacing(PAD)
        self._form.setVerticalSpacing(GAP)
        self._form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
        self._form.setFormAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self._form.setLabelAlignment(Qt.AlignmentFlag.AlignLeft)
        self._detail_section = self._section(layout, tr("Aufnahme"), self._details)
        self._detail_section.hide()  # bis eine Datei ausgewählt ist
        layout.addStretch(1)
        self.show_paths([])

    def eventFilter(self, watched, event) -> bool:
        handled = super().eventFilter(watched, event)
        if watched is self.widget() and event.type() in (QEvent.Type.LayoutRequest, QEvent.Type.Resize):
            # Umbrochene Texte zählen sonst je nach Reihenfolge nicht zur Höhe; dann wäre
            # unten etwas abgeschnitten, ohne dass man hinscrollen kann.
            needed = watched.layout().heightForWidth(self.viewport().width())
            if needed != watched.minimumHeight():
                watched.setMinimumHeight(needed)
        return handled

    @staticmethod
    def _section(parent: QVBoxLayout, title: str, *widgets: QWidget) -> QWidget:
        """Abschnitt mit Trennlinie und Überschrift."""
        box = QWidget()
        layout = QVBoxLayout(box)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(GAP)
        layout.addWidget(rule())
        layout.addSpacing(GAP)
        layout.addWidget(role(QLabel(title), "section"))
        for widget in widgets:
            layout.addWidget(widget)
        parent.addWidget(box)
        return box

    def show_paths(self, paths: list[str]) -> None:
        same_file = paths == self._paths
        self._paths = list(paths)
        self.widget().setEnabled(bool(paths))
        infos = list(self._catalog.info(paths).values())
        complete = bool(paths) and len(infos) == len(paths)
        ratings, labels = {i.rating for i in infos}, {i.label for i in infos}
        self._mixed_rating = len(ratings) > 1
        self._rating = ratings.pop() if complete and len(ratings) == 1 else 0
        self._label = labels.pop() if complete and len(labels) == 1 else 0
        for value, button in enumerate(self._stars, 1):
            button.set_icon("star-filled" if value <= self._rating else "star")
        for value, button in self._labels.items():
            button.setChecked(value == self._label)
        self._set_tags(sorted({t for i in infos for t in i.tags}, key=str.casefold))
        self._set_suggestions(self._catalog.suggestions(paths)[:_MOST_SUGGESTIONS])
        self._tag_input.setCompleter(QCompleter(self._catalog.all_tags(), self._tag_input,
                                     caseSensitivity=Qt.CaseSensitivity.CaseInsensitive))
        if len(paths) == 1:
            self._title.setText(os.path.basename(paths[0]))
            persons = [f'<a href="{i}">{(name or tr("Unbenannt")).replace("<", "&lt;")}</a>'
                       for i, name in self._catalog.persons_in(paths[0])]
            self._persons.setText(", ".join(persons))
            self._show_loose(self._catalog.loose_faces_in(paths[0]))
        else:
            self._title.setText(tr("{n} Dateien ausgewählt", n=len(paths)) if paths else tr("Nichts ausgewählt"))
            self._persons.clear()
            self._show_loose([])
        self._persons.setVisible(bool(self._persons.text()))
        self._person_section.setVisible(len(paths) == 1)
        self.add_person.setText(tr("Weitere Person hinzufügen …") if self._persons.text() or self.loose_buttons
                                else tr("Person hinzufügen …"))
        self._show_texts(paths)
        folders = {os.path.dirname(p) for p in paths}
        self._folder_section.setVisible(len(folders) == 1)
        if len(folders) == 1:
            self._folder.setText(folders.pop())
        if same_file:
            return
        self._adopt.hide()
        self._clear_details()
        if len(paths) == 1:
            path = paths[0]
            self._tasks.run(lambda: (metadata.read(path), os.stat(path), printing.photo_size(path), default_paper()),
                            lambda result: self._show_details(path, *result))

    def _show_texts(self, paths: list[str], from_file: dict[str, str] | None = None) -> None:
        """Bildtexte zeigen; bei mehreren Dateien nur, was bei allen gleich ist."""
        known = self._catalog.texts(paths)
        # Große Auswahlen nur einmal durchlaufen, auch wenn fast alle IPTC-Felder leer sind.
        common = {}
        mixed = set()
        for index, path in enumerate(paths):
            current = known.get(path, {})
            if index == 0:
                common = (from_file or {}) | current
            else:
                mixed.update(k for k in common.keys() | current.keys() if common.get(k, "") != current.get(k, ""))
        if self._mixed_rating:
            mixed.add("imageRating")
        elif self._rating:
            common["imageRating"] = str(self._rating)
            mixed.discard("imageRating")
        for key, edit in self.text_fields.items():
            if isinstance(edit, QLineEdit) and edit.hasFocus() and edit.isModified():
                continue  # nicht unter den Fingern wegnehmen
            value = "" if key in mixed else common.get(key, "")
            self._texts_shown[key] = value
            if isinstance(edit, RecordButton):
                edit.set_records(json.loads(value) if value else [], key in mixed)
                continue
            edit.setText(value)
            edit.setCursorPosition(0)
            hint = edit.property("hint") or ""
            edit.setPlaceholderText(tr("Verschieden") if key in mixed else hint)
            edit.setToolTip(value or edit.placeholderText())
            if key in ("creator", "copyright", "event"):
                edit.setCompleter(QCompleter(self._catalog.text_values(key), edit,
                                             caseSensitivity=Qt.CaseSensitivity.CaseInsensitive))

    def _edit_records(self, key):
        button = self.text_fields[key]
        if self._paths and button.change():
            self.text_set.emit(key, json.dumps(button.records, ensure_ascii=False) if button.records else "")

    def _finish_text(self, key: str) -> None:
        edit = self.text_fields[key]
        if not edit.isModified() or not self._paths:
            return
        edit.setModified(False)
        value = edit.text().strip()
        if value != self._texts_shown.get(key) or edit.placeholderText() == tr("Verschieden"):
            self.text_set.emit(key, value)

    def _show_loose(self, faces: list[Person]) -> None:
        """Je unbekanntem Gesicht ein Ausschnitt und ein Knopf zum Benennen."""
        self._face_request += 1
        request = self._face_request
        while item := self._loose_rows.takeAt(0):
            item.widget().hide()
            item.widget().deleteLater()
        self.loose_buttons = []
        pictures = []
        for face in faces:
            row = QWidget()
            line = QHBoxLayout(row)
            line.setContentsMargins(0, 0, 0, 0)
            line.setSpacing(GAP)
            picture = QLabel()
            picture.setFixedSize(40, 40)
            button = QPushButton(tr("Wer ist das?"))
            button.setToolTip(tr("Dieser Person einen Namen geben"))
            button.clicked.connect(lambda _=False, f=face: self.face_named.emit(f))
            line.addWidget(picture)
            line.addWidget(button, 1)
            self._loose_rows.addWidget(row)
            self.loose_buttons.append(button)
            pictures.append(picture)
        self._loose.setVisible(bool(faces))
        if not faces:
            return

        def show(images) -> None:
            if request != self._face_request:
                return
            for picture, image in zip(pictures, images):
                ratio = self.devicePixelRatioF()
                pixmap = _round(QPixmap.fromImage(image), 0).scaledToWidth(
                    round(40 * ratio), Qt.TransformationMode.SmoothTransformation)
                pixmap.setDevicePixelRatio(ratio)
                picture.setPixmap(pixmap)

        self._tasks.run(lambda: [for_screen(to_qimage(im)) for im in face_crops(faces[0].face_path,
                                                                    [f.face_box for f in faces])], show)

    def _set_tags(self, tags: list[str]) -> None:
        if tags == self._tags:
            return
        self._tags = tags
        while item := self._chip_flow.takeAt(0):
            item.widget().hide()
            item.widget().deleteLater()
        for tag in tags:
            chip = Chip(tag)
            chip.removed.connect(self.tag_removed)
            self._chip_flow.addWidget(chip)
        self._chips.setVisible(bool(tags))
        self._chips.updateGeometry()

    def _set_suggestions(self, found: list[tuple[str, int]]) -> None:
        while item := self._suggestion_flow.takeAt(0):
            item.widget().hide()
            item.widget().deleteLater()
        self.suggestion_chips = []
        for key, count in found:
            name = keywords.label(key)
            several = len(self._paths) > 1
            chip = SuggestionChip(name, tr("{name}: bei {count:n} von {n:n} Dateien", name=name, count=count,
                                           n=len(self._paths)) if several else name)
            chip.accepted.connect(lambda k=key: self.suggestion_settled.emit(k, True))
            chip.rejected.connect(lambda k=key: self.suggestion_settled.emit(k, False))
            self._suggestion_flow.addWidget(chip)
            self.suggestion_chips.append(chip)
        self._suggestion_title.setVisible(bool(found))
        self._suggestions.setVisible(bool(found))
        self._suggestions.updateGeometry()

    def _clear_details(self) -> None:
        self._detail_section.hide()
        while self._form.rowCount():
            self._form.removeRow(0)

    def _add_row(self, name: str, value: str) -> QLabel:
        label = QLabel(value, wordWrap=True)
        label.setTextFormat(Qt.TextFormat.PlainText)
        label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self._form.addRow(role(QLabel(name), "muted"), label)
        return label

    def _show_details(self, path: str, meta: metadata.Metadata, stat, size=None, printer=None) -> None:
        if self._paths != [path]:
            return
        self._clear_details()
        if meta.taken:
            known = metadata.capture(path, meta)[1]
            self._add_row(tr("Aufgenommen"), i18n.when(meta.taken)
                          + ("" if known else tr("\n12 Uhr ist ein Platzhalter")))
        elif found := metadata.date_from_name(path):
            self._add_row(tr("Aufgenommen"), i18n.when(found[0], found[1])
                          + tr("\naus dem Dateinamen"))
        self._add_row(tr("Dateigröße"), self.locale().formattedDataSize(
            stat.st_size, 1, QLocale.DataSizeFormat.DataSizeSIFormat))
        blurry, closed = self._catalog.review_notes(path)
        notes = [tr("vermutlich unscharf")] if blurry else []
        if closed:
            notes.append(tr("Augen geschlossen: {names}", names=", ".join(n or tr("Unbenannt") for n in closed)))
        if notes:
            self._add_row(tr("Hinweis"), "\n".join(notes))
        for name, value in meta.fields.items():
            self._add_row(tr(name), value)
        if size and min(size) > 0:
            lines, details = print_sizes(size, printer)
            self._add_row(tr("Druckgrößen"), "\n".join(lines)).setToolTip(details)
        lat, lon, by_hand = meta.lat, meta.lon, False
        if lat is None and (spot := self._catalog.location(path)):  # beim Verorten von Hand gesetzt
            (lat, lon), by_hand = spot, True
        if lat is not None:
            self._add_row(tr("Koordinaten"), f"{lat:.6f}, {lon:.6f}" + (tr("\nvon Hand gesetzt") if by_hand else ""))
            if meta.altitude is not None and not by_hand:
                self._add_row(tr("Höhe"), f"{meta.altitude:.0f} m")
            info = self._catalog.info([path]).get(path)
            place = info.place if info else ""
            self._add_row(tr("Ort"), place or tr("noch nicht zugeordnet"))
            small = MiniMap(self._tiles, lat, lon)
            small.clicked.connect(lambda: self.map_requested.emit(path, lat, lon))
            holder = QVBoxLayout()
            holder.setContentsMargins(0, GAP, 0, 0)
            holder.addWidget(small)
            self._form.addRow(holder)
        self._detail_section.show()
        if meta.texts:
            self._show_texts([path], meta.texts)  # noch nicht im Katalog, etwa vor dem ersten Abgleich
        own = {t.casefold() for t in self._tags}
        self._embedded = [k for k in meta.keywords if k.casefold() not in own]
        if self._embedded:
            self._adopt.setText(tr("{n} Schlagwörter aus der Datei übernehmen", n=len(self._embedded)))
            self._adopt.setToolTip(", ".join(self._embedded))
            self._adopt.show()

    def _add_tags(self) -> None:
        tags = [t.strip() for t in self._tag_input.text().split(",") if t.strip()]
        self._tag_input.clear()
        if tags:
            self.tags_added.emit(tags)

    def refresh_details(self) -> None:
        paths, self._paths = self._paths, []
        self.show_paths(paths)


def print_sizes(size: tuple[int, int], printer: tuple[str, tuple[float, float]] | None) -> tuple[list[str], str]:
    """Zeilen für den Info-Bereich und ein Tooltip mit allen Formaten. Gerechnet wird randlos, das Papier gefüllt."""
    fits = printing.fits(size)
    name = {f.name: f.name.replace(" ", "\u00a0") for f in fits}  # ein Format bricht nicht mitten um
    best = [name[f.name] for f in fits if f.dpi >= printing.GOOD]
    good = [name[f.name] for f in fits if printing.TOO_LOW <= f.dpi < printing.GOOD]
    low = [name[f.name] for f in fits if f.dpi < printing.TOO_LOW]
    lines = []
    if best:
        lines.append(tr("sehr gut: {sizes}", sizes=", ".join(best)))
    if good:
        lines.append(tr("gut: {sizes}", sizes=", ".join(good)))
    if low:
        lines.append(tr("zu wenig Auflösung ab {size}", size=low[0]))
    if printer and (fitting := [f.name for f in fits if printing.fits_on(f.paper, printer[1])]):
        lines.append(tr("{printer} druckt bis {size}", printer=printer[0], size=name[fitting[-1]]))
    details = [tr("{size}: {dpi} Punkte je Zoll", size=f.name, dpi=f.dpi)
               + (tr(", {percent} % fallen weg", percent=round(f.cut * 100)) if f.cut >= 0.01 else "")
               for f in fits]
    return lines, "\n".join([tr("Randlos, das Papier ganz gefüllt:"), *details])


def _pencil_rect(cell: QRect) -> QRect:
    """Knopf zum Benennen, unten rechts am runden Gesicht."""
    return QRect(cell.center().x() + _FACE // 2 - _PENCIL + 4, cell.top() + _FACE - _PENCIL + 4,
                 _PENCIL, _PENCIL)


class _PersonDelegate(QStyledItemDelegate):
    def paint(self, painter: QPainter, option, index) -> None:
        super().paint(painter, option, index)
        page: PersonsPage = self.parent()
        button = _pencil_rect(option.rect)
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(QPen(theme["border"], 1))
        painter.setBrush(theme["select" if page.over_pencil == index.row() else "raised"])
        painter.drawEllipse(button)
        icon = button.adjusted(7, 7, -7, -7)
        theme.icon("pencil", "text", icon.width()).paint(painter, icon)
        if page.choosing:
            self._paint_check(painter, option.rect, page.item(index.row()).isSelected())
        painter.restore()

    @staticmethod
    def _paint_check(painter: QPainter, cell: QRect, chosen: bool) -> None:
        """Häkchen oben links am Gesicht, wie bei einer Auswahlliste."""
        circle = QRect(cell.center().x() - _FACE // 2 - 2, cell.top() + 2, 26, 26)
        painter.setPen(QPen(theme["ink" if chosen else "border"], 1.5))
        painter.setBrush(theme["ink" if chosen else "raised"])
        painter.drawEllipse(circle)
        if chosen:
            painter.setPen(QPen(theme["on_ink"], 2.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap,
                                Qt.PenJoinStyle.RoundJoin))
            x, y = circle.x(), circle.y()
            painter.drawPolyline([QPointF(x + 7.5, y + 13.5), QPointF(x + 11.5, y + 17.5),
                                  QPointF(x + 18.5, y + 9.5)])


class PersonsPage(QListWidget):
    opened = Signal(object)  # Person
    rename_requested = Signal(object)  # Person

    def __init__(self, tasks: Tasks, parent=None):
        super().__init__(parent)
        self._tasks = tasks
        self._faces: dict[tuple, QIcon] = {}
        self.setViewMode(QListWidget.ViewMode.IconMode)
        self.setResizeMode(QListWidget.ResizeMode.Adjust)
        self.setMovement(QListWidget.Movement.Static)
        self.setIconSize(QSize(_FACE, _FACE + GAP))
        self.setGridSize(QSize(_FACE + 2 * GAP + PAD, _FACE + 88))
        self.setViewportMargins(PAD, PAD, 0, 0)
        natural_scrolling(self)
        self.setWordWrap(True)
        self.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.choosing = False  # jeder Klick wählt aus oder ab
        self.over_pencil = -1  # Zeile, über deren Knopf die Maus steht
        self._pressed = -1
        self.setMouseTracking(True)
        self.setItemDelegate(_PersonDelegate(self))
        self.itemActivated.connect(self._open)
        self.itemDoubleClicked.connect(self._open)

    def _open(self, item: QListWidgetItem) -> None:
        person: Person = item.data(Qt.ItemDataRole.UserRole)
        self.opened.emit(person)

    def set_choosing(self, on: bool) -> None:
        self.choosing = on
        self.setSelectionMode(QAbstractItemView.SelectionMode.MultiSelection if on
                              else QAbstractItemView.SelectionMode.ExtendedSelection)

    def pencil_at(self, position) -> int:
        """Zeile, deren Knopf zum Benennen an dieser Stelle liegt, sonst -1."""
        item = self.itemAt(position)
        hit = item and _pencil_rect(self.visualItemRect(item)).contains(position)
        return self.row(item) if hit else -1

    def mouseMoveEvent(self, event) -> None:
        self._hover(self.pencil_at(event.position().toPoint()))
        if self._pressed < 0:
            super().mouseMoveEvent(event)

    def leaveEvent(self, event) -> None:
        self._hover(-1)
        super().leaveEvent(event)

    def _hover(self, row: int) -> None:
        if row != self.over_pencil:
            self.over_pencil = row
            self.viewport().setCursor(Qt.CursorShape.PointingHandCursor if row >= 0
                                      else Qt.CursorShape.ArrowCursor)
            self.viewport().update()

    def mousePressEvent(self, event) -> None:
        self._pressed = self.pencil_at(event.position().toPoint()) \
            if event.button() == Qt.MouseButton.LeftButton else -1
        if self._pressed < 0:
            super().mousePressEvent(event)

    def mouseReleaseEvent(self, event) -> None:
        pressed, self._pressed = self._pressed, -1
        if pressed < 0:
            super().mouseReleaseEvent(event)
        elif self.pencil_at(event.position().toPoint()) == pressed:
            self.rename_requested.emit(self.item(pressed).data(Qt.ItemDataRole.UserRole))

    def mouseDoubleClickEvent(self, event) -> None:
        if self.pencil_at(event.position().toPoint()) < 0:
            super().mouseDoubleClickEvent(event)

    def viewportEvent(self, event) -> bool:
        if event.type() == QEvent.Type.ToolTip and self.pencil_at(event.pos()) >= 0:
            QToolTip.showText(event.globalPos(), tr("Person benennen (F2)"), self)
            return True
        return super().viewportEvent(event)

    def selected(self) -> list[Person]:
        return [i.data(Qt.ItemDataRole.UserRole) for i in self.selectedItems()]

    def set_persons(self, persons: list[Person]) -> None:
        self.over_pencil = self._pressed = -1
        self.clear()
        blank = QPixmap(2 * _FACE, 2 * _FACE)
        blank.fill(theme["hover"])
        blank = _round(blank)
        for person in persons:
            item = QListWidgetItem(QIcon(blank), 
                (person.name or (tr("Unbenannt") if person.id else tr("Wer ist das?"))) + "\n"
                + tr("{n} Bilder", n=person.count))
            item.setData(Qt.ItemDataRole.UserRole, person)
            item.setTextAlignment(Qt.AlignmentFlag.AlignHCenter)
            self.addItem(item)
            key = (person.face_path, person.face_box)
            if key in self._faces:
                item.setIcon(self._faces[key])
            else:
                self._tasks.run(lambda k=key: for_screen(to_qimage(face_crop(*k))),
                                lambda image, k=key: self._face_ready(k, image))

    def _face_ready(self, key: tuple, image) -> None:
        self._faces[key] = QIcon(_round(QPixmap.fromImage(image)))
        for row in range(self.count()):
            person = self.item(row).data(Qt.ItemDataRole.UserRole)
            if (person.face_path, person.face_box) == key:
                self.item(row).setIcon(self._faces[key])


class PersonsView(QWidget):
    """Personenübersicht mit Überschrift und den Knöpfen für unbekannte Gesichter."""

    def __init__(self, page: PersonsPage, parent=None):
        super().__init__(parent)
        self.title = role(QLabel(), "title")
        self.info = role(QLabel(), "muted")
        self.info.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        headings = QVBoxLayout()
        headings.setSpacing(2)
        headings.addWidget(self.title)
        headings.addWidget(self.info)
        self.selection = QPushButton()  # wirkt auf die ausgewählten Gesichter
        self.everything = QPushButton(tr("Alle ignorieren …"))
        self.ignored = QPushButton()  # zwischen Unbekannten und Ignorierten wechseln
        top = QHBoxLayout()
        top.setContentsMargins(PAD, ROW, PAD, ROW)
        top.setSpacing(GAP)
        top.addLayout(headings, 1)
        for button in (self.selection, self.everything, self.ignored):
            top.addWidget(button)
        head = QWidget(objectName="bar")
        head.setProperty("edge", "top")
        head.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
        head.setLayout(top)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(head)
        layout.addWidget(page, 1)
        self.setFocusProxy(page)


def _round(pixmap: QPixmap, gap: int = GAP) -> QPixmap:
    """Kreisförmig, mit etwas Luft zur Beschriftung darunter."""
    side = pixmap.width()
    result = QPixmap(side, side + side * gap // _FACE)
    result.fill(Qt.GlobalColor.transparent)
    painter = QPainter(result)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    path = QPainterPath()
    path.addEllipse(pixmap.rect())
    painter.setClipPath(path)
    painter.drawPixmap(0, 0, pixmap)
    painter.end()
    return result


def face_crop(path: str, box: tuple[float, float, float, float]):
    """Quadratischer Ausschnitt mit etwas Rand um das Gesicht."""
    return face_crops(path, [box])[0]


def face_crops(path: str, boxes: list[tuple[float, float, float, float]]) -> list:
    im = formats.load(path, 1440).convert("RGB")
    result = []
    for x, y, w, h in boxes:
        half = min(max(w * im.width, h * im.height) * 0.7, min(im.size) / 2)
        cx = min(max((x + w / 2) * im.width, half), im.width - half)
        cy = min(max((y + h / 2) * im.height, half), im.height - half)
        result.append(im.crop(tuple(round(v) for v in (cx - half, cy - half, cx + half, cy + half)))
                      .resize((240, 240)))
    return result
