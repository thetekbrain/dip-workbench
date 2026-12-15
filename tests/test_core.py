import io
import os
from datetime import datetime
from pathlib import Path

import numpy as np
import pypdfium2 as pdfium
import pytest
from PIL import Image
from PIL.TiffImagePlugin import IFDRational

from dip_workbench import batch, formats, indexer, metadata, ml
from dip_workbench.catalog import Catalog
from dip_workbench.ml import Face


def photo(path, color="red", size=(400, 300), orientation=1, gps=True, taken="2024:05:17 14:30:00"):
    exif = Image.Exif()
    exif[0x010F], exif[0x0110], exif[0x0112] = "FUJIFILM", "X-T5", orientation
    exif[0x8769] = {0x9003: taken, 0x829A: IFDRational(1, 250), 0x829D: IFDRational(28, 10), 0x8827: 400}
    if gps:
        exif[0x8825] = {1: "N", 2: (48.0, 8.0, 14.0), 3: "E", 4: (11.0, 34.0, 31.0)}
    im = Image.new("RGB", size, color)
    im.paste("white", (0, 0, size[0] // 2, size[1] // 2))
    im.save(path, exif=exif.tobytes())
    return str(path)


@pytest.fixture
def catalog(tmp_path):
    c = Catalog(tmp_path / "catalog.db")
    yield c
    c.close()


def test_metadata_and_gps(tmp_path):
    meta = metadata.read(photo(tmp_path / "a.jpg"))
    assert meta.taken == datetime(2024, 5, 17, 14, 30)
    assert meta.lat == pytest.approx(48.1372, abs=1e-3)
    assert meta.lon == pytest.approx(11.5753, abs=1e-3)
    assert meta.fields["Kamera"] == "FUJIFILM X-T5"
    assert meta.fields["Belichtung"] == "1/250 s"
    assert meta.fields["Blende"] == "f/2,8"


def test_formats_load(tmp_path):
    im = Image.new("RGB", (300, 200), "blue")
    for ext in ("png", "webp", "avif", "heic", "tif", "gif", "bmp"):
        path = tmp_path / f"x.{ext}"
        im.save(path)
        loaded = formats.load(path)
        assert loaded.size == (300, 200), ext
        r, g, b = loaded.convert("RGB").getpixel((150, 100))
        assert b > 240 and r < 12 and g < 12, ext
    turned = photo(tmp_path / "r.jpg", orientation=6)
    assert formats.load(turned).size == formats.pixel_size(turned) == (300, 400)


def test_sixteen_bit_and_transparency(tmp_path):
    Image.fromarray(np.full((20, 20), 32896, np.uint16)).save(tmp_path / "16.tif")
    assert formats.load(tmp_path / "16.tif").getpixel((5, 5)) == pytest.approx((128,) * 3, abs=1)
    Image.new("LA", (9, 9), (100, 40)).save(tmp_path / "la.png")
    assert formats.load(tmp_path / "la.png").getpixel((1, 1)) == (100, 100, 100, 40)


def test_multipage(tmp_path):
    pages = [Image.new("RGB", (100, 80), c) for c in ("red", "lime")]
    pages[0].save(tmp_path / "scan.tif", save_all=True, append_images=pages[1:])
    doc = pdfium.PdfDocument.new()
    doc.new_page(200, 100), doc.new_page(200, 100)
    doc.save(str(tmp_path / "d.pdf"))
    assert formats.page_count(tmp_path / "scan.tif") == formats.page_count(tmp_path / "d.pdf") == 2
    assert formats.load(tmp_path / "scan.tif", page=1).getpixel((5, 5)) == (0, 255, 0)
    assert max(formats.load(tmp_path / "d.pdf", 320).size) == 320
    options = batch.Options(tmp_path / "out", all_pages=True)
    written, errors = batch.convert([str(tmp_path / "scan.tif")], options)
    assert not errors and [p.name for p in written] == ["scan_S001.jpg", "scan_S002.jpg"]


@pytest.mark.parametrize("name", batch.FORMATS)
def test_convert(tmp_path, name):
    source = photo(tmp_path / "a.jpg", orientation=6)
    before = Path(source).read_bytes()
    options = batch.Options(tmp_path / "out", format=name, max_edge=200, pattern="{datum}_{n:3}",
                            watermark="© Test")
    (first,), errors = batch.convert([source], options)
    assert not errors
    (second,), _ = batch.convert([source], options)
    assert first.stem == "2024-05-17_001" and second.stem == "2024-05-17_001 (2)"
    if name == "PDF":
        return  # enthält keine EXIF-Angaben
    assert formats.load(first).size == (150, 200)
    meta = metadata.read(first)
    assert meta.taken == datetime(2024, 5, 17, 14, 30)
    assert meta.lat == pytest.approx(48.1372, abs=1e-3)
    assert Path(source).read_bytes() == before


def test_convert_strips_gps_and_metadata(tmp_path):
    source = photo(tmp_path / "a.jpg")
    (out,), _ = batch.convert([source], batch.Options(tmp_path / "o", keep_gps=False))
    assert metadata.read(out).lat is None and metadata.read(out).taken
    (out,), _ = batch.convert([source], batch.Options(tmp_path / "p", keep_metadata=False))
    assert metadata.read(out).taken is None


def noise(path, size=(900, 600)):
    Image.effect_noise(size, 80).convert("RGB").save(path, quality=95)
    return str(path)


def test_export_sizes():
    def size(source=(4000, 3000), **values):
        return batch.target_size(source, batch.Options(Path("."), **values))
    assert size() == (4000, 3000)
    assert size(max_edge=2000) == (2000, 1500) and size((3000, 4000), max_edge=2000) == (1500, 2000)
    assert size(max_box=(1000, 1000)) == (1000, 750) and size(max_box=(8000, 300)) == (400, 300)
    assert size(percent=25) == (1000, 750) and size(megapixels=3) == (2000, 1500)
    # nie vergrößern
    assert size((400, 300), max_edge=2000) == size((400, 300), megapixels=12) == \
        size((400, 300), max_box=(800, 800)) == (400, 300)


def test_export_crop(tmp_path):
    source = photo(tmp_path / "a.jpg", orientation=6)  # aufrecht 300 x 400
    (out,), errors = batch.convert([source], batch.Options(tmp_path / "o", format="PNG", crop=(0, 0.5, 1, 0.5)))
    assert not errors and formats.load(out).size == (300, 200)
    whole = formats.load(source)
    assert formats.load(out).convert("RGB").getpixel((20, 20)) == whole.convert("RGB").getpixel((20, 220))
    assert batch.crop_box((100, 50), (0.999, 0.999, 0.001, 0.001)) == (99, 49, 100, 50)
    assert batch.crop_box((100, 50), (-1, 0, 5, 1)) == (0, 0, 100, 50)


@pytest.mark.parametrize("name", [f for f in batch.FORMATS if f not in batch.LOSSLESS])
def test_export_to_a_file_size(tmp_path, name):
    source = noise(tmp_path / "a.jpg")
    free, limited = (batch.Options(tmp_path / "o", format=name, quality=95, max_bytes=m) for m in (None, 60_000))
    big, small = (batch.convert([source], o)[0][0] for o in (free, limited))
    assert big.stat().st_size > 60_000 >= small.stat().st_size > 30_000
    roomy = batch.Options(tmp_path / "o", format=name, quality=95, max_bytes=50_000_000)
    assert len(batch.render(formats.load(source), source, roomy)[0]) == pytest.approx(big.stat().st_size, rel=0.01)
    _, errors = batch.convert([source], batch.Options(tmp_path / "o", format=name, max_bytes=100))
    assert len(errors) == 1


def test_export_pdf(tmp_path):
    source = photo(tmp_path / "a.jpg")
    (out,), errors = batch.convert([source], batch.Options(tmp_path / "o", format="PDF"))
    assert not errors and formats.page_count(out) == 1
    width, height = formats.load(out).size
    assert width / height == pytest.approx(4 / 3, abs=0.01)


def test_export_originals_and_videos(tmp_path):
    raw = tmp_path / "a.RAF"
    raw.write_bytes(b"keine echten Rohdaten")
    video = tmp_path / "b.mp4"
    video.write_bytes(b"kein echtes Video")
    os.utime(video, (1_700_000_000, 1_700_000_000))
    (a, b), errors = batch.convert([str(raw), str(video)], batch.Options(
        tmp_path / "o", format=batch.ORIGINAL, pattern="{n:2}_{name}"))
    assert not errors and [a.name, b.name] == ["01_a.RAF", "02_b.mp4"]
    assert a.read_bytes() == raw.read_bytes() and b.stat().st_mtime == 1_700_000_000
    # Videos kommen auch beim Umwandeln unverändert mit
    (image, copy), errors = batch.convert([photo(tmp_path / "c.jpg"), str(video)],
                                          batch.Options(tmp_path / "p", format="PNG"))
    assert not errors and image.suffix == ".png" and copy.read_bytes() == video.read_bytes()


def test_export_albums(tmp_path, catalog):
    one, two = photo(tmp_path / "1.jpg"), photo(tmp_path / "2.jpg")
    groups = [("Urlaub: See/Berg", [one, two]), ("urlaub_ see_berg", [two]), ("Leer", []), ("..", [one])]
    seen = []
    written, errors = batch.export(groups, batch.Options(tmp_path / "o", pattern="{n}"),
                                   lambda *a: seen.append(a[:2]))
    assert not errors and seen == [(1, 4), (2, 4), (3, 4), (4, 4)]
    assert [str(p.relative_to(tmp_path / "o")) for p in written] == [
        "Urlaub_ See_Berg/1.jpg", "Urlaub_ See_Berg/2.jpg", "urlaub_ see_berg (2)/1.jpg", "_/1.jpg"]
    assert not (tmp_path / "o" / "Leer").exists()
    album = catalog.create_album("A")
    catalog.add_to_album(album, [one, two])
    with catalog._write() as db:
        db.execute("UPDATE files SET missing_since=1 WHERE path=?", (two,))
    assert catalog.album_paths(album) == [one]  # Gelöschtes geht nicht mit


def test_export_cancel_and_failure_leave_nothing_behind(tmp_path):
    sources = [photo(tmp_path / f"{i}.jpg") for i in range(3)]
    count = iter([False, True])
    written, errors = batch.convert(sources, batch.Options(tmp_path / "o"), cancelled=lambda: next(count))
    assert len(written) == 1 and not errors
    _, errors = batch.convert([str(tmp_path / "weg.jpg")], batch.Options(tmp_path / "p", format=batch.ORIGINAL))
    assert len(errors) == 1 and not list((tmp_path / "p").glob(".*"))


def test_rename_swap_keeps_catalog(tmp_path, catalog):
    a, b = photo(tmp_path / "1.jpg"), photo(tmp_path / "2.jpg", "blue")
    catalog.set_rating([a], 5)
    batch.rename([(a, b), (b, a)], catalog.moved)
    assert catalog.info([a, b])[b].rating == 5
    assert a not in catalog.info([a, b]) or catalog.info([a])[a].rating == 0
    sources = [batch.read_source(p) for p in (a, b)]
    assert [Path(n).name for _, n in batch.plan_rename(sources, "gleich")] == ["gleich.jpg", "gleich-2.jpg"]
    with pytest.raises(ValueError):
        batch.plan_rename(sources, "{quatsch}")


def test_catalog_follows_external_move(tmp_path, catalog):
    old = photo(tmp_path / "a.jpg")
    catalog.add_tags([old], ["Urlaub"])
    (tmp_path / "neu").mkdir()
    new = str(tmp_path / "neu" / "a.jpg")
    os.rename(old, new)
    catalog.ensure(new)
    assert catalog.info([new])[new].tags == ("Urlaub",)


def test_index_without_models(tmp_path, catalog):
    library = tmp_path / "100%_lib"
    library.mkdir()
    photo(library / "a.jpg"), photo(library / "b.jpg", taken="2023:12:24 18:00:00")
    (library / "kaputt.jpg").write_bytes(b"nein")
    catalog.add_root(str(library))
    indexer.run(catalog, tmp_path / "models", lambda *a: None, lambda: False)
    assert ("2024-05", 1) in catalog.months()
    assert len(catalog.in_period("2023")) == 1
    assert len(catalog.on_this_day("05-17", "2026")) == 1
    assert len(catalog.located()) == 2
    rows = catalog.hashes()
    assert ml.group_duplicates([h for _, h in rows]) == [[0, 1]]


def test_index_counts_only_pending_files(tmp_path, catalog):
    """Erst prüfen, dann nur zählen, was Arbeit braucht. Ein zweiter Lauf hat nichts mehr zu zählen."""
    library = tmp_path / "lib"
    library.mkdir()
    for name in "abc":
        photo(library / f"{name}.jpg")
    catalog.add_root(str(library))
    calls = []
    indexer.run(catalog, tmp_path / "models", lambda *a: calls.append(a[:2]), lambda: False)
    assert calls[0] == (0, 0) and calls[1:] == [(1, 3), (2, 3), (3, 3)]
    calls.clear()
    photo(library / "d.jpg")  # nur die neue Datei braucht Arbeit
    indexer.run(catalog, tmp_path / "models", lambda *a: calls.append(a[:2]), lambda: False)
    assert calls == [(0, 0), (1, 1)]
    calls.clear()
    indexer.run(catalog, tmp_path / "models", lambda *a: calls.append(a[:2]), lambda: False)
    assert calls == [(0, 0)] and catalog.count_files() == 4


def test_persons(tmp_path, catalog):
    rng = np.random.default_rng(1)
    centers = ml.normalize(rng.normal(size=(2, 512)))
    paths = []
    for i in range(8):
        paths.append(photo(tmp_path / f"{i}.jpg"))
        vector = ml.normalize(centers[i % 2] + rng.normal(scale=0.01, size=512))
        catalog.save_faces(catalog.ensure(paths[-1]), [Face((.1, .1, .2, .2), .9, vector)])
    assert catalog.assign_persons() == 8
    first, second = catalog.persons()
    assert first.count == second.count == 4
    catalog.reject_faces(first.id, catalog.person_paths(first.id)[:1])
    assert catalog.assign_persons() == 0
    catalog.rename_person(first.id, "Anna")
    catalog.rename_person(second.id, "Anna")
    (anna,) = catalog.persons()
    assert anna.name == "Anna" and anna.count == 7


def test_similarity_transform():
    points = np.array([[0, 0], [10, 0], [5, 8], [1, 9], [9, 9]], float)
    angle = 0.4
    turn = 2.5 * np.array([[np.cos(angle), -np.sin(angle)], [np.sin(angle), np.cos(angle)]])
    target = points @ turn.T + [3, 4]
    matrix = ml.similarity_transform(points, target)
    assert np.allclose(points @ matrix[:2, :2].T + matrix[:2, 2], target)


def test_places(tmp_path, catalog):
    import zipfile
    def row(name, lat, lon, code, country, admin):
        cells = [""] * 19
        cells[1], cells[4], cells[5], cells[7], cells[8], cells[10] = name, lat, lon, code, country, admin
        return "\t".join(cells)
    with zipfile.ZipFile(tmp_path / "cities500.zip", "w") as z:
        z.writestr("cities500.txt", "\n".join([
            row("Munich", "48.13743", "11.57549", "PPLA", "DE", "02"),
            row("Altstadt", "48.1372", "11.5753", "PPLX", "DE", "02"),
            row("Salzburg", "47.79941", "13.04399", "PPLA", "AT", "05")]))
    (tmp_path / "admin1CodesASCII.txt").write_text("DE.02\tBavaria\tBavaria\t1\nAT.05\tSalzburg\tS\t2\n")
    path = photo(tmp_path / "a.jpg")
    file_id = catalog.ensure(path)
    catalog.save_metadata(file_id, "2024-05-17 14:30:00", 48.1372, 11.5753, None)
    ocean = catalog.ensure(photo(tmp_path / "b.jpg"))
    catalog.save_metadata(ocean, "2024-05-17 14:30:00", 0.5, -30.0, None)
    indexer.assign_places(catalog, tmp_path, lambda: False)
    assert catalog.info([path])[path].place == "Munich, Bavaria, Deutschland"
    assert catalog.without_place() == []


def test_raw_pairs_are_not_duplicates():
    paths = ["/a/1.raf", "/a/1.JPG", "/a/2.raf", "/b/1.raf"]
    assert ml.without_raw_pairs(paths) == ["/a/1.JPG", "/a/2.raf", "/b/1.raf"]


def test_library_folders(tmp_path, catalog):
    root, other = tmp_path / "Garten_1", tmp_path / "GartenX1"
    for folder in (root / "2024" / "Mai", root / "2024 b", other):
        folder.mkdir(parents=True)
    for path in (root / "a.jpg", root / "2024" / "Mai" / "b.jpg", root / "2024 b" / "c.jpg", other / "d.jpg"):
        path.write_bytes(b"x")
        catalog.ensure(str(path))
    catalog.add_root(str(root))
    assert catalog.folders() == {str(root): {
        str(root): 3, str(root / "2024"): 1, str(root / "2024" / "Mai"): 1, str(root / "2024 b"): 1}}
    assert catalog.in_folder(str(root / "2024")) == [str(root / "2024" / "Mai" / "b.jpg")]
    assert len(catalog.in_folder(str(root))) == 3


def test_loose_faces_and_manual_persons(tmp_path, catalog):
    rng = np.random.default_rng(2)
    centers = ml.normalize(rng.normal(size=(3, 512)))

    def vector(i):
        return ml.normalize(centers[i] + rng.normal(scale=0.01, size=512))
    paths = [photo(tmp_path / f"{i}.jpg") for i in range(4)]
    for path, who in zip(paths, ((0, 1), (0,), (2,), ())):
        catalog.save_faces(catalog.ensure(path), [Face((.1 + .3 * i, .1, .2, .2), .9, vector(i)) for i in who])
    assert catalog.assign_persons() == 0 and catalog.persons() == [] and catalog.loose_count() == 4
    assert [p.count for p in catalog.loose_faces()] == [2, 1, 1]
    first, second = catalog.loose_faces_in(paths[0])
    assert first.face_box[0] < second.face_box[0]
    number = catalog.create_person(first.faces)
    catalog.rename_person(number, "Opa")
    assert catalog.assign_persons() == 1  # das zweite ähnliche Gesicht kommt dazu
    assert sorted(catalog.person_paths(number)) == paths[:2] and catalog.create_person(first.faces) == 0
    # Von Hand, ohne erkanntes Gesicht
    assert catalog.add_person_to(paths[3], " Opa ") == number == catalog.add_person_to(paths[3], "Opa")
    assert catalog.persons()[0].count == 3 and catalog.persons()[0].face_path in paths[:2]
    catalog.save_faces(catalog.ensure(paths[3]), [])  # neu analysiert: Eintrag bleibt
    assert catalog.persons_in(paths[3]) == [(number, "Opa")]
    other = catalog.add_person_to(paths[3], "Oma")
    assert catalog.assign_persons() == 0 and catalog.loose_count() == 2
    catalog.reject_faces(other, [paths[3]])
    assert [p.name for p in catalog.persons()] == ["Opa"] and catalog.loose_count() == 2
    catalog.reject_faces(number, [paths[0]])  # gelöste Gesichter bleiben benennbar
    assert len(catalog.loose_faces_in(paths[0])) == 2


def test_changed_file_keeps_its_persons(tmp_path, catalog):
    centers = ml.normalize(np.random.default_rng(5).normal(size=(3, 512)))
    path = photo(tmp_path / "a.jpg")
    file_id = catalog.ensure(path)

    def analyze(*who):
        catalog.save_faces(file_id, [Face((.1 * i, .1, .2, .2), .9, centers[i]) for i in who])
    analyze(0, 1, 2)
    first, second, _ = catalog.loose_faces_in(path)
    opa = catalog.create_person(first.faces)
    catalog.rename_person(opa, "Opa")
    wrong = catalog.create_person(second.faces)
    catalog.reject_faces(wrong, [path])
    analyze(2, 1, 0)  # außerhalb bearbeitet und neu analysiert
    assert catalog.persons_in(path) == [(opa, "Opa")] and len(catalog.loose_faces_in(path)) == 2
    assert catalog._all("SELECT COUNT(*) FROM faces WHERE rejected=1") == [(1,)]
    analyze(1)  # Opa ist nicht mehr auf dem Bild
    assert catalog.persons_in(path) == []
    analyze()
    assert catalog.loose_count() == 0


def test_name_of_hidden_person_shows_them_again(tmp_path, catalog):
    paths = [photo(tmp_path / f"{i}.jpg") for i in range(3)]
    opa = catalog.add_person_to(paths[0], "Opa")
    catalog.hide_person(opa)
    assert catalog.add_person_to(paths[1], "Opa") == opa and [p.count for p in catalog.persons()] == [2]
    catalog.hide_person(opa)
    catalog.rename_person(catalog.add_person_to(paths[2], "X"), "Opa")
    assert [(p.name, p.count) for p in catalog.persons()] == [("Opa", 3)]


@pytest.mark.parametrize("size, number, wanted", [
    ((3000, 2000), 0, (1080, 720)), ((2000, 3000), 0, (1080, 1440)), ((4000, 1000), 0, (1080, 565)),
    ((3000, 2000), 1, (1080, 1440)), ((2000, 3001), 2, (1080, 1350)), ((3000, 2000), 3, (1080, 1080)),
    ((3000, 2000), 4, (1080, 1920)), ((6000, 4000), 5, (2048, 1365)), ((3000, 2000), 9, (851, 315)),
    ((600, 400), 1, (300, 400))])
def test_export_templates(size, number, wanted):
    """Genau die Maße der Vorlage, nie vergrößert und ohne Angaben zur Aufnahme."""
    template = batch.TEMPLATES[number]
    options = batch.Options(Path(), max_box=template.box, ratio=template.ratio, max_bytes=template.max_bytes,
                            keep_metadata=False, keep_gps=False)
    data, result = batch.render(Image.effect_noise(size, 60).convert("RGB"), "x.jpg", options)
    assert result == pytest.approx(wanted, abs=1) and (number in (0, 5) or size == (600, 400) or result == wanted)
    if template.max_bytes:
        assert len(data) <= template.max_bytes


def test_template_crop_on_pages_of_other_shape():
    """Der gewählte Ausschnitt gilt, wo er passt; eine Seite in anderer Form wird aus der Mitte geschnitten."""
    options = batch.Options(Path(), format="PNG", crop=(0, 0, 2 / 3, 1), ratio=(1, 1))
    wide, tall = Image.new("RGB", (301, 200), "red"), Image.new("RGB", (200, 300))
    wide.paste("blue", (200, 0, 301, 200))
    im = Image.open(io.BytesIO(batch.render(wide, "x.jpg", options)[0]))
    assert im.getpixel((195, 5)) == (255, 0, 0)  # nicht aus der Mitte
    assert batch.render(tall, "x.jpg", options)[1] == (200, 200)


def test_sharpening_after_resize():
    """Nachschärfen hebt Kanten an, nachdem verkleinert wurde, und lässt Transparenz in Ruhe."""
    im = Image.new("RGB", (400, 400), (90, 90, 90))
    im.paste((170, 170, 170), (200, 0, 400, 400))  # harte Kante in der Mitte
    soft = batch.Options(Path(), format="PNG", max_edge=100)
    sharp = batch.Options(Path(), format="PNG", max_edge=100, sharpen="strong")
    plain = Image.open(io.BytesIO(batch.render(im, "x.jpg", soft)[0]))
    edged = Image.open(io.BytesIO(batch.render(im, "x.jpg", sharp)[0]))
    assert edged.size == plain.size == (100, 100)
    assert edged.getpixel((51, 50))[0] > plain.getpixel((51, 50))[0]  # helle Seite der Kante heller
    assert edged.getpixel((48, 50))[0] < plain.getpixel((48, 50))[0]  # dunkle Seite dunkler
    assert edged.getpixel((10, 50)) == plain.getpixel((10, 50))  # flache Fläche bleibt
    clear = Image.new("RGBA", (40, 40), (200, 0, 0, 0))
    assert batch.sharpen(clear, *batch.SHARPEN["normal"]).getchannel("A").getextrema() == (0, 0)


class _FourTimes:
    """Ersatz für Real-ESRGAN: vergrößert jedes Pixel genau vierfach."""
    calls = 0

    def get_inputs(self):
        return [type("Input", (), {"name": "input"})()]

    def run(self, _, feeds):
        _FourTimes.calls += 1
        return [feeds["input"].repeat(4, axis=2).repeat(4, axis=3)]


def test_upscale_in_tiles_without_seams(tmp_path, monkeypatch):
    monkeypatch.setattr(ml, "_upscale_session", lambda path: _FourTimes())
    model = tmp_path / "upscale_x4.onnx"
    rng = np.random.default_rng(3)
    im = Image.fromarray(rng.integers(0, 256, (250, 410, 3), dtype=np.uint8))  # mehrere Kacheln mit Rest
    big = ml.upscale(im, 4, model)
    assert big.size == (1640, 1000) and _FourTimes.calls == 6
    assert np.array_equal(np.asarray(big), np.asarray(im.resize((1640, 1000), Image.Resampling.NEAREST)))
    clear = Image.new("RGBA", (40, 30), (10, 20, 30, 0))
    half = ml.upscale(clear, 2, model)
    assert half.size == (80, 60) and half.mode == "RGBA" and half.getchannel("A").getextrema() == (0, 0)
    huge = Image.new("RGB", (8000, 7000))
    assert ml.upscale(huge, 4, model) is huge  # schon über dem Limit: unverändert


def test_export_upscales_before_resize(tmp_path, monkeypatch):
    monkeypatch.setattr(ml, "_upscale_session", lambda path: _FourTimes())
    im = Image.new("RGB", (200, 100), "red")
    options = batch.Options(tmp_path, format="PNG", upscale=4, upscale_model=tmp_path / "m.onnx", max_edge=600)
    _FourTimes.calls = 0
    assert batch.render(im, "x.jpg", options)[1] == (600, 300) and _FourTimes.calls
    _FourTimes.calls = 0
    assert batch.render(im, "x.jpg", options, preview=True)[1] == (600, 300) and not _FourTimes.calls
    assert batch.render(im, "x.jpg", batch.Options(tmp_path, format="PNG", upscale=4))[1] == (200, 100)
