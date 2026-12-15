"""Dialoge: Umbenennen, Zusatzdaten laden, Bibliotheksordner."""

from __future__ import annotations

import json
import os
import threading
from datetime import datetime
from pathlib import Path

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (QPlainTextEdit, QCheckBox, QComboBox, QDialog, QDialogButtonBox, QFileDialog,
                               QFormLayout, QHBoxLayout, QInputDialog, QLabel, QLineEdit, QListWidget,
                               QMessageBox, QProgressBar, QPushButton, QSizePolicy, QSpinBox,
                               QVBoxLayout, QWidget)

from .. import assets, batch, i18n, redate
from ..catalog import Catalog
from ..i18n import tr
from .common import Tasks
from .theme import CONTROL, GAP, GROUP, PAD, ROW
from .widgets import FlowLayout, natural_scrolling, role

_PATTERN_HELP = (tr("Platzhalter: {name}, {datum}, {zeit}, {jahr}, {monat}, {tag}, {kamera}, {n:3} "
                 "(Nummer mit 3 Stellen), {tagnr:3} (Nummer je Tag). {datum:kurz} und {zeit:kurz} "
                 "ohne Trennstriche."))


class _ErrorLabel(QLabel):
    """Fehlermeldung, die nur Platz belegt, wenn es etwas zu melden gibt."""

    def __init__(self):
        super().__init__(wordWrap=True)
        role(self, "error")
        self.hide()

    def setText(self, text: str) -> None:
        super().setText(text)
        self.setVisible(bool(text))

    def clear(self) -> None:
        self.setText("")


def _layout(dialog: QDialog) -> QVBoxLayout:
    layout = QVBoxLayout(dialog)
    layout.setContentsMargins(GROUP, GROUP, GROUP, GROUP)
    layout.setSpacing(PAD)
    return layout


def _fit(dialog: QDialog) -> None:
    """Höhe an den umbrochenen Text anpassen; Qt schätzt sie sonst für eine andere Breite."""
    dialog.layout().activate()
    width = max(dialog.width() if dialog.isVisible() else 0, dialog.minimumWidth())
    dialog.resize(width, dialog.layout().heightForWidth(width))


def _button_box() -> QDialogButtonBox:
    box = QDialogButtonBox()
    box.layout().setSpacing(GAP)
    return box


class _Form(QFormLayout):
    def addRow(self, label, *field) -> None:
        if field and label and isinstance(label, str):
            label = QLabel(label)
            label.setMinimumHeight(CONTROL)  # steht mittig neben dem Feld
        super().addRow(label, *field)


def _form(parent=None) -> QFormLayout:
    form = _Form(parent)
    form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.ExpandingFieldsGrow)
    form.setLabelAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
    form.setFormAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    form.setHorizontalSpacing(PAD)
    form.setVerticalSpacing(ROW)
    return form


# Bausteine für Namensmuster: Beschriftung -> Platzhalter
_BLOCKS = {tr("Alter Name"): "{name}", tr("Datum"): "{datum}", tr("Datum kurz"): "{datum:kurz}",
           tr("Uhrzeit"): "{zeit}", tr("Uhrzeit kurz"): "{zeit:kurz}", tr("Jahr"): "{jahr}", tr("Monat"): "{monat}",
           tr("Tag"): "{tag}", tr("Nummer"): "{n:3}", tr("Nummer je Tag"): "{tagnr:3}", tr("Kamera"): "{kamera}"}
_TEMPLATES = {tr("Datum und Uhrzeit"): "{datum}_{zeit}",
              tr("Datum und Uhrzeit, kurz"): "{datum:kurz}_{zeit:kurz}",
              tr("Datum und Nummer je Tag"): "{datum}_{tagnr:3}",
              tr("Datum, Uhrzeit und alter Name"): "{datum}_{zeit}_{name}",
              tr("Datum, Uhrzeit und Kamera"): "{datum}_{zeit}_{kamera}"}


_BLOCKS = {name: batch.localize(block) for name, block in _BLOCKS.items()}
_TEMPLATES = {name: batch.localize(pattern) for name, pattern in _TEMPLATES.items()}


class RenameDialog(QDialog):
    """Umbenennen nach Muster, mit Bausteinen, Vorlagen und Vorschau."""

    _progress = Signal(int, int)

    def __init__(self, paths: list[str], tasks: Tasks, settings, parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr("Umbenennen") if len(paths) == 1 else tr("{n} Dateien umbenennen", n=len(paths)))
        self._settings = settings
        self._stop = threading.Event()
        self._sources: list[batch.Source] = []
        self._occupied: set[str] = set()
        self.plan: list[tuple[str, str]] = []
        single = len(paths) == 1
        self._own: dict[str, str] = json.loads(settings.value("rename/templates", "{}"))
        # Geschweifte Klammern im Namen würden sonst als Platzhalter gelesen
        stem = Path(paths[0]).stem
        first = ("{name}" if "{" in stem else stem) if single else \
            batch.localize(settings.value("rename/pattern", _TEMPLATES[tr("Datum und Uhrzeit")]))
        self._pattern = QLineEdit(first)
        self._template = QComboBox()
        self._template.activated.connect(self._use_template)
        self._save = QPushButton(tr("Speichern …"))
        self._save.setToolTip(tr("Das aktuelle Muster als eigene Vorlage speichern"))
        self._save.clicked.connect(self._save_template)
        self._delete = QPushButton(tr("Löschen"))
        self._delete.setToolTip(tr("Diese eigene Vorlage löschen"))
        self._delete.clicked.connect(self._delete_template)
        templates = QHBoxLayout()
        templates.setSpacing(GAP)
        templates.addWidget(self._template, 1)
        templates.addWidget(self._save)
        templates.addWidget(self._delete)
        blocks = QWidget()
        flow = FlowLayout(6)
        blocks.setLayout(flow)
        policy = QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        policy.setHeightForWidth(True)
        blocks.setSizePolicy(policy)
        for name, block in _BLOCKS.items():
            button = QPushButton(name, autoDefault=False, focusPolicy=Qt.FocusPolicy.NoFocus)
            button.setToolTip(tr("{block} an der Schreibmarke einfügen", block=block))
            button.clicked.connect(lambda _=False, b=block: (self._pattern.insert(b),
                                                              self._pattern.setFocus()))
            flow.addWidget(button)
        blocks.ensurePolished()
        blocks.setFixedHeight(flow.heightForWidth(500))  # sonst plant Qt einen Baustein je Zeile ein
        self._start = QSpinBox(minimum=0, maximum=999999, value=1)
        self._order = QComboBox()
        self._order.addItem(tr("Aufnahmedatum"), True)
        self._order.addItem(tr("Reihenfolge im Fenster"), False)
        self._preview = QListWidget()
        natural_scrolling(self._preview)
        self._preview.setMinimumHeight(200)
        self._error = _ErrorLabel()
        form = _form()
        form.addRow(tr("Vorlage"), templates)
        form.addRow(tr("Neuer Name"), self._pattern)
        form.addRow(tr("Bausteine"), blocks)
        if not single:
            numbering = QHBoxLayout()
            numbering.setSpacing(GAP)
            numbering.addWidget(self._order, 1)
            numbering.addWidget(QLabel(tr("ab")))
            numbering.addWidget(self._start)
            form.addRow(tr("Nummerieren nach"), numbering)
        self._hint = role(QLabel(wordWrap=True), "muted")
        self._buttons = _button_box()
        self._ok = self._buttons.addButton(tr("Umbenennen"), QDialogButtonBox.ButtonRole.AcceptRole)
        self._buttons.addButton(tr("Abbrechen"), QDialogButtonBox.ButtonRole.RejectRole)
        self._buttons.accepted.connect(self.accept)
        self._buttons.rejected.connect(self.reject)
        for button in (self._save, self._delete):
            button.setAutoDefault(False)
        layout = _layout(self)
        layout.addLayout(form)
        layout.addWidget(self._preview, 1)
        layout.addWidget(self._hint)
        layout.addWidget(self._error)
        layout.addWidget(self._buttons)
        self.setMinimumWidth(680)
        self.resize(680, 600)
        self._fill_templates()
        self._pattern.textChanged.connect(self._update)
        self._start.valueChanged.connect(self._update)
        self._order.currentIndexChanged.connect(self._update)
        self._pattern.selectAll()
        self._pattern.setFocus()
        self._ok.setEnabled(False)
        self._hint.setText(tr("Aufnahmedaten werden gelesen …"))
        self._progress.connect(lambda n, total: self._hint.setText(
            tr("Aufnahmedaten werden gelesen: {n} von {total}", n=n, total=total)))
        tasks.run(lambda: self._read(paths), self._loaded, lambda e: self._error.setText(str(e)))

    def _read(self, paths: list[str]):
        sources = []
        for number, path in enumerate(paths, 1):
            if self._stop.is_set():
                return None
            self._progress.emit(number, len(paths))
            sources.append(batch.read_source(path))
        return sources, batch.occupied(paths)

    def _loaded(self, result) -> None:
        if result and not self._stop.is_set():
            self._sources, self._occupied = result
            self._update()

    def _fill_templates(self) -> None:
        self._template.clear()
        self._template.addItem(tr("Eigenes Muster"), "")
        for name, pattern in {**_TEMPLATES, **self._own}.items():
            self._template.addItem(name, pattern)
        self._match_template()

    def _match_template(self) -> None:
        self._template.setCurrentIndex(max(0, self._template.findData(self._pattern.text())))
        self._delete.setEnabled(self._template.currentText() in self._own)

    def _use_template(self, index: int) -> None:
        if pattern := self._template.itemData(index):
            self._pattern.setText(pattern)
        self._pattern.setFocus()

    def _save_template(self) -> None:
        name, ok = QInputDialog.getText(self, tr("Vorlage speichern"), tr("Name der Vorlage:"))
        name = name.strip()
        if not ok or not name:
            return
        if name in _TEMPLATES or name == tr("Eigenes Muster"):
            QMessageBox.information(self, tr("Vorlage speichern"), tr("Dieser Name gehört schon zu einer "
                                    "mitgelieferten Vorlage."))
            return
        self._own[name] = self._pattern.text()
        self._store_templates()

    def _delete_template(self) -> None:
        self._own.pop(self._template.currentText(), None)
        self._store_templates()

    def _store_templates(self) -> None:
        self._settings.setValue("rename/templates", json.dumps(self._own, ensure_ascii=False))
        self._fill_templates()

    def _update(self) -> None:
        self._match_template()
        if not self._sources:
            return
        self._preview.clear()
        pattern = self._pattern.text()
        try:
            self.plan = batch.plan_rename(self._sources, pattern, self._start.value(),
                                          self._order.currentData(), self._occupied)
        except (ValueError, OSError) as error:
            self.plan = []
            self._error.setText(str(error))
        else:
            self._error.clear()
            self._preview.addItems([f"{os.path.basename(a)}  →  {os.path.basename(b)}"
                                    for a, b in self.plan[:500]])
        changed = sum(a != b for a, b in self.plan)
        untimed = sum(not s.has_time for s in self._sources)
        hint = tr("{changed} von {n} Dateien bekommen einen neuen Namen.", changed=changed, n=len(self._sources))
        if untimed and ("{zeit" in pattern or "{time" in pattern):
            hint += (tr(" Bei {untimed} ist die Uhrzeit unbekannt. Dort steht stattdessen eine Nummer, die "
                        "jeden Tag bei 001 beginnt.",
                        untimed=untimed))
        self._hint.setText(hint)
        self._ok.setEnabled(bool(changed))

    def accept(self) -> None:
        if len(self._sources) > 1:
            self._settings.setValue("rename/pattern", self._pattern.text())
        super().accept()

    def reject(self) -> None:
        self._stop.set()
        super().reject()


class DateDialog(QDialog):
    """Datum aus dem Dateinamen in Dateien ohne Aufnahmedatum schreiben, mit Vorschau."""

    _progress = Signal(str, int, int)

    def __init__(self, paths: list[str], catalog: Catalog, tasks: Tasks, parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr("Datum aus Dateinamen schreiben"))
        self._catalog, self._tasks = catalog, tasks
        self._stop = threading.Event()
        self._running = False
        self.plan: list[tuple[str, datetime]] = []
        self.written: list[str] = []
        self._summary = QLabel(tr("Dateien werden geprüft …"), wordWrap=True)
        self._preview = QListWidget()
        natural_scrolling(self._preview)
        hint = QLabel(tr("Das Datum wird dauerhaft in deine Originaldateien geschrieben. Bild und Ton "
                      "bleiben unverändert. Steht keine Uhrzeit im Namen, wird 12:00 Uhr als Platzhalter eingetragen."),
                      wordWrap=True)
        role(hint, "muted")
        self._error = _ErrorLabel()
        buttons = _button_box()
        self._ok = buttons.addButton(tr("Schreiben"), QDialogButtonBox.ButtonRole.AcceptRole)
        self._ok.setEnabled(False)
        self._close = buttons.addButton(tr("Abbrechen"), QDialogButtonBox.ButtonRole.RejectRole)
        buttons.accepted.connect(self._write)
        buttons.rejected.connect(self.reject)
        layout = _layout(self)
        for widget in (self._summary, self._preview, hint, self._error, buttons):
            layout.addWidget(widget)
        self.setMinimumWidth(560)
        self._progress.connect(lambda text, n, total: self._summary.setText(
            tr("{text}: {n} von {total}", text=text, n=n, total=total)))
        tasks.run(lambda: self._examine(paths), self._show_plan, self._failed)

    def _examine(self, paths: list[str]):
        plan, unsupported = [], 0
        for number, path in enumerate(paths, 1):
            if self._stop.is_set():
                break
            self._progress.emit(tr("Dateien werden geprüft"), number, len(paths))
            if found := redate.missing_date(path):
                if redate.writable(path):
                    plan.append((path, *found))
                else:
                    unsupported += 1
        return plan, unsupported, len(paths)

    def _show_plan(self, result) -> None:
        plan, unsupported, total = result
        self.plan = [(path, taken) for path, taken, _ in plan]
        text = (tr("{n} von {total} Dateien haben kein Aufnahmedatum, aber eins im Namen.", n=len(plan), total=total)
                if plan else tr("Bei {total} geprüften Dateien gibt es nichts zu ergänzen.", total=total))
        if unsupported:
            text += (tr(" {unsupported} weitere sind weder JPEG noch MP4 oder MOV. Sie bleiben unverändert, "
                        "die Bibliothek verwendet trotzdem das Datum aus dem Namen.",
                        unsupported=unsupported))
        self._summary.setText(text)
        self._preview.addItems([
            f"{os.path.basename(path)}  →  {i18n.when(taken)}"
            + ("" if has_time else tr("  (12 Uhr als Platzhalter)")) for path, taken, has_time in plan])
        self._ok.setText(tr("In {n} Dateien schreiben", n=len(plan)))
        self._ok.setEnabled(bool(plan))

    def _write(self) -> None:
        self._running = True
        self._ok.setEnabled(False)
        self._close.setText(tr("Anhalten"))

        def work():
            written, errors = [], []
            for number, (path, taken) in enumerate(self.plan, 1):
                if self._stop.is_set():
                    break
                self._progress.emit(tr("Datum wird geschrieben"), number, len(self.plan))
                try:
                    redate.write(path, taken)
                    self._catalog.redated(path, taken.isoformat(" ", "seconds"))
                    written.append(path)
                except Exception as error:
                    errors.append(f"{os.path.basename(path)}: {error}")
            return written, errors

        self._tasks.run(work, self._finished, self._failed)

    def _finished(self, result) -> None:
        self._running = False
        self.written, errors = result
        self._close.setText(tr("Schließen"))
        self._summary.setText(tr("Datum in {written_count} von {plan_count} Dateien geschrieben.",
                                 written_count=len(self.written), plan_count=len(self.plan)))
        if errors:
            self._error.setText(tr("Nicht geändert:\n") + "\n".join(errors[:10]))

    def _failed(self, error: Exception) -> None:
        self._running = False
        self._error.setText(str(error))

    def reject(self) -> None:
        self._stop.set()
        if not self._running:  # sonst erst die laufende Datei abschließen
            super().reject()


class DownloadDialog(QDialog):
    """KI-Modelle und Ortsdatenbank nach ausdrücklicher Auswahl laden."""

    _progress = Signal(str, int)

    def __init__(self, directory: Path, tasks: Tasks, parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr("KI-Modelle und Ortsdaten"))
        self._dir, self._tasks = directory, tasks
        self._cancel = threading.Event()
        self._queue: list[str] = []
        self.changed = False
        layout = _layout(self)
        layout.addWidget(QLabel(tr("Diese Daten werden einmalig heruntergeladen. Danach arbeitet alles "
                                "lokal, deine Bilder verlassen den Rechner nicht."), wordWrap=True))
        self._rows: dict[str, tuple[QCheckBox, QProgressBar]] = {}
        for key, bundle in assets.BUNDLES.items():
            present = assets.available(directory, key)
            check = QCheckBox(f"{bundle.title} ({bundle.size / 1e6:.0f} MB)"
                              + (tr(" – vorhanden") if present else ""))
            check.setChecked(present)  # Vorhandenes angehakt und ausgegraut, Neues nur nach ausdrücklicher Wahl
            check.setEnabled(not present)
            detail = QLabel(tr("Dateien: {files}\nQuelle: {source}\nLizenz: {license}",
                               files=', '.join(f.url.rsplit('/', 1)[1] for f in bundle.files), source=bundle.source,
                               license=bundle.license), wordWrap=True)
            role(detail, "muted")
            detail.setContentsMargins(GROUP, 0, 0, 0)
            bar = QProgressBar(maximum=1000)
            bar.hide()
            block = QVBoxLayout()
            block.setSpacing(GAP)
            for widget in (check, detail, bar):
                block.addWidget(widget)
            layout.addLayout(block)
            self._rows[key] = (check, bar)
        self._error = _ErrorLabel()
        layout.addWidget(self._error)
        buttons = _button_box()
        self._start = buttons.addButton(tr("Herunterladen"), QDialogButtonBox.ButtonRole.AcceptRole)
        buttons.addButton(tr("Schließen"), QDialogButtonBox.ButtonRole.RejectRole)
        buttons.accepted.connect(self._begin)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        for check, _ in self._rows.values():
            check.toggled.connect(self._update_enabled)
        self._progress.connect(self._show_progress)
        self.setMinimumWidth(560)
        _fit(self)
        self._update_enabled()

    def _update_enabled(self) -> None:
        self._start.setEnabled(any(c.isEnabled() and c.isChecked() for c, _ in self._rows.values()))

    def _begin(self) -> None:
        self._error.clear()
        self._start.setEnabled(False)
        self._queue = [k for k, (c, _) in self._rows.items() if c.isEnabled() and c.isChecked()]
        self._next()

    def _next(self) -> None:
        if not self._queue:
            self._update_enabled()
            return
        key = self._queue[0]
        self._rows[key][1].show()
        self._tasks.run(
            lambda: assets.download(self._dir, key, lambda n: self._progress.emit(key, n),
                                    self._cancel.is_set),
            self._finished, self._failed)

    def _finished(self, complete: bool) -> None:
        if not complete:
            return
        key = self._queue.pop(0)
        check, bar = self._rows[key]
        bar.hide()
        check.setText(tr("{title} – vorhanden", title=assets.BUNDLES[key].title))
        check.setEnabled(False)
        self.changed = True
        self._next()

    def _failed(self, error: Exception) -> None:
        self._rows[self._queue[0]][1].hide()
        self._queue = []
        self._error.setText(tr("Download fehlgeschlagen: {error}", error=error))
        self._update_enabled()

    def _show_progress(self, key: str, received: int) -> None:
        self._rows[key][1].setValue(min(1000, round(1000 * received / assets.BUNDLES[key].size)))

    def reject(self) -> None:
        self._cancel.set()
        super().reject()


class LibraryDialog(QDialog):
    def __init__(self, catalog: Catalog, parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr("Bibliotheksordner"))
        self._catalog = catalog
        self._list = QListWidget()
        natural_scrolling(self._list)
        add, remove = QPushButton(tr("Ordner hinzufügen …")), QPushButton(tr("Entfernen"))
        add.clicked.connect(self._add)
        remove.clicked.connect(self._remove)
        row = QHBoxLayout()
        row.setSpacing(GAP)
        row.addWidget(add)
        row.addWidget(remove)
        row.addStretch(1)
        buttons = _button_box()
        buttons.addButton(tr("Fertig"), QDialogButtonBox.ButtonRole.AcceptRole)
        buttons.accepted.connect(self.accept)
        layout = _layout(self)
        layout.addWidget(QLabel(tr("Bilder in diesen Ordnern und ihren Unterordnern erscheinen in "
                                "Zeitleiste, Personen, Orten, Karte und Suche. Die Dateien bleiben, "
                                "wo sie sind."), wordWrap=True))
        layout.addWidget(self._list)
        layout.addLayout(row)
        layout.addWidget(buttons)
        self.setMinimumWidth(520)
        self._reload()

    def _reload(self) -> None:
        self._list.clear()
        self._list.addItems(self._catalog.roots())

    def _add(self) -> None:
        folder = QFileDialog.getExistingDirectory(self, tr("Ordner hinzufügen"), str(Path.home()))
        if folder:
            self._catalog.include_root(str(Path(folder)))
            self._reload()

    def _remove(self) -> None:
        if item := self._list.currentItem():
            self._catalog.remove_root(item.text())
            self._reload()


def license_text() -> str:
    """In der App die Lizenzen aller Teile (packaging/licenses.py), beim Start aus dem Quelltext nur die eigene."""
    package = Path(__file__).parent.parent
    for file in (package / "licenses.txt", package.parent.parent / "LICENSE"):
        if file.exists():
            return file.read_text()
    return "https://www.gnu.org/licenses/gpl-3.0.html"


class LicenseDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr("Lizenzen"))
        text = QPlainTextEdit(license_text(), readOnly=True)
        text.setAccessibleName(tr("Lizenzen"))
        buttons = _button_box()
        buttons.addButton(tr("Schließen"), QDialogButtonBox.ButtonRole.RejectRole)
        buttons.rejected.connect(self.reject)
        layout = _layout(self)
        layout.addWidget(text, 1)
        layout.addWidget(buttons)
        self.resize(760, 600)
