"""XMP-Aufträge der Reihe nach abarbeiten. Rückfragen gehören immer zur ursprünglichen Auswahl."""

from collections import deque
from pathlib import Path

from PySide6.QtWidgets import QMessageBox

from .. import iptc, sidecars, xmp
from ..i18n import tr


class XmpSync:
    def __init__(self, window):
        self.window = window
        self.queue = deque()
        self.busy = False

    def start(self, paths, *, reading=False, field=None):
        if not paths:
            self.window.statusBar().showMessage(tr("Wähle zuerst Fotos oder Videos aus."), 5000)
            return
        self.queue.append((list(paths), reading, field))
        if not self.busy:
            self._next()

    def _next(self):
        if not self.queue:
            self.busy = False
            return
        self.busy = True
        paths, self.reading, self.field = self.queue.popleft()
        self.paths = iter(paths)
        self.finder = sidecars.Finder()
        self.errors = []
        self.changed = []
        self.skipped = 0
        self.window.statusBar().showMessage(tr("XMP-Dateien werden abgeglichen …"))
        self._continue()

    def _continue(self):
        def work():
            for path in self.paths:
                try:
                    plan = xmp.prepare(self.window.catalog, path, reading=self.reading, field=self.field,
                                       finder=self.finder)
                    if plan.conflicts:
                        return plan
                    if plan.changes:
                        plan.apply(self.window.catalog)
                        self.changed.append(path)
                except Exception as error:
                    self.errors.append(f"{Path(path).name} — {error}")
            return None

        self.window.tasks.run(work, self._confirm)

    def _confirm(self, plan):
        if plan is None:
            if self.changed and self.reading:
                self.window._changed(self.changed)
                self.window._load_library_tree()
            message = tr("XMP · Geändert: {done} · Übersprungen: {skipped} · Fehler: {errors}",
                         done=len(self.changed), skipped=self.skipped, errors=len(self.errors))
            self.window.statusBar().showMessage(message, 8000)
            if self.errors:
                QMessageBox.warning(self.window, tr("XMP-Begleitdateien"), message + "\n\n" + "\n".join(self.errors[:8]))
            self._next()
            return
        names = {"label": tr("Farbe"), "keywords": tr("Schlagwörter"), "imageRating": tr("Bewertung")}
        fields = ", ".join(names[k] if k in names else tr(iptc.FIELDS[k].label) for k in plan.conflicts)
        question = (tr("„{file}“ enthält andere Angaben für {fields}. Die Werte im Katalog ersetzen?",
                       file=plan.target.name, fields=fields) if self.reading else
                    tr("„{file}“ enthält andere Angaben für {fields}. Die Werte in der XMP-Datei ersetzen?",
                       file=plan.target.name, fields=fields))
        answer = QMessageBox.question(self.window, tr("XMP-Begleitdateien"), question,
                                      QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No |
                                      QMessageBox.StandardButton.Cancel, QMessageBox.StandardButton.No)
        if answer == QMessageBox.StandardButton.Yes:
            def save():
                try:
                    plan.apply(self.window.catalog, confirmed=True)
                    self.changed.append(plan.path)
                except Exception as error:
                    self.errors.append(f"{plan.target.name} — {error}")

            self.window.tasks.run(save, lambda _: self._continue())
        else:
            self.skipped += 1
            if answer == QMessageBox.StandardButton.Cancel:
                self.skipped += sum(1 for _ in self.paths)
            self._continue()
