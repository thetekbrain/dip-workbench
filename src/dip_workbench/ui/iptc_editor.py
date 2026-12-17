"""Eingabe wiederholbarer IPTC-Strukturen, auch innerhalb anderer Strukturen."""

from PySide6.QtWidgets import (QDialog, QFormLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
                               QScrollArea, QVBoxLayout, QWidget)

from .. import iptc
from ..i18n import tr
from .theme import GAP, GROUP, IPTC_SIZE, PAD, ROW
from .widgets import role, rule


def text_input(spec, value=""):
    edit = QLineEdit(value)
    edit.setAccessibleName(tr(spec.label))
    edit.setMaxLength(max(len(value), edit.maxLength()))
    if spec.array:
        edit.setPlaceholderText(tr("Mit Semikolon trennen"))
    elif spec.kind == "date-time":
        edit.setPlaceholderText(tr("JJJJ-MM-TT"))
    elif spec.kind == "uri":
        edit.setPlaceholderText(tr("URI"))
    edit.setProperty("hint", edit.placeholderText())
    edit.setToolTip(value or edit.placeholderText())
    edit.textChanged.connect(lambda text: edit.setToolTip(text or edit.placeholderText()))
    return edit


class RecordButton(QPushButton):
    def __init__(self, spec, records):
        super().__init__()
        self.spec = spec
        self.setAccessibleName(tr(spec.label))
        self.set_records(records)
        self.setAutoDefault(False)

    def set_records(self, records, mixed=False):
        self.records = records
        self.setText(tr("Verschieden") if mixed else tr("Bearbeiten ({count}) …", count=len(records))
                     if records else tr("Hinzufügen …"))

    def change(self):
        dialog = RecordDialog(self.spec, self.records, self)
        if dialog.exec():
            records = dialog.values()
            if records != self.records:
                self.set_records(records)
                return True
        return False


class RecordDialog(QDialog):
    def __init__(self, spec, records, parent=None):
        super().__init__(parent)
        self.spec = spec
        self.setWindowTitle(tr(spec.label))
        self.resize(*IPTC_SIZE)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(GROUP, GROUP, GROUP, GROUP)
        layout.setSpacing(ROW)
        self.scroll = QScrollArea(widgetResizable=True)
        body = QWidget()
        self.rows = QVBoxLayout(body)
        self.rows.setContentsMargins(0, 0, PAD, 0)
        self.rows.setSpacing(ROW)
        self.rows.addStretch()
        self.scroll.setWidget(body)
        layout.addWidget(self.scroll)
        self.entries = {}
        for record in records or [{}]:
            self.add_record(record)
        actions = QHBoxLayout()
        actions.setSpacing(GAP)
        if spec.array:
            add = QPushButton(tr("Weiterer Eintrag"))
            add.clicked.connect(self._append)
            add.setAutoDefault(False)
            actions.addWidget(add)
        actions.addStretch()
        cancel = QPushButton(tr("Abbrechen"))
        cancel.clicked.connect(self.reject)
        actions.addWidget(cancel)
        save = QPushButton(tr("Übernehmen"))
        save.setDefault(True)
        save.clicked.connect(self.accept)
        actions.addWidget(save)
        layout.addLayout(actions)

    def _append(self):
        box = self.add_record({})
        self.rows.activate()
        self.scroll.ensureWidgetVisible(next(iter(self.entries[box].values())))

    def add_record(self, record):
        box = QWidget()
        form = QFormLayout(box)
        form.setContentsMargins(0, 0, 0, 0)
        form.setSpacing(GAP)
        form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
        form.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapLongRows)
        edits = self.entries[box] = {}
        for key, spec in iptc.STRUCTURES[self.spec.kind].items():
            if spec.kind in iptc.STRUCTURES:
                edit = RecordButton(spec, record.get(key, []))
                edit.clicked.connect(edit.change)
            else:
                edit = text_input(spec, record.get(key, ""))
            edits[key] = edit
            form.addRow(role(QLabel(tr(spec.label)), "muted"), edit)
        remove = QPushButton(tr("Eintrag entfernen"))
        remove.setAutoDefault(False)
        remove.clicked.connect(lambda: self._remove(box))
        form.addRow(remove)
        form.addRow(rule())
        self.rows.insertWidget(self.rows.count() - 1, box)
        return box

    def _remove(self, box):
        del self.entries[box]
        box.deleteLater()
        if not self.entries:
            self.add_record({})

    def values(self):
        result = []
        for edits in self.entries.values():
            record = {}
            for key, edit in edits.items():
                value = edit.records if isinstance(edit, RecordButton) else edit.text().strip()
                if value:
                    record[key] = value
            if record:
                result.append(record)
        return result
