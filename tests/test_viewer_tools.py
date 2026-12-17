"""Betrachter: Farben auf P3-Bildschirmen, Pixelraster, Hintergrund, Schieberegler, Drehen, KI-Prompts, Trackpad."""

import json
import os
import sqlite3

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PIL import Image, PngImagePlugin
from PySide6.QtCore import QPoint, QPointF, Qt
from PySide6.QtGui import QColor, QColorSpace, QImage, QPixmap, QWheelEvent
from PySide6.QtTest import QTest

from dip_workbench import batch, formats, metadata, printing
from dip_workbench.catalog import Catalog
from dip_workbench.ui import common
from dip_workbench.ui.viewer import STYLE, ImageView
from test_ui import folder, select, wait_for, window  # noqa: F401  Fixtures

P3 = bytes(QColorSpace(QColorSpace.NamedColorSpace.DisplayP3).iccProfile())


@pytest.fixture
def wide():
    formats.set_wide_profile(P3)
    yield
    formats._wide = None


def test_wide_colors_keep_p3_and_convert_srgb(tmp_path, wide):
    Image.new("RGB", (4, 4), (255, 0, 0)).save(tmp_path / "p3.png", icc_profile=P3)
    Image.new("RGB", (4, 4), (255, 0, 0)).save(tmp_path / "srgb.png")
    # Für den Bildschirm bleibt kräftiges P3-Rot erhalten, sRGB-Rot wird in P3 umgerechnet
    assert formats.load(tmp_path / "p3.png", wide=True).getpixel((0, 0)) == (255, 0, 0)
    red = formats.load(tmp_path / "srgb.png", wide=True).getpixel((0, 0))
    assert red[0] == pytest.approx(234, abs=2) and red[1] == pytest.approx(51, abs=3)
    # Export und Miniaturen bleiben sRGB
    assert formats.load(tmp_path / "srgb.png").getpixel((0, 0)) == (255, 0, 0)


def test_for_screen_only_after_switching_on(app, monkeypatch):
    image = QImage(2, 2, QImage.Format.Format_RGB32)
    image.fill(QColor(255, 0, 0))
    assert common.for_screen(image).pixelColor(0, 0) == QColor(255, 0, 0)
    monkeypatch.setattr(common, "_wide", True)
    converted = common.for_screen(image).pixelColor(0, 0)
    assert converted.red() == pytest.approx(234, abs=2) and converted.green() == pytest.approx(51, abs=3)


def _marked(size=(4, 2)):
    """Weißes Bild mit einem schwarzen Pixel oben links, daran lässt sich jede Drehung erkennen."""
    im = Image.new("RGB", size, "white")
    im.putpixel((0, 0), (0, 0, 0))
    return im


@pytest.mark.parametrize("turn", range(8))
def test_turn_image_and_box_agree(turn):
    im = formats.turn_image(_marked(), turn)
    assert im.size == formats.turn_size((4, 2), turn)
    x, y, w, h = formats.turn_box((0, 0, 1 / 4, 1 / 2), turn)
    black = [(px, py) for px in range(im.width) for py in range(im.height) if im.getpixel((px, py)) == (0, 0, 0)]
    assert black == [(round(x * im.width), round(y * im.height))]
    assert (round(w * im.width), round(h * im.height)) == (1, 1)
    # Die Qt-Fassung für Miniaturen dreht genauso
    qt = common.turn_qimage(common.to_qimage(_marked()), turn)
    assert qt.pixelColor(*black[0]) == QColor(0, 0, 0)


def test_turn_steps_compose():
    turn = 0
    for _ in range(4):
        turn = formats.turn_after(turn, "right")
    assert turn == 0
    assert formats.turn_after(formats.turn_after(5, "left"), "right") == 5
    assert formats.turn_after(formats.turn_after(3, "mirror"), "mirror") == 3
    # Spiegeln nach dem Drehen zeigt dasselbe wie das gespiegelte Bild andersherum gedreht
    for turn in range(8):
        shown = formats.turn_image(_marked(), turn)
        flipped = formats.turn_image(_marked(), formats.turn_after(turn, "mirror"))
        assert flipped.tobytes() == shown.transpose(Image.Transpose.FLIP_LEFT_RIGHT).tobytes()


def test_turn_in_catalog_export_and_print(tmp_path):
    path = str(tmp_path / "a.png")
    _marked().save(path)
    original = open(path, "rb").read()
    catalog = Catalog(tmp_path / "catalog.db")
    assert catalog.turn([path], "right") == {path: 1}
    assert catalog.turns() == {path: 1}
    assert open(path, "rb").read() == original  # die Datei bleibt, wie sie ist
    assert batch.load(path, batch.Options(tmp_path, turn=catalog.turns().get)).size == (2, 4)
    item = printing.probe([path], turns=catalog.turns())[0][0][0]
    assert item.size == (2, 4) and printing.load(item, 100).size == (2, 4)
    catalog.turn([path], "left")
    assert catalog.turns() == {}


def test_turn_column_added_to_old_catalog(tmp_path):
    Catalog(tmp_path / "catalog.db").close()
    with sqlite3.connect(tmp_path / "catalog.db") as db:
        db.execute("ALTER TABLE files DROP COLUMN turn")
    catalog = Catalog(tmp_path / "catalog.db")
    assert catalog.turns() == {}


def test_prompts_from_png(tmp_path):
    a1111 = PngImagePlugin.PngInfo()
    a1111.add_text("parameters", "a cat on a roof\nsunset\nNegative prompt: blurry\nSteps: 20, Sampler: Euler")
    Image.new("RGB", (4, 4)).save(tmp_path / "a.png", pnginfo=a1111)
    fields = metadata.read(tmp_path / "a.png").fields
    assert fields["KI-Prompt"] == "a cat on a roof\nsunset"
    assert fields["Negativer Prompt"] == "blurry"
    assert fields["KI-Einstellungen"] == "Steps: 20, Sampler: Euler"
    comfy = {"3": {"class_type": "KSampler", "inputs": {}},
             "6": {"class_type": "CLIPTextEncode", "inputs": {"text": "a dog"}}}
    assert metadata.generation({"prompt": json.dumps(comfy)}) == {"KI-Prompt": "a dog"}
    novel = {"Software": "NovelAI", "Description": "a bird", "Comment": json.dumps({"uc": "ugly", "steps": 28})}
    assert metadata.generation(novel) == {"KI-Prompt": "a bird", "Negativer Prompt": "ugly",
                                          "KI-Einstellungen": "steps: 28"}
    assert metadata.generation({"parameters": "x" * 5000})["KI-Prompt"].endswith(" …")


@pytest.fixture
def view(app):
    view = ImageView(loader=None)
    view.resize(200, 200)
    view.show()
    image = QImage(2, 2, QImage.Format.Format_RGB32)
    for x, y, color in ((0, 0, "red"), (1, 0, "blue"), (0, 1, "blue"), (1, 1, "red")):
        image.setPixelColor(x, y, QColor(color))
    view.set_pixmap(QPixmap.fromImage(image))
    yield view
    ImageView.set_style("dark", True)
    view.close()


def test_sharp_pixels_and_grid(view):
    view.zoom(40 / view.transform().m11())  # jedes Pixel 40 Punkte groß
    shot = view.viewport().grab().toImage()
    center = QPoint(shot.width() // 2, shot.height() // 2)
    # Scharf: Mitte eines Pixels und kurz vor der Grenze dieselbe Farbe, an der Grenze das Raster
    assert shot.pixelColor(center + QPoint(-20, -20)) == shot.pixelColor(center + QPoint(-2, -20)) == QColor("red")
    assert shot.pixelColor(center + QPoint(0, -20)) not in (QColor("red"), QColor("blue"))
    ImageView.set_style(pixels=False)
    soft = view.viewport().grab().toImage()
    assert soft.pixelColor(center + QPoint(-2, -20)) != QColor("red")
    assert STYLE.pixels is False


def test_background_choices(view):
    corner = QPoint(2, 2)
    for key, color in (("black", "#000000"), ("gray", "#3a3a3a")):
        ImageView.set_style(key)
        assert view.viewport().grab().toImage().pixelColor(corner) == QColor(color)
    ImageView.set_style("checker")
    view.set_pixmap(QPixmap())  # ohne Bild kein Schachbrett
    ImageView.set_style("nonsense")
    assert STYLE.background == "checker"


def test_trackpad_moves_wheel_zooms(view):
    big = QPixmap(100, 100)
    big.fill(QColor("red"))
    view.set_pixmap(big)
    view.zoom(10)
    scale = view.transform().m11()
    before = view.horizontalScrollBar().value()
    pad = QWheelEvent(QPointF(100, 100), QPointF(100, 100), QPoint(30, 0), QPoint(30, 0), Qt.MouseButton.NoButton,
                      Qt.KeyboardModifier.NoModifier, Qt.ScrollPhase.ScrollUpdate, False)
    view.wheelEvent(pad)
    assert view.transform().m11() == scale and view.horizontalScrollBar().value() != before
    wheel = QWheelEvent(QPointF(100, 100), QPointF(100, 100), QPoint(0, 0), QPoint(0, 120), Qt.MouseButton.NoButton,
                        Qt.KeyboardModifier.NoModifier, Qt.ScrollPhase.NoScrollPhase, False)
    view.wheelEvent(wheel)
    assert view.transform().m11() > scale


def test_compare_with_slider(window):
    select(window, "Bild 5.jpg", "Bild 10.jpg")
    window.open_compare(slider=True)
    compare = window.compare
    assert compare.slider and len(compare._views) == 1
    view = compare._views[0]
    wait_for(lambda: not view._split_pixmap.isNull() and not view._scene.sceneRect().isEmpty())
    middle = round(view.split_x())
    QTest.mousePress(view.viewport(), Qt.MouseButton.LeftButton, pos=QPoint(middle, 50))
    QTest.mouseMove(view.viewport(), QPoint(middle // 2, 50))
    QTest.mouseRelease(view.viewport(), Qt.MouseButton.LeftButton, pos=QPoint(middle // 2, 50))
    assert view.split == pytest.approx(0.25, abs=0.02)
    view.viewport().grab()
    QTest.keyClick(compare, Qt.Key.Key_S)
    assert not compare.slider and len(compare._views) == 2
    window.close_viewer()
    select(window, "Bild 5.jpg")
    window.open_compare(slider=True)
    assert "genau 2" in window.statusBar().currentMessage()


def test_turn_from_the_menu(window, folder):
    path = str(folder / "Bild 5.jpg")
    select(window, "Bild 5.jpg")
    window.turn("right")
    assert window.turns == {path: 1} == window.catalog.turns()
    wait_for(lambda: window.thumbs.lookup(path) is not None)
    thumb = window.thumbs.lookup(path)
    assert thumb.height() > thumb.width()  # das Foto ist breiter als hoch, gedreht steht es
    window.open_viewer(path)
    image = window.viewer.image
    wait_for(lambda: image._scene.sceneRect().height() == 400)
    window.turn("mirror")
    assert window.turns[path] == formats.turn_after(1, "mirror")
    window.turn("mirror")
    window.turn("left")
    assert window.turns == {}
    wait_for(lambda: image._scene.sceneRect().width() == 400)


def test_jpeg_xl(tmp_path, wide):
    path = tmp_path / "a.jxl"
    Image.new("RGB", (30, 20), (255, 0, 0)).save(path, lossless=True)  # das Paket schreibt immer sRGB
    assert formats.kind(path) == "image" and formats.pixel_size(path) == (30, 20)
    assert formats.load(path).getpixel((0, 0)) == (255, 0, 0)
    assert formats.load(path, wide=True).getpixel((0, 0))[1] == pytest.approx(51, abs=3)  # als sRGB erkannt
    assert formats.load(path, 10).size == (10, 7)
    assert metadata.read(path).fields["Auflösung"] == "30 × 20"


def test_controls_on_top(window, folder):
    """Zurück und Werkzeuge stehen im Betrachter oben wie in der Übersicht, unten nur die Videowiedergabe."""
    viewer = window.viewer
    window.open_viewer(str(folder / "Bild 5.jpg"))
    assert viewer._bar.y() < viewer._stack.y()
    assert viewer._transport.isHidden()
    viewer.step(-viewer._index + viewer._paths.index(str(folder / "film.mp4")))
    assert not viewer._transport.isHidden() and viewer._transport.y() > viewer._stack.y()
    viewer.set_chrome_visible(False)
    assert viewer._bar.isHidden() and viewer._transport.isHidden()
    viewer.set_chrome_visible(True)
    assert not viewer._transport.isHidden()
    window.close_viewer()

    select(window, "Bild 5.jpg", "Bild 10.jpg")
    window.open_compare()
    compare = window.compare
    assert compare._slider.isVisible() and not compare._slider.isChecked()
    compare._slider.click()
    assert compare.slider and compare._slider.isChecked() and len(compare._views) == 1
    compare._slider.click()
    window.close_viewer()
    select(window, "Bild 5.jpg", "Bild 10.jpg", "Bild 15.jpg")
    window.open_compare()
    assert compare._slider.isHidden() and "3" in compare._title.text()


def test_viewer_filmstrip(window, folder):
    viewer = window.viewer
    photos = [str(folder / name) for name in ("Bild 10.jpg", "Bild 5.jpg")]
    video = str(folder / "film.mp4")
    window.pages.setCurrentWidget(viewer)
    viewer.open([*photos, video], photos[0])
    viewer.setFocus()
    strip = viewer.strip
    assert strip.isVisible()
    assert [strip.item(row).data(Qt.ItemDataRole.UserRole) for row in range(strip.count())] == [*photos, video]
    assert strip.selected_paths() == photos[:1]

    QTest.keyClick(viewer, Qt.Key.Key_Right)
    assert viewer.path == photos[1] and strip.selected_paths() == photos[1:]
    QTest.mouseClick(strip.viewport(), Qt.MouseButton.LeftButton, pos=strip.visualItemRect(strip.item(2)).center())
    assert viewer.path == video and strip.selected_paths() == [video]
    assert viewer._stack.y() < viewer._transport.y() < viewer._filmstrip.y()
    assert viewer.hasFocus()

    viewer._strip_button.click()
    assert strip.isHidden() or not strip.isVisible()
    assert viewer._transport.isVisible()
    viewer.set_chrome_visible(False)
    viewer.set_chrome_visible(True)
    assert not strip.isVisible()
    viewer._strip_button.click()
    assert strip.isVisible() and strip.selected_paths() == [video]
    viewer.set_chrome_visible(False)
    assert not strip.isVisible()
    viewer.set_chrome_visible(True)

    viewer.remove_current()
    assert strip.count() == 2 and strip.selected_paths() == photos[1:]
    viewer.remove_current()
    assert strip.count() == 1 and not strip.isVisible()


def test_filmstrip_loads_only_visible_thumbnails(window, folder, monkeypatch):
    strip = window.viewer.strip
    calls = []
    monkeypatch.setattr(window.thumbs, "get", lambda path: calls.append(path))
    paths = [str(folder / f"Foto-{number}.jpg") for number in range(1000)]
    strip.set_paths(paths)
    assert not calls
    window.pages.setCurrentWidget(window.viewer)
    window.viewer._filmstrip.show()
    strip.select_path(paths[-1])
    strip.viewport().grab()
    assert paths[-1] in calls
    assert len(set(calls)) < 30


def test_viewer_resize_filmstrip(window, folder):
    from dip_workbench.ui.theme import FILMSTRIP_MAX, FILMSTRIP_MIN, GAP

    viewer = window.viewer
    photos = [str(folder / name) for name in ("Bild 10.jpg", "Bild 5.jpg")]
    window.pages.setCurrentWidget(viewer)
    viewer.open(photos, photos[1])
    grip, strip = viewer._strip_grip, viewer.strip
    start, height = strip.iconSize().width(), strip.height()

    point = grip.rect().center()
    QTest.mousePress(grip, Qt.MouseButton.LeftButton, pos=point)
    QTest.mouseMove(grip, point - QPoint(0, 40))
    QTest.mouseRelease(grip, Qt.MouseButton.LeftButton, pos=grip.rect().center())
    assert strip.iconSize().width() == start + 40
    assert strip.height() == height + 40
    assert strip.visualItemRect(strip.item(1)).width() == strip.gridSize().width()
    assert strip.selected_paths() == photos[1:]
    assert window.settings.value("filmstrip_size", type=int) == start + 40

    QTest.keyClick(grip, Qt.Key.Key_Plus)
    assert strip.iconSize().width() == start + 40 + GAP
    QTest.keyClick(grip, Qt.Key.Key_Down)
    assert strip.iconSize().width() == start + 40
    viewer._resize_filmstrip(-1000)
    assert strip.iconSize().width() == FILMSTRIP_MIN
    viewer._resize_filmstrip(1000)
    assert strip.iconSize().width() == min(FILMSTRIP_MAX, viewer.height() // 3)
    assert window.map.strip.iconSize().width() == start
