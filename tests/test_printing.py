"""Drucken: Aufteilung der Seiten, Auflösung und das Fenster. Gedruckt wird nur in PDF-Dateien."""

import time

import av
import pypdfium2 as pdfium
import pytest
from PIL import Image
from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QFileDialog, QMessageBox

from dip_workbench import printing
from dip_workbench.printing import CONTACT, FIXED, GRID, Item, Setup


def test_cells_fill_the_page():
    assert printing.cells(Setup()) == [(10, 10, 190, 277)]
    four = printing.cells(Setup(mode=GRID, gap=10))
    assert len(four) == 4 and four[0] == (10, 10, 90, 133.5) and four[3] == (110, 153.5, 90, 133.5)
    assert printing.cells(Setup(landscape=True))[0] == (10, 10, 277, 190)
    assert printing.cells(Setup(mode=GRID, columns=12, gap=50)) == []


def test_fixed_sizes_use_the_paper_well():
    two = printing.cells(Setup(mode=FIXED, size=(100, 150)))
    assert [cell[2:] for cell in two] == [(150, 100)] * 2  # quer passen zwei, hochkant nur eines
    assert printing.page_count(5, Setup(mode=FIXED, size=(100, 150))) == 3
    assert printing.cells(Setup(mode=FIXED, size=(300, 400))) == []
    # Randloses Papier in genau der Bildgröße, in Punkten gerundet
    paper = Setup(paper=(99.9, 149.8), margins=(0, 0, 0, 0), mode=FIXED, size=(100, 150))
    assert len(printing.cells(paper)) == 1


def test_place_fits_or_fills():
    cell = (0, 0, 100, 150)
    whole = printing.place((3000, 2000), cell, Setup())
    assert whole.turned and whole.box == (0, 0, 100, 150) and whole.crop == (0, 0, 1, 1)
    upright = printing.place((3000, 2000), cell, Setup(turn=False))
    assert not upright.turned and upright.box == pytest.approx((0, 41.667, 100, 66.667), abs=0.01)
    filled = printing.place((2000, 2000), cell, Setup(fill=True), (1, 0.5))
    assert filled.box == cell and filled.crop == pytest.approx((1 / 3, 0, 2 / 3, 1))
    assert printing.full_size(filled) == pytest.approx((150, 150))
    names = printing.place((1000, 1000), cell, Setup(mode=CONTACT, fill=True))
    assert names.crop == (0, 0, 1, 1) and names.box[1] + names.box[3] <= 150 - printing.NAME_HEIGHT


def test_resolution():
    item = Item("a.jpg", 0, (1000, 1500))
    assert printing.dpi(item, printing.place(item.size, (0, 0, 100, 150), Setup())) == 254
    assert printing.pixels(printing.place(item.size, (0, 0, 100, 150), Setup()), 300) == 1772
    # Zuschnitt: gezählt werden die Pixel, die wirklich auf dem Papier landen
    square = printing.place((1000, 500), (0, 0, 100, 100), Setup(fill=True))
    assert printing.dpi(Item("a", 0, (1000, 500)), square) == 127
    assert printing.dpi(Item("a.pdf", sharp=True), square) is None


def test_margins_respect_the_printer():
    least = (3, 5, 3, 12)
    assert printing.safe_margins(10, least, False) == (10, 10, 10, 12)
    assert printing.safe_margins(0, least, True) == (12, 3, 12, 3)


def film(path):
    with av.open(str(path), "w") as out:
        stream = out.add_stream("mpeg4", rate=10)
        stream.width, stream.height, stream.pix_fmt = 64, 48, "yuv420p"
        for _ in range(5):
            out.mux(stream.encode(av.VideoFrame.from_image(Image.new("RGB", (64, 48), "blue"))))
        out.mux(stream.encode())
    return str(path)


def test_probe_reads_all_kinds(tmp_path):
    turned = Image.Exif()
    turned[0x0112] = 6
    Image.new("RGB", (40, 20)).save(tmp_path / "a.jpg", exif=turned)
    Image.new("RGB", (30, 10)).save(tmp_path / "b.tif", save_all=True, append_images=[Image.new("RGB", (10, 30))])
    Image.new("RGB", (72, 144)).save(tmp_path / "c.pdf", resolution=72)
    (tmp_path / "d.jpg").write_bytes(b"kaputt")
    paths = [str(tmp_path / name) for name in ("a.jpg", "b.tif", "c.pdf", "d.jpg", "fehlt.jpg")]
    files, unreadable = printing.probe([*paths, film(tmp_path / "e.mp4")])
    assert [[item.size for item in pages] for pages in files] == [[(20, 40)], [(30, 10), (10, 30)], [(72, 144)],
                                                                  [(64, 48)]]
    assert unreadable == paths[3:] and files[2][0].sharp
    Image.new("RGBA", (8, 8), (0, 0, 0, 0)).save(tmp_path / "leer.png")
    assert printing.load(Item(str(tmp_path / "leer.png")), 4).getpixel((0, 0)) == (255, 255, 255)


@pytest.fixture
def make(app, tmp_path, monkeypatch):
    from dip_workbench.ui import print_dialog
    from dip_workbench.ui.common import Tasks
    monkeypatch.setattr(print_dialog, "printer_names", lambda: [])
    tasks = Tasks(app)
    settings = QSettings(str(tmp_path / "s.ini"), QSettings.Format.IniFormat)

    def build(*paths):
        dialog = print_dialog.PrintView([str(p) for p in paths], tasks, settings)
        wait(app, lambda: dialog._files is not None)
        return dialog
    yield build
    tasks.shutdown()


def wait(app, condition, seconds=15):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        app.processEvents()
        if condition():
            return
        time.sleep(0.005)
    raise AssertionError("Zeit abgelaufen")


def choose(box, value):
    box.setCurrentIndex(box.findData(value))


def save(app, dialog, monkeypatch, target):
    monkeypatch.setattr(QFileDialog, "getSaveFileName", lambda *a: (str(target), ""))
    dialog._save_pdf()
    wait(app, lambda: not dialog._running)
    with pdfium.PdfDocument(target.read_bytes()) as doc:
        return [(page.get_size(), page.render(scale=1).to_pil().convert("RGB")) for page in doc]


def near(color, wanted):
    return all(abs(a - b) < 12 for a, b in zip(color, wanted))


def test_prints_into_a_pdf(app, make, tmp_path, monkeypatch):
    half = Image.new("RGB", (1500, 1000), "red")  # links rot, rechts blau
    half.paste("blue", (750, 0, 1500, 1000))
    half.save(tmp_path / "quer.png")
    before = (tmp_path / "quer.png").read_bytes()
    dialog = make(tmp_path / "quer.png")
    assert not dialog._start.isEnabled() and dialog._save.isEnabled()  # ohne Drucker bleibt das PDF
    target = tmp_path / "druck.pdf"
    target.write_bytes(b"alt")
    (size, page), = save(app, dialog, monkeypatch, target)
    assert size == pytest.approx((595, 842), abs=1.5)
    # im Uhrzeigersinn gedreht: links wird oben
    assert near(page.getpixel((297, 250)), (255, 0, 0)) and near(page.getpixel((297, 600)), (0, 0, 255))
    assert page.getpixel((5, 5)) == (255, 255, 255)
    assert "druck.pdf" in dialog.report and (tmp_path / "quer.png").read_bytes() == before
    assert not list(tmp_path.glob(".*.pdf"))


def test_layouts_in_the_window(app, make, tmp_path, monkeypatch):
    paths = []
    for number in range(5):
        Image.new("RGB", (300, 200), (50 * number, 0, 0)).save(path := tmp_path / f"Bild {number}.png")
        paths.append(path)
    dialog = make(*paths, tmp_path / "fehlt.jpg", film(tmp_path / "film.mp4"))
    assert dialog._where.text() == "Seite 1 von 6" and "fehlt.jpg" in dialog._note.text()
    assert "6 Fotos haben" in dialog._note.text() and "Standbild" in dialog._note.text()
    choose(dialog._mode, printing.GRID)
    assert dialog._where.text() == "Seite 1 von 2"
    dialog._next.click()
    assert dialog._where.text() == "Seite 2 von 2" and not dialog._next.isEnabled()
    choose(dialog._mode, printing.FIXED)
    dialog.show()
    assert dialog._size.isVisible() and not dialog._columns.isVisible()
    assert dialog.setup().fill and dialog.setup().size == (100, 150)
    choose(dialog._size, "20x30")
    assert "passt nicht" in dialog._view.text and not dialog._save.isEnabled()
    dialog._borderless.setChecked(True)
    assert "passt nicht" in dialog._view.text
    choose(dialog._mode, printing.CONTACT)
    assert dialog._where.text() == "Seite 1 von 1" and dialog.setup().columns == 4
    (_, page), = save(app, dialog, monkeypatch, tmp_path / "kontakt.pdf")
    with pdfium.PdfDocument(tmp_path / "kontakt.pdf") as doc:
        assert "Bild 3.png" in doc[0].get_textpage().get_text_range()
    assert make(paths[0])._mode.currentData() == printing.CONTACT  # gemerkt


def test_papers_of_a_printer(app, monkeypatch):
    """Randlose Fassungen gehören zum gewöhnlichen Papier, Umschläge fehlen."""
    from types import SimpleNamespace

    from PySide6.QtCore import QMarginsF
    from PySide6.QtGui import QPageLayout, QPageSize

    from dip_workbench.ui import print_dialog
    plain, full = QPageSize(QPageSize.PageSizeId.A4), QPageSize(QPageSize.PageSizeId.A4)
    info = SimpleNamespace(isNull=lambda: False, supportedPageSizes=lambda: [
        plain, full, QPageSize(QPageSize.PageSizeId.A5), QPageSize(QPageSize.PageSizeId.Envelope10)])
    monkeypatch.setattr(print_dialog, "QPrinterInfo", SimpleNamespace(printerInfo=lambda name: info))
    given = iter([5, 0, 5])
    printer = SimpleNamespace(printerName=lambda: "", setPageSize=lambda size: None, pageLayout=lambda: QPageLayout(
        plain, QPageLayout.Orientation.Portrait, QMarginsF(9, 9, 9, 9), QPageLayout.Unit.Millimeter,
        QMarginsF(*[next(given)] * 4)))
    first, second = print_dialog.papers(printer)
    assert first.label == "A4 (210 × 297 mm)" and first.borderless and first.least[0] == pytest.approx(5, abs=0.2)
    assert second.borderless is None


def test_main_window_prints_selection_and_albums(app, tmp_path, monkeypatch):
    from dip_workbench.ui.main_window import MainWindow
    from dip_workbench.ui import print_dialog
    from dip_workbench.ui.print_dialog import PrintView
    monkeypatch.setattr(print_dialog, "printer_names", lambda: [])
    opened = []
    monkeypatch.setattr(QMessageBox, "information", lambda *a: opened.append(a[-1]))

    def shown():
        view = window.pages.currentWidget()
        if isinstance(view, PrintView):
            opened.append((view._name, len(view._paths)))
            view.reject()
    folder = tmp_path / "bilder"
    folder.mkdir()
    for number in range(2):
        Image.new("RGB", (30, 20)).save(folder / f"{number}.jpg")
    window = MainWindow(tmp_path / "data", tmp_path / "cache")
    window.catalog.add_to_album(album := window.catalog.create_album("Urlaub"),
                                [str(folder / "0.jpg"), str(folder / "1.jpg")])
    window.print_files()
    assert not opened
    window.show_library(("album", album, "Urlaub"))
    page = window.pages.currentWidget()
    page_count = window.pages.count()
    window.print_files()
    window._side_chosen(0)  # über die Seitenleiste weg: die Druckansicht schließt
    assert window._printing is None and window.pages.count() == page_count
    window.show_library(("album", album, "Urlaub"))
    window.print_files()  # ohne Auswahl das ganze Album
    shown()
    assert window.pages.currentWidget() is page and window._printing is None  # zurück, wo es war
    window._print_album(window.catalog.create_album("Leer"))
    assert opened == [("Urlaub", 2), "Die Sammlung ist leer."]
    window.close()


def test_raw_keeps_the_shape_of_the_camera(tmp_path, monkeypatch):
    """Rohdaten 3:2, an der Kamera aber 1:1 eingestellt: Das Bild darf nicht verzerrt werden."""
    from dip_workbench import formats
    preview = Image.new("RGB", (2000, 2000))
    developed = Image.new("RGB", (3000, 2000))
    monkeypatch.setattr(formats, "pixel_size", lambda path: developed.size)
    monkeypatch.setattr(formats, "raw_preview", lambda path: preview.copy())
    monkeypatch.setattr(formats, "load", lambda path, *rest: developed.copy())
    item = printing.probe(["a.raf"])[0][0][0]
    assert item.size == (2000, 2000) and printing.load(item, 4000).size == (2000, 2000)
    preview = Image.new("RGB", (160, 120))  # winzige Vorschau alter Kameras: aus den Rohdaten entwickeln
    item = printing.probe(["a.raf"])[0][0][0]
    assert item.size == (3000, 2000) and printing.load(item, 120).size == (120, 80)


def test_other_paper_in_the_system_window(app, make, tmp_path, monkeypatch):
    """Gleich großes Papier mit Rand statt randlos: Die Seite wird neu aufgeteilt."""
    from PySide6.QtCore import QMarginsF
    from PySide6.QtGui import QPageLayout, QPageSize

    from dip_workbench.ui import print_dialog
    Image.new("RGB", (300, 200)).save(tmp_path / "a.png")
    dialog = make(tmp_path / "a.png")
    dialog._borderless.setChecked(True)
    used, state = [], {"changed": False}

    class Printer:
        name = ""

        def setPrinterName(self, name):
            self.name = name

        def printerName(self):
            return self.name

        def pageLayout(self):
            return QPageLayout(QPageSize(QPageSize.PageSizeId.A4), QPageLayout.Orientation.Portrait,
                               QMarginsF(20, 20, 20, 20), QPageLayout.Unit.Millimeter,
                               QMarginsF(*[12 if state["changed"] else 0] * 4))

    class Window:
        PrintDialogOption = print_dialog.QPrintDialog.PrintDialogOption
        DialogCode = print_dialog.QPrintDialog.DialogCode

        def __init__(self, *args):
            pass

        def setOption(self, *args):
            pass

        def exec(self):
            state["changed"] = state["change"]
            return self.DialogCode.Accepted
    dialog._printer = Printer()
    monkeypatch.setattr(print_dialog, "QPrintDialog", Window)
    monkeypatch.setattr(dialog, "_prepare", lambda printer: None)
    monkeypatch.setattr(dialog, "_run", lambda printer, setup: used.append(setup.margins))
    for state["change"] in (False, True):
        dialog._print()
    assert used[0] == (0, 0, 0, 0) and used[1] == pytest.approx((12, 12, 12, 12), abs=0.2)


def test_moving_the_visible_part(app, make, tmp_path, monkeypatch):
    stripes = Image.new("RGB", (900, 300), "red")
    stripes.paste("blue", (300, 0, 600, 300))
    stripes.paste("green", (600, 0, 900, 300))
    stripes.save(tmp_path / "a.png")
    dialog = make(tmp_path / "a.png")
    choose(dialog._mode, printing.FIXED)
    choose(dialog._size, "own")
    dialog._width.setValue(5)
    dialog._height.setValue(5)
    item = dialog.items()[0]
    (_, page), = save(app, dialog, monkeypatch, tmp_path / "mitte.pdf")
    cell = printing.cells(dialog.setup())[0]
    center = round((cell[0] + 25) / 25.4 * 72), round((cell[1] + 25) / 25.4 * 72)
    assert near(page.getpixel(center), (0, 0, 255))
    dialog = make(tmp_path / "a.png")
    choose(dialog._size, "own")
    dialog._shift(item, -1000, 0)  # ganz nach links geschoben, rechts kommt Grün hervor
    assert dialog._adjust[item].focus == (1, 0.5)
    (_, page), = save(app, dialog, monkeypatch, tmp_path / "rechts.pdf")
    assert near(page.getpixel(center), (0, 128, 0))


def test_cancelling_leaves_no_file(app, make, tmp_path, monkeypatch):
    Image.new("RGB", (30, 20)).save(tmp_path / "a.png")
    dialog = make(*[tmp_path / "a.png"] * 30)
    monkeypatch.setattr(QFileDialog, "getSaveFileName", lambda *a: (str(tmp_path / "x.pdf"), ""))
    dialog._save_pdf()
    wait(app, lambda: dialog._bar.value() >= 2)
    dialog.reject()
    wait(app, lambda: not dialog._running)
    assert not list(tmp_path.glob("*.pdf")) and not list(tmp_path.glob(".*.pdf"))
    assert dialog._save.isEnabled() and not dialog.report


def test_broken_picture_leaves_its_field_empty(app, make, tmp_path, monkeypatch):
    Image.effect_noise((400, 400), 80).convert("RGB").save(tmp_path / "a.jpg")
    data = (tmp_path / "a.jpg").read_bytes()
    Image.new("RGB", (20, 20)).save(tmp_path / "b.jpg")
    dialog = make(tmp_path / "a.jpg", tmp_path / "b.jpg")
    (tmp_path / "a.jpg").write_bytes(data[:300])  # erst nach dem Prüfen beschädigt
    shown = []
    monkeypatch.setattr(QMessageBox, "exec", lambda self: shown.append(self.text()))
    assert len(save(app, dialog, monkeypatch, tmp_path / "x.pdf")) == 2
    assert shown == ["1 Foto konnte nicht geladen werden, sein Feld bleibt leer."]


def test_print_sizes_for_a_photo():
    fits = {f.name: f for f in printing.fits((6000, 4000))}
    assert fits["10 × 15 cm"].dpi == 1016 and fits["10 × 15 cm"].cut < 0.01
    assert fits["A4"].cut == pytest.approx(0.057, abs=0.001)  # 3:2 auf A4: etwas fällt weg
    assert fits["60 × 90 cm"].dpi == 169
    # Hochformat liegt auf Hochformat, das Ergebnis ist dasselbe
    assert printing.fits((4000, 6000)) == printing.fits((6000, 4000))
    assert printing.fits_on((210, 297), (215.9, 355.6)) and printing.fits_on((297, 210), (210, 297))
    assert not printing.fits_on((297, 420), (210, 297))


def test_print_sizes_text():
    from dip_workbench.ui.panels import print_sizes
    lines, details = print_sizes((4032, 3024), ("Canon G600 series", (210, 297)))
    assert [line.replace("\u00a0", " ") for line in lines] == [
        "sehr gut: 9 × 13 cm, 10 × 15 cm, 13 × 18 cm, A4, 20 × 30 cm", "gut: A3, 30 × 45 cm, 40 × 60 cm",
        "zu wenig Auflösung ab 50 × 75 cm", "Canon G600 series druckt bis A4"]
    assert "10\u00a0×\u00a015\u00a0cm" in lines[0]
    assert "10 × 15 cm: 683 Punkte je Zoll, 11 % fallen weg" in details
    assert [line.replace("\u00a0", " ") for line in print_sizes((800, 600), None)[0]] == [
        "gut: 9 × 13 cm", "zu wenig Auflösung ab 10 × 15 cm"]


def test_photo_size_skips_video_and_pdf(tmp_path):
    from PIL import Image
    Image.new("RGB", (300, 200)).save(tmp_path / "a.jpg")
    (tmp_path / "b.mp4").write_bytes(b"")
    assert printing.photo_size(str(tmp_path / "a.jpg")) == (300, 200)
    assert printing.photo_size(str(tmp_path / "b.mp4")) is None


def test_printer_label():
    from dip_workbench.ui.print_dialog import printer_label

    class Info:
        def __init__(self, description, model):
            self._d, self._m = description, model

        def description(self):
            return self._d

        def makeAndModel(self):
            return self._m

        def printerName(self):
            return "_queue"

    assert printer_label(Info("192.168.10.106", "Canon G600 series-AirPrint")) == "Canon G600 series"
    assert printer_label(Info("Büro", "Canon G600 series")) == "Büro"
    assert printer_label(Info("Cafe", "Canon G600 series")) == "Cafe"
    assert printer_label(Info("fe80::1", "Canon G600 series")) == "Canon G600 series"
    assert printer_label(Info("", "")) == "_queue"


def test_zoom_and_turn_by_hand():
    setup = printing.Setup(mode=printing.FIXED, size=(100, 150), fill=True)
    cell = printing.cells(setup)[0]
    auto = printing.place((6000, 4000), cell, setup)
    assert auto.crop == (0, 0, 1, 1)
    closer = printing.place((6000, 4000), cell, setup, (0.5, 0.5), zoom=2)
    assert closer.crop == (0.25, 0.25, 0.5, 0.5) and closer.box == auto.box
    item = printing.Item("a", 0, (6000, 4000), False)
    assert printing.dpi(item, closer) * 2 == printing.dpi(item, auto)  # weniger Bildpunkte auf derselben Fläche
    upright = printing.place((6000, 4000), cell, setup, turned=not auto.turned)
    assert upright.turned != auto.turned and upright.box == auto.box  # füllt das Feld, schneidet aber zu
    assert min(upright.crop[2:]) < 1
    whole = printing.Setup()  # ganzes Foto: Zoom schneidet trotzdem zu
    assert printing.place((6000, 4000), printing.cells(whole)[0], whole, (0, 0), zoom=1.5).crop[:2] == (0, 0)
    contact = printing.Setup(mode=printing.CONTACT, columns=2, rows=2)
    assert printing.place((6000, 4000), printing.cells(contact)[0], contact, zoom=3, turned=True) == \
        printing.place((6000, 4000), printing.cells(contact)[0], contact)


def test_each_photo_on_its_own(app, make, tmp_path, monkeypatch):
    Image.new("RGB", (600, 400), "red").save(tmp_path / "a.png")
    Image.new("RGB", (600, 400), "blue").save(tmp_path / "b.png")
    view = make(tmp_path / "a.png", tmp_path / "b.png")
    choose(view._mode, printing.FIXED)
    first, second = view.items()
    assert view._view.chosen_item() == first and view._zoom.isEnabled()
    view._zoom.setValue(200)
    entries = view.entries(0, view.setup())
    assert entries[0][2].crop[2] < entries[1][2].crop[2]  # nur das gewählte Foto
    view._rotate.click()
    assert view._adjust[first].turned is (not entries[0][2].turned)
    assert view.entries(0, view.setup())[0][2].turned is not entries[0][2].turned
    assert view._reset.isEnabled()
    view._reset.click()
    assert first not in view._adjust and view._zoom.value() == 100
    choose(view._mode, printing.CONTACT)
    assert not view._zoom.isEnabled() and not view._rotate.isEnabled()


def test_templates(app, make, tmp_path, monkeypatch):
    from dip_workbench.ui import print_dialog
    Image.new("RGB", (600, 400)).save(tmp_path / "a.png")
    view = make(tmp_path / "a.png")
    names = [view._template.itemText(i) for i in range(view._template.count())]
    assert "2 × 10 × 15 cm auf A4" in names and not view._drop.isEnabled()
    view._template.setCurrentIndex(names.index("2 × 10 × 15 cm auf A4"))
    view._template.activated.emit(view._template.currentIndex())
    assert view._mode.currentData() == printing.FIXED and view._size.currentData() == "10x15"
    assert view._template.currentText() == "2 × 10 × 15 cm auf A4"
    view._gap.setValue(12)
    assert view._template.currentIndex() == 0  # geändert: nicht mehr die Vorlage
    monkeypatch.setattr(print_dialog.QInputDialog, "getText", lambda *a: ("Meine", True))
    view._store.click()
    assert view._template.currentText() == "Meine" and view._drop.isEnabled()
    monkeypatch.setattr(print_dialog.QInputDialog, "getText", lambda *a: ("A4 randlos", True))
    view._store.click()  # heißt wie eine mitgelieferte: die eigene ist gewählt
    assert view._template.currentIndex() == view._template.count() - 1 and view._drop.isEnabled()
    again = make(tmp_path / "a.png")  # gesichert bleibt sie auch in der nächsten Druckansicht
    index = again._template.findText("Meine")
    again._template.setCurrentIndex(index)
    again._template.activated.emit(index)
    assert again._gap.value() == 12 and again._mode.currentData() == printing.FIXED
    answers = [QMessageBox.StandardButton.No, QMessageBox.StandardButton.Yes]
    monkeypatch.setattr(QMessageBox, "question", lambda *a: answers.pop(0))
    again._drop.click()
    assert again._template.findText("Meine") > 0  # nicht ohne Zustimmung
    again._drop.click()
    assert again._template.findText("Meine") < 0 and again._template.currentIndex() == 0


def test_borderless_shows_what_is_lost(app, make, tmp_path):
    Image.new("RGB", (600, 400)).save(tmp_path / "a.png")
    view = make(tmp_path / "a.png")
    assert not view.setup().borderless and "gestrichelten" not in view._note.text()
    if view._borderless.isEnabled():
        view._borderless.setChecked(True)
        assert view.setup().borderless and "gestrichelten" in view._note.text()
