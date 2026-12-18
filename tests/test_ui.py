import os
import time

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import av
import pytest
from PIL import Image, ImageDraw
from PySide6.QtCore import QPoint, QPointF, Qt
from PySide6.QtGui import QWheelEvent
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QAbstractItemView, QApplication, QDialog, QLabel, QMessageBox

from dip_workbench import formats
from dip_workbench.ui.dialogs import RenameDialog
from dip_workbench.ui.export_dialog import ExportDialog
from dip_workbench.ui.grid import ITEM_ROLE
from dip_workbench.ui.main_window import MainWindow
from test_core import photo


def wait_for(condition, seconds=10):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        QApplication.processEvents()
        if condition():
            return
        time.sleep(0.01)
    raise AssertionError("Zeit abgelaufen")


def make_video(path):
    with av.open(str(path), "w") as container:
        stream = container.add_stream("mpeg4", rate=10)
        context = stream.codec_context
        context.width, context.height, context.pix_fmt = 160, 120, "yuv420p"
        for i in range(30):
            frame = av.VideoFrame.from_image(Image.new("RGB", (160, 120), (i * 8, 80, 200)))
            container.mux(stream.encode(frame))
        container.mux(stream.encode())


@pytest.fixture
def folder(tmp_path):
    folder = tmp_path / "Bilder"
    (folder / "unter").mkdir(parents=True)
    for i, color in enumerate(("red", "green", "blue"), 1):
        path = photo(folder / f"Bild {i * 5}.jpg", color, taken=f"202{i}:05:17 14:30:00")
        im = Image.open(path)
        exif = im.info["exif"]
        ImageDraw.Draw(im).ellipse((i * 50, 100, i * 50 + 150, 250), fill="yellow")
        im.save(path, exif=exif)
    photo(folder / "unter" / "tief.jpg")
    Image.new("RGB", (200, 100), "white").save(
        folder / "scan.tif", save_all=True, append_images=[Image.new("RGB", (100, 200), "black")])
    make_video(folder / "film.mp4")
    (folder / "defekt.png").write_bytes(b"kaputt")
    return folder


@pytest.fixture
def window(app, tmp_path, folder):
    # Ohne Startordner würde das Fenster die echten Bilder des Benutzers auflisten
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "settings.ini").write_text(f"[General]\nfolder={folder}\n")
    w = MainWindow(tmp_path / "data", tmp_path / "cache")
    w.open_folder(str(folder))
    w.show()
    wait_for(lambda: w.model.rowCount() == 6)
    yield w
    w.close()


def sidebar_item(w, text):
    """Eintrag der Seitenleiste, auch eingerückt, etwa unter „Erkunden“."""
    return w._library.findItems(text, Qt.MatchFlag.MatchExactly | Qt.MatchFlag.MatchRecursive)[0]


def names(w):
    return [os.path.basename(p) for p in w.grid.visible_paths()]


def select(w, *wanted):
    w.grid.clearSelection()
    model = w.grid.selectionModel()
    for row in range(w.proxy.rowCount()):
        index = w.proxy.index(row, 0)
        if index.data() in wanted:
            model.select(index, model.SelectionFlag.Select)


def test_video_thumbnail(folder):
    assert formats.load(folder / "film.mp4", 100).size == (100, 75)


def test_browse_rate_filter(window):
    assert names(window)[:3] == ["Bild 5.jpg", "Bild 10.jpg", "Bild 15.jpg"]
    select(window, "Bild 5.jpg", "Bild 10.jpg")
    window.grid.setFocus()
    QTest.keyClick(window.grid, Qt.Key.Key_4)
    window._add_tags(["Urlaub"])
    window._rating.setCurrentIndex(4)
    assert names(window) == ["Bild 5.jpg", "Bild 10.jpg"]
    window._rating.setCurrentIndex(0)
    window._filter.setText("urlaub")
    assert window.proxy.rowCount() == 2
    window._filter.clear()
    window._recursive.setChecked(True)
    wait_for(lambda: window.model.rowCount() == 7)


def test_viewer(window, folder):
    window.open_viewer(str(folder / "Bild 5.jpg"))
    viewer = window.viewer
    wait_for(lambda: viewer._stack.currentWidget() is viewer.image
             and viewer.image._scene.sceneRect().width() == 400)
    QTest.keyClick(viewer, Qt.Key.Key_Right)
    assert viewer.path.endswith("Bild 10.jpg")
    QTest.keyClick(viewer, Qt.Key.Key_3)
    assert window.catalog.info([viewer.path])[viewer.path].rating == 3
    viewer.open([str(folder / "scan.tif")], str(folder / "scan.tif"))
    QTest.keyClick(viewer, Qt.Key.Key_PageDown)
    wait_for(lambda: viewer.image._scene.sceneRect().height() == 200)
    viewer.open([str(folder / "defekt.png")], str(folder / "defekt.png"))
    wait_for(lambda: "nicht angezeigt" in viewer._message.text())
    viewer.open([str(folder / "film.mp4")], str(folder / "film.mp4"))
    wait_for(lambda: viewer._player.duration() > 2000)
    QTest.keyClick(viewer, Qt.Key.Key_Escape)
    assert window.pages.currentWidget() is window._browser


def test_viewer_filters_before_first_paint(window, tmp_path, monkeypatch):
    from dip_workbench.ui.viewer import ViewerPixmap

    paths = []
    for width in (3600, 4000):
        path = tmp_path / f"Linien-{width}.png"
        sample = Image.new("L", (width, 1600), 255)
        ImageDraw.Draw(sample).line((0, 400, width - 1, 1200), fill=0)
        sample.save(path)
        paths.append(str(path))

    viewer = window.viewer
    frames = []
    paint = ViewerPixmap.paint

    def record(item, painter, option, widget=None):
        if item is viewer.image._item and item.pixmap().width() >= 3600:
            frames.append((item.pixmap().width(), item.preview.cacheKey()))
        paint(item, painter, option, widget)

    monkeypatch.setattr(ViewerPixmap, "paint", record)
    window.pages.setCurrentWidget(viewer)
    viewer.open(paths, paths[0])
    wait_for(lambda: any(width == 3600 for width, _ in frames))
    first = frames[-1]
    viewer.step(1)
    wait_for(lambda: any(width == 4000 for width, _ in frames))
    viewer.step(-1)
    viewer.image.grab()
    assert frames[-1] == first
    assert all(key for _, key in frames)


def test_viewer_suppresses_aliasing_when_fitted(window, folder):
    path = folder / "Feine Linien.png"
    stripe = Image.frombytes("L", (3200, 1), bytes((0, 255)) * 1600)
    sample = Image.new("L", (3200, 1600), 255)
    sample.paste(stripe.resize((3200, 800)), (0, 0))
    ImageDraw.Draw(sample).line((100, 900, 3100, 1430), fill=0)
    sample.save(path)
    window.open_viewer(str(path))
    view = window.viewer.image
    wait_for(lambda: view._scene.sceneRect().width() == 3200 and not view._item.preview.isNull())
    preview = view._item.preview.toImage()
    row = [preview.pixelColor(x, preview.height() // 4).red() for x in range(1, preview.width() - 1)]
    assert max(row) - min(row) < 60
    assert 115 < sum(row) / len(row) < 140
    assert preview.width() == round(3200 * view.transform().m11() * view.devicePixelRatioF())
    sx, sy = preview.width() / sample.width, preview.height() / sample.height
    for x in range(round(110 * sx), round(3090 * sx)):
        y = round((900 + (x / sx - 100) * 530 / 3000) * sy)
        assert any(preview.pixelColor(x, p).red() < 250 for p in range(y - 2, y + 3))

    view.actual_size()
    assert view.percent() == 100
    assert view._item.preview.isNull() and view._item.pixmap().width() == 3200


def test_viewer_resamples_visible_area_at_manual_zoom(window, folder):
    path = folder / "Diagonale.png"
    sample = Image.new("L", (4800, 1600), 255)
    ImageDraw.Draw(sample).line((0, 400, 4799, 1199), fill=0)
    sample.save(path)
    window.open_viewer(str(path))
    view = window.viewer.image
    wait_for(lambda: view._scene.sceneRect().width() == 4800)

    def verify_line():
        wait_for(lambda: view._preview_key is not None and view._preview_key == view._preview_target())
        preview, source = view._item.preview.toImage(), view._item.preview_area
        assert preview.width() <= view.viewport().width() * view.devicePixelRatioF() + 2
        sx, sy = source.width() / preview.width(), preview.height() / source.height()
        for x in range(3, preview.width() - 3):
            y = round((400 + (source.left() + x * sx) * 799 / 4799 - source.top()) * sy)
            if 2 <= y < preview.height() - 2:
                assert any(preview.pixelColor(x, p).red() < 250 for p in range(y - 2, y + 3))
        return view._preview_key

    for percent in (65, 83):
        view.zoom(percent / view.percent())
        assert not view.fitted and abs(view.percent() - percent) <= 1
        view.horizontalScrollBar().setValue(view.horizontalScrollBar().minimum())
        left = verify_line()
        view.horizontalScrollBar().setValue(view.horizontalScrollBar().maximum())
        right = verify_line()
        assert left.raster == right.raster
        assert right.area.left() > left.area.left()

    view.actual_size()
    assert view.percent() == 100 and view._item.preview.isNull()


def test_compare_syncs_zoom(window):
    select(window, "Bild 5.jpg", "Bild 10.jpg")
    window.open_compare()
    a, b = window.compare._views
    wait_for(lambda: a._scene.sceneRect().width() == b._scene.sceneRect().width() == 400)
    a.zoom(3)
    assert b.transform().m11() == pytest.approx(a.transform().m11())


def test_library(window, folder):
    window.catalog.add_root(str(folder))
    window.start_index()
    wait_for(lambda: not window._indexing)
    window.show_library(("all",))
    wait_for(lambda: window.model.rowCount() == 7)
    window.show_library(("period", "2022"))
    wait_for(lambda: window.model.rowCount() == 1)
    album = window.catalog.create_album("Test")
    window._add_to_album(album, [str(folder / "Bild 5.jpg")])
    window.show_library(("album", album, "Test"))
    wait_for(lambda: names(window) == ["Bild 5.jpg"])
    window.show_library(("map",))
    wait_for(lambda: len(window.map.map.clusters) == 4)
    window.map.map.grab()
    assert sum(node.count for _, node in window.map.map._drawn) == 4


def test_rename_and_trash_flow(window, folder, monkeypatch):
    path = str(folder / "Bild 5.jpg")
    window.catalog.set_rating([path], 5)
    dialog = RenameDialog([path, str(folder / "Bild 10.jpg")], window.tasks, window.settings)
    wait_for(lambda: dialog.plan)
    dialog._pattern.setText("{datum}_{n:3}")
    assert [os.path.basename(b) for _, b in dialog.plan] == ["2021-05-17_001.jpg", "2022-05-17_002.jpg"]
    dialog._pattern.setText("{quatsch}")
    assert not dialog._ok.isEnabled()


def test_batch_dialog(window, folder, tmp_path, monkeypatch):
    monkeypatch.setattr(QMessageBox, "exec", lambda self: 0)
    dialog = ExportDialog(window.tasks, window.settings, paths=[str(folder / "Bild 5.jpg"), str(folder / "defekt.png")])
    dialog._folder.setText(str(tmp_path / "aus"))
    dialog._format.setCurrentText("WebP")
    dialog._run()
    wait_for(lambda: not dialog._running)
    assert os.listdir(tmp_path / "aus") == ["Bild 5.webp"]


def test_export_one_picture(window, folder, tmp_path, monkeypatch):
    monkeypatch.setattr(QMessageBox, "exec", lambda self: 0)
    path = str(folder / "Bild 5.jpg")  # 400 x 300
    dialog = ExportDialog(window.tasks, window.settings, paths=[path])
    dialog.show()
    wait_for(lambda: dialog._image)
    wait_for(lambda: "400 × 300" in dialog._result.text())
    assert dialog._metadata.isVisible() and not dialog._camera.isVisible()
    dialog._format.setCurrentText("PNG")
    assert not dialog._quality.isEnabled() and not dialog._limit.isEnabled()
    dialog._ratio.setCurrentText("1:1")
    assert dialog.options().crop == pytest.approx((0.125, 0, 0.75, 1))
    wait_for(lambda: "300 × 300" in dialog._result.text())
    dialog._ratio.setCurrentText("3:2")
    dialog._turn.click()
    dialog._camera.setChecked(True)  # lädt neu, solange geht nichts
    assert not dialog._turn.isEnabled() and dialog._image is None
    wait_for(lambda: dialog._image)
    assert dialog._turn.isEnabled()
    wait_for(lambda: "200 × 300" in dialog._result.text())
    dialog._resize.setCurrentIndex(dialog._resize.findData("max_box"))
    assert dialog._width.isVisible() and not dialog._edge.isVisible()
    dialog._width.setValue(100)
    wait_for(lambda: "100 × 150" in dialog._result.text())
    dialog._folder.setText(str(tmp_path / "aus"))
    dialog._run()
    wait_for(lambda: not dialog._running)
    assert formats.load(tmp_path / "aus" / "Bild 5.png").size == (100, 150)
    assert dialog._image is None  # gibt den Speicher frei
    # Als Original geht der Zuschnitt nicht mit
    dialog = ExportDialog(window.tasks, window.settings, paths=[path])
    wait_for(lambda: dialog._image)
    dialog._ratio.setCurrentText("1:1")
    dialog._format.setCurrentIndex(dialog._format.count() - 1)
    assert dialog.options().crop is None and not dialog._ratio.isEnabled() and not dialog._mark.isEnabled()
    dialog.reject()


def test_export_templates_in_the_window(window, folder, tmp_path, monkeypatch):
    monkeypatch.setattr(QMessageBox, "exec", lambda self: 0)
    path = str(folder / "Bild 5.jpg")  # 400 x 300

    def pick(dialog, name):
        dialog._template.setCurrentIndex(next(i for i in range(dialog._template.count())
                                              if dialog._template.itemText(i).startswith(name)))
    dialog = ExportDialog(window.tasks, window.settings, paths=[path])
    wait_for(lambda: dialog._image)
    dialog._quality.setValue(70)
    pick(dialog, "Instagram: Quadrat")
    options = dialog.options()
    assert options.max_box == (1080, 1080) and options.quality == 85 and options.sharpen == "normal"
    assert options.crop == pytest.approx((0.125, 0, 0.75, 1))
    assert not options.keep_metadata and not options.keep_gps and not dialog._turn.isEnabled()
    dialog._format.setCurrentIndex(dialog._format.findData("original"))
    assert dialog.options().crop is None
    dialog._format.setCurrentIndex(0)
    assert dialog.options().crop == pytest.approx((0.125, 0, 0.75, 1))  # der Zuschnitt kommt zurück
    dialog._image = None  # noch nicht geladen
    dialog._view.stop_crop()
    assert dialog.options().ratio == (1, 1)
    dialog._load_image()
    wait_for(lambda: dialog._image)
    pick(dialog, "Instagram: möglichst")  # 4:3 passt ohne Zuschnitt
    assert dialog.options().crop is None and dialog._ratio.findData("template") < 0
    pick(dialog, "Facebook: Titelbild")
    assert dialog.options().max_bytes == 100_000
    pick(dialog, "Eigene")
    options = dialog.options()
    assert options.keep_metadata and options.keep_gps and options.max_box is None and options.crop is None
    dialog.reject()
    dialog = ExportDialog(window.tasks, window.settings, paths=[path, path])
    pick(dialog, "Instagram: Story")
    assert "aus der Mitte" in dialog._note.text()
    dialog._folder.setText(str(tmp_path / "aus"))
    dialog._run()
    wait_for(lambda: not dialog._running)
    assert formats.load(tmp_path / "aus" / "Bild 5.jpg").size == (169, 300)
    assert window.settings.value("batch/quality") is None  # eigene Werte bleiben


def test_crop_by_dragging(app):
    from PySide6.QtGui import QImage

    from dip_workbench.ui.export_dialog import CropView
    view = CropView()
    view.resize(400, 400)
    image = QImage(400, 200, QImage.Format.Format_RGB888)
    image.fill(Qt.GlobalColor.gray)
    view.set_image(image, (4000, 2000))
    view.show()

    def pull(start, end):
        QTest.mousePress(view, Qt.MouseButton.LeftButton, pos=QPoint(*start))
        QTest.mouseMove(view, QPoint(*end))
        QTest.mouseRelease(view, Qt.MouseButton.LeftButton, pos=QPoint(*end))
    view.start_crop(None)
    pull((0, 200), (100, 200))  # linke Kante, das Bild liegt zwischen y 100 und 300
    assert view.crop.getRect() == pytest.approx((0.25, 0, 0.75, 1), abs=0.01)
    pull((400, 300), (300, 200))  # rechte untere Ecke
    assert view.crop.getRect() == pytest.approx((0.25, 0, 0.5, 0.5), abs=0.01)
    pull((200, 150), (900, 900))  # verschieben endet am Rand
    assert view.crop.getRect() == pytest.approx((0.5, 0.5, 0.5, 0.5), abs=0.01)
    view.start_crop(1.0)
    assert view.crop.getRect() == pytest.approx((0.25, 0, 0.5, 1))
    for corner, target in (((300, 300), (250, 290)), ((100, 100), (0, 0)), ((100, 100), (160, 120))):
        pull(corner, target)
        x, y, w, h = view.crop.getRect()
        assert w * 4000 == pytest.approx(h * 2000) and min(x, y) >= 0 and max(x + w, y + h) <= 1 + 1e-9
    before = view.crop.x()
    QTest.keyClick(view, Qt.Key.Key_Left)
    assert view.crop.x() == pytest.approx(max(0, before - 0.01))
    view.close()


def test_export_albums_window(window, folder, tmp_path, monkeypatch):
    monkeypatch.setattr(QMessageBox, "exec", lambda self: 0)
    paths = [str(folder / name) for name in ("Bild 5.jpg", "Bild 10.jpg", "film.mp4")]
    trip, empty = window.catalog.create_album("Reise"), window.catalog.create_album("Leer")
    photo(folder / "weg.jpg")
    window.catalog.add_to_album(trip, [*paths, str(folder / "weg.jpg")])
    (folder / "weg.jpg").unlink()
    opened = []
    monkeypatch.setattr(ExportDialog, "exec", lambda self: opened.append(self))
    window._load_library_tree()
    window.show_library(("album", trip, "Reise"))
    wait_for(lambda: window.model.rowCount() >= 3)
    window.grid.clearSelection()
    window.export()  # ohne Auswahl das ganze Album
    dialog, = opened
    assert [name for name, _ in dialog._groups()] == ["Reise"]
    wait_for(lambda: dialog._unreachable == [str(folder / "weg.jpg")])
    assert "1 Datei ist nicht zu finden" in dialog._note.text() and "1 Video wird unverändert" in dialog._note.text()
    dialog._list.item(1).setCheckState(Qt.CheckState.Unchecked)
    assert not dialog._start.isEnabled()
    dialog._list.item(1).setCheckState(Qt.CheckState.Checked)
    assert dialog._start.isEnabled()
    dialog._folder.setText(str(tmp_path / "aus"))
    dialog._format.setCurrentText("JPEG")
    wait_for(lambda: dialog._unreachable)
    seen = []
    done = dialog._done
    monkeypatch.setattr(dialog, "_done", lambda result: (seen.append(result[1]), done(result)))
    dialog._run()
    wait_for(lambda: not dialog._running)
    assert sorted(p.name for p in (tmp_path / "aus" / "Reise").iterdir()) == ["Bild 10.jpg", "Bild 5.jpg", "film.mp4"]
    assert [tmp_path / "aus" / "Reise"] == list((tmp_path / "aus").iterdir())
    assert seen == [[]] and empty != trip  # die fehlende Datei stand schon im Hinweis


def test_export_videos_only_copies(window, folder):
    dialog = ExportDialog(window.tasks, window.settings, paths=[str(folder / "film.mp4")])
    assert dialog.options().format == "original" and not dialog._format.isEnabled() and not dialog._single
    dialog.reject()


def test_appearance_and_layout(window):
    from dip_workbench.ui.theme import DARK, LIGHT, theme
    window._set_appearance("dark")
    assert theme.colors is DARK
    window.grab()
    window._set_appearance("light")
    assert theme.colors is LIGHT
    assert window.minimumSizeHint().width() <= 1280
    select(window, "Bild 5.jpg")
    window._add_tags(["Urlaub", "Meer"])
    assert window.info_panel._tags == ["Meer", "Urlaub"]
    window.info_panel._chip_flow.itemAt(0).widget().removed.emit("Meer")
    assert window.info_panel._tags == ["Urlaub"]
    window._filter.setText("gibt es nicht")
    assert "Filtern" in window.grid.empty_text


def test_open_path_from_finder(window, folder):
    window.open_path(str(folder / "unter" / "tief.jpg"))
    wait_for(lambda: window.pages.currentWidget() is window.viewer)
    assert window.viewer.path == str(folder / "unter" / "tief.jpg")
    window.open_path(str(folder))
    wait_for(lambda: window.model.rowCount() == 6)
    assert window.pages.currentWidget() is window._browser


def test_side_panels_toggle(window):
    from dip_workbench.ui.widgets import IconButton
    window.show()
    for dock, tip in zip(window._docks, ("Navigation", "Infos")):
        button = next(b for b in window.findChildren(IconButton)
                      if b.toolTip() == f"{tip} ein- oder ausblenden")
        for switch in (button.click, dock.toggleViewAction().trigger):
            switch()
            assert dock.isHidden()
            switch()
            assert not dock.isHidden()


def test_identical_files(window, folder):
    import shutil
    for name in ("Bild 5.jpg", "film.mp4"):
        shutil.copy(folder / name, folder / "unter" / f"Kopie {name}")
    window.catalog.add_root(str(folder))
    window.start_index()
    wait_for(lambda: not window._indexing)
    assert window._mark_copies.isHidden()
    window.show_library(("identical",))
    assert window.model.rowCount() == 0
    wait_for(lambda: window.model.rowCount() == 4)
    assert "2 Gruppen" in window._heading.text()
    assert names(window) == ["Bild 5.jpg", "Kopie Bild 5.jpg", "film.mp4", "Kopie film.mp4"]
    window._mark_copies.click()
    marked = window.grid.selected_paths()
    assert [os.path.basename(p) for p in marked] == ["Kopie Bild 5.jpg", "Kopie film.mp4"]
    assert window.minimumSizeHint().width() <= 1280
    if target := os.environ.get("DIP_WORKBENCH_SHOT"):
        window.resize(1400, 880)
        wait_for(lambda: all(window.thumbs.get(p) for p in window.grid.visible_paths()))
        window.grab().save(target)
    for path in marked:
        os.remove(path)
    window.reload()
    wait_for(lambda: window.model.rowCount() == 0)
    assert "Keine Duplikate" in window.grid.empty_text and window._mark_copies.isHidden()
    # Wechsel während der Suche: deren Ergebnis darf nicht mehr erscheinen
    window.show_library(("identical",))
    window.show_library(("map",))
    window.tasks.pool.waitForDone()
    QApplication.processEvents()
    assert window.pages.currentWidget() is window.map


def test_scrollbar_only_when_needed(window):
    grid, bar = window.grid, window.grid.verticalScrollBar()

    def consistent():
        """Balken sichtbar genau dann, wenn Qt tatsächlich etwas zu scrollen hat."""
        for _ in range(5):
            QApplication.processEvents()
            time.sleep(0.005)
        assert bar.isVisible() == (bar.maximum() > 0)
        return bar.isVisible()

    window.resize(1400, 880)
    assert not consistent()
    if target := os.environ.get("DIP_WORKBENCH_SHOT"):
        wait_for(lambda: all(window.thumbs.get(p) or window.thumbs.failed(p)
                             for p in grid.visible_paths()))
        window.grab().save(target)
    window._size.setValue(360)
    assert consistent()
    window._filter.setText("film")
    assert not consistent()
    window._filter.clear()
    assert consistent()
    seen = set()
    for size in range(100, 361, 20):
        window._size.setValue(size)
        for height in range(500, 1000, 70):
            window.resize(1300 + size % 90, height)
            seen.add(consistent())
    assert seen == {True, False}


def test_scrolling_follows_finger(window):
    """100 Punkte Fingerweg bewegen den Inhalt um 100 Punkte, egal wie groß die Kacheln sind."""
    grid, bar = window.grid, window.grid.verticalScrollBar()
    window.resize(900, 500)
    for size in (200, 360):
        window._size.setValue(size)
        wait_for(lambda: bar.maximum() > 100)
        bar.setValue(0)
        for _ in range(10):  # macOS meldet je Punkt Fingerweg zwei Radeinheiten
            spot = QPointF(50, 50)
            QApplication.sendEvent(grid.viewport(), QWheelEvent(
                spot, grid.viewport().mapToGlobal(spot), QPoint(0, -10), QPoint(0, -20),
                Qt.MouseButton.NoButton, Qt.KeyboardModifier.NoModifier,
                Qt.ScrollPhase.ScrollUpdate, False))
        assert bar.value() == 100
    for view in window.findChildren(QAbstractItemView):
        if view.isVisible():
            view.doItemsLayout()
            assert view.verticalScrollBar().singleStep() == 20, view


def make_sound_video(path):
    import numpy as np
    with av.open(str(path), "w") as container:
        picture = container.add_stream("mpeg4", rate=10)
        context = picture.codec_context
        context.width, context.height, context.pix_fmt = 160, 120, "yuv420p"
        sound = container.add_stream("aac", rate=44100)
        for i in range(30):
            frame = av.VideoFrame.from_image(Image.new("RGB", (160, 120), (i * 8, 80, 200)))
            container.mux(picture.encode(frame))
        for i in range(120):
            frame = av.AudioFrame.from_ndarray(np.zeros((2, 1024), np.float32), "fltp", "stereo")
            frame.sample_rate, frame.pts = 44100, i * 1024
            container.mux(sound.encode(frame))
        container.mux(picture.encode()), container.mux(sound.encode())


def test_video_volume(window, folder, tmp_path):
    viewer = window.viewer
    loud = str(folder / "ton.mp4")
    make_sound_video(loud)
    viewer.open([loud], loud)
    window.pages.setCurrentWidget(viewer)
    wait_for(lambda: viewer._player.hasAudio() and viewer._volume.isEnabled())
    assert viewer._volume.isVisible() and viewer.volume == (100, False)
    assert viewer._audio.volume() == pytest.approx(1)
    viewer._volume.setValue(50)
    assert 0 < viewer._audio.volume() < 0.5
    QTest.keyClick(viewer, Qt.Key.Key_M)
    assert viewer._audio.isMuted()
    if target := os.environ.get("DIP_WORKBENCH_SHOT"):
        window.resize(1400, 880)
        QApplication.processEvents()
        window.grab().save(target)
    viewer._volume.setValue(60)  # Regler bewegen hebt die Stummschaltung auf
    assert viewer.volume == (60, False)
    viewer._mute.click()
    silent = str(folder / "film.mp4")
    viewer.open([silent, str(folder / "Bild 5.jpg")], silent)
    wait_for(lambda: viewer._player.duration() > 2000)
    assert not viewer._volume.isEnabled() and viewer.volume == (60, True)
    viewer.step(1)
    assert not viewer._volume.isVisible() and not viewer._mute.isVisible()
    window.close()
    again = MainWindow(tmp_path / "data", tmp_path / "cache")
    assert again.viewer.volume == (60, True)
    again.close()


def test_dates_and_templates(window, folder, monkeypatch):
    from dip_workbench.ui import dialogs
    shot = os.environ.get("DIP_WORKBENCH_SHOT")
    for number in range(2):
        Image.new("RGB", (60, 40), ("red", "blue")[number]).save(folder / f"IMG-20240820-WA000{number}.jpg")
    paths = [str(folder / n) for n in sorted(os.listdir(folder)) if n.endswith(".jpg")]
    dialog = dialogs.DateDialog(paths, window.catalog, window.tasks, window)
    wait_for(lambda: dialog.plan)
    assert [os.path.basename(p) for p, _ in dialog.plan] == ["IMG-20240820-WA0000.jpg", "IMG-20240820-WA0001.jpg"]
    if shot:
        dialog.show(), QApplication.processEvents(), dialog.grab().save(shot + "-datum.png")
    dialog._ok.click()
    wait_for(lambda: len(dialog.written) == 2)
    dialog.close()
    monkeypatch.setattr(dialogs.QInputDialog, "getText", lambda *a, **k: ("Garten", True))
    dialog = RenameDialog(paths, window.tasks, window.settings, window)
    wait_for(lambda: dialog.plan)
    assert dialog._template.currentText() == "Datum und Uhrzeit"
    new = {os.path.basename(a): os.path.basename(b) for a, b in dialog.plan}
    assert new["IMG-20240820-WA0001.jpg"] == "2024-08-20_002.jpg"
    assert new["Bild 5.jpg"] == "2021-05-17_14-30-00.jpg"
    if shot:
        dialog.show(), QApplication.processEvents(), dialog.grab().save(shot + "-name.png")
    dialog._pattern.setText("Garten_{datum}")
    assert not dialog._delete.isEnabled()
    dialog._save.click()
    assert dialog._template.currentText() == "Garten" and dialog._delete.isEnabled()
    dialog.accept()
    again = RenameDialog(paths, window.tasks, window.settings, window)
    assert again._template.currentText() == "Garten"
    again._delete.click()
    assert again._template.currentText() == "Eigenes Muster"
    again.reject()


def test_review_similar(window, folder, monkeypatch):
    from dip_workbench.ui import main_window
    trashed = []
    monkeypatch.setattr(main_window.QFile, "moveToTrash",
                        staticmethod(lambda p: (trashed.append(p), os.remove(p), True)[2]))
    for number, name in enumerate(("Bild 5", "Bild 10", "Bild 15")):
        with Image.open(folder / f"{name}.jpg") as im:
            im.resize((200, 150)).save(folder / f"IMG-2022051{number}-WA0000.jpg")
    window.catalog.add_root(str(folder))
    window.start_index()
    wait_for(lambda: not window._indexing)
    window.catalog.set_rating([str(folder / "IMG-20220510-WA0000.jpg")], 4)
    window.show_library(("duplicates",))
    page = window.review
    wait_for(lambda: window.pages.currentWidget() is page and len(page.cards) >= 2)
    shown = [[os.path.basename(p) for p in g] for g in page.groups]
    if len(shown) == 1:  # die Testbilder ähneln sich untereinander
        pytest.fail(f"Testbilder nicht unterscheidbar: {shown}")
    total = len(page.groups)
    first = {os.path.basename(c.details.path): c for c in page.cards}
    assert page.cards[0].keep.isChecked() and not page.cards[1].keep.isChecked()
    assert page.cards[0].details.width == 400 and not page.cards[0].badge.isHidden()
    wait_for(lambda: all(c.image._scene.sceneRect().width() for c in page.cards))
    page.cards[0].image.zoom(3)
    a, b = (c.image.view_state() for c in page.cards[:2])
    assert a[0] == pytest.approx(b[0])  # gleicher Ausschnitt trotz anderer Auflösung
    page.cards[0].image.fit()
    if target := os.environ.get("DIP_WORKBENCH_SHOT"):
        window.resize(1400, 880)
        QApplication.processEvents()
        window.grab().save(target + "-paar.png")
    page.cards[0].keep.setChecked(False)
    assert not page._discard.isEnabled()
    window.trash()
    assert not trashed
    page.cards[0].keep.setChecked(True)
    keeper = page.cards[0].details.path
    window.trash()
    assert len(trashed) == 1 and os.path.exists(keeper) and len(page.groups) == total - 1
    assert any(n.startswith("IMG") for n in first)
    if "IMG-20220510-WA0000.jpg" in first:
        assert window.catalog.info([keeper])[keeper].rating == 4
    wait_for(lambda: page.cards)
    page._keep_all.click()
    assert len(trashed) == 1 and len(page.groups) == total - 2
    window.show_library(("duplicates", "grid"))
    wait_for(lambda: window.pages.currentWidget() is window._browser and window.model.rowCount() == 2 * (total - 2))
    window._compare_similar.click() if total > 2 else None


def test_folder_in_info_panel(window, folder, monkeypatch):
    from dip_workbench.ui import main_window
    started = []
    panel = window.info_panel
    assert panel._folder_section.isHidden()
    deep = str(folder / "unter" / "tief.jpg")
    window.catalog.add_root(str(folder))
    window.start_index()
    wait_for(lambda: not window._indexing)
    window.show_library(("all",))
    wait_for(lambda: window.model.rowCount() == 7)
    select(window, "tief.jpg", "Bild 5.jpg")
    assert panel._folder_section.isHidden()  # verschiedene Ordner
    select(window, "tief.jpg")
    assert panel._folder.text() == str(folder / "unter") and not panel._folder_section.isHidden()
    if target := os.environ.get("DIP_WORKBENCH_SHOT"):
        window.resize(1400, 880)
        wait_for(lambda: panel._form.rowCount())
        QApplication.processEvents()
        window.grab().save(target + "-ordner.png")
    reveal, browse = panel.folder_buttons
    if os.uname().sysname == "Darwin":
        with monkeypatch.context() as patch:
            patch.setattr(main_window.subprocess, "Popen", started.append)
            reveal.click()
        assert started == [["open", "-R", deep]]
    window._side_choice.button(1).click()
    browse.click()
    wait_for(lambda: names(window) == ["tief.jpg"])
    wait_for(lambda: window.grid.selected_paths() == [deep])
    assert window._view == () and window._tabs.currentIndex() == 0
    window.open_viewer(deep)
    assert panel._folder.text() == str(folder / "unter")
    browse.click()
    wait_for(lambda: window.pages.currentWidget() is window._browser and window.grid.selected_paths() == [deep])


def test_library_folder_tree(window, folder):
    window.catalog.add_root(str(folder))
    window.start_index()
    wait_for(lambda: not window._indexing)

    def node(*names):
        item = window._library.invisibleRootItem()
        for name in names:
            item = next(item.child(i) for i in range(item.childCount()) if item.child(i).text(0) == name)
        return item

    drive = node("Ordner").child(0).text(0)
    assert node("Ordner").isExpanded() and node("Ordner", drive).isExpanded()
    assert node("Ordner", drive, "Bilder").text(1) == "7"
    window._library_clicked(node("Ordner", drive, "Bilder", "unter"))
    wait_for(lambda: names(window) == ["tief.jpg"])
    assert window._heading.text() == "unter" and window._heading_path.text() == str(folder)
    node("Ordner", drive, "Bilder").setExpanded(True)
    node("Zeitleiste").setExpanded(False)
    window._library.setCurrentItem(node("Ordner", drive, "Bilder", "unter"))
    window._load_library_tree()
    assert node("Ordner", drive, "Bilder").isExpanded() and not node("Zeitleiste").isExpanded()
    assert window._library.currentItem().text(0) == "unter"
    window._library_clicked(node("Ordner", drive, "Bilder"))
    wait_for(lambda: window.model.rowCount() == 7)
    if target := os.environ.get("DIP_WORKBENCH_SHOT"):
        window._side_choice.button(1).click()
        window.resize(1400, 880)
        QApplication.processEvents()
        window.grab().save(target + "-baum.png")


def test_drives_in_library(window, folder, monkeypatch):
    from dip_workbench import volumes
    from dip_workbench.ui import main_window
    mounts = {"/": ("apfs", "/dev/disk1"), "/Volumes/Fotos": ("exfat", "/dev/disk9"),
              "/Volumes/captures": ("smbfs", "//ich@nas.local/captures")}
    monkeypatch.setattr(volumes, "mounted", lambda: mounts)
    window._system_name = "Macintosh HD"
    paths = ["/Volumes/Fotos/Urlaub", "/Volumes/captures/Fujifilm", "/Volumes/Alt/Archiv", str(folder)]
    real = os.path.isdir
    monkeypatch.setattr(main_window.os.path, "isdir",
                        lambda p: p in ("/Volumes/Fotos/Urlaub", str(folder)) or real(p))
    for path in paths:
        window.catalog.add_root(path)
    window._load_library_tree()
    wait_for(lambda: len(window._unreachable) == 2)

    def tree():
        top = next(window._library.topLevelItem(i) for i in range(window._library.topLevelItemCount())
                   if window._library.topLevelItem(i).text(0) == "Ordner")
        return {top.child(i).text(0): [top.child(i).child(k).text(0) for k in range(top.child(i).childCount())]
                for i in range(top.childCount())}

    assert tree() == {"Macintosh HD": ["Bilder"], "Fotos": ["Urlaub"], "Alt (nicht verbunden)": ["Archiv"],
                      "captures": ["Fujifilm (nicht erreichbar)"]}
    if target := os.environ.get("DIP_WORKBENCH_SHOT"):
        window._side_choice.button(1).click()
        window.resize(1400, 880)
        QApplication.processEvents()
        window.grab().save(target + "-laufwerk.png")
    del mounts["/Volumes/Fotos"]
    window._load_library_tree()
    assert "Fotos (nicht verbunden)" in tree()


def test_world_map(window, folder, monkeypatch):
    from dip_workbench.ui.map_view import MiniMap
    window.catalog.add_root(str(folder))
    window.start_index()
    wait_for(lambda: not window._indexing)
    spots = {"Bild 5.jpg": (52.52, 13.405), "Bild 10.jpg": (52.39, 13.064), "Bild 15.jpg": (48.208, 16.373),
             "unter/tief.jpg": (52.39, 13.064)}
    for name, (lat, lon) in spots.items():
        window.catalog._db.execute("UPDATE files SET lat=?,lon=? WHERE path=?", (lat, lon, str(folder / name)))
    window.resize(1400, 880)
    page, world = window.map, window.map.map
    window.show_library(("map",))
    wait_for(lambda: len(world.clusters) == 4 and world._flight.state() == world._flight.State.Stopped)
    assert page._show.text() == "4 Fotos anzeigen"
    world._jump(world.center, 3)

    def settled():
        return world._split.state() == world._split.State.Stopped == world._flight.state()
    wait_for(settled)
    world.grab()
    (_, group), = world._drawn
    assert group.count == 4
    world.open_node(group)
    wait_for(lambda: settled() and world.zoom > 4)
    world.grab()
    assert len(world._drawn) > 1 and sum(n.count for _, n in world._drawn) == 4
    # Während der Teilung starten die Gruppen an der gemeinsamen Stelle
    world._jump(world.center, 3)
    wait_for(settled)
    world._jump((group.x, group.y), 6)
    world._split.pause(), world._split.setCurrentTime(0)
    assert len({(round(x), round(y)) for x, y, _ in world._markers()}) == 1
    world._split.stop()
    # Zwei Fotos am selben Ort lassen sich nicht weiter teilen und erscheinen als Raster
    world.open_node(world.clusters.leaf_of[str(folder / "Bild 10.jpg")])
    wait_for(lambda: window.pages.currentWidget() is window._browser and window.model.rowCount() == 2)
    assert not window._back_to_map.isHidden()
    before = world.zoom
    window._back_to_map.click()
    wait_for(lambda: window.pages.currentWidget() is page and not world.loading)
    assert world.zoom == before  # Ausschnitt bleibt
    page.folder_chosen.emit(str(folder / "unter"))
    wait_for(lambda: len(world.clusters) == 1)
    assert page._folder.currentText() == "unter"
    page.closed.emit()
    assert window.pages.currentWidget() is window._browser
    # Kleine Karte im Info-Bereich
    window.open_folder(str(folder))
    wait_for(lambda: names(window)[:1] == ["Bild 5.jpg"])
    select(window, "Bild 5.jpg")
    wait_for(lambda: window.info_panel.findChildren(MiniMap))
    QTest.mouseClick(window.info_panel.findChildren(MiniMap)[0], Qt.MouseButton.LeftButton)
    wait_for(lambda: window.pages.currentWidget() is page and not world.loading)
    assert world.zoom == 16 and world._focus == str(folder / "Bild 5.jpg")
    QTest.keyClick(page, Qt.Key.Key_Escape)
    assert window.pages.currentWidget() is window._browser and window._view == ()


def test_info_panel_scrolls(window, folder):
    window.catalog.add_tags([str(folder / "Bild 5.jpg")], [f"Schlagwort {i}" for i in range(9)])
    panel = window.info_panel
    select(window, "Bild 5.jpg")
    wait_for(lambda: panel._form.rowCount() > 5)
    for height in (900, 600, 500):
        window.resize(1300, height)
        for _ in range(5):
            QApplication.processEvents()
        body = panel.widget()
        assert body.height() >= body.layout().heightForWidth(body.width())
        assert panel.verticalScrollBar().maximum() == max(0, body.height() - panel.viewport().height())
    assert panel.verticalScrollBar().maximum() > 0
    from dip_workbench.ui.map_view import MiniMap
    last, = panel.findChildren(MiniMap)
    panel.verticalScrollBar().setValue(9999)
    bottom = last.mapTo(panel.viewport(), last.rect().bottomLeft()).y()
    assert bottom < panel.viewport().height()


def test_clean_up_missing(window, folder, monkeypatch):
    from PySide6.QtCore import QFile
    from PySide6.QtWidgets import QMessageBox
    window.catalog.add_root(str(folder))
    window.start_index()
    wait_for(lambda: not window._indexing)
    total = len(window.catalog.library_paths())
    monkeypatch.setattr(QFile, "moveToTrash", staticmethod(lambda p: (os.remove(p), True)[1]))
    select(window, "Bild 5.jpg")
    window.trash()
    assert len(window.catalog.library_paths()) == total - 1  # sofort ausgeblendet
    window.catalog.set_rating([str(folder / "Bild 10.jpg")], 3)
    os.remove(folder / "Bild 10.jpg")
    shown = []

    def answer(label):
        def run(box):
            shown.append((box.text(), box.informativeText()))
            next(b for b in box.buttons() if b.text() == label).click()
        return run
    for label, left in (("Abbrechen", total), ("Einträge löschen", total - 2)):
        count = len(shown)
        monkeypatch.setattr(QMessageBox, "exec", answer(label))
        window.clean_up()
        wait_for(lambda: len(shown) > count and not window._indexing)
        assert len(window.catalog.all_paths()) == left
    assert shown[0][0] == "2 Dateien gibt es nicht mehr." and "1 davon mit Bewertung" in shown[0][1]
    told = []
    monkeypatch.setattr(QMessageBox, "information", lambda *a: told.append(a[2]))
    window.clean_up()
    wait_for(lambda: told)
    assert told == ["Es gibt keine Einträge gelöschter Dateien."]


def test_cameras_in_sidebar(window, folder):
    window.catalog.add_root(str(folder))
    window.start_index()
    wait_for(lambda: not window._indexing)
    window.catalog._db.execute("UPDATE files SET lens='XF35mmF2' WHERE name='Bild 5.jpg'")
    window._load_library_tree()
    tree = window._library
    top = sidebar_item(window, "Kameras")
    models = {top.child(i).text(0): top.child(i) for i in range(top.childCount())}
    assert list(models) == ["FUJIFILM X-T5", "Ohne Kameraangabe"]
    fuji = models["FUJIFILM X-T5"]
    assert fuji.text(1) == "4" and models["Ohne Kameraangabe"].childCount() == 0
    assert [fuji.child(i).text(0) for i in range(fuji.childCount())] == ["XF35mmF2", "Ohne Objektivangabe"]
    window._library_clicked(top)
    assert top.isExpanded()
    window._library_clicked(fuji)
    wait_for(lambda: window.model.rowCount() == 4)
    window._library_clicked(fuji.child(0))
    wait_for(lambda: names(window) == ["Bild 5.jpg"])


def test_picture_profiles_in_sidebar(window, folder):
    window.catalog.add_root(str(folder))
    window.start_index()
    wait_for(lambda: not window._indexing)
    window.catalog._db.execute("UPDATE files SET profile='Classic Chrome' WHERE name='Bild 10.jpg'")
    window._load_library_tree()
    tree = window._library
    top = sidebar_item(window, "Bildprofile")
    assert top.childCount() == 1 and top.child(0).text(0) == "Classic Chrome" and top.child(0).text(1) == "1"
    window._library_clicked(top.child(0))
    wait_for(lambda: names(window) == ["Bild 10.jpg"])


def test_review_blurry_and_closed_eyes(window, folder):
    import numpy as np
    window.catalog.add_root(str(folder))
    window.start_index()
    wait_for(lambda: not window._indexing)
    tree = window._library

    def cleanup():
        top = next(tree.topLevelItem(i) for i in range(tree.topLevelItemCount())
                   if tree.topLevelItem(i).text(0) == "Aufräumen")
        return top, [(top.child(i).text(0), top.child(i).text(1)) for i in range(top.childCount())]
    assert cleanup()[1] == [("Bitgleiche Dateien", ""), ("Fast gleiche Bilder", "")]  # nichts unscharf
    db = window.catalog._db
    db.execute("UPDATE files SET sharpness=0.1 WHERE name='Bild 5.jpg'")
    db.execute("INSERT INTO persons(id,name) VALUES(1,'Anna')")
    db.execute("INSERT INTO faces(file_id,x,y,w,h,score,embedding,person_id,eyes) VALUES("
               "(SELECT id FROM files WHERE name='Bild 10.jpg'),.2,.2,.4,.4,1,?,1,0.02)",
               (np.zeros(512, dtype=np.float32).tobytes(),))
    window._load_library_tree()
    top, children = cleanup()
    assert top.isExpanded()
    assert children[2:] == [("Unscharf", "1"), ("Augen zu", "1")]
    assert top.child(2).toolTip(0) == "Vermutlich unscharf"
    window._library_clicked(top.child(2))
    wait_for(lambda: names(window) == ["Bild 5.jpg"])
    window._library_clicked(top.child(3))
    wait_for(lambda: names(window) == ["Bild 10.jpg"])
    window.grid.setCurrentIndex(window.proxy.index(0, 0))
    form = window.info_panel._form
    wait_for(lambda: any(form.itemAt(i).widget() and form.itemAt(i).widget().text() == "Augen geschlossen: Anna"
                         for i in range(form.count())))
    # Druckgrößen stehen bei Fotos dabei
    texts = [form.itemAt(i).widget().text() for i in range(form.count()) if form.itemAt(i).widget()]
    assert "Druckgrößen" in texts and any(t.startswith("zu wenig Auflösung ab 9\u00a0×") for t in texts)


def test_name_person_with_pencil(window, folder, monkeypatch):
    import numpy as np
    from PySide6.QtCore import QPoint
    from PySide6.QtWidgets import QInputDialog
    from dip_workbench.ui.panels import _pencil_rect
    window.catalog.add_root(str(folder))
    window.start_index()
    wait_for(lambda: not window._indexing)
    db = window.catalog._db
    for person, name in enumerate(("Bild 5.jpg", "Bild 10.jpg", "Bild 15.jpg"), 1):
        db.execute("INSERT INTO persons(id) VALUES(?)", (person,))
        db.execute("INSERT INTO faces(file_id,x,y,w,h,score,embedding,person_id) VALUES("
                   "(SELECT id FROM files WHERE name=?),.2,.2,.4,.4,1,?,?)",
                   (name, np.eye(1, 512, person, dtype=np.float32).tobytes(), person))
    window.resize(1300, 800)
    window.show_library(("persons",))
    page = window.persons_page
    window.persons_view.grab()
    asked = []

    def answer(name):
        monkeypatch.setattr(QInputDialog, "getItem", lambda *a: (asked.append(a[3][0]), (name, True))[1])

    def pencil(row):
        return _pencil_rect(page.visualItemRect(page.item(row))).center()

    def person_at(row):
        return page.item(row).data(Qt.ItemDataRole.UserRole)
    first = person_at(0).id
    answer("Anna")
    QTest.mouseClick(page.viewport(), Qt.MouseButton.LeftButton, pos=pencil(0))
    assert asked == [""] and {p.id: p.name for p in window.catalog.persons()}[first] == "Anna"
    assert window.pages.currentWidget() is window.persons_view
    # Neben dem Knopf wird ausgewählt; F2 benennt die Auswahl
    QTest.mouseClick(page.viewport(), Qt.MouseButton.LeftButton, pos=pencil(1) - QPoint(50, 30))
    assert len(asked) == 1 and [p.id for p in page.selected()] == [person_at(1).id]
    answer("Berta")
    window.rename()
    assert sorted(p.name for p in window.catalog.persons()) == ["", "Anna", "Berta"]
    # In den Bildern einer Person: Knopf oben; ein vorhandener Name legt zusammen
    unnamed = next(p.id for p in window.catalog.persons() if not p.name)
    window.show_library(("person", unnamed))
    wait_for(lambda: window.model.rowCount() == 1)
    assert not window._name_person.isHidden()
    answer("Anna")
    window._name_person.click()
    wait_for(lambda: window.model.rowCount() == 2)
    assert window._view == ("person", first) and len(window.catalog.persons()) == 2
    window.show_library(("all",))
    assert window._name_person.isHidden()


def test_tags_as_tiles(window, folder):
    tree, page = window._library, window.tags_page
    entry = sidebar_item(window, "Schlagwörter")
    window._library_clicked(entry)
    assert window.pages.currentWidget() is page and page.count() == 0
    assert "Noch keine" in window._count.text()
    window.open_folder(str(folder))
    wait_for(lambda: window.pages.currentWidget() is window._browser and window.model.rowCount() == 6)
    select(window, "Bild 5.jpg", "Bild 10.jpg")
    window._add_tags(["Urlaub"])
    select(window, "Bild 15.jpg")
    window._add_tags(["urlaub", "Ärger", "Zoo"])
    window.show_library(("tags",))
    window.resize(1300, 800)
    page.grab()
    shown = [page.item(i).data(Qt.ItemDataRole.UserRole)[:2] for i in range(page.count())]
    assert [name.casefold() for name, _ in shown] == ["ärger", "urlaub", "zoo"]
    assert {name.casefold(): n for name, n in shown} == {"urlaub": 3, "ärger": 1, "zoo": 1}
    holiday = next(page.item(i) for i in range(page.count()) if page.item(i).text().casefold() == "urlaub")
    QTest.mouseClick(page.viewport(), Qt.MouseButton.LeftButton, pos=page.visualItemRect(holiday).center())
    wait_for(lambda: window.pages.currentWidget() is window._browser and window.model.rowCount() == 3)
    assert window._view[0] == "tag"
    select(window, "Bild 5.jpg")
    window._remove_tag("Urlaub")
    wait_for(lambda: window.model.rowCount() == 2)
    os.remove(folder / "Bild 15.jpg")
    window.catalog.set_missing([str(folder / "Bild 15.jpg")])
    assert [(t.casefold(), n) for t, n, _ in window.catalog.tag_counts()] == [("urlaub", 1)]


def test_drives_and_include_folder(window, folder, tmp_path, monkeypatch):
    from pathlib import Path
    from PySide6.QtWidgets import QMessageBox
    from dip_workbench import volumes
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: home))
    inner = volumes.Volume("/", "Mac", "internal")
    disk = volumes.Volume(str(folder), "Fotoplatte", "external")
    gone = volumes.Volume(str(tmp_path / "weg"), "Weg", "network")
    connected = [inner, disk, gone]
    monkeypatch.setattr(volumes, "drives", lambda _: list(connected))
    drives, tree = window._drive_list, window._folder_tree

    def root():
        return window._folders.filePath(tree.rootIndex())
    window._load_drives()
    assert [drives.topLevelItem(i).text(0) for i in range(3)] == ["Mac", "Fotoplatte", "Weg"]
    assert drives.currentItem().text(0) == "Fotoplatte" and root() == str(folder)
    window._drive_clicked(drives.topLevelItem(0))
    wait_for(lambda: window._folder == str(home))
    assert root() == "/" and drives.currentItem().text(0) == "Mac"
    window._recursive.setChecked(True)
    window._drive_clicked(drives.topLevelItem(1))
    wait_for(lambda: window._folder == str(folder) and window.model.rowCount() == 6)
    assert not window._recursive.isChecked()
    window._drive_clicked(drives.topLevelItem(2))
    wait_for(lambda: "nicht erreichbar" in window.statusBar().currentMessage())
    assert window._folder == str(folder) and drives.currentItem().text(0) == "Fotoplatte"
    # Unterordner aufnehmen, danach den übergeordneten
    deep = str(folder / "unter")
    window.open_folder(deep)
    assert window._include.isEnabled() and window._include.text() == "Zur Bibliothek hinzufügen"
    window._include.click()
    assert window.catalog.roots() == [deep]
    assert not window._include.isEnabled() and window._include.text() == "In der Bibliothek"
    wait_for(lambda: not window._indexing)
    assert len(window.catalog.library_paths()) == 1
    window.open_folder(str(folder))
    monkeypatch.setattr(QMessageBox, "question", lambda *a: QMessageBox.StandardButton.No)
    window._include.click()  # ganzes Laufwerk: erst nach Rückfrage
    assert window.catalog.roots() == [deep]
    monkeypatch.setattr(QMessageBox, "question", lambda *a: QMessageBox.StandardButton.Yes)
    window._include.click()
    assert window.catalog.roots() == [str(folder)]
    wait_for(lambda: not window._indexing)
    assert len(window.catalog.library_paths()) == 7
    # „Bilder 2“ liegt neben dem Ordner, nicht darin
    assert window.catalog.in_library(deep) and not window.catalog.in_library(f"{folder} 2")
    connected.remove(disk)  # Laufwerk abgezogen
    window._load_drives()
    assert window._folder == str(home) and root() == "/"


def test_name_face_from_photo(window, folder, monkeypatch):
    import numpy as np
    from PySide6.QtWidgets import QInputDialog
    window.catalog.add_root(str(folder))
    window.start_index()
    wait_for(lambda: not window._indexing)
    vector = np.eye(1, 512, 3, dtype=np.float32).tobytes()
    for name in ("Bild 5.jpg", "Bild 10.jpg"):
        window.catalog._db.execute("INSERT INTO faces(file_id,x,y,w,h,score,embedding) VALUES("
                                   "(SELECT id FROM files WHERE name=?),.2,.2,.4,.4,.9,?)", (name, vector))
    panel = window.info_panel
    select(window, "Bild 5.jpg")
    assert len(panel.loose_buttons) == 1 and panel.add_person.text() == "Weitere Person hinzufügen …"
    monkeypatch.setattr(QInputDialog, "getItem", lambda *a: ("Opa", True))
    panel.loose_buttons[0].click()
    assert "Opa" in panel._persons.text() and not panel.loose_buttons
    wait_for(lambda: window.catalog.persons()[0].count == 2)  # Bild 10 kommt von allein dazu
    select(window, "Bild 15.jpg")
    assert not panel.loose_buttons and panel.add_person.text() == "Person hinzufügen …"
    panel.add_person.click()
    assert "Opa" in panel._persons.text() and window.catalog.persons()[0].count == 3
    # Eigener Unterpunkt für Unbekannte
    window.catalog._db.execute("INSERT INTO faces(file_id,x,y,w,h,score,embedding) VALUES("
                               "(SELECT id FROM files WHERE name='tief.jpg'),.2,.2,.4,.4,.9,?)",
                               (np.eye(1, 512, 9, dtype=np.float32).tobytes(),))
    window.show_library(("persons",))
    assert window.persons_page.count() == 1
    window.show_library(("strangers",))
    wait_for(lambda: window.persons_page.count() == 1)
    assert "Wer ist das?" in window.persons_page.item(0).text()
    window.persons_page.opened.emit(window.persons_page.item(0).data(Qt.ItemDataRole.UserRole))
    wait_for(lambda: names(window) == ["tief.jpg"])
    monkeypatch.setattr(QInputDialog, "getItem", lambda *a: ("Anna", True))
    window._name_person.click()
    assert window._view[0] == "person" and {p.name for p in window.catalog.persons()} == {"Opa", "Anna"}
    window.show_library(("strangers",))
    wait_for(lambda: window._count.text() == "0 Unbekannte")
    assert window.persons_page.count() == 0


def test_placeholder_time_is_shown(window, folder):
    path = folder / "IMG-20240726-WA0005.jpg"
    photo(path, taken="2024:07:26 12:00:00")
    window.reload()
    wait_for(lambda: path.name in names(window))
    select(window, path.name)
    form = window.info_panel._form
    wait_for(lambda: form.rowCount())
    shown = form.itemAt(0, form.ItemRole.FieldRole).widget().text()
    assert shown == "26.07.2024, 12:00:00\n12 Uhr ist ein Platzhalter"


def test_ignore_strangers(window, folder, monkeypatch):
    import numpy as np
    from PySide6.QtWidgets import QInputDialog, QMessageBox
    window.catalog.add_root(str(folder))
    window.start_index()
    wait_for(lambda: not window._indexing)

    def face(name, who):
        window.catalog._db.execute("INSERT INTO faces(file_id,x,y,w,h,score,embedding) VALUES("
                                   "(SELECT id FROM files WHERE name=?),.2,.2,.4,.4,.9,?)",
                                   (name, np.eye(1, 512, who, dtype=np.float32).tobytes()))
    for who in range(4):
        face("Bild 5.jpg", who)
    page, view = window.persons_page, window.persons_view
    window.show_library(("strangers",))
    wait_for(lambda: page.count() == 4)
    assert not view.selection.isEnabled() and not view.ignored.isEnabled()
    page.item(0).setSelected(True)
    assert view.selection.text() == "1 ignorieren"
    gone = page.selected()[0].faces
    view.selection.click()
    wait_for(lambda: page.count() == 3)
    assert window.catalog.persons() == [] and window.catalog.loose_count() == 3
    # Dieselbe Person auf einem neuen Foto bleibt ignoriert
    who = int(np.frombuffer(window.catalog._all("SELECT embedding FROM faces WHERE id=?", gone)[0][0],
                            dtype=np.float32).argmax())
    face("Bild 10.jpg", who)
    assert window.catalog.assign_persons() == 1 and window.catalog.loose_count() == 3
    assert window.catalog.loose_faces_in(str(folder / "Bild 10.jpg")) == []
    monkeypatch.setattr(QMessageBox, "question", lambda *a: QMessageBox.StandardButton.Yes)
    view.everything.click()
    wait_for(lambda: window._count.text() == "0 Unbekannte")
    assert view.ignored.text() == "Ignorierte (4)" and not view.everything.isEnabled()
    window.catalog.show_all_persons()  # betrifft nur von Hand ausgeblendete Personen
    assert window.catalog.persons() == []
    view.ignored.click()
    wait_for(lambda: page.count() == 4)
    page.item(1).setSelected(True)
    assert view.selection.text() == "1 zurückholen"
    view.selection.click()
    wait_for(lambda: page.count() == 3)
    assert window.catalog.loose_count() == 1
    # Doch bekannt: Ein Name holt die Person heraus
    monkeypatch.setattr(QInputDialog, "getItem", lambda *a: ("Nachbar", True))
    page.rename_requested.emit(page.item(0).data(Qt.ItemDataRole.UserRole))
    wait_for(lambda: page.count() == 2)
    assert [p.name for p in window.catalog.persons()] == ["Nachbar"]


def test_choose_several_faces_by_clicking(window, folder):
    import numpy as np
    from PySide6.QtCore import QPoint
    window.catalog.add_root(str(folder))
    window.start_index()
    wait_for(lambda: not window._indexing)
    for who in range(4):
        window.catalog._db.execute("INSERT INTO faces(file_id,x,y,w,h,score,embedding) VALUES("
                                   "(SELECT id FROM files WHERE name='Bild 5.jpg'),.2,.2,.4,.4,.9,?)",
                                   (np.eye(1, 512, who, dtype=np.float32).tobytes(),))
    window.resize(1300, 800)
    page, button = window.persons_page, window.persons_view.selection
    window.show_library(("strangers",))
    wait_for(lambda: page.count() == 4)
    window.persons_view.grab()

    def click(row):
        QTest.mouseClick(page.viewport(), Qt.MouseButton.LeftButton,
                         pos=page.visualItemRect(page.item(row)).center() - QPoint(0, 40))
    click(0), click(2), click(3), click(2)  # ohne Zusatztaste; der zweite Klick wählt ab
    assert button.text() == "2 ignorieren"
    window.persons_view.grab()
    button.click()
    wait_for(lambda: page.count() == 2)
    assert window.catalog.ignored_count() == 2 and not button.isEnabled()
    window._offer_download = lambda text: None  # ohne Modelle käme eine Nachfrage
    window.show_library(("persons",))
    assert not page.choosing and button.isHidden()


def test_face_frames_in_viewer(window, folder, monkeypatch):
    import numpy as np
    from PySide6.QtWidgets import QInputDialog
    window.catalog.add_root(str(folder))
    window.start_index()
    wait_for(lambda: not window._indexing)

    def face(name, who, x):
        window.catalog._db.execute("INSERT INTO faces(file_id,x,y,w,h,score,embedding) VALUES("
                                   "(SELECT id FROM files WHERE name=?),?,.3,.2,.3,.9,?)",
                                   (name, x, np.eye(1, 512, who, dtype=np.float32).tobytes()))
    face("Bild 5.jpg", 1, .1)
    face("Bild 5.jpg", 2, .6)
    face("Bild 10.jpg", 2, .4)
    window.resize(1300, 800)
    window.open_viewer(str(folder / "Bild 5.jpg"))
    viewer, image = window.viewer, window.viewer.image
    wait_for(lambda: viewer._stack.currentWidget() is image)
    QTest.qWait(200)
    image.grab()
    assert len(image._faces) == 2
    clicked = []
    window._face_menu = lambda person, real=window._face_menu: clicked.append(real(person)) or clicked[-1]

    def choose(number, text):
        QTest.mouseClick(image.viewport(), Qt.MouseButton.LeftButton,
                         pos=image.face_frame(number).center().toPoint())
        menu = clicked[-1]
        action = next(a for a in menu.actions() if a.text() == text)
        menu.close()
        action.trigger()
    monkeypatch.setattr(QInputDialog, "getItem", lambda *a: ("Opa", True))
    choose(0, "Benennen …")
    assert [f.name for f in image._faces] == ["Opa", ""] and window.pages.currentWidget() is viewer
    choose(1, "Ignorieren")
    wait_for(lambda: len(image._faces) == 1)
    wait_for(lambda: window.catalog.loose_count() == 0)  # dasselbe Gesicht auf Bild 10 folgt
    assert window.catalog.ignored_count() == 1
    choose(0, "Das ist nicht Opa")
    assert [f.name for f in image._faces] == [""] and window.catalog.persons() == []
    QTest.keyClick(viewer, Qt.Key.Key_G)
    assert image._faces == [] and not window.settings.value("faces", True, type=bool)
    QTest.keyClick(viewer, Qt.Key.Key_G)
    viewer.toggle_slideshow()
    assert image._faces == []  # in der Diashow stören Rahmen
    viewer.toggle_slideshow()
    assert len(image._faces) == 1
    window.open_viewer(str(folder / "Bild 15.jpg"))
    assert image._faces == []


def test_macos_adds_nothing_to_edit_menu(window):
    title = next(a.text() for a in window.menuBar().actions() if "Bearbeiten" in a.text())
    assert title.endswith("\u200b")  # sonst ergänzt macOS Diktat, Emoji und automatisches Ausfüllen


def test_back_up_and_restore_catalog(window, folder, tmp_path, monkeypatch):
    from dip_workbench.ui import backup_dialogs
    window.catalog.add_root(str(folder))
    rated = str(folder / "Bild 5.jpg")
    window.catalog.set_rating([rated], 4)
    window._size.setValue(240)
    window.settings.setValue("thumb_size", 240)
    window.settings.setValue("appearance", "dark")
    target = tmp_path / "Sicherung"

    def save(dialog):
        assert any("nicht enthalten" in w.text() for w in dialog.findChildren(backup_dialogs.QLabel))
        monkeypatch.setattr(backup_dialogs.QFileDialog, "getSaveFileName", lambda *a: (str(target), ""))
        dialog._choose()
        wait_for(lambda: not dialog._running)
        assert "Gesichert und geprüft: 1 Foto" in dialog._text.text(), dialog._error.text()

    monkeypatch.setattr(backup_dialogs.BackupDialog, "exec", save)
    window.back_up()
    target = target.with_suffix(".dipcat")
    assert target.is_file()

    window.catalog.set_rating([rated], 1)
    window.catalog.remove_root(str(folder))
    window._set_appearance("light")
    window._size.setValue(100)
    moved = folder.with_name("Umgezogen")
    window.open_folder(str(tmp_path))
    folder.rename(moved)

    def play_back(dialog):
        dialog.show()
        wait_for(lambda: not dialog._running)
        assert "nicht gefunden" in dialog._places.item(0).text()
        monkeypatch.setattr(backup_dialogs.QFileDialog, "getExistingDirectory", lambda *a: str(moved))
        dialog._choose()
        wait_for(lambda: not dialog._running)
        assert "nicht" not in dialog._places.item(0).text()
        dialog._ok.click()
        wait_for(lambda: dialog.restored)

    monkeypatch.setattr(backup_dialogs.RestoreDialog, "exec", play_back)
    window.restore_from(str(target))
    assert window.catalog.roots() == [str(moved)]
    assert window.catalog.info([str(moved / "Bild 5.jpg")])[str(moved / "Bild 5.jpg")].rating == 4
    assert window._size.value() == 240
    assert next(a for a in window._modes.actions() if a.isChecked()).data() == "dark"
    wait_for(lambda: not window._indexing and window.model.rowCount() > 0)
    data = tmp_path / "data"
    assert len(list((data / "backups").glob("*.dipcat"))) == 1
    assert not list(data.glob("zurueckspielen-*")) and not list(data.glob("sicherung-*"))
    window._set_appearance("system")


def test_unusable_backup_changes_nothing(window, folder, tmp_path, monkeypatch):
    from dip_workbench.ui import backup_dialogs
    window.catalog.add_root(str(folder))
    (tmp_path / "x.dipcat").write_bytes(b"nichts")

    def look(dialog):
        wait_for(lambda: not dialog._running)
        assert "beschädigt" in dialog._error.text() and dialog._ok.isHidden()
        dialog.reject()

    monkeypatch.setattr(backup_dialogs.RestoreDialog, "exec", look)
    window.restore_from(str(tmp_path / "x.dipcat"))
    assert window.catalog.roots() == [str(folder)] and not window._restoring
    wait_for(lambda: not window._indexing)


def test_settle_suggestions(window, folder, monkeypatch):
    from PySide6.QtWidgets import QMessageBox
    window.catalog.add_root(str(folder))
    window.start_index()
    wait_for(lambda: not window._indexing)
    paths = [str(folder / f"Bild {n}.jpg") for n in (5, 10, 15)]
    for path in paths:
        window.catalog.save_suggestions(window.catalog.ensure(path), [("dog", 0.9), ("cat", 0.8)])
    # im Info-Bereich
    select(window, "Bild 5.jpg", "Bild 10.jpg")
    chips = window.info_panel.suggestion_chips
    assert len(chips) == 2
    chips[0].accepted.emit()
    assert len(window.catalog.tagged("Hund")) == 2 and len(window.info_panel.suggestion_chips) == 1
    # Übersicht und Raster
    window.show_library(("suggestions",))
    page = window.tags_page
    assert {page.item(i).text() for i in range(page.count())} == {"Hund", "Katze"}
    page.opened.emit("Katze")
    wait_for(lambda: window.model.rowCount() == 3 and window._view == ("suggestion", "cat"))
    assert window._accept_shown.isVisible() and window._accept_shown.text() == "Alle übernehmen"
    select(window, "Bild 5.jpg")
    assert window._reject_shown.text() == "1 verwerfen"
    window._reject_shown.click()
    wait_for(lambda: window.model.rowCount() == 2)
    window.grid.clearSelection()
    monkeypatch.setattr(QMessageBox, "question", lambda *a: QMessageBox.StandardButton.No)
    window._accept_shown.click()
    assert not window.catalog.tagged("Katze")
    monkeypatch.setattr(QMessageBox, "question", lambda *a: QMessageBox.StandardButton.Yes)
    window._accept_shown.click()
    assert len(window.catalog.tagged("Katze")) == 2
    assert window._view == ("suggestions",) and page.count() == 1
    window.show_library(("all",))
    assert not window._accept_shown.isVisible()
    # Den letzten Vorschlag in der Einzelansicht erledigen
    window.show_library(("suggestion", "dog"))
    wait_for(lambda: window.model.rowCount() == 1 and window._view == ("suggestion", "dog"))
    window.open_viewer(paths[2])
    wait_for(lambda: window.pages.currentWidget() is window.viewer)
    window._settle_suggestion("dog", False)
    window.close_viewer()
    wait_for(lambda: window._view == ("suggestions",) and page.count() == 0)


def test_text_filter_matches_word_starts():
    from dip_workbench.ui.grid import text_filter

    def hit(text, name="20240906_134529.jpg", *others):
        return text_filter(text)(name, *others)
    assert hit("1345") and hit("2024") and hit("20240906_1345") and hit("20240906_134529.jpg")
    assert not hit("j") and not hit("jpg") and not hit("529")
    assert hit("123", "DSCF1234.RAF") and hit("dscf12", "DSCF1234.RAF") and hit("45", "IMG0045.jpg")
    assert hit("dresden boo", "a.jpg", "Dresden, Deutschland", "Boot") and not hit("dresden auto", "a.jpg", "Dresden", "Boot")
    assert hit("himmel", "a.jpg", "Blauer Himmel") and not hit("immel", "a.jpg", "Blauer Himmel")
    assert hit("bär", "Ba\u0308r im Wald.jpg") and hit("(1", "Foto (1).jpg")
    assert hit("Foto 1.jpg", "Foto 1.jpg") and hit("_1345") and hit("(1", "Foto(1).jpg")
    assert hit(".jpg") and hit(".jp 2024") and not hit(".png")


def test_search_can_be_ended(window, folder, monkeypatch):
    import numpy as np

    class Clip:
        def embed_text(self, _text):
            return np.ones(512, dtype=np.float32)
    hits = [str(folder / "Bild 5.jpg")]
    monkeypatch.setattr(window, "_clip_model", lambda: Clip())
    monkeypatch.setattr(window.catalog, "search_vector", lambda *_, **__: hits)
    monkeypatch.setattr(window.catalog, "clip_vector", lambda _path: np.ones(512, dtype=np.float32))

    def search(text):
        window._search.setText(text)
        window._search.returnPressed.emit()
        wait_for(lambda: window._view == ("search", text) and window.model.rowCount() == 1)
    # aus dem Ordner: Text bleibt stehen, das X im Feld beendet die Suche
    search("Himmel")
    assert window._search.text() == "Himmel" and window._back.isVisible()
    window._search.clear()
    wait_for(lambda: window._view == () and window.model.rowCount() == 6)
    assert not window._back.isVisible() and window._sort.currentText() == "Name"
    # aus der Bibliothek, mit zweiter Suche und ähnlichen Bildern dazwischen
    window.catalog.add_root(str(folder))
    window.show_library(("favorites",))
    search("Hund")
    search("Katze")
    select(window, "Bild 5.jpg")
    window.find_similar()
    wait_for(lambda: window._view[:1] == ("similar",) and window.model.rowCount() == 1)
    assert window._search.text() == "" and window._back.isVisible()
    window._back.click()
    assert window._view == ("favorites",) and not window._back.isVisible()
    # Wechsel in eine andere Ansicht leert das Feld, halb Getipptes bleibt beim Neuladen
    search("Hund")
    window.open_folder(str(folder))
    wait_for(lambda: window.model.rowCount() == 6)
    assert window._search.text() == "" and window._view == ()
    window._search.setText("Hu")
    window.reload()
    wait_for(lambda: window.model.rowCount() == 6)
    assert window._search.text() == "Hu"


def test_search_with_fields(window, folder, monkeypatch):
    import numpy as np
    from PySide6.QtWidgets import QMessageBox
    window.catalog.add_root(str(folder))
    for path in folder.glob("*.jpg"):
        window.catalog.ensure(str(path))
    window.catalog.set_rating([str(folder / "Bild 5.jpg"), str(folder / "Bild 10.jpg")], 5)
    window.show_library(("all",))
    monkeypatch.setattr(window, "_clip_model", lambda: None)  # Felder allein brauchen kein Modell
    shown = []
    monkeypatch.setattr(QMessageBox, "information", lambda *a: shown.append(a[2]))

    def search(text):
        window._search.setText(text)
        window._search.returnPressed.emit()
    search("sterne:5")
    wait_for(lambda: window._view == ("search", "sterne:5") and window.model.rowCount() == 2)
    search("iso:800")
    assert shown and "iso" in shown[0] and "sterne:" in shown[0] and window._view == ("search", "sterne:5")

    class Clip:
        def embed_text(self, text):
            assert text == "Hund"
            return np.ones(512, dtype=np.float32)
    seen = []
    monkeypatch.setattr(window, "_clip_model", lambda: Clip())
    monkeypatch.setattr(window.catalog, "search_vector",
                        lambda vector, limit=200, among=None: seen.append(sorted(among or [])) or [str(folder / "Bild 10.jpg")])
    search("sterne:5 Hund")
    wait_for(lambda: window._view == ("search", "sterne:5 Hund") and window.model.rowCount() == 1)
    assert [len(paths) for paths in seen] == [2]  # Inhaltssuche nur unter den Treffern der Felder


def test_running_search_gives_way(window, folder, monkeypatch):
    import threading
    from PySide6.QtWidgets import QMessageBox
    go, finished = threading.Event(), []

    class Clip:
        def embed_text(self, text):
            go.wait(10)
            finished.append(text)
            if text == "kaputt":
                raise ValueError("kaputt")
    monkeypatch.setattr(window, "_clip_model", lambda: Clip())
    monkeypatch.setattr(window.catalog, "search_vector", lambda *_, **__: [str(folder / "Bild 5.jpg")])
    warnings = []
    monkeypatch.setattr(QMessageBox, "warning", lambda *a: warnings.append(a))

    def start(text):
        go.clear()
        window._search.setText(text)
        window._search.returnPressed.emit()
        assert window._count.text() == "Suche läuft …"

    def let_finish():
        number = len(finished)
        go.set()
        wait_for(lambda: len(finished) > number)
        for _ in range(20):
            QApplication.processEvents()
            time.sleep(0.01)
    window._sort.setCurrentText("Aufnahmedatum")
    window._descending.setChecked(True)
    start("Hund")
    window._search.clear()  # abgebrochen, bevor Treffer da sind
    let_finish()
    assert window._view == () and window._search.text() == "" and "6 Dateien" in window._count.text()
    start("Hund")
    window.open_viewer(str(folder / "Bild 10.jpg"))
    let_finish()
    assert window.pages.currentWidget() is window.viewer
    window.close_viewer()
    start("kaputt")
    let_finish()
    assert warnings and "6 Dateien" in window._count.text()
    start("Hund")
    let_finish()
    wait_for(lambda: window._view == ("search", "Hund"))
    window._back.click()
    wait_for(lambda: window.model.rowCount() == 6)
    assert window._sort.currentText() == "Aufnahmedatum" and window._descending.isChecked()


def test_filter_boxes_show_whole_text(window):
    boxes = (window._rating, window._label, window._kind, window._sort)
    window.resize(1280, 800)
    QApplication.processEvents()
    for hint in (window._filter, window._search):
        assert hint.fontMetrics().horizontalAdvance(hint.placeholderText()) < hint.width() - 48
    for box in boxes:
        for index in range(box.count()):
            box.setCurrentIndex(index)
            QApplication.processEvents()
            assert box.width() >= box.needed_width(box.currentText()), box.currentText()
    # alle zugleich am breitesten: passt trotzdem in das schmale Fenster
    for box in boxes:
        box.setCurrentText(max((box.itemText(i) for i in range(box.count())), key=box.needed_width))
    QApplication.processEvents()
    assert all(box.width() >= box.needed_width(box.currentText()) for box in boxes)
    assert window.minimumSizeHint().width() <= 1280 and window.width() == 1280


def test_start_shows_welcome_then_library(app, tmp_path, folder, monkeypatch):
    from dip_workbench.ui import main_window
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "settings.ini").write_text(f"[General]\nfolder={folder}\n")
    w = MainWindow(tmp_path / "data", tmp_path / "cache")
    w.show()
    assert w.pages.currentWidget() is w.welcome and w._tabs.currentIndex() == 1
    assert w._library.currentItem().text(0) == "Alle Medien"
    for size in ((1280, 740), (1600, 1000)):
        w.resize(*size)
        QApplication.processEvents()
        for label in w.welcome.findChildren(QLabel):
            assert label.height() >= label.heightForWidth(label.width())
        assert w.welcome.add.height() >= w.welcome.add.sizeHint().height()
    w._library_clicked(w._library.topLevelItem(1))  # ohne Nachfrage, die Begrüßung bleibt
    assert w.pages.currentWidget() is w.welcome
    w.welcome.browse.click()
    wait_for(lambda: w.model.rowCount() == 6)
    assert w._view == () and w._tabs.currentIndex() == 0 and w._folder == str(folder)
    w._side_choice.button(1).click()
    assert w.pages.currentWidget() is w.welcome and w.model.rowCount() == 0
    monkeypatch.setattr(main_window.QFileDialog, "getExistingDirectory", lambda *a: "")
    w.welcome.add.click()
    assert w.pages.currentWidget() is w.welcome and not w.catalog.roots()
    monkeypatch.setattr(main_window.QFileDialog, "getExistingDirectory", lambda *a: str(folder))
    w.welcome.add.click()
    assert w.pages.currentWidget() is w._browser
    wait_for(lambda: not w._indexing and w.model.rowCount() == 7)  # erscheint ohne weiteres Zutun
    w.close()

    again = MainWindow(tmp_path / "data", tmp_path / "cache")
    again.show()
    wait_for(lambda: again.model.rowCount() == 7)
    assert again._view == ("all",) and again._tabs.currentIndex() == 1
    again._side_choice.button(0).click()
    wait_for(lambda: again.model.rowCount() == 6)
    assert again._heading.text() == "Bilder" and again._view == ()
    again._side_choice.button(1).click()
    wait_for(lambda: again.model.rowCount() == 7)
    assert again._view == ("all",)
    again.show_library(("favorites",))
    again.catalog.remove_root(str(folder))
    again._roots_changed()  # letzter Ordner entfernt
    assert again.pages.currentWidget() is again.welcome
    again.close()


def test_all_media_as_timeline(window, folder):
    from PySide6.QtWidgets import QAbstractItemView
    from dip_workbench.ui.grid import month_title
    window.catalog.add_root(str(folder))
    window.start_index()
    wait_for(lambda: not window._indexing)
    window.show_library(("all",))
    wait_for(lambda: "Bild 10.jpg" in names(window))
    grid = window.grid
    assert grid.timeline() and grid.scrubber.isVisibleTo(window)
    assert window._sort.currentText() == "Aufnahmedatum" and window._descending.isChecked()
    keys = [s.key for s in grid.sections]
    assert keys == sorted(set(keys), reverse=True) and {"2023-05", "2022-05", "2021-05"} <= set(keys)
    assert month_title("2022-05") == "Mai 2022"
    # Jede Kachel liegt dort, wo die Maus sie findet; über der Überschrift ist keine
    model = grid.model()
    for row in range(model.rowCount()):
        index = model.index(row, 0)
        assert grid.indexAt(grid.visualRect(index).center()) == index
    may = next(s for s in grid.sections if s.key == "2022-05")
    assert not grid.indexAt(grid.visualRect(model.index(may.start, 0)).topLeft() - QPoint(0, 20)).isValid()
    assert model.index(may.start, 0).data(ITEM_ROLE).name == "Bild 10.jpg"
    # Pfeil nach unten springt in den nächsten Monat, nach oben zurück
    grid.setCurrentIndex(model.index(may.start, 0))
    down = grid.moveCursor(QAbstractItemView.CursorAction.MoveDown, Qt.KeyboardModifier.NoModifier)
    assert down.data(ITEM_ROLE).name == "Bild 5.jpg"
    grid.setCurrentIndex(down)
    up = grid.moveCursor(QAbstractItemView.CursorAction.MoveUp, Qt.KeyboardModifier.NoModifier)
    assert up.data(ITEM_ROLE).name == "Bild 10.jpg"
    # Aufziehen mit der Maus wählt alles darunter aus
    from PySide6.QtCore import QRect
    grid.verticalScrollBar().setValue(0)
    grid.setSelection(QRect(0, 0, grid.viewport().width(), grid.total),
                      grid.selectionModel().SelectionFlag.ClearAndSelect)
    assert len(grid.selected_paths()) == model.rowCount()
    grid.setSelection(QRect(0, 0, grid.viewport().width(), 30), grid.selectionModel().SelectionFlag.ClearAndSelect)
    assert not grid.selected_paths()  # nur die Überschrift getroffen
    # Die Jahresleiste nennt unten den ältesten Monat
    grid.scrubber.hover_y = grid.scrubber.height() - 1
    assert grid.scrubber.hover_title() == "Mai 2021"
    grid.scrubber.hover_y = None
    # Nach Namen sortiert oder in einer anderen Ansicht: gewöhnliches Raster
    window._sort.setCurrentText("Name")
    assert not grid.timeline() and not grid.scrubber.isVisibleTo(window)
    window._sort.setCurrentText("Aufnahmedatum")
    assert grid.timeline()
    window.show_library(("favorites",))
    assert not grid.timeline()


def test_nested_collections_in_the_sidebar(window, folder, monkeypatch):
    from PySide6.QtWidgets import QInputDialog, QMenu
    five, ten = str(folder / "Bild 5.jpg"), str(folder / "Bild 10.jpg")
    asked = iter(["Thailand", "Bangkok", "Chiang Mai", "Krung Thep"])
    monkeypatch.setattr(QInputDialog, "getText", lambda *a, **k: (next(asked), True))
    window._new_album([five])
    thailand = window.catalog.albums()[0][0]
    window._new_album([ten], thailand)  # „Neue Sammlung darin …“
    window._new_album([], thailand)

    def tree():
        top = next(window._library.topLevelItem(i) for i in range(window._library.topLevelItemCount())
                   if window._library.topLevelItem(i).text(0) == "Sammlungen")
        land = top.child(0)
        return land.text(0), land.text(1), [(land.child(i).text(0), land.child(i).text(1))
                                            for i in range(land.childCount())]
    assert tree() == ("Thailand", "2", [("Bangkok", "1"), ("Chiang Mai", "0")])
    bangkok, chiang_mai = (a[0] for a in window.catalog.albums()[1:])
    window.show_library(("album", thailand, "Thailand"))  # zeigt auch, was in Bangkok liegt
    wait_for(lambda: sorted(names(window)) == ["Bild 10.jpg", "Bild 5.jpg"])
    window._rename_album(bangkok)
    assert tree()[2] == [("Chiang Mai", "0"), ("Krung Thep", "1")]  # nach Namen geordnet
    # Verschieben: nicht in sich selbst, am eigenen Platz nichts zu tun
    menu = QMenu()
    window._move_menu(menu, thailand)
    assert [(a.text(), a.isEnabled()) for a in menu.actions() if a.text()] == [("Oberste Ebene", False)]
    menu = QMenu()
    window._move_menu(menu, chiang_mai)
    assert [(a.text(), a.isEnabled()) for a in menu.actions() if a.text()] == [
        ("Oberste Ebene", True), ("Thailand", False), ("Thailand › Krung Thep", True)]
    next(a for a in menu.actions() if a.text() == "Thailand › Krung Thep").trigger()
    assert [a[1] for a in window.catalog.albums()] == ["Thailand", "Thailand › Krung Thep",
                                                       "Thailand › Krung Thep › Chiang Mai"]
    # Löschen fragt nach, wenn weitere darin liegen
    monkeypatch.setattr(QMessageBox, "question", lambda *a: QMessageBox.StandardButton.No)
    window._delete_album(thailand)
    assert len(window.catalog.albums()) == 3
    monkeypatch.setattr(QMessageBox, "question", lambda *a: QMessageBox.StandardButton.Yes)
    window._delete_album(thailand)
    assert window.catalog.albums() == [] and window._view == ("all",)


def test_only_without_album(window, folder):
    film, five = str(folder / "film.mp4"), str(folder / "Bild 5.jpg")
    album = window.catalog.create_album("Test")
    window._loose.setChecked(True)
    assert window.proxy.rowCount() == 6
    window._add_to_album(album, [film, five])  # verschwindet gleich, Videos genauso
    assert window.proxy.rowCount() == 4 and not {"film.mp4", "Bild 5.jpg"} & set(names(window))
    assert window._count.text().startswith("4 von 6")
    window._rating.setCurrentIndex(1)  # zusammen mit den anderen Filtern
    assert window.proxy.rowCount() == 0 and "Nur ohne Sammlung" in window.grid.empty_text
    window._rating.setCurrentIndex(0)
    window.show_library(("album", album, "Test"))  # im Album selbst gilt der Filter nicht
    wait_for(lambda: sorted(names(window)) == ["Bild 5.jpg", "film.mp4"])
    assert not window._loose.isEnabled() and window._loose.isChecked()
    window.open_folder(str(folder))
    wait_for(lambda: window.model.rowCount() == 6)
    assert window._loose.isEnabled() and window.proxy.rowCount() == 4
    window._delete_album(album)
    assert window.proxy.rowCount() == 6
    empty = window.catalog.create_album("Leer")
    window.show_library(("album", empty, "Leer"))
    wait_for(lambda: "Zu Sammlung hinzufügen" in window.grid.empty_text)
    window._delete_album(empty)  # das offene Album gibt es nicht mehr
    assert window._view == ("all",)


def test_all_media_follow_the_index(window, folder):
    window.catalog.add_root(str(folder))
    window.start_index()
    wait_for(lambda: not window._indexing)
    window.show_library(("all",))
    wait_for(lambda: window.model.rowCount() == 7)
    window._sort.setCurrentText("Name")
    window._descending.setChecked(True)
    select(window, "Bild 10.jpg")
    photo(folder / "neu.jpg", "white")
    window.start_index()
    wait_for(lambda: not window._indexing and window.model.rowCount() == 8)
    assert [os.path.basename(p) for p in window.grid.selected_paths()] == ["Bild 10.jpg"]
    assert window._sort.currentText() == "Name" and window._descending.isChecked()
    window.open_viewer(str(folder / "neu.jpg"))  # gefunden, während ein Bild offen ist
    photo(folder / "noch eins.jpg", "white")
    window.start_index()
    wait_for(lambda: not window._indexing)
    assert window.pages.currentWidget() is window.viewer
    window.close_viewer()
    wait_for(lambda: window.model.rowCount() == 9)
    assert window._sort.currentText() == "Name"


def test_status_bar_fits_stop_button(window):
    """Der Abgleich zeigt Fortschritt und „Anhalten“ unten, beide ganz sichtbar."""
    window.resize(1280, 800)
    window._progress.show()
    window._stop_button.show()
    QApplication.processEvents()
    bar = window.statusBar()
    for widget in (window._progress, window._stop_button):
        inside = widget.geometry().translated(widget.parentWidget().mapTo(bar, widget.parentWidget().rect().topLeft()))
        assert inside.top() >= 0 and inside.bottom() < bar.height(), widget
    window._set_appearance("dark")  # das Stylesheet wird neu gesetzt
    QApplication.processEvents()
    assert bar.height() >= window._stop_button.height() + 8
    window._set_appearance("system")
    window._progress.hide()
    window._stop_button.hide()


def test_download_dialog_ticks_only_present(window, tmp_path):
    from dip_workbench import assets
    from dip_workbench.ui.dialogs import DownloadDialog
    models = tmp_path / "modelle"
    models.mkdir()
    for asset in assets.BUNDLES["geo"].files:  # schon geladen
        (models / asset.name).write_bytes(b"x")
    dialog = DownloadDialog(models, window.tasks, window)
    geo = dialog._rows.pop("geo")[0]
    assert geo.isChecked() and not geo.isEnabled()
    checks = [check for check, _ in dialog._rows.values()]
    assert checks and not any(c.isChecked() for c in checks) and not dialog._start.isEnabled()
    dialog._rows["upscale"][0].setChecked(True)
    assert dialog._start.isEnabled()


def test_export_remembers_upscaling(window, folder, tmp_path, monkeypatch):
    from dip_workbench import batch
    monkeypatch.setattr(batch, "export", lambda *a, **k: ([], []))
    monkeypatch.setattr(QMessageBox, "exec", lambda self: 0)
    models = tmp_path / "modelle"
    models.mkdir()
    (models / "upscale_x4.onnx").write_bytes(b"x")
    path = str(folder / "Bild 5.jpg")
    dialog = ExportDialog(window.tasks, window.settings, paths=[path], model_dir=models)
    dialog._upscale.setCurrentIndex(dialog._upscale.findData(2))
    dialog._folder.setText(str(tmp_path / "ziel"))
    dialog._run()
    wait_for(lambda: not dialog._running)
    again = ExportDialog(window.tasks, window.settings, paths=[path], model_dir=models)
    assert again.options().upscale == 2
    without = ExportDialog(window.tasks, window.settings, paths=[path], model_dir=tmp_path / "leer")
    assert without.options().upscale == 1 and not without._upscale.isEnabled()


def test_export_uploads_with_rclone(window, folder, tmp_path, monkeypatch):
    import tempfile
    from dip_workbench import cloud
    from test_cloud import fake_rclone
    cloud_dir = tmp_path / "wolke"
    rclone = fake_rclone(tmp_path, f"""
        if args[0] == "listremotes":
            print(json.dumps([{{"name": "pcloud", "type": "pcloud"}}]))
        elif args[0] == "lsf":
            sys.exit(0)
        elif args[0] == "copy":
            remote, _, path = args[2].partition(":")
            shutil.copytree(args[1], pathlib.Path({str(cloud_dir)!r}) / remote / path, dirs_exist_ok=True)
            print(json.dumps({{"level": "notice", "stats": {{"bytes": 10, "totalBytes": 10}}}}), file=sys.stderr)
    """)
    monkeypatch.setattr(cloud, "find", lambda: rclone)
    monkeypatch.setattr(QMessageBox, "exec", lambda self: 0)
    scratch = tmp_path / "zwischen"
    scratch.mkdir()
    monkeypatch.setattr(tempfile, "tempdir", str(scratch))
    dialog = ExportDialog(window.tasks, window.settings, paths=[str(folder / "Bild 5.jpg"), str(folder / "Bild 10.jpg")])
    dialog._remotes = []  # eingetipptes Ziel, bevor die Abfrage im Hintergrund fertig ist
    dialog._folder.setText("pcloud:Schnell")
    dialog._run()
    wait_for(lambda: not dialog._running, 15)
    assert (cloud_dir / "pcloud" / "Schnell").is_dir()
    dialog = ExportDialog(window.tasks, window.settings, paths=[str(folder / "Bild 5.jpg"), str(folder / "Bild 10.jpg")])
    # Vom letzten Mal: Ziel fest vor dem Feld, im Feld nur der Ordner, schon bevor rclone geantwortet hat
    assert dialog._remote == "pcloud" and dialog._prefix.text() == "pcloud:" and dialog._folder.text() == "Schnell"
    wait_for(lambda: dialog._remotes == ["pcloud"])
    assert dialog._remote == "pcloud"
    dialog._choose_local = lambda: dialog._set_remote("", str(tmp_path))  # statt des Ordnerdialogs
    dialog._choose_local()
    assert dialog._prefix.isHidden() and dialog._target() is None
    dialog._choose_remote("pcloud")
    assert dialog._folder.text() == "Schnell" and dialog._folder.selectedText() == "Schnell"  # zuletzt benutzt
    dialog._folder.setText("")
    assert dialog._target() == ("pcloud", "")  # oberste Ebene
    dialog._folder.setText("pcloud:Fotos")
    assert dialog._target() == ("pcloud", "Fotos")  # Ziel versehentlich noch einmal eingetippt
    dialog._folder.setText("Fotos/Urlaub/")
    dialog._run()
    wait_for(lambda: not dialog._running, 15)
    assert sorted(p.name for p in (cloud_dir / "pcloud" / "Fotos" / "Urlaub").iterdir()) == ["Bild 10.jpg", "Bild 5.jpg"]
    assert not list(scratch.iterdir())  # Zwischenordner aufgeräumt
    assert window.settings.value("batch/remote/pcloud") == "Fotos/Urlaub"
    window.settings.setValue("batch/folder", "weg:Fotos")  # Ziel inzwischen aus rclone entfernt
    gone = ExportDialog(window.tasks, window.settings, paths=[str(folder / "Bild 5.jpg")])
    assert gone._remote == "weg"
    wait_for(lambda: gone._remotes == ["pcloud"])
    assert gone._remote == "" and gone._prefix.isHidden() and os.path.isabs(gone._folder.text())


def test_remotes_dialog_set_up_check_remove(window, tmp_path, monkeypatch):
    from dip_workbench import cloud
    from dip_workbench.ui.cloud_dialogs import AddRemoteDialog, RemotesDialog
    from test_cloud import SETUP, calls, fake_rclone
    rclone = fake_rclone(tmp_path, SETUP)
    monkeypatch.setattr(cloud, "find", lambda: rclone)
    dialog = RemotesDialog(window.tasks, window)
    wait_for(lambda: dialog._list.count() == 1)
    assert not dialog._list.item(0).flags() & Qt.ItemFlag.ItemIsSelectable  # Hinweis, dass es noch nichts gibt

    def fill(add):  # statt des modalen Fensters: ausfüllen, einrichten, warten
        add._inputs["host"].setText("ftp.example.com")
        add._inputs["pass"].setText("geheim")
        add._name.setText("mein ftp")
        add._begin()
        assert not add._error.isHidden() and not add._running  # Leerzeichen im Namen
        add._name.setText("meinftp")
        add._begin()
        wait_for(lambda: not add._running)
        return add.result()
    monkeypatch.setattr(AddRemoteDialog, "exec", fill)
    dialog._add(next(p for p in cloud.PROVIDERS if p.key == "ftp"))
    wait_for(lambda: dialog._selected() == "meinftp")
    assert dialog.changed and cloud.remote_types(rclone) == {"meinftp": "ftp"}
    assert dialog._list.currentItem().text() == "meinftp  ·  FTP"
    dialog._check_selected()
    wait_for(lambda: "klappt" in dialog._status.text())
    monkeypatch.setattr(QMessageBox, "exec", lambda self: 0)
    monkeypatch.setattr(QMessageBox, "clickedButton", lambda self: next(
        b for b in self.buttons() if self.buttonRole(b) == QMessageBox.ButtonRole.DestructiveRole))
    dialog._remove_selected()
    wait_for(lambda: dialog._list.count() == 1 and not dialog._selected())
    assert cloud.remote_types(rclone) == {}
    assert ["config", "delete", "meinftp"] in calls(rclone)


def test_add_remote_cancel_while_waiting_for_browser(window, tmp_path):
    from dip_workbench import cloud
    from dip_workbench.ui.cloud_dialogs import AddRemoteDialog
    from test_cloud import SETUP, calls, fake_rclone
    rclone = fake_rclone(tmp_path, SETUP)
    pcloud = next(p for p in cloud.PROVIDERS if p.key == "pcloud")
    add = AddRemoteDialog(rclone, pcloud, {"pcloud": "pcloud"}, window.tasks, window)
    assert add._name.text() == "pcloud2"
    add.show()
    add._begin()
    assert "Browser" in add._status.text() and not add._start.isEnabled()
    add.reject()  # wartet noch auf die Anmeldung
    wait_for(lambda: not add._running, 10)
    assert add.result() == QDialog.DialogCode.Rejected and not add.isVisible()
    assert ["config", "delete", "pcloud2"] in calls(rclone)


def test_add_remote_cancel_leaves_nothing(window, tmp_path):
    """Auch wer erst abbricht, während schon die Verbindung geprüft wird, behält kein halbes Ziel."""
    from dip_workbench import cloud
    from dip_workbench.ui.cloud_dialogs import AddRemoteDialog
    from test_cloud import SETUP, fake_rclone
    rclone = fake_rclone(tmp_path, SETUP.replace('elif args[0] == "lsf":', 'elif args[0] == "lsf":\n        time.sleep(1)'))
    ftp = next(p for p in cloud.PROVIDERS if p.key == "ftp")
    add = AddRemoteDialog(rclone, ftp, {}, window.tasks, window)
    add._inputs["host"].setText("ftp.example.com")
    add.show()
    add._begin()
    wait_for(lambda: "Verbindung" in add._status.text(), 10)  # rclone hat das Ziel schon angelegt
    add.reject()
    wait_for(lambda: not add._running, 10)
    assert add.result() == QDialog.DialogCode.Rejected
    assert cloud.remote_types(rclone) == {}


def test_back_to_overview(window, folder):
    """Aus der Übersicht der Schlagwörter Geöffnetes führt mit „Zurück“ wieder zu ihr, wie bei der Suche."""
    select(window, "Bild 5.jpg", "Bild 10.jpg")
    window._add_tags(["Urlaub"])
    window.show_library(("tags",))
    assert not window._back.isVisible()
    window.tags_page.opened.emit("Urlaub")
    wait_for(lambda: window._view == ("tag", "Urlaub") and window.model.rowCount() == 2)
    assert window._back.isVisible() and "Übersicht" in window._back.toolTip()
    window._back.click()
    assert window._view == ("tags",) and window.pages.currentWidget() is window.tags_page
    assert not window._back.isVisible()
    window.tags_page.opened.emit("Urlaub")  # auch mit Cmd+[
    wait_for(lambda: window._view == ("tag", "Urlaub"))
    assert window._back_action.isEnabled() and window._back_action.shortcut().toString() == "Ctrl+["
    window._back_action.trigger()
    assert window._view == ("tags",)
    window.tags_page.opened.emit("Urlaub")
    wait_for(lambda: window._view == ("tag", "Urlaub"))
    window._library_clicked(window._library.topLevelItem(0))  # weg über die Seitenleiste
    assert window._view == ("all",) and not window._back.isVisible() and not window._back_action.isEnabled()
    window.show_library(("tag", "Urlaub"))  # direkt geöffnet: nichts, wohin es zurückginge
    assert not window._back.isVisible()


def test_edit_captions(window, folder, monkeypatch):
    from PySide6.QtWidgets import QMessageBox
    one, two = str(folder / "Bild 5.jpg"), str(folder / "Bild 10.jpg")
    wait_for(lambda: len(names(window)) >= 2)
    select(window, "Bild 5.jpg")
    wait_for(lambda: window.info_panel._paths == [one])
    title = window.info_panel.text_fields["title"]
    title.setText("Am Strand")
    title.setModified(True)
    title.editingFinished.emit()
    assert window.catalog.texts([one])[one]["title"] == "Am Strand"
    # Mehrere mit verschiedenen Titeln: erst fragen, bei Nein bleibt alles
    window.catalog.set_text([two], "title", "Im Wald")
    select(window, "Bild 5.jpg", "Bild 10.jpg")
    wait_for(lambda: sorted(window.info_panel._paths) == sorted([one, two]))
    assert title.text() == "" and title.placeholderText() == "Verschieden"
    asked = []
    monkeypatch.setattr(QMessageBox, "question", lambda *a: asked.append(a[2]) or QMessageBox.StandardButton.No)
    title.setText("Urlaub")
    title.setModified(True)
    title.editingFinished.emit()
    assert asked and ("Im Wald" in asked[0] or "Am Strand" in asked[0])
    assert window.catalog.texts([one, two])[two]["title"] == "Im Wald"
    monkeypatch.setattr(QMessageBox, "question", lambda *a: QMessageBox.StandardButton.Yes)
    title.setText("Urlaub")
    title.setModified(True)
    title.editingFinished.emit()
    assert {t["title"] for t in window.catalog.texts([one, two]).values()} == {"Urlaub"}
    # Gleiche Werte bei allen: ohne Rückfrage für alle
    creator = window.info_panel.text_fields["creator"]
    creator.setText("Anna Muster")
    creator.setModified(True)
    creator.editingFinished.emit()
    assert {t["creator"] for t in window.catalog.texts([one, two]).values()} == {"Anna Muster"}
    assert title.text() == "Urlaub" and creator.text() == "Anna Muster"
    # Export: Katalog vor Datei, Unbekanntes aus der Datei
    from test_texts import photo_with_texts
    other = photo_with_texts(folder / "fremd.jpg")
    assert window._export_notes(other)[0]["title"] == "Titel aus XMP"
    window.catalog.set_text([other], "title", "Neu")
    texts = window._export_notes(other)[0]
    assert texts["title"] == "Neu" and texts["creator"] == "Anna Muster"


def test_trash_takes_voice_note(window, folder, monkeypatch):
    from dip_workbench.ui import main_window
    trashed = []
    monkeypatch.setattr(main_window.QFile, "moveToTrash",
                        staticmethod(lambda p: (trashed.append(os.path.basename(p)), os.remove(p), True)[2]))
    (folder / "Bild 5.WAV").write_bytes(b"Notiz")
    (folder / "Bild 10.jpg.xmp").write_bytes(b"<x/>")
    assert window._move_to_trash([str(folder / "Bild 5.jpg"), str(folder / "Bild 10.jpg")])
    assert sorted(trashed) == ["Bild 10.jpg", "Bild 10.jpg.xmp", "Bild 5.WAV", "Bild 5.jpg"]


def test_export_to_apple_photos(window, folder, tmp_path, monkeypatch):
    import tempfile
    from dip_workbench import apple_photos
    handed, warnings = [], []

    def send(groups, progress, cancelled):  # statt Fotos: festhalten, was ankommt
        handed.extend((album, sorted(f.name for f in files), all(f.exists() for f in files)) for album, files in groups)
        return sum(len(files) for _, files in groups)
    monkeypatch.setattr(apple_photos, "available", lambda: True)
    monkeypatch.setattr(apple_photos, "send", send)
    monkeypatch.setattr(QMessageBox, "exec", lambda self: 0)
    monkeypatch.setattr(QMessageBox, "warning", lambda *a: warnings.append(a[2]))
    scratch = tmp_path / "zwischen"
    scratch.mkdir()
    monkeypatch.setattr(tempfile, "tempdir", str(scratch))
    paths = [str(folder / "Bild 5.jpg"), str(folder / "film.mp4")]
    dialog = ExportDialog(window.tasks, window.settings, paths=paths)
    dialog._choose_photos()
    assert dialog._prefix.text() == "Apple Fotos:" and dialog._target() is None
    assert "Mediathek" in dialog._note.text()
    dialog._format.setCurrentText("PDF")
    dialog._run()
    assert warnings and not handed and not dialog._running
    dialog._format.setCurrentText("JPEG")
    dialog._folder.setText("Urlaub")
    dialog._run()
    wait_for(lambda: not dialog._running)
    assert handed == [("Urlaub", ["Bild 5.jpg", "film.mp4"], True)]
    assert not list(scratch.iterdir())  # Zwischenordner aufgeräumt
    assert window.settings.value("batch/folder") is None  # der Ordner für Exporte auf den Mac bleibt, wie er war
    again = ExportDialog(window.tasks, window.settings, paths=paths)  # vom letzten Mal
    assert again._to_photos and again._folder.text() == "Urlaub"
    again._choose_local = lambda: again._set_remote("", str(tmp_path))  # statt des Ordnerdialogs
    again._choose_local()
    assert not again._to_photos and again._prefix.isHidden()
    # Ganze Alben: jedes wird ein Album in Fotos
    handed.clear()
    trip = window.catalog.create_album("Reise")
    window.catalog.add_to_album(trip, paths[:1])
    albums = ExportDialog(window.tasks, window.settings, catalog=window.catalog, chosen=(trip,))
    assert albums._to_photos and not albums._folder.isEnabled()
    albums._run()
    wait_for(lambda: not albums._running)
    assert handed == [("Reise", ["Bild 5.jpg"], True)]
    monkeypatch.setattr(apple_photos, "available", lambda: False)  # Windows, Linux oder ohne Fotos
    elsewhere = ExportDialog(window.tasks, window.settings, paths=paths)
    assert not elsewhere._to_photos and not elsewhere._photos_app


def test_place_photos_on_the_map(window, folder, monkeypatch):
    from PySide6.QtCore import QMimeData, QUrl
    from dip_workbench import geo
    from dip_workbench.ui.map_view import MiniMap
    window.catalog.add_root(str(folder))
    window.start_index()
    wait_for(lambda: not window._indexing)
    film, scan = str(folder / "film.mp4"), str(folder / "scan.tif")  # ohne GPS
    camera = str(folder / "Bild 5.jpg")
    page, world = window.map, window.map.map
    # In der Bibliothek unter Orte → Ohne Ort, mit Zahl
    window._load_library_tree()
    entry = next(item for item in window._library.findItems("Ohne Ort", Qt.MatchFlag.MatchRecursive)
                 if tuple(item.data(0, Qt.ItemDataRole.UserRole)) == ("unlocated",))
    assert entry.text(1) == "2" and entry.parent().text(0) == "Orte"
    window.show_library(("unlocated",))
    wait_for(lambda: window.model.rowCount() == 2)
    assert sorted(names(window)) == ["film.mp4", "scan.tif"]
    window.open_folder(str(folder))
    wait_for(lambda: window.model.rowCount() == 6)
    select(window, "scan.tif")
    window.start_placing([scan])  # wie über das Kontextmenü
    wait_for(lambda: window.pages.currentWidget() is page)
    wait_for(lambda: page.strip.count() == 2)
    assert page.placing() and world.placing and page.strip.selected_paths() == [scan]
    assert "1 ausgewählt" in page._hint.text()
    # Der Info-Bereich zeigt das im Streifen gewählte Foto, Änderungen dort wirken darauf
    page.strip.clearSelection()
    page.strip._items[scan].setSelected(True)  # Reihenfolge hängt von den Aufnahmezeiten ab
    assert window.info_panel._paths == [scan] and window.targets() == [scan]
    window.set_rating(4)
    assert window.catalog.info([scan])[scan].rating == 4
    world.spot.emit(13.75, 100.5)  # Klick auf die Karte
    assert window.catalog.location(scan) == (13.75, 100.5)
    wait_for(lambda: page.strip.count() == 1)
    assert window.catalog.location(camera) != (13.75, 100.5)
    # Ziehen auf die Karte, auch mit einer Datei, die schon GPS hat
    data = QMimeData()
    data.setUrls([QUrl.fromLocalFile(film), QUrl.fromLocalFile(camera)])
    assert page.strip.mimeData([page.strip.item(0)]).urls()[0].toLocalFile() == film
    world.dropped.emit([film, camera], 18.79, 98.98)
    assert window.catalog.location(film) == (18.79, 98.98) and window.catalog.placed([film, camera]) == {film}
    wait_for(lambda: page.strip.count() == 0)
    assert "Alle Fotos und Videos haben einen Ort" in page._hint.text()
    # ⌘Z nimmt das Letzte zurück
    QTest.keyClick(page, Qt.Key.Key_Z, Qt.KeyboardModifier.ControlModifier)
    assert window.catalog.location(film) is None and window.catalog.location(scan) == (13.75, 100.5)
    wait_for(lambda: page.strip.count() == 1)
    # Ortssuche fliegt hin
    monkeypatch.setattr(geo, "search", lambda *a, **k: [geo.Found("Chiang Mai", "Chiang Mai", "Thailand", 18.79, 98.98)])
    from dip_workbench import assets
    monkeypatch.setattr(assets, "available", lambda *a: True)
    page._search.setText("chiang")
    page._start_search()
    wait_for(lambda: page.found_menu)
    assert [action.text() for action in page.found_menu.actions()] == ["Chiang Mai, Chiang Mai, Thailand"]
    page.found_menu.actions()[0].trigger()
    page.found_menu.close()
    wait_for(lambda: world._flight.state() == world._flight.State.Stopped and world.zoom >= 13)
    QTest.keyClick(page, Qt.Key.Key_Escape)  # beendet erst das Verorten
    assert not page.placing() and window.pages.currentWidget() is page
    QTest.keyClick(page, Qt.Key.Key_Escape)
    # Info-Bereich zeigt den gesetzten Ort, das Kontextmenü entfernt ihn
    select(window, "scan.tif")
    wait_for(lambda: window.info_panel.findChildren(MiniMap))
    assert any("von Hand gesetzt" in label.text() for label in window.info_panel.findChildren(QLabel))
    # Von Hand gesetzten Ort ändern: steht vorn im Streifen, ⌘Z bringt den alten zurück
    window.start_placing([scan])
    wait_for(lambda: page.strip.count() == 2 and page.strip.selected_paths() == [scan])
    world.spot.emit(1.0, 2.0)
    assert window.catalog.location(scan) == (1.0, 2.0)
    QTest.keyClick(page, Qt.Key.Key_Z, Qt.KeyboardModifier.ControlModifier)
    assert window.catalog.location(scan) == (13.75, 100.5)
    QTest.keyClick(page, Qt.Key.Key_Escape)
    QTest.keyClick(page, Qt.Key.Key_Escape)
    window.remove_place([scan])
    assert window.catalog.location(scan) is None


def test_iptc_records(window, folder, monkeypatch):
    import json
    from dip_workbench.ui.iptc_editor import RecordDialog

    path = str(folder / "Bild 5.jpg")
    wait_for(lambda: len(names(window)) >= 2)
    select(window, "Bild 5.jpg")
    wait_for(lambda: window.info_panel._paths == [path])

    def edit(dialog):
        next(iter(dialog.entries.values()))["city"].setText("Bonn")
        dialog.add_record({"city": "Köln"})
        return 1

    monkeypatch.setattr(RecordDialog, "exec", edit)
    button = window.info_panel.text_fields["locationsShown"]
    button.click()
    saved = window.catalog.texts([path])[path]["locationsShown"]
    assert json.loads(saved) == [{"city": "Bonn"}, {"city": "Köln"}]
    monkeypatch.setattr(RecordDialog, "exec", lambda self: 0)
    button.click()
    assert window.catalog.texts([path])[path]["locationsShown"] == saved


def test_xmp_actions(window, folder, monkeypatch):
    from dip_workbench import metadata

    errors = []
    monkeypatch.setattr(QMessageBox, "warning", lambda *args: errors.append(args[2]))
    monkeypatch.setattr(QMessageBox, "question", lambda *args: QMessageBox.StandardButton.No)
    path = str(folder / "Bild 5.jpg")
    target = folder / "Bild 5.jpg.xmp"
    select(window, "Bild 5.jpg")
    wait_for(lambda: window.targets() == [path])
    window.set_label(2)
    assert not target.exists() and not window._auto_xmp.isChecked()
    window.xmp_sync.start(window.targets())
    wait_for(lambda: not window.xmp_sync.busy)
    assert metadata.read(path).label == "Yellow"
    window._auto_xmp.trigger()
    window.set_rating(3)
    window._add_tags(["Stadt"])
    wait_for(lambda: not window.xmp_sync.busy)
    assert metadata.read(path).texts["imageRating"] == "3" and metadata.read(path).keywords == ["Stadt"]
    window.set_rating(5)
    wait_for(lambda: not window.xmp_sync.busy)
    assert metadata.read(path).texts["imageRating"] == "3"
    monkeypatch.setattr(QMessageBox, "question", lambda *args: QMessageBox.StandardButton.Yes)
    window.xmp_sync.start(window.targets(), reading=True)
    wait_for(lambda: not window.xmp_sync.busy)
    assert window.catalog.info([path])[path].rating == 3
    assert not errors


def test_inline_rename(window, folder, monkeypatch):
    from PySide6.QtWidgets import QLineEdit

    grid = window.grid
    dialogs = []
    monkeypatch.setattr(RenameDialog, "exec", lambda self: dialogs.append(self) or 0)
    errors = []
    monkeypatch.setattr(QMessageBox, "warning", lambda *args: errors.append(args[2]))
    window.activateWindow()
    select(window, "Bild 5.jpg")
    grid.setFocus()
    QApplication.processEvents()
    QTest.keyClick(grid, Qt.Key.Key_F2)
    edit = grid.findChild(QLineEdit)
    assert edit.isVisible() and edit.selectedText() == "Bild 5"
    QTest.keyClicks(edit, "Test 45")
    window.model._thumb_ready(str(folder / "Bild 5.jpg"))
    assert edit.text() == "Test 45"
    QTest.keyClick(edit, Qt.Key.Key_Escape)
    QApplication.processEvents()
    assert (folder / "Bild 5.jpg").exists()
    select(window, "Bild 5.jpg", "Bild 10.jpg")
    window.rename()
    assert len(dialogs) == 1
    select(window, "film.mp4")
    grid.setFocus()
    QTest.keyClick(grid, Qt.Key.Key_Return)
    QApplication.processEvents()
    edit = QApplication.focusWidget()
    assert isinstance(edit, QLineEdit) and edit.selectedText() == "film"
    QTest.keyClicks(edit, "Neuer Film")
    QTest.keyClick(edit, Qt.Key.Key_Return)
    wait_for(lambda: "Neuer Film.mp4" in names(window))
    assert grid.selected_paths() == [str(folder / "Neuer Film.mp4")]
    assert not errors


def test_inline_timeline(window, folder):
    from PySide6.QtWidgets import QLineEdit

    (folder / "Bild 10.jpg.xmp").write_bytes(b"XMP")
    window.catalog.add_root(str(folder))
    window.start_index()
    wait_for(lambda: not window._indexing)
    window.show_library(("all",))
    wait_for(lambda: window.grid.timeline() and "tief.jpg" in names(window))
    grid = window.grid
    window.activateWindow()
    grid.setFocus()
    select(window, "Bild 10.jpg")
    old = str(folder / "Bild 10.jpg")
    window.catalog.set_rating([old], 4)
    idx = grid.selectionModel().selectedIndexes()[0]
    grid.scrollTo(idx)
    QApplication.processEvents()
    line = grid._delegate.name_rect(grid.visualRect(idx))
    QTest.mouseClick(grid.viewport(), Qt.MouseButton.LeftButton, pos=line.center())
    wait_for(lambda: isinstance(QApplication.focusWidget(), QLineEdit) and grid.isAncestorOf(QApplication.focusWidget()))
    edit = QApplication.focusWidget()
    assert edit.geometry().contains(line.center()) and edit.selectedText() == "Bild 10"
    QTest.keyClicks(edit, "Ausflug")
    QTest.keyClick(edit, Qt.Key.Key_Return)
    new = str(folder / "Ausflug.jpg")
    wait_for(lambda: grid.selected_paths() == [new])
    assert (folder / "Ausflug.jpg.xmp").read_bytes() == b"XMP"
    assert window.catalog.info([new])[new].rating == 4 and not os.path.exists(old)


def test_inline_click_away(window, folder, monkeypatch):
    from PySide6.QtWidgets import QLineEdit

    grid = window.grid
    window.activateWindow()
    select(window, "Bild 5.jpg")
    grid.setFocus()
    QApplication.processEvents()
    window.rename()
    edit = grid.findChild(QLineEdit)
    QTest.keyClicks(edit, "Sommer")
    other = window.proxy.mapFromSource(window.model.index(window.model.row_of(str(folder / "Bild 10.jpg"))))
    QTest.mouseClick(grid.viewport(), Qt.MouseButton.LeftButton, pos=grid.visualRect(other).center())
    wait_for(lambda: "Sommer.jpg" in names(window))
    assert grid.selected_paths() == [str(folder / "Bild 10.jpg")]
    opened = []
    grid.opened.disconnect()
    grid.opened.connect(opened.append)
    index = grid.selectionModel().selectedIndexes()[0]
    point = grid._delegate.name_rect(grid.visualRect(index)).center()
    QTest.mouseClick(grid.viewport(), Qt.MouseButton.LeftButton, pos=point)
    QTest.mouseDClick(grid.viewport(), Qt.MouseButton.LeftButton, pos=point)
    assert opened == [str(folder / "Bild 10.jpg")] and not grid._name_click.isActive()


def test_inline_rename_folder_notification(window, folder):
    select(window, "Bild 5.jpg")
    old, new = str(folder / "Bild 5.jpg"), str(folder / "Hafen.jpg")
    window._rename_one(old, "Hafen")
    window._folder_changed()  # Meldung des Zwischennamens vor dem Ergebnis des Hintergrundauftrags
    wait_for(lambda: window.grid.selected_paths() == [new])
    window._folder_changed()
    wait_for(lambda: not window._select_after)
    assert window.grid.selected_paths() == [new]


def test_iptc_template_dialog(window, folder, monkeypatch):
    from dip_workbench.ui.iptc_templates import PreviewDialog, TemplateDialog

    photo, film = (str(folder / name) for name in ("Bild 5.jpg", "film.mp4"))
    select(window, "Bild 5.jpg", "film.mp4")
    window.catalog.set_text([photo], "creator", "Alter Name")
    window.catalog.set_text([film], "copyright", "© Alt")
    editor = TemplateDialog(window.settings, True, window)
    editor.name.setText("Redaktion")
    editor.edits["creator"].setText("Neuer Name")
    editor.edits["usageTerms"].setPlainText("Intern\nMit Namensnennung")
    editor.save.click()
    other = TemplateDialog(window.settings, True, window)
    other.choice.setCurrentIndex(1)
    assert other.name.text() == "Redaktion"
    assert other.edits["usageTerms"].toPlainText() == "Intern\nMit Namensnennung"

    monkeypatch.setattr(TemplateDialog, "exec", lambda self: (self.choice.setCurrentIndex(1), 1)[1])
    previewed = []
    accept = False

    def preview(dialog):
        from PySide6.QtWidgets import QPlainTextEdit
        previewed.append(dialog.findChild(QPlainTextEdit).toPlainText())
        return int(accept)

    monkeypatch.setattr(PreviewDialog, "exec", preview)
    window.edit_iptc_templates()
    wait_for(lambda: len(previewed) == 1)
    assert "Alter Name" in previewed[0] and "Neuer Name" in previewed[0]
    assert window.catalog.texts([photo])[photo]["creator"] == "Alter Name"
    accept = True
    window.edit_iptc_templates()
    wait_for(lambda: window.catalog.texts([film])[film].get("creator") == "Neuer Name")
    assert window.catalog.texts([film])[film]["copyright"] == "© Alt"
    monkeypatch.setattr(QMessageBox, "question", lambda *args, **kwargs: QMessageBox.StandardButton.Yes)
    other.delete.click()
    assert TemplateDialog(window.settings, False).choice.count() == 1


def test_sidebar_widths_survive_restart(app, tmp_path, folder):
    from PySide6.QtWidgets import QSizePolicy

    class NarrowTestWindow(MainWindow):
        def _build_pages(self, cache_dir):
            super()._build_pages(cache_dir)
            # Der Bildschirm des Offscreen-Plugins ist nur 800 Pixel breit.
            self.pages.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)

    data = tmp_path / "data"
    data.mkdir()
    (data / "settings.ini").write_text(f"[General]\nfolder={folder}\n")
    widths = [315, 352]

    first = NarrowTestWindow(data, tmp_path / "cache")
    first.resize(780, 735)
    first.show()
    QApplication.processEvents()
    try:
        first.resizeDocks(first._docks, widths, Qt.Orientation.Horizontal)
        QApplication.processEvents()
        assert [dock.width() for dock in first._docks] == widths
        first._docks[1].hide()
        QApplication.processEvents()
    finally:
        first.close()

    second = NarrowTestWindow(data, tmp_path / "cache")
    second.show()
    QApplication.processEvents()
    try:
        assert [dock.width() for dock in second._docks] == widths
    finally:
        second.close()


def test_organize_files(window, folder, tmp_path, monkeypatch):
    from dip_workbench.ui import main_window
    from dip_workbench.ui.organize_dialog import OrganizeDialog
    window.catalog.set_rating([str(folder / "Bild 5.jpg")], 5)
    paths = [str(folder / name) for name in ("Bild 5.jpg", "Bild 10.jpg", "scan.tif", "film.mp4")]
    window.settings.setValue("organize/root", str(tmp_path / "Ordnung"))
    dialog = OrganizeDialog(paths, window.catalog.roots(), window.tasks, window.settings, window)
    wait_for(lambda: dialog._tree.topLevelItemCount())
    years = {dialog._tree.topLevelItem(i).text(0) for i in range(dialog._tree.topLevelItemCount())}
    assert {"2021", "2022"} <= years
    # Ohne Aufnahmedatum zunächst abgewählt, mit Hinweis
    assert sorted(os.path.basename(a) for a, _ in dialog.moves) == ["Bild 10.jpg", "Bild 5.jpg"]
    assert "Abgewählt" in dialog._hint.text()
    dialog._pattern.setText("{quatsch}")
    assert not dialog._ok.isEnabled() and dialog._error.text()
    dialog._pattern.setText("{jahr}/{monat}")
    assert dialog._ok.isEnabled() and len(dialog.moves) == 2
    dialog.exec = lambda: (dialog.accept(), QDialog.DialogCode.Accepted)[1]
    monkeypatch.setattr(main_window, "OrganizeDialog", lambda *args: dialog)
    monkeypatch.setattr(window, "targets", lambda: paths)
    window.organize()
    target = tmp_path / "Ordnung" / "2021" / "05" / "Bild 5.jpg"
    wait_for(lambda: target.exists() and (tmp_path / "Ordnung" / "2022" / "05" / "Bild 10.jpg").exists())
    wait_for(lambda: str(target) in window.catalog.info([str(target)]))
    assert window.catalog.info([str(target)])[str(target)].rating == 5
    assert not (folder / "Bild 5.jpg").exists() and (folder / "scan.tif").exists()
    assert window.settings.value("organize/pattern") == "{jahr}/{monat}"


def test_drag_photos_onto_library_folder(window, folder, monkeypatch):
    from PySide6.QtCore import QMimeData, QPointF, QUrl
    from PySide6.QtGui import QDragEnterEvent, QDropEvent
    from PySide6.QtWidgets import QApplication, QMessageBox
    from dip_workbench.ui import folder_drop
    w = window
    w.catalog.add_root(str(folder))
    w.start_index()
    wait_for(lambda: not w._indexing)
    picture, film = str(folder / "Bild 5.jpg"), str(folder / "film.mp4")
    (folder / "Bild 5.jpg.m4a").write_bytes(b"Notiz")
    w.catalog.set_rating([picture, film], 4)
    w._load_library_tree()
    w._show_side(1)
    monkeypatch.setattr(folder_drop.FolderDrop, "_from_app", staticmethod(lambda event: True))
    asked = []
    monkeypatch.setattr(QMessageBox, "exec", lambda self: asked.append(self.text()) or
                        self.clickedButton() or [b for b in self.buttons()
                                                 if self.buttonRole(b) == QMessageBox.ButtonRole.AcceptRole][0].click())
    item = next(i for i in _tree_items(w._library)
                if tuple(i.data(0, Qt.ItemDataRole.UserRole) or ()) == ("folder", str(folder / "unter")))
    w._library.scrollToItem(item)
    point = QPointF(w._library.visualItemRect(item).center())
    data = QMimeData()
    data.setUrls([QUrl.fromLocalFile(path) for path in (picture, film)])
    viewport = w._library.viewport()
    enter = QDragEnterEvent(point.toPoint(), Qt.DropAction.CopyAction, data, Qt.MouseButton.LeftButton,
                            Qt.KeyboardModifier.NoModifier)
    QApplication.sendEvent(viewport, enter)
    assert enter.isAccepted() and w._library.currentItem() is item  # Ordner hervorgehoben
    drop = QDropEvent(point, Qt.DropAction.CopyAction, data, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier)
    QApplication.sendEvent(viewport, drop)
    assert asked == ["2 Dateien nach „unter“ verschieben?"]
    moved = [str(folder / "unter" / "Bild 5.jpg"), str(folder / "unter" / "film.mp4")]
    wait_for(lambda: all(os.path.exists(path) for path in moved))
    wait_for(lambda: w.catalog.info(moved)[moved[1]].rating == 4)
    assert not os.path.exists(picture) and (folder / "unter" / "Bild 5.jpg.m4a").exists()
    # Auf den Ordner, in dem sie schon liegen, nimmt der Baum sie nicht an
    again = QMimeData()
    again.setUrls([QUrl.fromLocalFile(path) for path in moved])
    enter = QDragEnterEvent(point.toPoint(), Qt.DropAction.CopyAction, again, Qt.MouseButton.LeftButton,
                            Qt.KeyboardModifier.NoModifier)
    QApplication.sendEvent(viewport, enter)
    drop = QDropEvent(point, Qt.DropAction.CopyAction, again, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier)
    QApplication.sendEvent(viewport, drop)
    assert not drop.isAccepted() and len(asked) == 1


def _tree_items(tree):
    stack = [tree.topLevelItem(i) for i in range(tree.topLevelItemCount())]
    while stack:
        item = stack.pop()
        item.setExpanded(True)
        yield item
        stack += [item.child(i) for i in range(item.childCount())]


def test_filmstrip_marks_videos(window, folder, monkeypatch):
    from PySide6.QtCore import QRect
    from PySide6.QtGui import QPixmap
    from dip_workbench.ui import filmstrip
    # Die Vorschau liegt mittig im Quadrat, das Abzeichen sitzt an ihrer Ecke
    wide = QPixmap(160, 120)
    assert filmstrip._fitted(wide, QRect(0, 0, 96, 96)) == QRect(0, 12, 96, 72)
    marked = []
    monkeypatch.setattr(filmstrip, "_paint_play", lambda painter, image: marked.append(image))
    w = window
    film = str(folder / "film.mp4")
    w.open_viewer(str(folder / "Bild 5.jpg"))
    strip = w.viewer.strip
    wait_for(lambda: strip.count() == 6)
    paths = [strip.item(i).data(Qt.ItemDataRole.UserRole) for i in range(strip.count())]
    wait_for(lambda: w.thumbs.get(film) is not None and w.thumbs.get(paths[0]) is not None)
    marked.clear()
    strip.grab()
    assert len(marked) == 1  # nur das Video, nicht die Fotos
    item_rect = strip.visualItemRect(strip.item(paths.index(film)))
    assert item_rect.contains(marked[0].center())
