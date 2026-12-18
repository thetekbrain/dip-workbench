"""Bausteine bearbeiten und ihre Wirkung vor dem Ausführen prüfen."""

from PySide6.QtCore import QSignalBlocker, QTimer, Qt, Signal
from PySide6.QtWidgets import (QComboBox, QFrame, QHBoxLayout, QLabel, QLineEdit, QMenu, QMessageBox,
                               QPushButton, QScrollArea, QSizePolicy, QToolButton, QTreeWidget,
                               QTreeWidgetItem, QVBoxLayout, QWidget)

from .. import batch, iptc, organize, workflows
from ..i18n import tr
from ..workflows import Preview, Step
from .grid import ITEM_ROLE, FileModel, GridView, make_items
from .theme import CONTROL, GAP, PAD, ROW, TIGHT, WORKFLOW_THUMB
from .widgets import IconButton, natural_scrolling, role
from .iptc_templates import PreviewDialog
from .workflow_rules import ConditionsEditor, MoveEditor, TargetsDialog, TemplateEditor

_DEFAULT_STEPS = ()  # ein neuer Workflow beginnt leer: Bausteine fügt man selbst hinzu
_ID = Qt.ItemDataRole.UserRole


def _card():
    card = QWidget(objectName="card")
    card.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
    layout = QVBoxLayout(card)
    layout.setContentsMargins(ROW, GAP, ROW, GAP)
    layout.setSpacing(TIGHT)
    return card, layout


def _scroll(widget):
    scroll = QScrollArea(widgetResizable=True)
    scroll.setFrameShape(QFrame.Shape.NoFrame)
    scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    scroll.setWidget(widget)
    return scroll


class WorkflowFiles(FileModel):
    def __init__(self, catalog, thumbs, parent):
        super().__init__(catalog, thumbs, parent)
        self.excluded: set[str] = set()

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if role == Qt.ItemDataRole.CheckStateRole and index.isValid():
            item = self.items[index.row()]
            return Qt.CheckState.Unchecked if item.path in self.excluded else Qt.CheckState.Checked
        return super().data(index, role)

    def toggle(self, index):
        self.excluded.symmetric_difference_update({index.data(ITEM_ROLE).path})
        self.dataChanged.emit(index, index, [Qt.ItemDataRole.CheckStateRole])


class WorkflowPage(QWidget):
    applied = Signal(list)
    texts_applied = Signal(dict)  # Datei -> geänderte Bildtexte, für die XMP-Dateien

    def __init__(self, catalog, tasks, thumbs, settings=None):
        super().__init__()
        self.catalog, self.tasks, self.settings = catalog, tasks, settings
        self._selected = ()
        self._albums = []
        self._id = None
        self._steps = []
        self._original = ("", ())
        self._preview = None
        self._request = 0
        self._loading = True
        self._running = False
        self._show_all = False
        self._status = ""
        self._timer = QTimer(self, singleShot=True, interval=180)
        self._timer.timeout.connect(self._calculate)
        self._titles = {"rating": tr("Bewertung filtern"), "filter": tr("Nach Bedingungen filtern"),
                        "album": tr("Zu Sammlung hinzufügen"), "tag": tr("Schlagwort setzen"),
                        "move": tr("In Ordner verschieben"), "iptc": tr("IPTC-Vorlage anwenden")}
        self._build_sidebar()

        self._name = QLineEdit(placeholderText=tr("Workflow-Name"), clearButtonEnabled=True)
        self._name.setAccessibleName(tr("Workflow-Name"))
        self._name.textChanged.connect(self._buttons)
        self._save = QPushButton(tr("Speichern"))
        self._save.clicked.connect(self._save_workflow)
        self._delete = IconButton("close", tr("Workflow löschen"), self._delete_workflow)
        head = QHBoxLayout()
        head.setSpacing(GAP)
        head.addWidget(self._name, 1)
        head.addWidget(self._save)
        head.addWidget(self._delete)

        cards = QWidget()
        self._cards = QVBoxLayout(cards)
        self._cards.setContentsMargins(0, 0, GAP, 0)
        self._cards.setSpacing(GAP)
        self._editor = QWidget()
        editor = QVBoxLayout(self._editor)
        editor.setContentsMargins(0, 0, 0, 0)
        editor.setSpacing(ROW)
        editor.addWidget(role(QLabel(tr("Workflow")), "title"))
        editor.addLayout(head)
        editor.addWidget(_scroll(cards), 1)

        self._counts = QLabel(wordWrap=True)
        self._counts.setTextFormat(Qt.TextFormat.PlainText)
        self._effects = QLabel(wordWrap=True)
        self._effects.setTextFormat(Qt.TextFormat.PlainText)
        self._effects.setAlignment(Qt.AlignmentFlag.AlignTop)
        self._effect_scroll = _scroll(self._effects)
        self._effect_scroll.setMaximumHeight(WORKFLOW_THUMB)
        self._effect_scroll.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Maximum)
        self.grid = GridView(thumbs)
        self.grid.setSelectionMode(GridView.SelectionMode.NoSelection)
        self.grid.setDragEnabled(False)
        self.grid.set_thumb_size(WORKFLOW_THUMB)
        self.grid.setToolTip(tr("Dateien per Klick an- oder abwählen"))
        self.grid.clicked.connect(self._toggle_file)
        self._model = WorkflowFiles(catalog, thumbs, self.grid)
        self.grid.setModel(self._model)
        self._all = QPushButton()
        self._all.clicked.connect(self._toggle_all)
        self._targets = QPushButton(tr("Ziele anzeigen …"))
        self._targets.setToolTip(tr("Zeigt als Ordnerbaum, wohin die Dateien verschoben werden"))
        self._targets.clicked.connect(self._show_targets)
        self._changes = QPushButton(tr("IPTC-Änderungen anzeigen …"))
        self._changes.setToolTip(tr("Zeigt je Datei, welche Bildtexte die Vorlage ändert"))
        self._changes.clicked.connect(self._show_changes)

        preview = QVBoxLayout()
        preview.setSpacing(GAP)
        preview.addWidget(role(QLabel(tr("Vorschau")), "title"))
        preview.addWidget(self._counts)
        preview.addWidget(self._effect_scroll)
        shows = QHBoxLayout()
        shows.setSpacing(GAP)
        shows.addWidget(self._targets)
        shows.addWidget(self._changes)
        shows.addStretch(1)
        preview.addLayout(shows)
        preview.addWidget(self.grid, 1)
        preview.addWidget(self._all, alignment=Qt.AlignmentFlag.AlignLeft)

        columns = QHBoxLayout()
        columns.setSpacing(PAD)
        columns.addWidget(self._editor, 1)
        columns.addLayout(preview, 1)
        self._run = QPushButton(tr("Workflow ausführen"))
        self._run.setDefault(True)
        self._run.clicked.connect(self._execute)
        self._footer = role(QLabel(wordWrap=True), "muted")
        footer = QHBoxLayout()
        footer.setSpacing(ROW)
        footer.addWidget(self._footer, 1)
        footer.addWidget(self._run)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(PAD, PAD, PAD, PAD)
        layout.setSpacing(ROW)
        layout.addLayout(columns, 1)
        layout.addLayout(footer)
        self._load_draft(None, "", _DEFAULT_STEPS)

    def _build_sidebar(self):
        self.sidebar = QWidget()
        layout = QVBoxLayout(self.sidebar)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(GAP)
        layout.addWidget(role(QLabel(tr("Gespeicherte Workflows")), "muted"))
        self._saved = QTreeWidget(headerHidden=True, rootIsDecorated=False)
        self._saved.setFrameShape(QFrame.Shape.NoFrame)
        self._saved.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        natural_scrolling(self._saved)
        self._saved.itemClicked.connect(self._open_saved)
        self._saved.itemActivated.connect(self._open_saved)
        layout.addWidget(self._saved, 1)
        self._new = QPushButton(tr("Neuer Workflow"))
        self._new.clicked.connect(self._new_workflow)
        layout.addWidget(self._new)

    def activate(self, selected, fresh=False):
        """fresh: Die Seite wird neu betreten. Dann beginnt sie leer, ein ungespeicherter Entwurf entfällt."""
        if self._running:
            return
        if fresh:
            self._load_draft(None, "", _DEFAULT_STEPS)
        self._selected = tuple(dict.fromkeys(selected))
        self._model.excluded.clear()
        self._show_all = False
        self._loading = True
        self._refresh_preview()
        request = self._request

        def done(albums):
            if request == self._request:
                self._albums = albums
                self._loading = False
                if self._id is not None and self._draft() == self._original:
                    name = self._name.text()
                    self._load_draft(self._id, name, self.catalog.workflow_steps(self._id))
                else:
                    self._render_cards()
                    self._refresh_preview()
                self._refresh_saved()

        def failed(error):
            if request == self._request:
                self._counts.setText(str(error))

        self.tasks.run(self.catalog.albums, done, failed)

    @property
    def running(self):
        return self._running

    def update_preview(self):
        if not (self._running or self._loading):
            self._refresh_preview()

    def reset(self):
        self._load_draft(None, "", _DEFAULT_STEPS)
        self._refresh_saved()

    def _load_draft(self, workflow_id, name, steps):
        self._id = workflow_id
        self._steps = list(steps)
        self._original = name, tuple(steps)
        self._name.setText(name)
        self._render_cards()
        self._refresh_preview()

    def _refresh_saved(self):
        with QSignalBlocker(self._saved):
            self._saved.clear()
            for workflow_id, name in self.catalog.workflows():
                item = QTreeWidgetItem([name])
                item.setData(0, _ID, workflow_id)
                item.setToolTip(0, name)
                self._saved.addTopLevelItem(item)
                if workflow_id == self._id:
                    self._saved.setCurrentItem(item)

    def _draft(self):
        return self._name.text().strip(), tuple(self._steps)

    def can_discard(self):
        if self._draft() == self._original:
            return True
        return QMessageBox.question(self, tr("Workflow"), tr("Ungespeicherte Änderungen verwerfen?"),
                                    QMessageBox.StandardButton.Discard | QMessageBox.StandardButton.Cancel,
                                    QMessageBox.StandardButton.Cancel) == QMessageBox.StandardButton.Discard

    def _open_saved(self, item, _column):
        workflow_id = item.data(0, _ID)
        if workflow_id == self._id:
            return
        if self.can_discard():
            self._load_draft(workflow_id, item.text(0), self.catalog.workflow_steps(workflow_id))
        else:
            self._refresh_saved()

    def _new_workflow(self):
        if self.can_discard():
            self._load_draft(None, "", _DEFAULT_STEPS)
            self._name.setFocus()
        self._refresh_saved()

    def _save_workflow(self):
        name, steps = self._draft()
        try:
            self._id = self.catalog.save_workflow(self._id, name, steps)
        except Exception as error:
            QMessageBox.warning(self, tr("Workflow"), str(error))
            return
        self._original = name, steps
        self._refresh_saved()
        self._buttons()

    def _delete_workflow(self):
        if QMessageBox.question(self, tr("Workflow löschen"), tr("Diesen gespeicherten Workflow löschen?"),
                                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.Cancel,
                                QMessageBox.StandardButton.Cancel) != QMessageBox.StandardButton.Yes:
            return
        try:
            self.catalog.delete_workflow(self._id)
        except Exception as error:
            QMessageBox.warning(self, tr("Workflow"), str(error))
            return
        self.reset()

    def _add_button(self, position, compact):
        button = QPushButton("+" if compact else tr("Baustein hinzufügen"))
        button.setToolTip(tr("Baustein hinzufügen"))
        button.setAccessibleName(tr("Baustein hinzufügen"))
        menu = QMenu(button)
        for step in (Step("rating", 4), Step("filter", workflows.DEFAULT_FILTER), Step("album", None),
                     Step("tag", ""), Step("iptc", ""), None):
            if step is None:
                menu.addAction(self._titles["move"], lambda: self._insert(position, self._new_move()))
            else:
                menu.addAction(self._titles[step.kind], lambda step=step: self._insert(position, step))
        button.setMenu(menu)
        return button

    def _new_move(self):
        roots = self.catalog.roots()
        move = workflows.load_move(workflows.DEFAULT_MOVE)
        return Step("move", workflows.dump_move(workflows.Move(roots[0] if roots else "", (),
                                                               batch.localize(move.otherwise))))

    def _insert(self, position, step):
        self._steps.insert(position, step)
        self._structure_changed()

    def _move(self, position, target):
        self._steps.insert(target, self._steps.pop(position))
        self._structure_changed()

    def _remove(self, position):
        self._steps.pop(position)
        self._structure_changed()

    def _structure_changed(self):
        self._render_cards()
        self._refresh_preview()

    def _change_value(self, position, value, structural=False):
        self._steps[position] = Step(self._steps[position].kind, value)
        if structural:
            self._structure_changed()
        else:
            self._refresh_preview()

    def _render_cards(self):
        while self._cards.count():
            if widget := self._cards.takeAt(0).widget():
                widget.hide()
                widget.deleteLater()
        card, layout = _card()
        layout.addWidget(role(QLabel(tr("Medienquelle")), "section"))
        layout.addWidget(QLabel(tr("Aktuelle Auswahl")))
        self._cards.addWidget(card)
        for position, step in enumerate(self._steps):
            self._cards.addWidget(self._add_button(position, True), alignment=Qt.AlignmentFlag.AlignHCenter)
            card, layout = _card()
            row = QHBoxLayout()
            row.setSpacing(GAP)
            row.addWidget(role(QLabel(self._titles[step.kind]), "section"), 1)
            options = QToolButton(text="⋯", toolTip=tr("Baustein bearbeiten"),
                                  accessibleName=tr("Baustein bearbeiten"))
            options.setFixedSize(CONTROL, CONTROL)
            menu = QMenu(options)
            menu.addAction(tr("Nach oben verschieben"), lambda i=position: self._move(i, i - 1)).setEnabled(position > 0)
            menu.addAction(tr("Nach unten verschieben"), lambda i=position: self._move(i, i + 1)).setEnabled(
                position + 1 < len(self._steps))
            menu.addAction(tr("Baustein entfernen"), lambda i=position: self._remove(i))
            options.clicked.connect(
                lambda _checked=False, button=options, popup=menu: popup.popup(
                    button.mapToGlobal(button.rect().bottomLeft())))
            row.addWidget(options)
            layout.addLayout(row)
            field = self._value_field(position, step)
            field.setAccessibleName(self._titles[step.kind])
            layout.addWidget(field)
            self._cards.addWidget(card)
        self._cards.addWidget(self._add_button(len(self._steps), False), alignment=Qt.AlignmentFlag.AlignLeft)
        self._cards.addStretch(1)

    def _value_field(self, position, step):
        if step.kind == "iptc":
            editor = TemplateEditor(step.value, self._templates())
            editor.changed.connect(lambda value: self._change_value(position, value, True))
            return editor
        if step.kind == "filter":
            editor = ConditionsEditor(workflows.load_conditions(step.value) or (), tr("Nur wenn"), self._suggest)
            editor.changed.connect(lambda structural: self._change_value(
                position, workflows.dump_conditions(editor.conditions()), structural))
            return editor
        if step.kind == "move":
            editor = MoveEditor(workflows.load_move(step.value) or workflows.Move(), self._suggest)
            editor.changed.connect(lambda value, structural: self._change_value(position, value, structural))
            return editor
        if step.kind == "tag":
            field = QLineEdit(step.value or "", placeholderText=tr("Schlagwort"))
            field.textChanged.connect(lambda text: self._change_value(position, text.strip()))
            return field
        field = QComboBox()
        field.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        if step.kind == "rating":
            for stars in range(1, 6):
                field.addItem(tr("Mindestens {stars}", stars="★" * stars), stars)
        else:
            field.addItem(tr("Sammlung auswählen"), None)
            for album_id, name, _count in self._albums:
                field.addItem(name, album_id)
                field.setItemData(field.count() - 1, name, Qt.ItemDataRole.ToolTipRole)
            if step.value is not None and field.findData(step.value) < 0:
                field.addItem(tr("Sammlung fehlt"), step.value)
        field.setCurrentIndex(max(0, field.findData(step.value)))
        field.setToolTip(field.currentText())

        def changed():
            field.setToolTip(field.currentText())
            self._change_value(position, field.currentData())

        field.currentIndexChanged.connect(changed)
        return field

    def _templates(self):
        """IPTC-Vorlagen aus Bearbeiten → IPTC-Vorlagen …"""
        import json
        from .iptc_templates import _SETTINGS_KEY
        if self.settings is None:
            return {}
        try:
            return dict(json.loads(self.settings.value(_SETTINGS_KEY, "{}")))
        except ValueError:
            return {}

    def _suggest(self, field, key):
        """Bisher vergebene Werte, zum Auswählen in Bedingungen."""
        match field:
            case "tag":
                return self.catalog.all_tags()
            case "camera" | "lens":
                column = 0 if field == "camera" else 1
                return sorted({row[column] for row in self.catalog.gear() if row[column]}, key=str.casefold)
            case "iptc":
                return self.catalog.text_values(key)
        return []

    def _complete(self):
        albums = {album_id for album_id, _name, _count in self._albums}
        return (all(step.valid() and (step.kind != "album" or step.value in albums) for step in self._steps) and
                any(step.kind not in workflows.FILTERS for step in self._steps) and
                sum(step.kind == "move" for step in self._steps) <= 1)

    def _buttons(self):
        name, _steps = self._draft()
        idle = not (self._running or self._loading)
        self._editor.setEnabled(idle)
        self.sidebar.setEnabled(idle)
        self._save.setEnabled(idle and bool(name) and self._complete() and self._draft() != self._original)
        self._delete.setEnabled(idle and self._id is not None)
        self.grid.setEnabled(idle)
        self._run.setEnabled(idle and self._preview is not None and bool(self._preview.paths))

    def _refresh_preview(self, status="", *, keep_grid=False):
        self._request += 1
        self._preview = None
        self._status = status
        self._timer.stop()
        if not keep_grid:
            self._model.set_items([])
            self._effect_scroll.hide()
            self._all.hide()
            self._targets.hide()
            self._changes.hide()
        self._footer.setText(status)
        if self._loading:
            text = tr("Lädt …")
        elif not self._selected:
            text = tr("Wähle im Ordner oder in der Bibliothek Fotos oder Videos aus und öffne dann Workflows.")
        elif not self._steps:
            text = tr("Füge mit „Baustein hinzufügen“ die Schritte hinzu und speichere den Workflow.")
        elif sum(step.kind == "move" for step in self._steps) > 1:
            text = tr("Ein Workflow kann nur einmal verschieben.")
        elif not self._complete():
            text = tr("Vervollständige die Bausteine und füge mindestens eine Aktion hinzu.")
        else:
            text = tr("Vorschau wird berechnet …")
            self._timer.start()
        self._counts.setText(text)
        self._buttons()

    def _toggle_file(self, index):
        if not self._running and index.isValid():
            self._model.toggle(index)
            self._refresh_preview(keep_grid=True)

    def _checked_paths(self):
        return tuple(path for path in self._selected if path not in self._model.excluded)

    def _calculate(self):
        request, selected, steps = self._request, self._selected, tuple(self._steps)
        checked = self._checked_paths()

        def work():
            full = self.catalog.preview_workflow(selected, steps)
            preview = full if checked == selected else self.catalog.preview_workflow(checked, steps)
            return preview, make_items(list(full.paths))

        def done(result):
            if request == self._request:
                self._show_preview(*result)

        def failed(error):
            if request == self._request:
                self._counts.setText(str(error))

        self.tasks.run(work, done, failed)

    def _show_preview(self, preview: Preview, items):
        self._preview, self._items = preview, items
        self._counts.setText(tr("{n:n} ausgewählt · {missing:n} nicht verfügbar", n=preview.selected,
                                missing=preview.unavailable) if preview.unavailable else
                             tr("{n:n} ausgewählt", n=preview.selected))
        albums = {album_id: name for album_id, name, _count in self._albums}
        lines = []
        for effect in preview.effects:
            n, existing = len(effect.paths), effect.existing
            match effect.step:
                case Step("rating", _):
                    lines.append(tr("Nach Bewertung · {n:n} übrig", n=n))
                case Step("filter", _):
                    lines.append(tr("Nach Bedingungen · {n:n} übrig", n=n))
                case Step("iptc", value):
                    name = (workflows.load_template(value) or ("", {}))[0]
                    counts = {}
                    for change in effect.changes:
                        counts[change.field] = counts.get(change.field, 0) + 1
                    fields = ", ".join(f"{tr(iptc.FIELDS[field].label)} {count:n}" for field, count in counts.items())
                    lines.append(tr("IPTC „{name}“ · {n:n} Dateien ändern sich", name=name, n=n) +
                                 (f" · {fields}" if fields else ""))
                case Step("move", _):
                    parts = [tr("Verschieben · {n:n} Dateien", n=n)]
                    if existing:
                        parts.append(tr("{n:n} liegen schon richtig", n=existing))
                    if effect.skipped:
                        parts.append(tr("{n:n} ohne Angabe für das Muster bleiben liegen", n=effect.skipped))
                    if effect.unmatched:
                        parts.append(tr("{n:n} ohne passende Regel bleiben liegen", n=effect.unmatched))
                    lines.append(" · ".join(parts))
                case Step("album", album):
                    lines.append(tr("„{name}“ · {n:n} neu · {existing:n} bereits enthalten",
                                    name=albums.get(album, tr("Sammlung")), n=n, existing=existing))
                case Step("tag", tag):
                    lines.append(tr("„{name}“ · {n:n} neu · {existing:n} bereits verschlagwortet",
                                    name=tag, n=n, existing=existing))
        self._effects.setText("\n".join(lines))
        self._targets.setVisible(bool(preview.moves))
        self._changes.setVisible(any(effect.changes for effect in preview.effects))
        self._effect_scroll.setVisible(bool(lines))
        self._footer.setText(self._status or (tr("{n:n} Dateien mit Änderungen", n=len(preview.paths))
                                              if preview.paths else tr("Keine Änderungen.")))
        self._update_grid()
        self._buttons()

    def _update_grid(self):
        shown = self._items if self._show_all else self._items[:6]
        if [item.path for item in shown] != self._model.paths():
            self._model.set_items(shown, load_info=False)
        self._all.setVisible(len(self._items) > 6)
        self._all.setText(tr("Weniger anzeigen") if self._show_all else
                          tr("Alle {n:n} anzeigen", n=len(self._items)))

    def _toggle_all(self):
        self._show_all = not self._show_all
        self._update_grid()

    def _show_targets(self):
        move = next((s for s in self._steps if s.kind == "move"), None)
        if self._preview and move:
            TargetsDialog(workflows.load_move(move.value).root, self._preview.moves, self).exec()

    def _show_changes(self):
        if self._preview:
            changes = [change for effect in self._preview.effects for change in effect.changes]
            PreviewDialog(changes, self, view_only=True).exec()

    def _execute(self):
        if self._running or not self._preview or not self._preview.paths:
            return
        selected, steps, preview = self._checked_paths(), tuple(self._steps), self._preview
        self._running = True
        self._buttons()

        def work():
            if not self.catalog.execute_workflow(selected, steps, preview):
                return False, [], []
            # Erst nach Sammlungen und Schlagwörtern: Der Katalog zieht beim Verschieben alles mit.
            moved, errors = organize.run(list(preview.moves), self.catalog.moved) if preview.moves else ([], [])
            return True, moved, errors

        def done(result):
            applied, moved, errors = result
            self._running = False
            if moved:
                renamed = dict(moved)
                self._selected = tuple(renamed.get(path, path) for path in self._selected)
                self._model.excluded = {renamed.get(path, path) for path in self._model.excluded}
            if applied:
                self.applied.emit(list(preview.paths) + [new for _, new in moved])
                renamed = dict(moved)
                fields = {}
                for effect in preview.effects:
                    for change in effect.changes:
                        fields.setdefault(renamed.get(change.path, change.path), []).append(change.field)
                if fields:
                    self.texts_applied.emit(fields)
            if errors:
                status = tr("Workflow ausgeführt, {n} Dateien nicht verschoben: {first}", n=len(errors),
                            first=f"{errors[0][0]}: {errors[0][1]}")
            elif applied:
                status = tr("Workflow ausgeführt.")
            else:
                status = tr("Die Auswahl oder der Katalog hat sich geändert. Prüfe die neue Vorschau.")
            self._refresh_preview(status)

        def failed(error):
            self._running = False
            self._refresh_preview(str(error))

        self.tasks.run(work, done, failed)
