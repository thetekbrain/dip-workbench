"""Eingabe von Bedingungen (UND, ODER, NICHT) und der Regeln für „In Ordner verschieben“ (WENN, DANN, SONST)."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from pathlib import Path

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (QCheckBox, QComboBox, QDialog, QDialogButtonBox, QFileDialog, QHBoxLayout, QLabel,
                               QLineEdit, QPushButton, QSpinBox, QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget)

from .. import batch, catalog, iptc, workflows
from ..i18n import tr
from ..workflows import Condition, Move, Rule
from .theme import GAP, GROUP, PAD, TIGHT
from .widgets import IconButton, natural_scrolling, role

FIELD_NAMES = {"kind": tr("Art"), "rating": tr("Sterne"), "label": tr("Farbe"), "camera": tr("Kamera"),
               "year": tr("Jahr"), "tag": tr("Schlagwort"), "name": tr("Dateiname"),
               "lens": tr("Objektiv"), "iptc": tr("Bildtext")}
OP_NAMES = {"ge": tr("mindestens"), "le": tr("höchstens"), "eq": tr("genau"), "is": tr("ist"),
            "contains": tr("enthält"), "has": tr("vorhanden"), "present": tr("ausgefüllt")}
KIND_NAMES = {"photo": tr("Foto"), "raw": tr("RAW"), "video": tr("Video")}
_DEFAULTS = {"kind": "video", "rating": 4, "label": 1, "camera": "", "year": date.today().year, "tag": "",
             "name": "", "lens": "", "iptc": ""}
_TEXTS = ("tag", "camera", "lens", "iptc")  # Felder mit Vorschlägen aus dem Katalog


def text_names() -> dict[str, str]:
    return {key: tr(iptc.FIELDS[key].label) for key in workflows.TEXT_FIELDS}


def _row() -> QHBoxLayout:
    row = QHBoxLayout()
    row.setContentsMargins(0, 0, 0, 0)
    row.setSpacing(GAP)
    return row


def _combo(items: dict, current) -> QComboBox:
    box = QComboBox()
    box.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToContents)
    for value, text in items.items():
        box.addItem(text, value)
    box.setCurrentIndex(max(0, box.findData(current)))
    return box


class ConditionsEditor(QWidget):
    """Bedingungen untereinander. Jede ab der zweiten ist mit UND oder ODER an die vorige geknüpft."""

    changed = Signal(bool)  # True: Aufbau geändert, die Karten werden neu gezeichnet

    def __init__(self, conditions: tuple[Condition, ...], first: str, suggest=None, parent=None):
        super().__init__(parent)
        self._conditions = list(conditions)
        self._suggest = suggest  # (Feld, Bildtext) -> bisher vergebene Werte
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(GAP)
        for index, condition in enumerate(self._conditions):
            layout.addLayout(self._lines(index, condition, first))
        add = QPushButton(tr("Bedingung hinzufügen"), autoDefault=False)
        add.clicked.connect(self._add)
        layout.addWidget(add, alignment=Qt.AlignmentFlag.AlignLeft)

    def conditions(self) -> tuple[Condition, ...]:
        return tuple(self._conditions)

    def _set(self, index: int, structural: bool = False, **changes) -> None:
        self._conditions[index] = replace(self._conditions[index], **changes)
        self.changed.emit(structural)

    def _add(self) -> None:
        self._conditions.append(Condition())
        self.changed.emit(True)

    def _remove(self, index: int) -> None:
        self._conditions.pop(index)
        self.changed.emit(True)

    def _lines(self, index: int, condition: Condition, first: str) -> QVBoxLayout:
        lines = QVBoxLayout()
        lines.setSpacing(TIGHT)
        top = _row()
        if index:
            join = _combo({"and": tr("UND"), "or": tr("ODER")}, condition.join)
            join.setToolTip(tr("UND bindet stärker als ODER: „A UND B ODER C“ heißt „(A und B) oder C“."))
            join.currentIndexChanged.connect(lambda _=0, box=join: self._set(index, join=box.currentData()))
            top.addWidget(join)
        else:
            top.addWidget(QLabel(first))
        field = _combo(FIELD_NAMES, condition.field)
        field.currentIndexChanged.connect(lambda _=0, box=field: self._set(
            index, True, field=box.currentData(),
            op="present" if box.currentData() == "iptc" else workflows.FIELDS[box.currentData()][0],
            value=_DEFAULTS[box.currentData()], key="copyright" if box.currentData() == "iptc" else ""))
        top.addWidget(field, 1)
        if condition.field == "iptc":
            key = _combo(text_names(), condition.key)
            # Schmal genug für die Zeile; lange Namen wie „Verfasser der Beschreibung“ zeigt der Tooltip
            key.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
            key.setMinimumContentsLength(8)
            key.setToolTip(key.currentText())
            key.currentIndexChanged.connect(lambda _=0, box=key: self._set(index, True, key=box.currentData()))
            top.addWidget(key, 1)
        ops = workflows.FIELDS[condition.field]
        if len(ops) > 1:
            op = _combo({key: OP_NAMES[key] for key in ops}, condition.op)
            # „ausgefüllt“ braucht kein Wertfeld: Wechsel dorthin baut die Zeile neu
            op.currentIndexChanged.connect(lambda _=0, box=op: self._set(
                index, condition.field == "iptc", op=box.currentData()))
            top.addWidget(op)
        else:
            top.addWidget(QLabel(OP_NAMES[ops[0]]))
        lines.addLayout(top)
        bottom = _row()
        negate = QCheckBox(tr("NICHT"), checked=condition.negate)
        negate.setToolTip(tr("Trifft zu, wenn die Bedingung nicht erfüllt ist"))
        negate.toggled.connect(lambda checked: self._set(index, negate=checked))
        bottom.addWidget(negate)
        bottom.addWidget(self._value(index, condition), 1)
        bottom.addWidget(IconButton("close", tr("Bedingung entfernen"), lambda: self._remove(index)))
        lines.addLayout(bottom)
        return lines

    def _value(self, index: int, condition: Condition) -> QWidget:
        match condition.field:
            case "kind":
                box = _combo(KIND_NAMES, condition.value)
            case "label":
                box = _combo({0: tr("Keine"), **{k: tr(v) for k, v in catalog.LABELS.items()}}, condition.value)
            case "rating" | "year":
                box = QSpinBox(minimum=0, maximum=5) if condition.field == "rating" else \
                    QSpinBox(minimum=1900, maximum=2100)
                box.setValue(int(condition.value))
                box.valueChanged.connect(lambda value: self._set(index, value=value))
                return box
            case _ if condition.op == "present":
                return QWidget()  # ohne Wert
            case field if field in _TEXTS and self._suggest:
                box = QComboBox(editable=True)
                box.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
                box.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
                box.addItems(self._suggest(field, condition.key))
                box.setEditText(str(condition.value))
                box.lineEdit().setPlaceholderText(FIELD_NAMES[field])
                box.setToolTip(tr("Auswählen oder eintippen"))
                box.editTextChanged.connect(lambda text: self._set(index, value=text))
                return box
            case _:
                edit = QLineEdit(str(condition.value), placeholderText=FIELD_NAMES[condition.field])
                edit.textChanged.connect(lambda text: self._set(index, value=text))
                return edit
        box.currentIndexChanged.connect(lambda _=0, b=box: self._set(index, value=b.currentData()))
        return box


class MoveEditor(QWidget):
    """Zielordner, Regeln WENN … DANN Ordner, dazu ein SONST-Ordner."""

    changed = Signal(str, bool)  # Baustein als JSON, Aufbau geändert

    def __init__(self, move: Move, suggest=None, parent=None):
        super().__init__(parent)
        self._move = move
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(GAP)
        root = _row()
        self._root = QLineEdit(move.root, placeholderText=tr("Zielordner wählen"), readOnly=True)
        self._root.setToolTip(move.root)
        root.addWidget(self._root, 1)
        choose = QPushButton(tr("Wählen …"), autoDefault=False)
        choose.setToolTip(tr("Zielordner"))
        choose.clicked.connect(self._choose)
        root.addWidget(choose)
        layout.addLayout(root)
        for number, rule in enumerate(move.rules):
            head = _row()
            head.addWidget(role(QLabel(tr("Regel {n}", n=number + 1)), "muted"), 1)
            head.addWidget(IconButton("close", tr("Regel entfernen"), lambda i=number: self._remove(i)))
            layout.addLayout(head)
            conditions = ConditionsEditor(rule.conditions, tr("WENN"), suggest)
            conditions.changed.connect(lambda structural, i=number, editor=conditions: self._update(
                structural, rules=self._with_rule(i, conditions=editor.conditions())))
            layout.addWidget(conditions)
            then = _row()
            then.addWidget(QLabel(tr("DANN")))
            pattern = QLineEdit(rule.pattern, placeholderText=tr("Ordner, etwa {example}", example=batch.localize("{jahr}/{monat}")))
            pattern.textChanged.connect(lambda text, i=number: self._update(
                False, rules=self._with_rule(i, pattern=text)))
            then.addWidget(pattern, 1)
            layout.addLayout(then)
        add = QPushButton(tr("Regel hinzufügen"), autoDefault=False)
        add.setToolTip(tr("Dateien, auf die Bedingungen zutreffen, in einen eigenen Ordner legen"))
        add.clicked.connect(lambda: self._update(True, rules=(*self._move.rules, Rule(
            (Condition(),), batch.localize("{jahr}")))))
        layout.addWidget(add, alignment=Qt.AlignmentFlag.AlignLeft)
        otherwise = _row()
        otherwise.addWidget(QLabel(tr("SONST") if move.rules else tr("Ordner")))
        self._otherwise = QLineEdit(move.otherwise, placeholderText=tr("Leer: nicht verschieben"))
        self._otherwise.textChanged.connect(lambda text: self._update(False, otherwise=text))
        otherwise.addWidget(self._otherwise, 1)
        layout.addLayout(otherwise)
        hint = role(QLabel(tr("Platzhalter wie beim Umbenennen. Ein Schrägstrich trennt Unterordner. Die erste "
                              "zutreffende Regel gilt. Fehlt eine Angabe, bleibt die Datei liegen."),
                           wordWrap=True), "muted")
        layout.addWidget(hint)

    def _with_rule(self, index: int, **changes) -> tuple[Rule, ...]:
        rules = list(self._move.rules)
        rules[index] = replace(rules[index], **changes)
        return tuple(rules)

    def _remove(self, index: int) -> None:
        self._update(True, rules=self._move.rules[:index] + self._move.rules[index + 1:])

    def _choose(self) -> None:
        if folder := QFileDialog.getExistingDirectory(self, tr("Zielordner"), self._move.root):
            self._root.setText(folder)
            self._root.setToolTip(folder)
            self._update(False, root=folder)

    def _update(self, structural: bool, **changes) -> None:
        self._move = replace(self._move, **changes)
        self.changed.emit(workflows.dump_move(self._move), structural)


class TemplateEditor(QWidget):
    """IPTC-Vorlage wählen. Ihre Werte kommen in den Baustein, damit er gleich bleibt, wenn die Vorlage sich ändert."""

    changed = Signal(str)

    def __init__(self, value: str, templates: dict[str, dict[str, str]], parent=None):
        super().__init__(parent)
        name, values = workflows.load_template(value) or ("", {})
        self._templates = templates
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(TIGHT)
        self.box = QComboBox()
        self.box.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.box.addItem(tr("Vorlage auswählen"), "")
        for template in templates:
            self.box.addItem(template, template)
        if name and (name not in templates or workflows.dump_template(name, templates[name]) != value):
            # Gelöscht oder seither geändert: der Baustein behält die gespeicherten Werte
            self.box.addItem(tr("{name} (wie gespeichert)", name=name), None)
            self.box.setCurrentIndex(self.box.count() - 1)
        else:
            self.box.setCurrentIndex(max(0, self.box.findData(name)))
        self.box.setToolTip(self.box.currentText())
        self.box.currentIndexChanged.connect(self._chosen)
        layout.addWidget(self.box)
        fields = [tr(iptc.FIELDS[key].label) for key in workflows.TEMPLATE_FIELDS if values.get(key)]
        hint = role(QLabel(tr("Setzt: {fields}", fields=", ".join(fields)) if fields else
                           tr("Vorlagen legst du unter Bearbeiten → IPTC-Vorlagen … an."), wordWrap=True), "muted")
        layout.addWidget(hint)

    def _chosen(self) -> None:
        name = self.box.currentData()
        if name is None:
            return  # der gespeicherte Stand
        self.changed.emit(workflows.dump_template(name, self._templates.get(name, {})) if name else "")


class TargetsDialog(QDialog):
    """Wohin ein Workflow verschiebt, als Ordnerbaum."""

    def __init__(self, root: str, moves: tuple[tuple[str, str], ...], parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr("Ziele"))
        tree = QTreeWidget(headerHidden=True)
        natural_scrolling(tree)
        base = Path(root)
        folders: dict[Path, QTreeWidgetItem] = {}

        def folder_item(folder: Path) -> QTreeWidgetItem:
            if folder not in folders:
                parent_item = tree.invisibleRootItem() if folder.parent in (base, folder) else \
                    folder_item(folder.parent)
                folders[folder] = QTreeWidgetItem(parent_item, [folder.name])
                folders[folder].setToolTip(0, str(folder))
            return folders[folder]

        for source, target in sorted(moves, key=lambda pair: pair[1].casefold()):
            item = QTreeWidgetItem(folder_item(Path(target).parent), [Path(target).name])
            item.setToolTip(0, source)
        tree.expandAll() if len(moves) <= 300 else None
        buttons = QDialogButtonBox()
        buttons.addButton(tr("Schließen"), QDialogButtonBox.ButtonRole.RejectRole)
        buttons.rejected.connect(self.reject)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(GROUP, GROUP, GROUP, GROUP)
        layout.setSpacing(PAD)
        layout.addWidget(QLabel(root, wordWrap=True))
        layout.addWidget(tree, 1)
        layout.addWidget(buttons)
        self.resize(560, 600)
