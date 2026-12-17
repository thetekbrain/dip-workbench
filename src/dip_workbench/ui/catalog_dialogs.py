"""Katalogordner verschieben und beim Start nach einem nicht erreichbaren Ordner fragen."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtWidgets import QDialog, QDialogButtonBox, QFileDialog, QLabel, QMessageBox

from .. import catalog_folder
from ..catalog import Catalog
from ..i18n import tr
from .common import Tasks
from .dialogs import _button_box, _ErrorLabel, _fit, _layout
from .widgets import role


class CatalogFolderDialog(QDialog):
    """Zeigt, wo Katalog und Miniaturen liegen, und verschiebt beides an einen gewählten Ort."""

    def __init__(self, catalog: Catalog, writer: Tasks, parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr("Katalog verschieben"))
        self._catalog, self._writer = catalog, writer
        self._running = False
        self.moved: Path | None = None
        self._text = QLabel(tr("Katalog, Miniaturen und Sicherungen liegen in:\n{folder}",
                               folder=catalog.path.parent), wordWrap=True)
        hint = QLabel(tr("Einstellungen und KI-Modelle bleiben auf diesem Mac. Liegt der Katalog auf einem externen "
                         "Laufwerk, schließ es vor dem Start von DIP Workbench an."), wordWrap=True)
        role(hint, "muted")
        self._error = _ErrorLabel()
        buttons = _button_box()
        self._close = buttons.addButton(tr("Abbrechen"), QDialogButtonBox.ButtonRole.RejectRole)
        self._ok = buttons.addButton(tr("Verschieben …"), QDialogButtonBox.ButtonRole.AcceptRole)
        buttons.accepted.connect(self._choose)
        buttons.rejected.connect(self.reject)
        layout = _layout(self)
        for widget in (self._text, hint, self._error):
            layout.addWidget(widget)
        layout.addStretch(1)
        layout.addWidget(buttons)
        self.setMinimumWidth(520)
        _fit(self)

    def _choose(self) -> None:
        chosen = QFileDialog.getExistingDirectory(self, tr("Neuer Ort für den Katalog"),
                                                  str(self._catalog.path.parent.parent))
        if chosen:
            self.move(catalog_folder.target_for(chosen))

    def move(self, target: Path) -> None:
        self._error.clear()
        self._busy(True)
        self._text.setText(tr("Wird verschoben …"))
        self._writer.run(lambda: catalog_folder.move(self._catalog, target), lambda _: self._done(target),
                         self._failed)

    def _busy(self, on: bool) -> None:
        self._running = on
        self._ok.setEnabled(not on)
        self._close.setEnabled(not on)

    def _done(self, target: Path) -> None:
        self._busy(False)
        self.moved = target
        self._ok.hide()
        self._close.setText(tr("Fertig"))
        self._text.setText(tr("Katalog, Miniaturen und Sicherungen liegen jetzt in:\n{folder}\n\nDie Miniaturen "
                              "ziehen im Hintergrund nach.", folder=target))
        _fit(self)

    def _failed(self, error: Exception) -> None:
        self._busy(False)
        self._text.setText(tr("Der Katalog liegt weiter in:\n{folder}", folder=self._catalog.path.parent))
        self._error.setText(str(error))
        _fit(self)

    def reject(self) -> None:
        if not self._running:
            super().reject()


def ask_unreachable(folder: Path) -> Path | None:
    """Beim Start: Ordner wieder anschließen lassen oder einen anderen wählen. None heißt Beenden."""
    while not folder.is_dir():
        box = QMessageBox(QMessageBox.Icon.Warning, tr("Katalog nicht erreichbar"),
                          tr("DIP Workbench findet den Katalogordner nicht:\n{folder}", folder=folder))
        box.setInformativeText(tr("Schließ das Laufwerk an, auf dem er liegt, und versuch es nochmal. Wählst du einen "
                                  "anderen Ordner ohne Katalog, beginnt dort ein neuer, leerer Katalog."))
        quit_button = box.addButton(tr("Beenden"), QMessageBox.ButtonRole.RejectRole)
        other = box.addButton(tr("Anderen Ordner wählen …"), QMessageBox.ButtonRole.ActionRole)
        again = box.addButton(tr("Nochmal versuchen"), QMessageBox.ButtonRole.AcceptRole)
        box.setDefaultButton(again)
        box.exec()
        if box.clickedButton() is quit_button:
            return None
        if box.clickedButton() is other:
            chosen = QFileDialog.getExistingDirectory(None, tr("Katalogordner wählen"), str(Path.home()))
            if chosen:
                folder = Path(chosen)
    return folder
