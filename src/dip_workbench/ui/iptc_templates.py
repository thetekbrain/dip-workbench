"""IPTC-Vorlagen verwalten und ihre Änderungen vor dem Anwenden anzeigen."""

import json
from itertools import groupby

from PySide6.QtWidgets import (QComboBox, QDialog, QFormLayout, QHBoxLayout, QLabel, QLineEdit,
                               QMessageBox, QPlainTextEdit, QPushButton, QVBoxLayout)

from .. import iptc, iptc_templates
from ..i18n import tr
from .iptc_editor import RecordButton, text_input
from .theme import GAP, GROUP, IPTC_SIZE, IPTC_TERMS_HEIGHT, ROW

_SETTINGS_KEY = "iptc/templates"


class TemplateDialog(QDialog):
    def __init__(self, settings, has_selection: bool, parent=None):
        super().__init__(parent)
        self.settings = settings
        self.templates = json.loads(settings.value(_SETTINGS_KEY, "{}"))
        self.has_selection = has_selection
        self.setWindowTitle(tr("IPTC-Vorlagen"))
        self.setMinimumWidth(IPTC_SIZE[0])
        layout = QVBoxLayout(self)
        layout.setContentsMargins(GROUP, GROUP, GROUP, GROUP)
        layout.setSpacing(ROW)
        form = QFormLayout()
        form.setSpacing(GAP)
        form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
        form.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapLongRows)
        layout.addLayout(form)

        self.choice = QComboBox()
        self.choice.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.name = QLineEdit()
        form.addRow(tr("Vorlage"), self.choice)
        form.addRow(tr("Vorlagenname"), self.name)
        self.edits = {}
        for key in iptc_templates.FIELDS:
            spec = iptc.FIELDS[key]
            if key == "creatorContactInfo":
                edit = RecordButton(spec, [])
                edit.clicked.connect(self._edit_contact)
            elif key == "usageTerms":
                edit = QPlainTextEdit()
                edit.setTabChangesFocus(True)
                edit.setFixedHeight(IPTC_TERMS_HEIGHT)
                edit.setProperty("iptc", True)
                edit.setAccessibleName(tr(spec.label))
                edit.textChanged.connect(self._update)
            else:
                edit = text_input(spec)
                edit.textChanged.connect(self._update)
            self.edits[key] = edit
            form.addRow(tr(spec.label), edit)
        hint = QLabel(tr("Leere Felder lassen vorhandene Angaben unverändert."), wordWrap=True)
        layout.addWidget(hint)
        actions = QHBoxLayout()
        actions.setSpacing(GAP)
        layout.addLayout(actions)
        self.save = QPushButton(tr("Vorlage speichern"))
        self.delete = QPushButton(tr("Löschen"))
        close = QPushButton(tr("Schließen"))
        self.preview = QPushButton(tr("Vorschau"))
        self.preview.setDefault(True)
        for button in (self.save, self.delete, close):
            button.setAutoDefault(False)
        actions.addWidget(self.save)
        actions.addWidget(self.delete)
        actions.addStretch()
        actions.addWidget(close)
        actions.addWidget(self.preview)
        self.save.clicked.connect(self._save)
        self.delete.clicked.connect(self._delete)
        close.clicked.connect(self.reject)
        self.preview.clicked.connect(self.accept)
        self.choice.currentIndexChanged.connect(self._load)
        self.name.textChanged.connect(self._update)
        self._fill()
        self._load()

    def values(self):
        contact = self.edits["creatorContactInfo"].records
        values = {
            "creator": self.edits["creator"].text().strip(),
            "copyright": self.edits["copyright"].text().strip(),
            "creatorContactInfo": json.dumps(contact, ensure_ascii=False) if contact else "",
            "usageTerms": self.edits["usageTerms"].toPlainText().strip(),
        }
        return {key: value for key, value in values.items() if value}

    def _edit_contact(self):
        self.edits["creatorContactInfo"].change()
        self._update()

    def _update(self):
        has_values = bool(self.values())
        self.save.setEnabled(bool(self.name.text().strip()) and has_values)
        self.delete.setEnabled(self.choice.currentData() in self.templates)
        self.preview.setEnabled(self.has_selection and has_values)

    def _fill(self, name=None):
        self.choice.blockSignals(True)
        self.choice.clear()
        self.choice.addItem(tr("Neue Vorlage"))
        for key in sorted(self.templates, key=str.casefold):
            self.choice.addItem(key, key)
        self.choice.setCurrentIndex(max(0, self.choice.findData(name)))
        self.choice.blockSignals(False)

    def _load(self):
        name = self.choice.currentData()
        values = self.templates.get(name, {})
        self.name.setText(name or "")
        self.edits["creator"].setText(values.get("creator", ""))
        self.edits["copyright"].setText(values.get("copyright", ""))
        self.edits["creatorContactInfo"].set_records(json.loads(values.get("creatorContactInfo", "[]")))
        self.edits["usageTerms"].setPlainText(values.get("usageTerms", ""))
        self._update()

    def _store(self):
        self.settings.setValue(_SETTINGS_KEY, json.dumps(self.templates, ensure_ascii=False))

    def _save(self):
        name = self.name.text().strip()
        values = self.values()
        if name in self.templates and values != self.templates[name]:
            answer = QMessageBox.question(self, tr("IPTC-Vorlagen"), tr("Vorlage „{name}“ ersetzen?", name=name),
                                          defaultButton=QMessageBox.StandardButton.No)
            if answer != QMessageBox.StandardButton.Yes:
                return
        self.templates[name] = values
        self._store()
        self._fill(name)
        self._update()

    def _delete(self):
        name = self.choice.currentData()
        answer = QMessageBox.question(self, tr("IPTC-Vorlagen"), tr("Vorlage „{name}“ löschen?", name=name),
                                      defaultButton=QMessageBox.StandardButton.No)
        if answer == QMessageBox.StandardButton.Yes:
            del self.templates[name]
            self._store()
            self._fill()
            self._load()


class PreviewDialog(QDialog):
    def __init__(self, changes, parent=None, view_only=False):
        super().__init__(parent)
        self.setWindowTitle(tr("IPTC-Vorschau"))
        self.resize(*IPTC_SIZE)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(GROUP, GROUP, GROUP, GROUP)
        layout.setSpacing(ROW)
        paths = {change.path for change in changes}
        count = sum(bool(change.before) for change in changes)
        summary = QLabel(tr("Dateien mit Änderungen – {files:n} · Ersetzungen – {replaced:n}",
                            files=len(paths), replaced=count), wordWrap=True)
        layout.addWidget(summary)
        lines = []
        for path, group in groupby(changes, key=lambda change: change.path):
            lines.append(path)
            for change in group:
                label = tr(iptc.FIELDS[change.field].label)
                before = iptc_templates.display(change.field, change.before, tr) if change.before else tr("Leer")
                after = iptc_templates.display(change.field, change.after, tr)
                lines.extend((label, tr("Vorher – {value}", value=before), tr("Nachher – {value}", value=after)))
                lines.append("")
        preview = QPlainTextEdit("\n".join(lines), readOnly=True)
        preview.setProperty("iptc", True)
        preview.setAccessibleName(tr("IPTC-Vorschau"))
        layout.addWidget(preview)
        actions = QHBoxLayout()
        actions.setSpacing(GAP)
        actions.addStretch()
        cancel = QPushButton(tr("Schließen") if view_only else tr("Abbrechen"))
        cancel.clicked.connect(self.reject)
        actions.addWidget(cancel)
        if view_only:  # aus der Vorschau eines Workflows: Angewendet wird dort
            cancel.setDefault(True)
        else:
            apply = QPushButton(tr("Vorlage anwenden"))
            apply.setDefault(True)
            apply.clicked.connect(self.accept)
            actions.addWidget(apply)
        layout.addLayout(actions)
