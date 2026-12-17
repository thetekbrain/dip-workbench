"""Fast gleiche Bilder nebeneinander prüfen und entscheiden, was bleibt."""

from __future__ import annotations

import os

from PySide6.QtCore import QLocale, Qt, Signal
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (QCheckBox, QFrame, QGridLayout, QHBoxLayout, QLabel, QPushButton,
                               QScrollArea, QVBoxLayout, QWidget)

from .. import duplicates, i18n
from ..catalog import LABELS, Catalog
from ..i18n import tr
from .common import Tasks
from .theme import GAP, PAD, ROW
from .viewer import ImageLoader, ImageView
from .widgets import ElidedLabel, IconButton, role

_ORIGIN = {"file": tr("aus der Datei"), "name": tr("aus dem Dateinamen"), "mtime": tr("nur Änderungsdatum")}


class _Card(QFrame):
    """Eine Datei der Gruppe: Bild, Entscheidung und Angaben."""

    def __init__(self, details: duplicates.Details, albums: dict[int, str], loader: ImageLoader, shorter: bool = False,
                 parent=None):
        super().__init__(parent, objectName="card")
        self.setProperty("image", True)  # das Bild reicht bis an die oberen Ecken
        self.details = details
        self.image = ImageView(loader)
        self.image.setMinimumHeight(160)
        self.message = role(QLabel(alignment=Qt.AlignmentFlag.AlignCenter, wordWrap=True), "muted")
        self.message.hide()
        self.keep = QCheckBox(tr("Behalten"), focusPolicy=Qt.FocusPolicy.NoFocus)
        self.badge = role(QLabel(tr("Vorschlag")), "badge")
        policy = self.badge.sizePolicy()
        policy.setRetainSizeWhenHidden(True)  # sonst wären die Karten verschieden hoch
        self.badge.setSizePolicy(policy)
        name = role(ElidedLabel(os.path.basename(details.path)), "section")
        name.setToolTip(details.path)
        choice = QHBoxLayout()
        choice.setSpacing(GAP)
        choice.addWidget(self.keep)
        choice.addStretch(1)
        choice.addWidget(self.badge)
        self._table = QGridLayout()
        self._table.setHorizontalSpacing(PAD)
        self._table.setVerticalSpacing(GAP)
        self._table.setColumnStretch(1, 1)
        self.values: dict[str, QLabel] = {}
        for row, (title, value) in enumerate(_rows(details, albums, shorter).items()):
            label = QLabel(value or "fehlt", wordWrap=True)
            label.setTextFormat(Qt.TextFormat.PlainText)
            if not value:
                role(label, "muted")
            self._table.addWidget(role(QLabel(title), "muted"), row, 0, Qt.AlignmentFlag.AlignTop)
            self._table.addWidget(label, row, 1)
            self.values[title] = label
        text = QVBoxLayout()
        text.setContentsMargins(PAD, ROW, PAD, PAD)
        text.setSpacing(ROW)
        text.addLayout(choice)
        text.addWidget(name)
        text.addLayout(self._table)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(1, 1, 1, 1)
        layout.setSpacing(0)
        layout.addWidget(self.image, 1)
        layout.addWidget(self.message)
        layout.addLayout(text)
        self.setMinimumWidth(270)


def _rows(d: duplicates.Details, albums: dict[int, str], shorter: bool) -> dict[str, str]:
    date = i18n.when(d.taken, d.has_time) + ("" if d.has_time else tr(", ohne Uhrzeit"))
    date += f"\n{_ORIGIN[d.source]}"
    notes = []
    for kind, value in sorted(d.notes, key=str):
        notes.append({"rating": lambda v: "★" * v, "label": lambda v: tr(LABELS[v]), "tag": str,
                      "album": lambda v: tr("Sammlung {name}", name=albums.get(v, v))}[kind](value))
    rows = {tr("Aufgenommen"): date,
            tr("Auflösung"): f"{d.width} × {d.height}" if d.width else "",
            tr("Dateigröße"): QLocale().formattedDataSize(d.size, 1, QLocale.DataSizeFormat.DataSizeSIFormat),
            tr("Kamera"): d.camera, "GPS": tr("vorhanden") if d.located else "",
            tr("Angaben"): ", ".join(notes) or tr("keine"),
            "Folder" if i18n.language == "en" else "Ordner": os.path.dirname(d.path)}
    if d.duration:
        rows[tr("Dauer")] = d.duration + (tr(", kürzer") if shorter else "")
        rows[tr("Bildrate")] = d.rate
    return rows


class ReviewPage(QWidget):
    overview = Signal()  # alle Gruppen als Raster zeigen
    discarded = Signal(list, list)  # (in den Papierkorb, behalten)
    kept = Signal(list)

    def __init__(self, catalog: Catalog, tasks: Tasks, loader: ImageLoader, parent=None):
        super().__init__(parent)
        self._catalog, self._tasks, self._loader = catalog, tasks, loader
        self.groups: list[list[str]] = []
        self._index = 0
        self._token = 0
        self._syncing = False
        self.cards: list[_Card] = []
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

        self._title = role(QLabel(tr("Fast gleiche Bilder")), "title")
        self._position = role(QLabel(), "muted")
        headings = QVBoxLayout()
        headings.setSpacing(2)
        headings.addWidget(self._title)
        headings.addWidget(self._position)
        self._previous = IconButton("previous", tr("Vorherige Gruppe (←)"), lambda: self.step(-1), 32)
        self._next = IconButton("next", tr("Nächste Gruppe (→)"), lambda: self.step(1), 32)
        grid = QPushButton(tr("Alle als Raster"), focusPolicy=Qt.FocusPolicy.NoFocus)
        grid.clicked.connect(self.overview)
        top = QHBoxLayout()
        top.setContentsMargins(PAD, ROW, PAD, ROW)
        top.setSpacing(GAP)
        top.addLayout(headings, 1)
        top.addWidget(grid)
        top.addSpacing(GAP)
        top.addWidget(self._previous)
        top.addWidget(self._next)
        head = self._bar("top", top)

        self._row = QHBoxLayout()
        self._row.setContentsMargins(PAD, PAD, PAD, PAD)
        self._row.setSpacing(PAD)
        content = QWidget(objectName="canvas")
        content.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
        content.setLayout(self._row)
        scroll = QScrollArea(widgetResizable=True, focusPolicy=Qt.FocusPolicy.NoFocus)
        scroll.setWidget(content)

        self._hint = QLabel(wordWrap=True)
        self._keep_all = QPushButton(tr("Alle behalten"), focusPolicy=Qt.FocusPolicy.NoFocus)
        self._keep_all.setToolTip(tr("Nichts löschen und diese Gruppe nicht mehr vorschlagen"))
        self._keep_all.clicked.connect(self._keep_group)
        self._discard = QPushButton(default=True, focusPolicy=Qt.FocusPolicy.NoFocus)
        self._discard.setToolTip(tr("Nicht behaltene Dateien in den Papierkorb legen (Entf)"))
        self._discard.clicked.connect(self.discard)
        bottom = QHBoxLayout()
        bottom.setContentsMargins(PAD, ROW, PAD, ROW)
        bottom.setSpacing(GAP)
        bottom.addWidget(self._hint, 1)
        bottom.addSpacing(PAD)
        bottom.addWidget(self._keep_all)
        bottom.addWidget(self._discard)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(head)
        layout.addWidget(scroll, 1)
        layout.addWidget(self._bar("bottom", bottom))

    @staticmethod
    def _bar(edge: str, layout) -> QWidget:
        bar = QWidget(objectName="bar")
        bar.setProperty("edge", edge)
        bar.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
        bar.setLayout(layout)
        return bar

    def set_groups(self, groups: list[list[str]], index: int = 0) -> None:
        self.groups = [list(g) for g in groups]
        self._index = index
        self._show()

    def step(self, delta: int) -> None:
        if 0 <= self._index + delta < len(self.groups):
            self._index += delta
            self._show()

    def remove_files(self, paths: list[str]) -> None:
        """Gelöschte Dateien herausnehmen; erledigte Gruppen verschwinden."""
        gone = set(paths)
        groups = [[p for p in group if p not in gone] for group in self.groups]
        # Die aktuelle Gruppe ist entschieden, auch wenn mehrere Dateien bleiben.
        groups[self._index] = []
        self._drop_small(groups)

    def _drop_small(self, groups: list[list[str]]) -> None:
        self._index -= sum(len(g) < 2 for g in groups[:self._index])
        self.groups = [g for g in groups if len(g) > 1]
        self._index = max(0, min(self._index, len(self.groups) - 1))
        self._show()

    def _clear(self) -> None:
        self.cards = []
        while self._row.count():
            if widget := self._row.takeAt(0).widget():
                widget.hide()
                widget.deleteLater()

    def _show(self) -> None:
        self._token += 1
        token = self._token
        self._clear()
        self._previous.setEnabled(self._index > 0)
        self._next.setEnabled(self._index < len(self.groups) - 1)
        self._keep_all.setEnabled(False)
        self._discard.setEnabled(False)
        self._discard.setText(tr("In den Papierkorb"))
        if not self.groups:
            self._position.setText(tr("Bibliothek"))
            self._hint.setText("")
            self._row.addWidget(role(QLabel(tr("Keine fast gleichen Bilder mehr offen."),
                                            alignment=Qt.AlignmentFlag.AlignCenter), "muted"))
            return
        group = self.groups[self._index]
        self._position.setText(tr("Gruppe {number} von {groups_count}, {group_count} Dateien", number=self._index + 1,
                                  groups_count=len(self.groups), group_count=len(group)))
        self._hint.setText(tr("Angaben werden gelesen …"))

        def work():
            notes, found = self._catalog.notes(group), []
            for path in group:
                try:
                    found.append(duplicates.read_details(path, notes.get(path, ())))
                except OSError:
                    pass  # inzwischen gelöscht oder Laufwerk getrennt
            return found, {number: name for number, name, _ in self._catalog.albums()}

        def done(result):
            if token != self._token:
                return
            found, albums = result
            if len(found) < 2:
                groups = list(self.groups)
                groups[self._index] = []
                self._drop_small(groups)
                return
            self._fill(found, albums, token)

        def failed(error):
            if token == self._token:
                self._hint.setText(tr("Angaben nicht lesbar: {error}", error=error))

        self._tasks.run(work, done, failed, priority=5)

    def _fill(self, found: list[duplicates.Details], albums: dict[int, str], token: int) -> None:
        self._advice = duplicates.recommend(found)
        order = [self._advice.best] + [i for i in range(len(found)) if i != self._advice.best]
        for place, number in enumerate(order):
            card = _Card(found[number], albums, self._loader, duplicates.is_shorter(found[number], found))
            card.badge.setVisible(not place)
            card.keep.setChecked(not place)
            card.keep.toggled.connect(self._update_choice)
            card.image.changed.connect(lambda v=card.image: self._sync(v))
            self._row.addWidget(card, 1)
            self.cards.append(card)

            def loaded(image, c=card):
                if token == self._token:
                    c.image.set_pixmap(QPixmap.fromImage(image))

            def broken(error, c=card):
                if token == self._token:
                    c.message.setText(tr("Nicht lesbar: {error}", error=error))
                    c.message.show()

            self._loader.load(card.details.path, 0, loaded, broken)
        self._highlight()
        self._keep_all.setEnabled(True)
        self._update_choice()

    def _highlight(self) -> None:
        """Den jeweils besten Wert hervorheben, wenn sich die Dateien darin unterscheiden."""
        for title, value in ((tr("Aufgenommen"), lambda d: d.date_quality),
                             (tr("Auflösung"), lambda d: d.width * d.height),
                             (tr("Dateigröße"), lambda d: d.size), (tr("Kamera"), lambda d: bool(d.camera)),
                             ("GPS", lambda d: d.located), (tr("Angaben"), lambda d: len(d.notes))):
            values = [value(c.details) for c in self.cards]
            for card, own in zip(self.cards, values):
                if own == max(values) != min(values):
                    role(card.values[title], "best")

    def _update_choice(self, *_) -> None:
        losers = [c for c in self.cards if not c.keep.isChecked()]
        winners = [c for c in self.cards if c.keep.isChecked()]
        self._discard.setEnabled(bool(losers and winners))
        self._discard.setText(tr("In den Papierkorb") if not losers else
                              tr("{n} Dateien in den Papierkorb", n=len(losers)))
        advice = self._advice
        if not winners:
            text = tr("Mindestens eine Datei muss bleiben.")
        elif advice.reasons or advice.doubts:
            text = tr("Vorschlag: ") + (", ".join(advice.reasons) or tr("nicht eindeutig")) + "."
            if advice.doubts:
                text += tr(" Bitte prüfen: ") + ", ".join(advice.doubts) + "."
        else:
            text = tr("Die Dateien sind gleichwertig.")
        if winners and any(c.details.notes - winners[0].details.notes for c in losers):
            text += (tr(" Bewertung, Farbe, Schlagwörter und Sammlungen gehen auf „{name}“ über.",
                        name=os.path.basename(winners[0].details.path)))
        self._hint.setText(text)

    def discard(self) -> None:
        if self._discard.isEnabled():
            self.discarded.emit([c.details.path for c in self.cards if not c.keep.isChecked()],
                                [c.details.path for c in self.cards if c.keep.isChecked()])

    def _keep_group(self) -> None:
        group = self.groups[self._index]
        self.kept.emit(group)
        groups = list(self.groups)
        groups[self._index] = []
        self._drop_small(groups)

    def _sync(self, source: ImageView) -> None:
        if self._syncing:
            return
        self._syncing = True
        try:
            for card in self.cards:
                if card.image is not source:
                    card.image.fit() if source.fitted else card.image.apply_state(source.view_state())
        finally:
            self._syncing = False

    def keyPressEvent(self, event) -> None:
        match event.key():
            case Qt.Key.Key_Left:
                self.step(-1)
            case Qt.Key.Key_Right:
                self.step(1)
            case _:
                super().keyPressEvent(event)
