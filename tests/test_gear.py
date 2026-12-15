from pathlib import Path

import pytest
from PIL import Image

from dip_workbench import indexer, metadata
from dip_workbench.catalog import Catalog

PHONE = "iPhone 13 Pro Max"


def shot(path, make="", model="", lens=""):
    exif = Image.Exif()
    if model:
        exif[0x010F], exif[0x0110] = make, model
    if lens:
        exif[0x8769] = {0xA434: lens}
    Image.new("RGB", (60, 40), "red").save(path, exif=exif.tobytes())
    return str(path)


@pytest.mark.parametrize("make,model,name", [
    ("samsung", "Galaxy S23 Ultra", "Samsung Galaxy S23 Ultra"), ("FUJIFILM", "X-T3", "FUJIFILM X-T3"),
    ("NIKON CORPORATION", "NIKON Z 6", "NIKON Z 6"), ("Canon", "Canon EOS R5", "Canon EOS R5"),
    ("Apple", PHONE, f"Apple {PHONE}"), ("", "X100", "X100"), ("Sony", "", "")])
def test_camera_name(make, model, name):
    assert metadata.camera_name(make, model) == name


def test_gear_in_catalog(tmp_path):
    folder = tmp_path / "Bilder"
    folder.mkdir()
    same = [shot(folder / f"{i}.jpg", "Apple", PHONE, f"{PHONE} back {kind}camera 5.7mm f/1.5")
            for i, kind in enumerate(("", "triple ", "dual wide "))]
    front = shot(folder / "front.jpg", "Apple", PHONE, f"{PHONE} front camera 2.71mm f/2.2")
    fuji = shot(folder / "fuji.jpg", "FUJIFILM", "X-T3", "XF50-140mmF2.8 R LM OIS WR")
    bare = shot(folder / "bare.jpg", "samsung", "SM-F936B")
    none = shot(folder / "none.jpg")
    catalog = Catalog(tmp_path / "c.db")
    catalog.add_root(str(folder))

    def index():
        assert indexer.run(catalog, Path(tmp_path / "m"), lambda *_: None, lambda: False)
    index()
    expected = [(f"Apple {PHONE}", "2,7 mm f/2,2 (vorne)", 1),
                (f"Apple {PHONE}", "5,7 mm f/1,5 (hinten)", 3),
                ("FUJIFILM X-T3", "XF50-140mmF2.8 R LM OIS WR", 1), ("Samsung SM-F936B", "", 1), ("", "", 1)]
    assert catalog.gear() == expected
    assert sorted(catalog.taken_with(f"Apple {PHONE}")) == sorted([*same, front])
    assert sorted(catalog.taken_with(f"Apple {PHONE}", "5,7 mm f/1,5 (hinten)")) == sorted(same)
    assert catalog.taken_with("") == [none] and catalog.taken_with("Samsung SM-F936B", "") == [bare]
    # Bestehender Katalog: Kamera wird nachgetragen, Ort und Datum bleiben unberührt
    catalog._db.execute("UPDATE files SET camera=NULL,lens=NULL,country='Testland',taken='2001-01-01 00:00:00'")
    assert catalog.gear() == []
    index()
    assert catalog.gear() == expected
    assert catalog._all("SELECT DISTINCT country,taken FROM files") == [("Testland", "2001-01-01 00:00:00")]
    assert fuji in catalog.library_paths()
    catalog.close()


@pytest.mark.parametrize("film,saturation,name", [
    (0x600, 0, "Classic Chrome"), (0x000, 0, "Provia/Standard"), (0xB00, 0x8000, "Reala Ace"),
    (None, 0x500, "Acros"), (0x000, 0x501, "Acros + R Filter"), (0xFFF, 0, ""), (None, None, "")])
def test_fujifilm_film_simulation(film, saturation, name):
    assert metadata.fuji_profile(film, saturation) == name


def test_nikon_picture_control():
    def block(version: bytes, name: bytes, gap: int) -> bytes:
        return version + b"\0" * gap + name.ljust(20, b"\0") + b"STANDARD".ljust(20, b"\0") + b"\0" * 20
    assert metadata.nikon_profile(block(b"0100", b"VIVID", 0)) == "Vivid"
    assert metadata.nikon_profile(block(b"0310", b"FLAT", 4)) == "Flat"
    assert metadata.nikon_profile(block(b"0200", b"Mein Abend", 0)) == "Mein Abend"
    assert metadata.nikon_profile(b"kaputt") == ""


def test_profiles_in_catalog_and_old_catalogs(tmp_path):
    """Bildprofile lassen sich auflisten und filtern; ältere Kataloge lesen Fujifilm und Nikon neu ein."""
    paths = [shot(tmp_path / f"{n}.jpg") for n in range(3)]
    catalog = Catalog(tmp_path / "catalog.db")
    catalog.add_root(str(tmp_path))
    for path, (camera, profile) in zip(paths, [("FUJIFILM X-T3", "Acros"), ("FUJIFILM X-T3", "Acros"),
                                               ("Canon EOS R5", "")]):
        catalog.save_gear(catalog.ensure(path), camera, "", profile)
    assert catalog.profiles() == [("Acros", 2)]
    assert sorted(catalog.with_profile("Acros")) == sorted(paths[:2])
    with catalog._write() as db:  # Stand vor 0.12.0 nachbauen
        db.execute("ALTER TABLE files DROP COLUMN profile")
    catalog._db.close()
    catalog = Catalog(tmp_path / "catalog.db")
    cameras = dict(catalog._all("SELECT path, camera FROM files"))
    assert cameras[paths[0]] is None and cameras[paths[2]] == "Canon EOS R5"
    assert catalog.profiles() == []
