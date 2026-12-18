from PySide6.QtCore import Qt
from PySide6.QtTest import QTest

from dip_workbench.catalog import Catalog
from dip_workbench.workflows import Step
from test_core import photo
from test_ui import folder, wait_for, window  # noqa: F401


def test_workflow_preview_and_execution(tmp_path):
    image = photo(tmp_path / "bild.jpg")
    video = tmp_path / "film.mp4"
    video.write_bytes(b"Video")
    files = (image, str(video), str(tmp_path / "fehlt.jpg"))
    catalog = Catalog(tmp_path / "catalog.db")
    album = catalog.create_album("Portfolio")
    catalog.set_rating(list(files[:2]), 4)
    catalog.add_to_album(album, [image])
    catalog.add_tags([image], ["Ausgewählt"])
    steps = (Step("rating", 4), Step("album", album), Step("tag", "Ausgewählt"))
    preview = catalog.preview_workflow(files, steps)
    assert (preview.selected, preview.unavailable) == (3, 1)
    assert [effect.paths for effect in preview.effects] == [files[:2], files[1:2], files[1:2]]
    assert [effect.existing for effect in preview.effects] == [0, 1, 1]
    assert catalog.album_paths(album) == [image]
    assert catalog.info([str(video)])[str(video)].tags == ()

    catalog.set_rating([str(video)], 3)
    assert not catalog.execute_workflow(files, steps, preview)
    assert catalog.album_paths(album) == [image]
    catalog.set_rating([str(video)], 4)
    assert catalog.execute_workflow(files, steps, preview)
    assert set(catalog.album_paths(album)) == set(files[:2])
    assert catalog.info([str(video)])[str(video)].tags == ("Ausgewählt",)
    assert not catalog.preview_workflow(files, steps).paths
    assert video.read_bytes() == b"Video"
    catalog.close()


def test_saved_steps_survive_backup_and_missing_album(tmp_path):
    database = tmp_path / "catalog.db"
    catalog = Catalog(database)
    album = catalog.create_album("Portfolio")
    steps = (Step("album", album), Step("rating", 4), Step("tag", "Ausgewählt"))
    workflow = catalog.save_workflow(None, "Portfolio sammeln", steps)
    catalog.close()

    catalog = Catalog(database)
    catalog.copy_to(tmp_path / "backup.db")
    catalog.delete_album(album)
    assert catalog.workflow_steps(workflow) == (Step("album", None), *steps[1:])
    catalog.replace_with(tmp_path / "backup.db")
    assert catalog.workflows() == [(workflow, "Portfolio sammeln")]
    assert catalog.workflow_steps(workflow) == steps
    catalog.delete_workflow(workflow)
    assert not catalog.workflows()
    assert not catalog.workflow_steps(workflow)
    catalog.close()


def test_workflow_from_navigation(window, folder):
    w = window
    page = w.workflows
    picture = str(folder / "Bild 5.jpg")
    film = str(folder / "film.mp4")
    w.catalog.set_rating([picture, film], 4)
    album = w.catalog.create_album("Portfolio")
    for path in (picture, film):
        index = w.proxy.mapFromSource(w.model.index(w.model.row_of(path), 0))
        w.grid.scrollTo(index)
        point = w.grid._delegate.check_rect(w.grid.visualRect(index)).center()
        QTest.mouseClick(w.grid.viewport(), Qt.MouseButton.LeftButton, pos=point)
    assert set(w.targets()) == {picture, film}
    w._side_choice.button(2).click()
    assert w.pages.currentWidget() is page
    wait_for(lambda: page._editor.isEnabled())
    assert page._steps == [] and page._name.text() == ""  # leer: Bausteine fügt man selbst hinzu
    assert not page._save.isEnabled() and not page._run.isEnabled()
    for position, step in enumerate((Step("rating", 4), Step("album", None), Step("tag", ""))):
        page._insert(position, step)
    page._name.setText("Portfolio sammeln")
    page._change_value(1, album)
    page._change_value(2, "Ausgewählt")
    page._save.click()
    assert w.catalog.workflows() == [(page._id, "Portfolio sammeln")]
    wait_for(page._run.isEnabled)
    assert set(page._model.paths()) == {picture, film}
    video_index = page._model.index(page._model.row_of(film), 0)
    point = page.grid._delegate.check_rect(page.grid.visualRect(video_index)).center()
    QTest.mouseClick(page.grid.viewport(), Qt.MouseButton.LeftButton, pos=point)
    wait_for(lambda: page._preview is not None and page._preview.paths == (picture,))
    assert video_index.data(Qt.ItemDataRole.CheckStateRole) == Qt.CheckState.Unchecked
    assert film in page._model.paths()
    page._run.click()
    wait_for(lambda: not page.running and page._preview is not None)
    assert w.catalog.album_paths(album) == [picture]
    assert not page._preview.paths
    assert not page._run.isEnabled()
    video_index = page._model.index(page._model.row_of(film), 0)
    QTest.mouseClick(page.grid.viewport(), Qt.MouseButton.LeftButton,
                     pos=page.grid._delegate.check_rect(page.grid.visualRect(video_index)).center())
    wait_for(lambda: page._preview is not None and page._preview.paths == (film,))
    page._run.click()
    wait_for(lambda: not page.running and page._preview is not None)
    assert set(w.catalog.album_paths(album)) == {picture, film}
    assert not page._run.isEnabled()

    page._new.click()
    saved = page._saved.topLevelItem(0)
    page._saved.itemClicked.emit(saved, 0)
    assert page._name.text() == "Portfolio sammeln"
    assert page._steps == [Step("rating", 4), Step("album", album), Step("tag", "Ausgewählt")]
    page.can_discard = lambda: True  # sonst fragt das Schließen nach dem Entwurf
    page._insert(3, Step("tag", "Entwurf"))  # nicht gespeichert
    w._side_choice.button(0).click()
    assert w.pages.currentWidget() is w._browser
    # Beim nächsten Betreten ist die Seite wieder leer, gespeicherte Workflows stehen links
    w._side_choice.button(2).click()
    wait_for(lambda: page._editor.isEnabled())
    assert page._steps == [] and page._name.text() == "" and page._id is None
    assert page._saved.topLevelItemCount() == 1
    w._side_choice.button(0).click()


def test_folder_and_album_menu_start_workflow_and_organize(window, folder, monkeypatch):
    from PySide6.QtWidgets import QMenu

    from dip_workbench.ui import main_window
    w = window
    w.catalog.add_root(str(folder))
    w.start_index()
    wait_for(lambda: not w._indexing)
    album = w.catalog.create_album("Reise")
    w.catalog.add_to_album(album, [str(folder / "Bild 5.jpg")])
    w._load_library_tree()
    menus = []

    class Recording(QMenu):
        def exec(self, *args):
            menus.append({action.text(): action for action in self.actions()})

    monkeypatch.setattr(main_window, "QMenu", Recording)

    def menu_of(view):
        item = next(item for item in _tree_items(w._library) if tuple(item.data(0, Qt.ItemDataRole.UserRole)) == view)
        w._library.scrollToItem(item)
        w._library_menu(w._library.visualItemRect(item).center())
        return menus[-1]

    opened = []
    monkeypatch.setattr(main_window, "OrganizeDialog", lambda paths, roots, tasks, settings, parent, root: (
        opened.append((sorted(paths), root)), type("Rejected", (), {"exec": lambda self: 0, "moves": []})())[1])
    menu_of(("folder", str(folder)))["Dateien organisieren …"].trigger()
    assert opened[-1] == (sorted(w.catalog.in_folder(str(folder))), str(folder)) and len(opened[-1][0]) == 7
    menu_of(("folder", str(folder)))["Workflow für diesen Ordner …"].trigger()
    assert w.pages.currentWidget() is w.workflows
    wait_for(lambda: w.workflows._editor.isEnabled())
    assert set(w.workflows._selected) == set(w.catalog.in_folder(str(folder)))
    w.show_library(("all",))
    view = next(tuple(i.data(0, Qt.ItemDataRole.UserRole)) for i in _tree_items(w._library)
                if (i.data(0, Qt.ItemDataRole.UserRole) or [None])[0] == "album")
    actions = menu_of(view)
    actions["Dateien organisieren …"].trigger()
    assert opened[-1] == ([str(folder / "Bild 5.jpg")], "")
    actions["Workflow für diese Sammlung …"].trigger()
    assert w.workflows._selected == (str(folder / "Bild 5.jpg"),)


def _tree_items(tree):
    stack = [tree.topLevelItem(i) for i in range(tree.topLevelItemCount())]
    while stack:
        item = stack.pop()
        item.setExpanded(True)
        yield item
        stack += [item.child(i) for i in range(item.childCount())]


def test_move_step_in_the_workflow_page(window, folder, tmp_path, monkeypatch):
    from PySide6.QtWidgets import QPushButton
    window.workflows.can_discard = lambda: True  # sonst fragt das Schließen nach dem Entwurf

    from dip_workbench import workflows
    from dip_workbench.ui.workflow_rules import ConditionsEditor, MoveEditor
    w, page = window, window.workflows
    paths = [str(folder / name) for name in ("Bild 5.jpg", "Bild 10.jpg", "film.mp4")]
    w.catalog.set_rating(paths[:1], 5)
    w.open_workflows(paths)
    wait_for(lambda: page._editor.isEnabled())
    target = tmp_path / "Ziel"
    page._load_draft(None, "", (Step("move", workflows.dump_move(workflows.Move(str(target), (), ""))),))
    def shown(kind):  # die neu gezeichnete Karte; die alte wird erst später gelöscht
        return next(widget for widget in page.findChildren(kind) if not widget.isHidden())

    editor = shown(MoveEditor)
    assert "Vervollständige" in page._counts.text()  # weder Regel noch SONST
    next(b for b in editor.findChildren(QPushButton) if b.text() == "Regel hinzufügen").click()
    editor = shown(MoveEditor)
    conditions = shown(ConditionsEditor)
    assert conditions.conditions() == (workflows.Condition(),)  # mindestens 4 Sterne
    move = workflows.load_move(page._steps[0].value)
    assert [rule.pattern for rule in move.rules] == ["{jahr}"]
    editor._otherwise.setText("Rest")
    wait_for(lambda: page._run.isEnabled())
    assert "Verschieben · 3 Dateien" in page._effects.text() and page._targets.isVisible()
    assert set(dict(page._preview.moves).values()) == {
        str(target / "2021" / "Bild 5.jpg"), str(target / "Rest" / "Bild 10.jpg"), str(target / "Rest" / "film.mp4")}
    page._run.click()
    wait_for(lambda: (target / "2021" / "Bild 5.jpg").exists() and not page.running)
    moved = str(target / "2021" / "Bild 5.jpg")
    assert moved in page._selected and w.catalog.info([moved])[moved].rating == 5
    assert "Workflow ausgeführt." in page._footer.text() or page._preview is None


def test_iptc_template_step_in_the_workflow_page(window, folder, monkeypatch):
    import json
    from PySide6.QtWidgets import QComboBox
    from dip_workbench import workflows
    from dip_workbench.ui import workflow_page
    from dip_workbench.ui.workflow_rules import ConditionsEditor, TemplateEditor
    window.workflows.can_discard = lambda: True  # sonst fragt das Schließen nach dem Entwurf
    w, page = window, window.workflows
    w.settings.setValue("iptc/templates", json.dumps({"Studio": {"creator": "Ada", "copyright": "© Ada"}}))
    paths = [str(folder / name) for name in ("Bild 5.jpg", "Bild 10.jpg", "film.mp4")]
    w.catalog.set_text(paths[:1], "copyright", "© Bea")
    w.catalog.add_tags(paths[:1], ["Hund"])
    written = []
    monkeypatch.setattr(w, "_write_xmp", lambda affected, fields: written.append((sorted(affected), fields)))
    w.open_workflows(paths)
    wait_for(lambda: page._editor.isEnabled())
    missing = (workflows.Condition("iptc", "present", "", negate=True, key="copyright"),)
    page._load_draft(None, "", (Step("filter", workflows.dump_conditions(missing)), Step("iptc", "")))

    def shown(kind):
        return next(widget for widget in page.findChildren(kind) if not widget.isHidden())

    # Bedingungen bieten bisher vergebene Werte zur Auswahl an
    shown(ConditionsEditor)._set(0, True, field="tag", op="has", value="", key="")
    def editable():
        return [b for e in page.findChildren(ConditionsEditor) if not e.isHidden()
                for b in e.findChildren(QComboBox) if b.isEditable()]
    wait_for(editable)
    values = editable()[0]
    assert [values.itemText(i) for i in range(values.count())] == ["Hund"]
    page._load_draft(None, "", (Step("filter", workflows.dump_conditions(missing)), Step("iptc", "")))
    assert "Vervollständige" in page._counts.text()
    shown(TemplateEditor).box.setCurrentIndex(shown(TemplateEditor).box.findData("Studio"))
    assert workflows.load_template(page._steps[1].value) == ("Studio", {"creator": "Ada", "copyright": "© Ada"})
    wait_for(lambda: page._run.isEnabled())
    assert "IPTC „Studio“ · 2 Dateien ändern sich" in page._effects.text() and page._changes.isVisible()
    shown_dialogs = []
    monkeypatch.setattr(workflow_page.PreviewDialog, "exec", lambda self: shown_dialogs.append(self) or 0)
    page._changes.click()
    assert shown_dialogs
    page._run.click()
    wait_for(lambda: not page.running and written)
    texts = w.catalog.texts(paths)
    assert texts[paths[0]]["copyright"] == "© Bea" and "creator" not in texts[paths[0]]
    assert texts[paths[2]] == {"copyright": "© Ada", "creator": "Ada"}
    assert written == [(sorted(paths[1:]), ("creator", "copyright"))] or \
        written == [(sorted(paths[1:]), ("copyright", "creator"))]
