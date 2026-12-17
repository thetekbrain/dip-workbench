"""Fenster zum Sichern und Zurückspielen des Katalogs."""

from __future__ import annotations

import os
import tempfile
from datetime import date
from importlib.metadata import version
from pathlib import Path

from PySide6.QtCore import QSettings, Qt, Signal
from PySide6.QtWidgets import (QDialog, QDialogButtonBox, QFileDialog, QHBoxLayout, QLabel, QListWidget,
                               QListWidgetItem, QPushButton, QVBoxLayout)

from .. import backup, catalog_folder, i18n
from ..catalog import Catalog
from ..cleanup import GRACE_DAYS
from ..i18n import tr
from .common import Tasks
from .dialogs import _button_box, _ErrorLabel, _fit, _layout
from .theme import GAP
from .widgets import natural_scrolling, role

_FILTER = tr("Sicherung von DIP Workbench ({pattern})", pattern=f"*{backup.SUFFIX}")


def describe(summary: backup.Summary) -> str:
    return ", ".join((tr("{n:n} Fotos und Videos", n=summary.files), tr("{n:n} benannte Personen", n=summary.persons),
                      tr("{n:n} Gesichter", n=summary.faces),
                      tr("{n:n} Dateien mit Sternen oder Farbe", n=summary.rated),
                      tr("{n:n} Schlagwörter", n=summary.tags), tr("{n:n} Sammlungen", n=summary.albums)))


def _size(number: int) -> str:
    return tr("weniger als 1 MB") if number < 1e6 else tr("höchstens {size:.0f} MB", size=number / 1e6)


class BackupDialog(QDialog):
    """Erklärt, was gesichert wird, und schreibt die Datei an den gewählten Ort."""

    def __init__(self, catalog: Catalog, settings: QSettings, tasks: Tasks, parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr("Katalog sichern"))
        self._catalog, self._settings, self._tasks = catalog, settings, tasks
        self._running = False
        self._text = QLabel(
            tr("Gesichert werden {summary}, dazu deine Bibliotheksordner und Einstellungen. Die "
               "Datei braucht {size} Platz.",
               summary=describe(backup.summarize(catalog.path)), size=_size(catalog.path.stat().st_size)), wordWrap=True)
        photos = QLabel(tr("Deine Fotos und Videos sind nicht enthalten. Sichere sie getrennt."), wordWrap=True)
        role(photos, "section")
        hint = QLabel(tr("Lege die Sicherung am besten auf ein anderes Laufwerk. Sie enthält Namen und "
                      "Gesichtsmerkmale und ist nicht verschlüsselt. Gib sie deshalb nicht weiter."), wordWrap=True)
        role(hint, "muted")
        self._error = _ErrorLabel()
        buttons = _button_box()
        self._close = buttons.addButton(tr("Abbrechen"), QDialogButtonBox.ButtonRole.RejectRole)
        self._ok = buttons.addButton(tr("Sichern …"), QDialogButtonBox.ButtonRole.AcceptRole)
        buttons.accepted.connect(self._choose)
        buttons.rejected.connect(self.reject)
        layout = _layout(self)
        for widget in (self._text, photos, hint, self._error):
            layout.addWidget(widget)
        layout.addStretch(1)
        layout.addWidget(buttons)
        self.setMinimumWidth(520)
        _fit(self)

    def _choose(self) -> None:
        start = self._settings.value("backup_folder", "")
        start = start if os.path.isdir(start) else str(Path.home() / "Documents")
        name = f"DIP Workbench {date.today():%Y-%m-%d}{backup.SUFFIX}"
        target, _ = QFileDialog.getSaveFileName(self, tr("Katalog sichern"), os.path.join(start, name), _FILTER)
        if target:
            self.save(target if target.endswith(backup.SUFFIX) else target + backup.SUFFIX)

    def save(self, target: str) -> None:
        self._settings.setValue("backup_folder", os.path.dirname(target))
        self._settings.sync()
        self._error.clear()
        self._busy(True)
        self._text.setText(tr("Wird gesichert und geprüft …"))
        self._tasks.run(lambda: backup.create(self._catalog, Path(self._settings.fileName()), target,
                                              version("dip-workbench")),
                        lambda summary: self._done(target, summary), self._failed)

    def _busy(self, on: bool) -> None:
        self._running = on
        self._ok.setEnabled(not on)
        self._close.setEnabled(not on)

    def _done(self, target: str, summary: backup.Summary) -> None:
        self._busy(False)
        self._ok.hide()
        self._close.setText(tr("Fertig"))
        self._text.setText(tr("Gesichert und geprüft: {summary}.\n\n{target}", summary=describe(summary),
                              target=target))
        _fit(self)

    def _failed(self, error: Exception) -> None:
        self._busy(False)
        self._text.setText(tr("Es wurde nichts gesichert."))
        self._error.setText(str(error))

    def reject(self) -> None:
        if not self._running:
            super().reject()


class RestoreDialog(QDialog):
    """Zeigt den Inhalt einer Sicherung, stellt Ordner um und ersetzt dann den Katalog."""

    _progress = Signal(int, int)

    def __init__(self, path: str, catalog: Catalog, settings: QSettings, tasks: Tasks, writer: Tasks,
                 parent=None):
        """„writer“ ist die Warteschlange des Abgleichs: Ersetzt wird erst, wenn der beendet ist."""
        super().__init__(parent)
        self.setWindowTitle(tr("Katalog zurückspielen"))
        self._catalog, self._settings, self._tasks, self._writer = catalog, settings, tasks, writer
        self._work = tempfile.TemporaryDirectory(dir=catalog.path.parent, prefix="zurueckspielen-",
                                                 ignore_cleanup_errors=True)
        self._running = True
        self.backup: backup.Backup | None = None
        self.restored = False
        self._text = QLabel(tr("Die Sicherung wird geprüft …"), wordWrap=True)
        self._now = QLabel(wordWrap=True)
        self._places = QListWidget()
        natural_scrolling(self._places)
        self._places.itemSelectionChanged.connect(self._update)
        self._places.itemDoubleClicked.connect(lambda _: self._choose())
        self._places_text = QLabel(tr("Wo liegen deine Fotos und Videos jetzt?"), wordWrap=True)
        role(self._places_text, "section")
        self._move = QPushButton(tr("Anderen Ort wählen …"))
        self._move.clicked.connect(self._choose)
        self._hint = QLabel(tr("Was noch fehlt, kannst du später an denselben Ort kopieren. DIP Workbench blendet es so "
                               "lange aus und behält die Angaben mindestens {grace_days} Tage.",
                               grace_days=GRACE_DAYS), wordWrap=True)
        role(self._hint, "muted")
        self._error = _ErrorLabel()
        buttons = _button_box()
        self._close = buttons.addButton(tr("Abbrechen"), QDialogButtonBox.ButtonRole.RejectRole)
        self._ok = buttons.addButton(tr("Zurückspielen"), QDialogButtonBox.ButtonRole.AcceptRole)
        self._ok.setEnabled(False)
        buttons.accepted.connect(self._restore)
        buttons.rejected.connect(self.reject)
        row = QHBoxLayout()
        row.addWidget(self._move)
        row.addStretch(1)
        block = QVBoxLayout()
        block.setSpacing(GAP)
        for widget in (self._places_text, self._places):
            block.addWidget(widget)
        block.addLayout(row)
        layout = _layout(self)
        layout.addWidget(self._text)
        layout.addLayout(block)
        for widget in (self._hint, self._now, self._error):
            layout.addWidget(widget)
        layout.addStretch(1)
        layout.addWidget(buttons)
        self._details = (self._places_text, self._places, self._move, self._hint, self._now)
        for widget in self._details:
            widget.hide()
        self.setMinimumWidth(600)
        self._progress.connect(lambda n, total: self._text.setText(tr("Dateien werden zugeordnet: {n:n} von {total:n}",
                                                                      n=n, total=total)))
        tasks.run(lambda: backup.open_backup(path, Path(self._work.name)), self._opened, self._unusable)

    def _opened(self, found: backup.Backup) -> None:
        self.backup = found
        self._running = False
        self._text.setText(tr("Sicherung vom {when} Uhr mit Version {version}: {summary}.",
                              when=i18n.when(found.created, seconds=False), version=found.version,
                              summary=describe(found.summary)))
        self._now.setText(tr("Das ersetzt deinen jetzigen Katalog: {summary}. DIP Workbench sichert ihn vorher von "
                             "selbst. Deine Fotos und Videos bleiben unverändert.",
                             summary=describe(backup.summarize(self._catalog.path))))
        for widget in self._details:
            widget.show()
        self._show_places()
        self._ok.setEnabled(True)
        self._ok.setDefault(True)
        _fit(self)

    def _unusable(self, error: Exception) -> None:
        self._running = False
        self._text.setText(tr("Diese Datei lässt sich nicht zurückspielen. An deinem Katalog hat sich nichts "
                              "geändert."))
        self._error.setText(str(error))
        self._ok.hide()
        self._close.setText(tr("Schließen"))

    def _show_places(self) -> None:
        row = self._places.currentRow()
        self._places.clear()
        for place in self.backup.places:
            state = (tr("gefunden") if place.found == 1 else tr("nicht gefunden") if not place.found
                     else tr("etwa {found:.0f} % gefunden", found=100 * place.found))
            item = QListWidgetItem(f"{place.target}\n{tr('{n:n} Dateien', n=place.files)}, {state}")
            item.setToolTip(place.target if place.target == place.path else tr("Bisher: {path}\nJetzt: {target}",
                                                                               path=place.path, target=place.target))
            self._places.addItem(item)
        missing = next((n for n, p in enumerate(self.backup.places) if p.files and not p.found), 0)
        self._places.setCurrentRow(row if row >= 0 else missing)
        self._places.setFixedHeight(min(5, max(2, self._places.count())) * self._places.sizeHintForRow(0) + GAP * 2)
        self._update()

    def _update(self) -> None:
        self._move.setEnabled(not self._running and self._places.currentRow() >= 0)

    def _choose(self) -> None:
        if self._running or self._places.currentRow() < 0:
            return
        place = self.backup.places[self._places.currentRow()]
        start = place.target
        while not os.path.isdir(start) and start != os.path.dirname(start):
            start = os.path.dirname(start)
        folder = QFileDialog.getExistingDirectory(self, tr("Wo liegt „{name}“ jetzt?",
                                                           name=os.path.basename(place.path)), start)
        if folder:
            self.relocate(place, str(Path(folder)))

    def relocate(self, place: backup.Place, folder: str) -> None:
        self._error.clear()
        self._busy(True)

        def done(_) -> None:
            self._busy(False)
            self._show_places()

        self._tasks.run(lambda: backup.relocate(self.backup, place.path, folder), done, self._failed)

    def _busy(self, on: bool) -> None:
        self._running = on
        self._ok.setEnabled(not on)
        self._close.setEnabled(not on)
        self._update()

    def _restore(self) -> None:
        self._error.clear()
        self._busy(True)
        self._text.setText(tr("Wird zurückgespielt …"))
        self._settings.sync()
        rescue = self._catalog.path.parent / "backups"
        self._writer.run(
            lambda: backup.restore(self._catalog, self.backup, Path(self._settings.fileName()), rescue,
                                   version("dip-workbench"), self._progress.emit),
            self._done, self._failed)

    def _done(self, _rescue: Path) -> None:
        self.restored = True
        self._take_settings()
        self._running = False
        self.accept()

    def _take_settings(self) -> None:
        """Einstellungen übernehmen, außer Fenstergröße, Sprache und Ort des Katalogs: Die gehören zu diesem Mac."""
        if not self.backup.settings:
            return
        old = QSettings(str(self.backup.settings), QSettings.Format.IniFormat)
        for key in old.allKeys():
            value = old.value(key)
            if key in ("geometry", "language", catalog_folder.KEY):
                continue
            if key in ("folder", "backup_folder", "transfer_folder", "batch/folder"):
                value = backup.new_path(str(value), self.backup.places)
                if not os.path.isdir(value):
                    continue
            self._settings.setValue(key, value)

    def _failed(self, error: Exception) -> None:
        self._busy(False)
        self._text.setText(tr("Dein bisheriger Katalog ist unverändert."))
        self._error.setText(str(error))

    def reject(self) -> None:
        if not self._running:
            super().reject()

    def done(self, result: int) -> None:
        self._work.cleanup()
        super().done(result)
