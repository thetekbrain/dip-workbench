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
    w._side_choice.button(0).click()
    assert w.pages.currentWidget() is w._browser
