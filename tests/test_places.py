"""Fotos ohne GPS von Hand verorten: Katalog, Ortssuche und Export."""

import zipfile

import pytest
from PIL import Image

from dip_workbench import batch, geo, metadata
from dip_workbench.catalog import Catalog
from test_core import photo


@pytest.fixture
def library(tmp_path):
    folder = tmp_path / "Bilder"
    folder.mkdir()
    catalog = Catalog(tmp_path / "catalog.db")
    catalog.add_root(str(folder))
    paths = {name: photo(folder / f"{name}.jpg", gps=name == "kamera", taken=f"2024:05:1{n} 10:00:00")
             for n, name in enumerate(("kamera", "ohne", "zweites"))}
    for path in paths.values():
        meta = metadata.read(path)
        catalog.save_metadata(catalog.ensure(path), "2024", meta.lat, meta.lon, b"hash")
    yield catalog, paths
    catalog.close()


def test_set_and_clear_location(library):
    catalog, paths = library
    assert catalog.unlocated() == [paths["ohne"], paths["zweites"]]
    camera = catalog.location(paths["kamera"])
    assert catalog.set_location(list(paths.values()), 13.75, 100.5) == [paths["ohne"], paths["zweites"]]
    assert catalog.location(paths["kamera"]) == camera  # GPS der Kamera bleibt
    assert catalog.location(paths["ohne"]) == (13.75, 100.5) and catalog.unlocated() == []
    assert catalog.placed(list(paths.values())) == {paths["ohne"], paths["zweites"]}
    assert ("place", 13.75, 100.5) in catalog.notes([paths["ohne"]])[paths["ohne"]]
    assert {p for p, *_ in catalog.located()} == set(paths.values())
    assert catalog.set_location([paths["ohne"]], 18.8, 98.98) == [paths["ohne"]]  # ändern geht
    assert catalog.clear_location(list(paths.values())) == [paths["ohne"], paths["zweites"]]
    assert catalog.location(paths["ohne"]) is None and catalog.location(paths["kamera"]) == camera
    assert catalog.unlocated() == [paths["ohne"], paths["zweites"]]


def test_set_location_survives_reading_the_file_again(library, tmp_path):
    catalog, paths = library
    catalog.set_location([paths["ohne"]], 13.75, 100.5)
    file_id = catalog.ensure(paths["ohne"])
    catalog.save_metadata(file_id, "2024", None, None, b"hash")  # erneut eingelesen, die Datei hat kein GPS
    assert catalog.location(paths["ohne"]) == (13.75, 100.5) and catalog.placed([paths["ohne"]])
    catalog.save_metadata(file_id, "2024", 1.0, 2.0, b"hash")  # jetzt mit GPS, etwa nachträglich geschrieben
    assert catalog.location(paths["ohne"]) == (1.0, 2.0) and not catalog.placed([paths["ohne"]])


def test_deleted_copy_passes_its_location_on(library):
    catalog, paths = library
    catalog.set_location([paths["ohne"]], 13.75, 100.5)
    catalog.inherit_notes(paths["zweites"], [paths["ohne"]])
    catalog.inherit_notes(paths["kamera"], [paths["ohne"]])  # hat GPS, bleibt
    assert catalog.location(paths["zweites"]) == (13.75, 100.5) and catalog.placed([paths["zweites"]])
    assert not catalog.placed([paths["kamera"]])


def test_search_places(tmp_path):
    def row(name, alternates, lat, lon, country, admin, people):
        cells = [""] * 19
        cells[1], cells[2], cells[3], cells[4], cells[5] = name, name, alternates, lat, lon
        cells[7], cells[8], cells[10], cells[14] = "PPLA", country, admin, people
        return "\t".join(cells)
    with zipfile.ZipFile(tmp_path / "cities500.zip", "w") as z:
        z.writestr("cities500.txt", "\n".join([
            row("Munich", "München,Monaco di Baviera", "48.13743", "11.57549", "DE", "02", "1260391"),
            row("Münchenstein", "", "47.51", "7.61", "CH", "13", "12000"),
            row("Munster", "", "51.96", "7.62", "DE", "07", "300000")]))
    (tmp_path / "admin1CodesASCII.txt").write_text("DE.02\tBavaria\tBavaria\t1\n")
    found = geo.search(tmp_path / "cities500.zip", tmp_path / "admin1CodesASCII.txt", "münchen")
    assert [(f.name, f.region, f.country) for f in found] == [("Munich", "Bavaria", "Deutschland"),
                                                              ("Münchenstein", "", "Schweiz")]
    assert found[0].lat == pytest.approx(48.13743)
    assert [f.name for f in geo.search(tmp_path / "cities500.zip", tmp_path / "admin1CodesASCII.txt", "MUN")] \
        == ["Munich", "Munster"]  # nach Einwohnern; „ü“ ist nicht „u“
    assert geo.search(tmp_path / "cities500.zip", tmp_path / "admin1CodesASCII.txt", "m") == []


def test_export_writes_the_set_location(tmp_path):
    source = tmp_path / "ohne.jpg"
    Image.new("RGB", (64, 48), "red").save(source)
    for fmt in ("JPEG", "PNG", "HEIC"):
        for keep in (True, False):
            options = batch.Options(output_dir=tmp_path, format=fmt, keep_gps=keep, location=lambda p: (-33.8688, 151.2093))
            data, _ = batch.render(Image.open(source), str(source), options)
            out = tmp_path / f"aus{batch.FORMATS[fmt][1]}"
            out.write_bytes(data)
            meta = metadata.read(str(out))
            assert (meta.lat, meta.lon) == ((pytest.approx(-33.8688, abs=1e-5), pytest.approx(151.2093, abs=1e-5))
                                            if keep else (None, None))
    # GPS aus der Kamera geht vor
    camera = photo(tmp_path / "kamera.jpg")
    data, _ = batch.render(Image.open(camera), camera, batch.Options(output_dir=tmp_path, location=lambda p: (1.0, 2.0)))
    (tmp_path / "k.jpg").write_bytes(data)
    assert metadata.read(str(tmp_path / "k.jpg")).lat == pytest.approx(48.137, abs=1e-3)
