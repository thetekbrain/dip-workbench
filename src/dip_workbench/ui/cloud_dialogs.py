"""Ziele zum Hochladen in rclone einrichten, prüfen und entfernen."""

from __future__ import annotations

import threading

from PySide6.QtCore import QEvent, Qt, QUrl, Signal
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (QCheckBox, QComboBox, QDialog, QDialogButtonBox, QHBoxLayout, QLabel, QLineEdit,
                               QListWidget, QListWidgetItem, QMenu, QMessageBox, QProgressBar, QPushButton, QSpinBox)

from .. import cloud
from ..i18n import tr
from .common import Tasks
from .dialogs import _button_box, _ErrorLabel, _fit, _form, _layout
from .theme import CONTROL, GAP
from .widgets import role

_TITLES = {provider.key: provider.title for provider in cloud.PROVIDERS}


class RemotesDialog(QDialog):
    """Liste der Ziele aus rclone, mit Hinzufügen, Prüfen und Entfernen."""

    def __init__(self, tasks: Tasks, parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr("Ziele zum Hochladen"))
        self._tasks = tasks
        self._rclone = cloud.find()
        self._types: dict[str, str] = {}
        self._from_terminal = False
        self._open = True
        self.changed = False
        layout = _layout(self)
        buttons = _button_box()
        if not self._rclone:
            layout.addWidget(QLabel(tr("Zum Hochladen braucht DIP Workbench das freie Programm rclone. Installiere "
                                       "es, zum Beispiel mit Homebrew: brew install rclone. Öffne dieses Fenster "
                                       "danach wieder."), wordWrap=True))
            # Hauptknopf rechts; das Fenster bleibt offen, bis rclone installiert ist
            buttons.addButton(tr("Anleitung öffnen"), QDialogButtonBox.ButtonRole.AcceptRole)
            buttons.accepted.connect(lambda: QDesktopServices.openUrl(QUrl("https://rclone.org/install/")))
        else:
            layout.addWidget(QLabel(tr("Zu diesen Zielen kann der Export hochladen. Die Zugangsdaten speichert "
                                       "rclone, nicht DIP Workbench."), wordWrap=True))
            self._list = QListWidget()
            self._list.setMinimumHeight(5 * CONTROL)
            self._list.itemSelectionChanged.connect(self._update_buttons)
            layout.addWidget(self._list)
            row = QHBoxLayout()
            row.setSpacing(GAP)
            add = QPushButton(tr("Hinzufügen"))
            menu = QMenu(add)
            for provider in cloud.PROVIDERS:
                menu.addAction(provider.title, lambda provider=provider: self._add(provider))
            menu.addSeparator()
            menu.addAction(tr("Anderer Anbieter im Terminal …"), self._in_terminal)
            add.setMenu(menu)
            self._check = QPushButton(tr("Verbindung prüfen"))
            self._check.clicked.connect(self._check_selected)
            self._remove = QPushButton(tr("Entfernen …"))
            self._remove.clicked.connect(self._remove_selected)
            for button in (add, self._check, self._remove):
                button.setAutoDefault(False)  # kein Hauptknopf: Eingabe soll nichts auslösen
                row.addWidget(button)
            row.addStretch(1)
            layout.addLayout(row)
            self._status = role(QLabel(wordWrap=True), "muted")
            self._status.hide()
            layout.addWidget(self._status)
            self._error = _ErrorLabel()
            layout.addWidget(self._error)
            self._update_buttons()
            self._refresh()
        buttons.addButton(tr("Schließen"), QDialogButtonBox.ButtonRole.RejectRole).setAutoDefault(False)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        self.setMinimumWidth(560)
        _fit(self)

    def _refresh(self, select: str = "") -> None:
        rclone = self._rclone
        self._tasks.run(lambda: cloud.remote_types(rclone), lambda types: self._show(types, select))

    def _show(self, types: dict[str, str], select: str) -> None:
        if not self._open:
            return
        select = select or self._selected()
        self._types = types
        self._list.clear()
        for name, kind in types.items():
            item = QListWidgetItem(f"{name}  ·  {_TITLES.get(kind, kind)}")
            item.setData(Qt.ItemDataRole.UserRole, name)
            self._list.addItem(item)
            if name == select:
                self._list.setCurrentItem(item)
        if not types:
            empty = QListWidgetItem(tr("Noch keine Ziele. Füge eines mit „Hinzufügen“ hinzu."))
            empty.setFlags(Qt.ItemFlag.NoItemFlags)
            self._list.addItem(empty)
        self._update_buttons()

    def _selected(self) -> str:
        item = self._list.currentItem()
        return item.data(Qt.ItemDataRole.UserRole) or "" if item and item.isSelected() else ""

    def _update_buttons(self) -> None:
        for button in (self._check, self._remove):
            button.setEnabled(bool(self._selected()))

    def _say(self, text: str) -> None:
        self._error.clear()
        self._status.setText(text)
        self._status.setVisible(bool(text))

    def _add(self, provider: cloud.Provider) -> None:
        dialog = AddRemoteDialog(self._rclone, provider, self._types, self._tasks, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.changed = True
            self._say(tr("„{name}“ ist eingerichtet. Im Export findest du es unter „Wählen …“.", name=dialog.name))
            self._refresh(dialog.name)

    def _check_selected(self) -> None:
        name, rclone = self._selected(), self._rclone
        self._check.setEnabled(False)
        self._say(tr("Prüfe die Verbindung zu „{name}“ …", name=name))

        def done(_) -> None:
            if self._open:
                self._say(tr("Die Verbindung zu „{name}“ klappt.", name=name))
                self._update_buttons()

        def failed(error: Exception) -> None:
            if self._open:
                self._say("")
                self._error.setText(tr("Keine Verbindung zu „{name}“: {error}", name=name, error=error))
                self._update_buttons()
        self._tasks.run(lambda: cloud.check(rclone, name), done, failed)

    def _remove_selected(self) -> None:
        name = self._selected()
        box = QMessageBox(QMessageBox.Icon.Question, tr("Ziel entfernen"), tr("„{name}“ entfernen?", name=name),
                          parent=self)
        box.setInformativeText(tr("Das Ziel verschwindet aus rclone, auch für andere Programme, die rclone nutzen. "
                                  "Deine Dateien beim Anbieter bleiben erhalten."))
        remove = box.addButton(tr("Entfernen"), QMessageBox.ButtonRole.DestructiveRole)
        box.addButton(tr("Abbrechen"), QMessageBox.ButtonRole.RejectRole)
        box.exec()
        if box.clickedButton() is not remove:
            return
        cloud.delete(self._rclone, name)
        self.changed = True
        self._say(tr("„{name}“ ist entfernt.", name=name))
        self._refresh()

    def _in_terminal(self) -> None:
        cloud.configure_in_terminal(self._rclone)
        self._from_terminal = True
        self._say(tr("Richte das Ziel im Terminal ein. Wenn du hierher zurückkommst, erscheint es in der Liste."))

    def changeEvent(self, event) -> None:
        super().changeEvent(event)
        if event.type() == QEvent.Type.ActivationChange and self.isActiveWindow() and self._from_terminal:
            self.changed = True
            self._refresh()

    def done(self, result: int) -> None:
        self._open = False
        super().done(result)


class AddRemoteDialog(QDialog):
    """Formular für ein neues Ziel. Bei Cloud-Diensten meldet man sich im Browser an."""

    _checking = Signal()

    def __init__(self, rclone: str, provider: cloud.Provider, known, tasks: Tasks, parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr("{provider} einrichten", provider=provider.title))
        self._rclone, self._provider, self._known, self._tasks = rclone, provider, known, tasks
        self._cancel = threading.Event()
        self._running = False
        self.name = ""
        layout = _layout(self)
        form = _form()
        self._name = QLineEdit(cloud.suggest_name(provider, known))
        self._name.setToolTip(tr("Unter diesem Namen erscheint das Ziel im Export, etwa als Name:Fotos."))
        form.addRow(tr("Name"), self._name)
        self._inputs: dict[str, QLineEdit | QSpinBox | QCheckBox | QComboBox] = {}
        for field in provider.fields:
            if field.kind == "check":
                widget = QCheckBox(field.label)
                widget.setChecked(field.default == "true")
                form.addRow("", widget)
            else:
                if field.kind == "choice":
                    widget = QComboBox()
                    for value, label in field.choices:
                        widget.addItem(label, value)
                    widget.setCurrentIndex(max(0, widget.findData(field.default)))
                elif field.kind == "number":
                    widget = QSpinBox(minimum=1, maximum=65535, value=int(field.default or 1))
                    widget.setGroupSeparatorShown(False)
                else:
                    widget = QLineEdit(field.default)
                    widget.setPlaceholderText(field.placeholder)
                    if field.kind == "password":
                        widget.setEchoMode(QLineEdit.EchoMode.Password)
                form.addRow(field.label, widget)
            widget.setToolTip(field.hint)
            self._inputs[field.key] = widget
        layout.addLayout(form)
        if provider.browser:
            note = tr("Nach dem Klick auf „Einrichten“ öffnet sich dein Browser. Melde dich dort bei {provider} an "
                      "und erlaube rclone den Zugriff. Danach geht es hier weiter.", provider=provider.title)
        else:
            note = tr("Das Passwort speichert rclone verschleiert in seinen Einstellungen, nicht DIP Workbench.")
        layout.addWidget(role(QLabel(note, wordWrap=True), "muted"))
        self._bar = QProgressBar(minimum=0, maximum=0, textVisible=False)
        self._bar.hide()
        layout.addWidget(self._bar)
        self._status = role(QLabel(wordWrap=True), "muted")
        self._status.hide()
        layout.addWidget(self._status)
        self._error = _ErrorLabel()
        layout.addWidget(self._error)
        buttons = _button_box()
        buttons.addButton(tr("Abbrechen"), QDialogButtonBox.ButtonRole.RejectRole).setAutoDefault(False)
        self._start = buttons.addButton(tr("Einrichten"), QDialogButtonBox.ButtonRole.AcceptRole)
        self._start.setDefault(True)
        buttons.accepted.connect(self._begin)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        self._checking.connect(lambda: self._show_status(tr("Prüfe die Verbindung …")))
        self.setMinimumWidth(560)
        _fit(self)

    def values(self) -> dict[str, str]:
        values = {}
        for key, widget in self._inputs.items():
            if isinstance(widget, QCheckBox):
                values[key] = "true" if widget.isChecked() else "false"
            elif isinstance(widget, QComboBox):
                values[key] = widget.currentData()
            elif isinstance(widget, QSpinBox):
                values[key] = str(widget.value())
            else:
                values[key] = widget.text()
        return values

    def _show_status(self, text: str) -> None:
        self._status.setText(text)
        self._status.setVisible(bool(text))
        _fit(self)

    def _set_running(self, running: bool) -> None:
        self._running = running
        for widget in (self._name, self._start, *self._inputs.values()):
            widget.setEnabled(not running)
        self._bar.setVisible(running)
        if not running:
            self._show_status("")

    def _begin(self) -> None:
        name, values = self._name.text().strip(), self.values()
        problem = cloud.name_problem(name, self._known)
        missing = [field.label for field in self._provider.fields if field.required and not values[field.key].strip()]
        if problem or missing:
            self._error.setText(problem or tr("Bitte „{field}“ ausfüllen.", field=missing[0]))
            _fit(self)
            return
        self._error.clear()
        self._set_running(True)
        self._show_status(tr("Warte auf die Anmeldung im Browser …") if self._provider.browser
                          else tr("Richte „{name}“ ein …", name=name))
        rclone, provider, cancelled = self._rclone, self._provider, self._cancel.is_set

        def work() -> bool:
            if not cloud.create(rclone, name, provider, values, cancelled):
                return False
            if not cancelled():
                self._checking.emit()
            try:
                if not cancelled():
                    cloud.check(rclone, name)
            except Exception:
                cloud.delete(rclone, name)  # ein Ziel ohne Verbindung soll nicht in der Liste stehen bleiben
                raise
            if cancelled():  # erst während der Prüfung abgebrochen: auch dann nichts zurücklassen
                cloud.delete(rclone, name)
                return False
            return True
        self.name = name
        self._tasks.run(work, self._done, self._failed)

    def _done(self, created: bool) -> None:
        self._set_running(False)
        if created and not self._cancel.is_set():
            self.accept()
        else:
            super().reject()

    def _failed(self, error: Exception) -> None:
        self._set_running(False)
        if self._cancel.is_set():
            super().reject()
            return
        text = tr("Einrichten hat nicht geklappt: {error}", error=error)
        tls = self._inputs.get("explicit_tls")
        if isinstance(tls, QCheckBox) and tls.isChecked():
            text += " " + tr("Falls der Server keine Verschlüsselung kann, nimm den Haken bei „Verschlüsselt "
                             "(FTPS)“ heraus.")
        self._error.setText(text)
        _fit(self)

    def reject(self) -> None:
        if self._running:  # rclone beenden; _done schließt das Fenster
            self._cancel.set()
            self._show_status(tr("Breche ab …"))
        else:
            super().reject()
