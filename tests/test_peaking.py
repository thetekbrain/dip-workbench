"""Scharfe Kanten (Focus Peaking): Erkennung an erzeugten Bildern und Anzeige im Betrachter und Vergleich."""

import io
import os
import struct
import threading
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np
import pytest
from PIL import Image, ImageDraw, ImageFilter
from PySide6.QtCore import QEvent, QObject, QPointF, Qt
from PySide6.QtGui import QColor, QImage, QPixmap
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication

from dcim_toolbox import i18n, peaking
from dcim_toolbox.ui import peaking as ui_peaking
from dcim_toolbox.ui.common import to_qimage
from dcim_toolbox.ui.theme import PEAKING
from dcim_toolbox.ui.viewer import STYLE, ImageView
from test_ui import folder, wait_for, window  # noqa: F401  Fixtures


def scene(width=600, height=400, seed=2) -> Image.Image:
    """Formen und Linien in vielen Richtungen mit sauber geglätteten, also scharfen Rändern."""
    random = np.random.default_rng(seed)
    im = Image.new("L", (width * 2, height * 2), 128)
    draw = ImageDraw.Draw(im)
    for _ in range(150):
        x, y = (int(v) for v in random.integers(0, (width * 2, height * 2)))
        size, value, shape = int(random.integers(8, 120)), int(random.integers(20, 235)), random.integers(0, 3)
        if shape == 0:
            draw.ellipse((x, y, x + size, y + size * 0.7), fill=value)
        elif shape == 1:
            draw.polygon([(x, y), (x + size, y + size // 3), (x + size // 4, y + size)], fill=value)
        else:
            draw.line((x, y, x + size, y + int(random.integers(-size, size))), fill=value, width=4)
    return im.resize((width, height), Image.Resampling.LANCZOS)


def share(image) -> float:
    return float(peaking.sharp_edges(np.ascontiguousarray(image)).mean())


def moved(image: Image.Image, length: int, axis: int) -> np.ndarray:
    """Verwackelt: das Bild über `length` Pixel in eine Richtung verschmiert."""
    pixels = np.asarray(image, np.float32)
    return (sum(np.roll(pixels, n, axis) for n in range(length)) / length).astype(np.uint8)


def noisy(image, strength: float) -> np.ndarray:
    noise = np.random.default_rng(1).normal(0, strength, np.shape(image))
    return np.clip(np.asarray(image) + noise, 0, 255).astype(np.uint8)


def test_sharp_is_marked_blurred_is_not():
    sharp = scene()
    assert share(sharp) > 0.02
    assert share(noisy(sharp, 3)) > 0.02
    for radius in (1.5, 3, 8):
        assert share(sharp.filter(ImageFilter.GaussianBlur(radius))) < peaking.NOTHING, radius


@pytest.mark.parametrize("length", (6, 15, 30))
@pytest.mark.parametrize("axis", (0, 1))
def test_camera_shake_removes_only_edges_across_the_motion(length, axis):
    """Verwackeln wird nicht eigens erkannt: Kanten längs zur Bewegung sind scharf abgebildet und bleiben gefärbt."""
    picture = np.full((400, 800), 200, np.uint8)
    for start in range(40, 340, 60):
        picture[40:360, start:start + 20] = 60  # links senkrechte Balken
        picture[start:start + 20, 440:760] = 60  # rechts waagerechte
    sharp = peaking.sharp_edges(picture)
    shaken = peaking.sharp_edges(np.ascontiguousarray(moved(Image.fromarray(picture), length, axis)))
    # Die Bewegung entlang Achse 1 (waagerecht) trifft die senkrechten Balken links
    inner, left, right = slice(80, 320), slice(None, 400), slice(460, 740)  # ohne die Enden der Balken
    across, along = (right, left) if axis == 0 else (left, right)
    assert sharp[inner, across].mean() > 0.01 and sharp[inner, along].mean() > 0.01
    assert shaken[inner, across].mean() < peaking.NOTHING
    assert shaken[inner, along].mean() >= 0.9 * sharp[inner, along].mean()


def blades(width=900, height=600) -> tuple[Image.Image, Image.Image]:
    """Scharfe Halme, um etwa 8 Grad um die Senkrechte gestreut, und ihre Deckung."""
    random = np.random.default_rng(3)
    cover = Image.new("L", (width * 2, height * 2), 0)
    draw = ImageDraw.Draw(cover)
    for x in range(100, width * 2 - 100, 90):
        lean = np.tan(np.deg2rad(random.normal(0, 8))) * height * 1.6
        draw.line((x, height * 2, x + lean, height * 0.4), fill=255, width=12)
    cover = cover.resize((width, height), Image.Resampling.LANCZOS)
    return Image.new("L", (width, height), 30), cover


@pytest.mark.parametrize("radius", (2, 4, 8, 12))
def test_sharp_subject_before_soft_structured_background_keeps_its_color(radius):
    color, cover = blades()
    background = scene(900, 600, seed=5).filter(ImageFilter.GaussianBlur(radius))
    picture = Image.composite(color, background, cover)
    mask = peaking.sharp_edges(np.ascontiguousarray(picture))
    alone = peaking.sharp_edges(np.ascontiguousarray(Image.composite(color, Image.new("L", cover.size, 128), cover)))
    near = np.asarray(cover.filter(ImageFilter.MaxFilter(9))) > 0
    assert alone.mean() > 0.01
    assert mask[near].sum() >= 0.8 * alone[near].sum()
    assert mask[~near].mean() < peaking.NOTHING  # der weiche Hintergrund bleibt ohne Farbe


@pytest.mark.parametrize("strength", (3, 6, 8, 12))
def test_noise_and_smooth_areas_get_no_color(strength):
    flat = np.full((400, 600), 128, np.uint8)
    assert share(flat) == 0
    assert share(np.tile(np.linspace(0, 255, 600).astype(np.uint8), (400, 1))) == 0
    assert share(noisy(flat, strength)) < peaking.NOTHING
    assert share(noisy(scene().filter(ImageFilter.GaussianBlur(3)), strength)) < peaking.NOTHING


def stripes(angle: int) -> Image.Image:
    """40 Pixel breite Streifen, um `angle` Grad geneigt."""
    y, x = np.mgrid[:2400, :2400].astype(np.float32)
    across = y * np.cos(np.deg2rad(angle)) - x * np.sin(np.deg2rad(angle))
    pixels = np.where(np.mod(across, 320) < 160, 60, 200).astype(np.uint8)
    return Image.fromarray(pixels).resize((600, 600), Image.Resampling.BOX)


@pytest.mark.parametrize("angle", (0, 3, 10, 15, 30, 45, 75, 90, 110, 135, 170))
def test_slanted_sharp_edges_are_marked(angle):
    sharp = stripes(angle)
    for picture in (sharp, noisy(sharp, 3)):
        assert share(picture) > 0.01


def test_strong_contrast_does_not_make_a_soft_edge_sharp():
    step = np.full((200, 300), 0, np.uint8)
    step[:, 150:] = 255
    assert share(step) > 0.005
    assert share(Image.fromarray(step).filter(ImageFilter.GaussianBlur(1.5))) == 0
    weak = np.where(step > 0, 140, 100).astype(np.uint8)
    assert share(weak) > 0.005  # eine scharfe Kante mit wenig Kontrast zählt


def test_only_the_sharp_background_is_marked():
    background = scene(seed=5)
    front = scene(seed=7).filter(ImageFilter.GaussianBlur(5))
    background.paste(front.crop((150, 100, 450, 300)), (150, 100))
    mask = peaking.sharp_edges(np.ascontiguousarray(background))
    inside = mask[110:290, 160:440]
    assert inside.mean() < 0.0005 and mask.mean() > 0.01


def test_strips_give_the_same_result(monkeypatch):
    gray = np.ascontiguousarray(scene(300, 701))
    whole = peaking.sharp_edges(gray)
    monkeypatch.setattr(peaking, "_STRIP", 7)
    assert (peaking.sharp_edges(gray) == whole).all()


@pytest.mark.parametrize("size", ((1, 1), (6, 6), (7, 7), (1, 500), (500, 1), (7, 900), (900, 8)))
def test_small_and_narrow_images(size):
    gray = np.random.default_rng(0).integers(0, 255, size[::-1], np.uint8)
    mask = peaking.sharp_edges(gray)
    assert mask.shape == gray.shape
    overlay = ui_peaking.analyze(to_qimage(Image.fromarray(gray).convert("RGB")))
    assert (overlay.levels[0].width(), overlay.levels[0].height()) == size


def test_thin_lines_survive_every_level():
    mask = np.zeros((1001, 1503), bool)
    mask[:, 777] = True
    mask[1000, :] = True
    for number, level in enumerate(peaking.levels(mask)):
        assert level[:, 777 >> number].all() and level[1000 >> number, :].all(), number


def test_grayscale_and_transparency(app):
    assert ui_peaking.analyze(to_qimage(scene().convert("RGB"))).share > 0.02
    # Schwarze Linien auf durchsichtigem Grund, der selbst ebenfalls schwarz gespeichert ist
    drawing = Image.new("RGBA", (200, 200), (0, 0, 0, 0))
    ImageDraw.Draw(drawing).line((20, 30, 180, 150), fill=(0, 0, 0, 255), width=3)
    assert not ui_peaking.analyze(to_qimage(drawing)).empty
    assert ui_peaking.analyze(to_qimage(Image.new("RGBA", (200, 200), (9, 9, 9, 0)))).empty


# Oberfläche

def colored(view) -> list[QPointF]:
    """Stellen in Bildkoordinaten, an denen die Ansicht in der Farbe der scharfen Kanten malt."""
    image = view.viewport().grab().toImage().convertToFormat(QImage.Format.Format_RGB32)
    ratio = image.devicePixelRatio()
    data = np.frombuffer(image.constBits(), np.uint8).reshape(image.height(), image.width(), 4).astype(int)
    color = QColor(PEAKING)
    hit = (np.abs(data[..., 2] - color.red()) + np.abs(data[..., 1] - color.green())
           + np.abs(data[..., 0] - color.blue())) < 12
    return [view.mapToScene(int(x / ratio), int(y / ratio)) for y, x in np.argwhere(hit)[::7]]


def corner(path, size=(1600, 1200), quality=95):
    """Unscharfes Bild, nur oben links ein Feld mit scharfen Kanten."""
    im = Image.new("L", size, 128)
    im.paste(scene(size[0] // 4, size[1] // 4), (0, 0))
    im.convert("RGB").save(path, quality=quality)
    return str(path)


def shown(window, path):
    window.open_viewer(path)
    viewer = window.viewer
    wait_for(lambda: viewer._stack.currentWidget() is viewer.image and viewer.path == path
             and "base" in viewer.image._sources)
    return viewer


def computed(view, slot="base"):
    def ready():
        view.viewport().grab()  # gerechnet wird erst, was auch gezeichnet wird
        return slot in view._overlays
    wait_for(ready)


def in_corner(view, points, box):
    left, top, right, bottom = box
    size = view._scene.sceneRect()
    slack = 3 / view.transform().m11() + 3
    return all(left * size.width() - slack <= p.x() <= right * size.width() + slack
               and top * size.height() - slack <= p.y() <= bottom * size.height() + slack for p in points)


def test_switch_is_remembered_and_off_costs_nothing(window, folder, monkeypatch):
    calls = []
    original = ui_peaking.analyze
    monkeypatch.setattr(ui_peaking, "analyze", lambda image: calls.append(1) or original(image))
    viewer = shown(window, corner(folder / "ecke.jpg"))
    assert not STYLE.peaking and not window._peaking.isChecked() and not viewer._peaks.isChecked()
    plain = viewer.image.viewport().grab().toImage()
    assert not calls and not colored(viewer.image)
    viewer._peaks.click()
    assert window._peaking.isChecked() and window.settings.value("focus_peaking", type=bool)
    computed(viewer.image)
    assert colored(viewer.image) and viewer._note.text() == ""
    QTest.keyClick(viewer, Qt.Key.Key_K)
    assert not STYLE.peaking and not viewer._peaks.isChecked() and not window._peaking.isChecked()
    assert viewer.image.viewport().grab().toImage() == plain
    window._peaking.trigger()
    assert STYLE.peaking and viewer._peaks.isChecked()
    assert "base" in viewer.image._overlays and len(calls) == 1  # aus dem Zwischenspeicher
    window.settings.sync()
    ImageView.set_style(peaking=False)
    window._apply_view_style()
    assert STYLE.peaking


def test_overlay_follows_zoom_and_turning(window, folder):
    path = corner(folder / "ecke.jpg")
    window._set_view_style("focus_peaking", True)
    viewer = shown(window, path)
    view = viewer.image
    computed(view)
    points = colored(view)
    assert points and in_corner(view, points, (0, 0, .25, .25))
    view.zoom(4)
    view.centerOn(200, 150)
    assert colored(view) and in_corner(view, colored(view), (0, 0, .25, .25))
    view.fit()
    window.turn("right")
    wait_for(lambda: view._scene.sceneRect().width() == 1200 and "base" in view._sources)
    computed(view)
    points = colored(view)
    assert points and in_corner(view, points, (.75, 0, 1, .25))


def test_nothing_found_is_said(window, folder):
    path = str(folder / "weich.jpg")
    scene(1200, 800).filter(ImageFilter.GaussianBlur(4)).convert("RGB").save(path)
    viewer = shown(window, path)
    assert viewer._note.text() == ""
    window._set_view_style("focus_peaking", True)
    computed(viewer.image)
    assert viewer._note.text() == "Kaum scharfe Kanten gefunden" and not colored(viewer.image)
    window._set_view_style("focus_peaking", False)
    assert viewer._note.text() == ""


def test_video_has_no_overlay(window, folder):
    window._set_view_style("focus_peaking", True)
    viewer = shown(window, str(folder / "Bild 5.jpg"))
    computed(viewer.image)
    viewer.open([str(folder / "film.mp4")], str(folder / "film.mp4"))
    assert not viewer._peaks.isEnabled() and not viewer._peaks.isChecked() and viewer._note.text() == ""
    QTest.keyClick(viewer, Qt.Key.Key_K)
    QTest.keyClick(viewer, Qt.Key.Key_K)
    viewer.open([str(folder / "Bild 5.jpg")], str(folder / "Bild 5.jpg"))
    assert viewer._peaks.isEnabled() and viewer._peaks.isChecked()


def test_outdated_results_are_dropped_without_a_queue(window, folder, monkeypatch):
    gate, calls = threading.Event(), []
    original = ui_peaking.analyze

    def slow(image):
        calls.append((image.width(), image.height()))
        assert gate.wait(10)
        return original(image)

    monkeypatch.setattr(ui_peaking, "analyze", slow)
    paths = [corner(folder / f"ecke{n}.jpg", (1600 + 40 * n, 1200)) for n in range(5)]
    window._set_view_style("focus_peaking", True)
    viewer = shown(window, paths[0])
    view, service = viewer.image, window.loader.peaking
    try:
        view.viewport().grab()
        wait_for(lambda: calls)
        for path in paths[1:]:
            viewer.open(paths, path)
            wait_for(lambda: viewer.image._item.pixmap().width() == 1600 + 40 * paths.index(path))
            view.viewport().grab()
        assert len(calls) == 1 and len(service._wanted) == 1
        assert not view._overlays
    finally:
        gate.set()
    computed(view)
    # Nur das erste (schon begonnene) und das zuletzt gezeigte Bild wurden gerechnet
    assert calls == [(1600, 1200), (1760, 1200)]
    assert view._overlays["base"][1].levels[0].width() == 1760


def test_thumbnail_placeholder_is_not_analyzed(window, folder):
    window._set_view_style("focus_peaking", True)
    view = window.viewer.image
    view.set_pixmap(QPixmap.fromImage(to_qimage(scene().convert("RGB"))), analyze=False)
    view.viewport().grab()
    assert not view._sources and window.loader.peaking._running is None


@pytest.mark.parametrize("slider", (False, True))
def test_compare_marks_every_picture(window, folder, slider):
    window._set_view_style("focus_peaking", True)
    window._recursive.setChecked(False)
    paths = [corner(folder / "a.jpg"), corner(folder / "b.jpg")]
    window.compare.open(paths, slider)
    window.pages.setCurrentWidget(window.compare)
    views = window.compare._views
    slots = ("base", "split") if slider else ("base",)
    wait_for(lambda: all(set(v._sources) == set(slots) and not v._scene.sceneRect().isEmpty() for v in views))
    for view in views:
        view.fit()
        for slot in slots:
            computed(view, slot)
        points = colored(view)
        assert points and in_corner(view, points, (0, 0, .25, .25))
    if slider:
        view, = views
        view.split = 1.0  # nur das linke Bild
        assert colored(view)
        view.split = 0.0  # nur das rechte
        assert colored(view)


def dng(path, preview: Image.Image, raw: np.ndarray) -> str:
    """Kleines DNG: das Kamerabild als JPEG-Vorschau, daneben eigene Rohdaten (16 Bit, Bayer-Muster RGGB)."""
    buffer = io.BytesIO()
    preview.convert("RGB").save(buffer, "JPEG", quality=95)
    jpeg, data = buffer.getvalue(), raw.astype("<u2").tobytes()
    formats_of = {1: "B", 2: "s", 3: "H", 4: "I", 10: "i"}

    def directory(entries, start):
        """TIFF-Verzeichnis an der Stelle `start`, lange Werte dahinter."""
        table, extra = struct.pack("<H", len(entries)), b""
        end = start + 2 + 12 * len(entries) + 4
        for tag, type_, values in sorted(entries):
            if type_ == 2:
                count, packed = len(values), values
            else:
                count = len(values) // (2 if type_ == 10 else 1)
                packed = struct.pack(f"<{len(values)}{formats_of[type_]}", *values)
            if len(packed) > 4:
                table += struct.pack("<HHII", tag, type_, count, end + len(extra))
                extra += packed + b"\0" * (len(packed) % 2)
            else:
                table += struct.pack("<HHI", tag, type_, count) + packed.ljust(4, b"\0")
        return table + b"\0\0\0\0" + extra

    def image(width, height, bits, compression, photometric, samples, offset, length):
        return [(256, 4, [width]), (257, 4, [height]), (258, 3, [bits] * samples), (259, 3, [compression]),
                (262, 3, [photometric]), (273, 4, [offset]), (277, 3, [samples]), (278, 4, [height]),
                (279, 4, [length])]

    height, width = raw.shape
    jpeg_at = 8
    data_at = jpeg_at + len(jpeg) + len(jpeg) % 2
    sub_at = data_at + len(data)
    sub = directory([(254, 4, [0]), *image(width, height, 16, 1, 32803, 1, data_at, len(data)),
                     (33421, 3, [2, 2]), (33422, 1, [0, 1, 1, 2]), (50717, 4, [65535])], sub_at)
    first_at = sub_at + len(sub) + len(sub) % 2
    matrix = [v for n in (1, 0, 0, 0, 1, 0, 0, 0, 1) for v in (n, 1)]
    first = directory([(254, 4, [1]), *image(*preview.size, 8, 7, 6, 3, jpeg_at, len(jpeg)),
                       (330, 4, [sub_at]), (50706, 1, [1, 4, 0, 0]), (50708, 2, b"Test\0"), (50721, 10, matrix),
                       (50778, 3, [21])], first_at)
    Path(path).write_bytes(b"II*\0" + struct.pack("<I", first_at) + jpeg + b"\0" * (len(jpeg) % 2)
                           + data + sub + b"\0" * (len(sub) % 2) + first)
    return str(path)


def test_raw_gets_new_colors_when_developed(window, folder):
    preview = Image.open(corner(folder / "vorschau.jpg", (1200, 800)))
    path = dng(folder / "roh.dng", preview, np.full((800, 1200), 20000))
    window._set_view_style("focus_peaking", True)
    viewer = shown(window, path)
    computed(viewer.image)
    assert colored(viewer.image) and viewer._note.text() == ""
    for developed in (True, False):
        before = viewer.image._sources["base"]
        QTest.keyClick(viewer, Qt.Key.Key_R)
        wait_for(lambda: viewer.image._sources.get("base") not in (None, before) and not viewer._developing)
        computed(viewer.image)
        assert bool(colored(viewer.image)) != developed
        assert viewer._note.text() == ("Kaum scharfe Kanten gefunden" if developed else "")


def test_every_pdf_page_has_its_own_colors(window, folder):
    sharp = Image.open(corner(folder / "seite.jpg", (1200, 800))).convert("RGB")
    soft = scene(1200, 800).filter(ImageFilter.GaussianBlur(4)).convert("RGB")
    path = str(folder / "seiten.pdf")
    sharp.save(path, save_all=True, append_images=[soft], resolution=200)
    window._set_view_style("focus_peaking", True)
    viewer = shown(window, path)
    computed(viewer.image)
    assert colored(viewer.image) and viewer._note.text() == ""
    for key, found in ((Qt.Key.Key_PageDown, False), (Qt.Key.Key_PageUp, True)):
        before = viewer.image._sources["base"]
        QTest.keyClick(viewer, key)
        wait_for(lambda: viewer.image._sources.get("base") not in (None, before))
        computed(viewer.image)
        assert bool(colored(viewer.image)) == found
        assert viewer._note.text() == ("" if found else "Kaum scharfe Kanten gefunden")


def test_duplicates_are_marked(window, folder):
    window._set_view_style("focus_peaking", True)
    window.review.set_groups([[corner(folder / "a.jpg"), corner(folder / "b.jpg")]])
    window.pages.setCurrentWidget(window.review)
    wait_for(lambda: len(window.review.cards) == 2
             and all("base" in card.image._sources for card in window.review.cards))
    for card in window.review.cards:
        computed(card.image)
        assert colored(card.image) and in_corner(card.image, colored(card.image), (0, 0, .25, .25))
    window._peaking.trigger()
    assert not any(colored(card.image) for card in window.review.cards)


@pytest.fixture
def language(request, monkeypatch):
    """Vor `window` angefordert, sonst wäre die Oberfläche schon deutsch beschriftet."""
    monkeypatch.setattr(i18n, "language", request.param)
    return request.param


def text_fits(label) -> bool:
    return label.fontMetrics().horizontalAdvance(label.text()) <= label.contentsRect().width()


def several(window, path):
    """Betrachter wie im Normalfall: mehrere Dateien in der Liste, also mit Filmstreifenknopf."""
    viewer = shown(window, path)
    neighbor = Path(path).with_name("nachbar.jpg")
    scene(120, 80).convert("RGB").save(neighbor)
    viewer.open([path, str(neighbor)], path)
    wait_for(lambda: "base" in viewer.image._sources)
    return viewer


@pytest.mark.parametrize("language", ("de", "en"), indirect=True)
@pytest.mark.parametrize("name", ("DSC_1234.NEF", "_DSC1234.ARW", "IMG_1234.CR3", "DSCF1234.RAF", "Urlaub 2026.dng",
                                  "DSC_1234.JPG", "Urlaub 2026.jpg", "Rechnung 2026.pdf"))
def test_note_and_name_fit_at_1280(language, window, folder, name):
    path = str(folder / name)
    soft = scene(1200, 800).filter(ImageFilter.GaussianBlur(4)).convert("RGB")
    is_raw = name.lower().endswith(("nef", "arw", "cr3", "raf", "dng"))
    if is_raw:
        dng(path, soft, np.full((800, 1200), 20000))  # LibRaw erkennt das DNG am Inhalt, nicht an der Endung
    else:
        soft.save(path, **({"save_all": True, "append_images": [soft]} if name.endswith("pdf") else {}))
    window._recursive.setChecked(False)
    window.resize(1280, 740)
    window._set_view_style("focus_peaking", True)
    viewer = several(window, path)
    computed(viewer.image)
    QApplication.processEvents()
    assert window.width() == 1280 and all(dock.isVisible() for dock in window._docks)
    assert viewer._strip_button.isVisible() and viewer._raw.isVisible() == is_raw
    assert viewer._raw.text() == "RAW" and viewer._raw.accessibleName() == (
        "Develop RAW from sensor data" if language == "en" else "RAW aus den Rohdaten entwickeln")
    note = viewer._note
    assert note.text() == ("Hardly any sharp edges found" if language == "en" else "Kaum scharfe Kanten gefunden")
    assert note.isVisible() and text_fits(note) and viewer.image.rect().contains(note.geometry())
    assert viewer._name.text() == name == viewer._name.toolTip()
    assert text_fits(viewer._name), (viewer._name.width(), viewer._name.fontMetrics().horizontalAdvance(name))
    # Der Zähler weicht nur, wenn sonst der Name gekürzt wäre
    assert text_fits(viewer._counter) if viewer._counter.isVisible() else not name.lower().endswith("jpg")
    if name.endswith("pdf"):
        assert text_fits(viewer._page_label) and viewer._page_label.text() == "1 / 2"


def test_bar_is_fitted_only_when_something_changes(window, folder):
    class Watch(QObject):
        seen = 0

        def eventFilter(self, target, event):
            self.seen += event.type() in (QEvent.Type.Show, QEvent.Type.Hide)
            return False

    long = str(folder / "Ein sehr langer Dateiname aus dem Urlaub am Meer 2026.jpg")
    scene(1200, 800).convert("RGB").save(long)
    window._recursive.setChecked(False)
    window.resize(1280, 740)
    viewer = several(window, long)
    QApplication.processEvents()
    counter, watch = viewer._counter, Watch()
    assert not counter.isVisible()
    counter.installEventFilter(watch)
    for step in range(20):  # wie beim Verschieben und Zoomen: Die Ansicht meldet jede Änderung
        viewer.image.zoom(1.02 if step % 2 else 1.03)
        viewer.image.changed.emit()
    QApplication.processEvents()
    assert watch.seen == 0 and not counter.isVisible()
    window.resize(2000, 740)  # Breite
    wait_for(counter.isVisible)
    window.resize(1280, 740)
    wait_for(lambda: not counter.isVisible())
    short = str(folder / "nachbar.jpg")
    viewer.step(1)  # Beschriftung
    assert viewer.path == short and counter.isVisible()
    viewer.step(-1)
    assert not counter.isVisible()
    viewer.open([short], short)  # Knöpfe: ohne Filmstreifenknopf
    assert counter.isVisible()
