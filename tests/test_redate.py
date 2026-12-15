import os
from datetime import datetime
from pathlib import Path

import av
import pytest
from PIL import Image

from dip_workbench import batch, indexer, metadata, redate
from dip_workbench.batch import Source
from test_core import catalog, photo  # noqa: F401
from test_ui import make_video


@pytest.mark.parametrize("name, expected", [
    ("IMG-20240820-WA0000.jpg", (datetime(2024, 8, 20, 12), False)),
    ("20240920_142550.mp4", (datetime(2024, 9, 20, 14, 25, 50), True)),
    ("PXL_20240820_142550123.jpg", (datetime(2024, 8, 20, 14, 25, 50), True)),
    ("WhatsApp Image 2024-08-20 at 14.30.12.jpeg", (datetime(2024, 8, 20, 14, 30, 12), True)),
    ("Bildschirmfoto 2024-08-20 um 14.30.12.png", (datetime(2024, 8, 20, 14, 30, 12), True)),
    ("Bild 2024-08-20 at 02.30.12 PM.png", (datetime(2024, 8, 20, 12), False)),
    ("2024-08-20_001.jpg", (datetime(2024, 8, 20, 12), False)),
    ("20240820_257099.jpg", (datetime(2024, 8, 20, 12), False)),
    ("DSCF20241399.jpg", None), ("20991231.jpg", None), ("1724156712345.jpg", None),
    ("IMG_0005.HEIC", None), ("20240231.jpg", None)])
def test_date_from_name(name, expected):
    assert metadata.date_from_name(name) == expected


def scan_data(data):
    return data[data.index(b"\xff\xda"):]


def test_write_jpeg_keeps_everything_else(tmp_path):
    path = tmp_path / "IMG-20240820-WA0000.jpg"
    exif = Image.Exif()
    exif[0x0131], exif[0x010F] = "Picasa", "Älter"
    exif[0x8769] = {0xA420: "abc"}
    exif[0x8825] = {1: "N", 2: (48.0, 8.0, 14.0), 3: "E", 4: (11.0, 34.0, 31.0)}
    Image.effect_noise((200, 100), 50).save(path, exif=exif, icc_profile=b"farbe", comment=b"hallo")
    before = path.read_bytes()
    inode = path.stat().st_ino
    taken, has_time = redate.missing_date(path)
    redate.write(str(path), taken)
    after = path.read_bytes()
    assert scan_data(after) == scan_data(before)
    assert path.stat().st_ino == inode and os.listdir(tmp_path) == [path.name]
    meta = metadata.read(path)
    assert meta.taken == datetime(2024, 8, 20, 12) and meta.lat == pytest.approx(48.137, abs=1e-3)
    with Image.open(path) as im:
        assert im.getexif()[0x0131] == "Picasa" and im.getexif().get_ifd(0x8769)[0xA420] == "abc"
        assert im.info["icc_profile"] == b"farbe" and im.info["comment"] == b"hallo"
    assert metadata.capture(path) == (taken, False)  # Uhrzeit bleibt als unbekannt erkennbar
    assert redate.missing_date(path) is None
    with pytest.raises(ValueError):
        redate.write(str(path), datetime(2020, 1, 1))


def test_write_jpeg_without_exif_and_failure(tmp_path, monkeypatch):
    path = tmp_path / "2024-08-20.jpg"
    Image.new("RGB", (50, 50), "red").save(path)
    before = path.read_bytes()
    with monkeypatch.context() as patch:
        patch.setattr(redate, "_check", lambda *a: (_ for _ in ()).throw(ValueError("nein")))
        with pytest.raises(ValueError):
            redate.write(str(path), datetime(2024, 8, 20, 12))
    assert path.read_bytes() == before and os.listdir(tmp_path) == [path.name]
    redate.write(str(path), datetime(2024, 8, 20, 12))
    data = path.read_bytes()
    assert data[2:4] == b"\xff\xe0" and scan_data(data) == scan_data(before)


def test_write_video(tmp_path, monkeypatch):
    path = tmp_path / "20240920_142550.mp4"
    make_video(path)
    before = path.read_bytes()
    assert metadata.read(path).taken is None
    with monkeypatch.context() as patch:
        patch.setattr(redate, "_check", lambda *a: (_ for _ in ()).throw(ValueError("nein")))
        with pytest.raises(ValueError):
            redate.write(str(path), datetime(2024, 9, 20, 14, 25, 50))
    assert path.read_bytes() == before
    redate.write(str(path), datetime(2024, 9, 20, 14, 25, 50))
    after = path.read_bytes()
    assert len(after) == len(before)
    assert 0 < sum(a != b for a, b in zip(before, after)) <= 24
    assert metadata.read(path).taken == datetime(2024, 9, 20, 14, 25, 50)
    with av.open(str(path)) as container:
        assert sum(1 for _ in container.decode(video=0)) == 30


def test_library_uses_name_and_keeps_faces(tmp_path, catalog):  # noqa: F811
    root = tmp_path / "lib"
    root.mkdir()
    path = root / "IMG-20240820-WA0000.jpg"
    Image.new("RGB", (50, 50), "red").save(path)
    catalog.add_root(str(root))
    indexer.run(catalog, tmp_path / "m", lambda *a: None, lambda: False)
    assert catalog.months() == [("2024-08", 1)]
    file_id = catalog.ensure(str(path))
    catalog.save_faces(file_id, [])
    redate.write(str(path), datetime(2024, 8, 20, 12))
    catalog.redated(str(path), "2024-08-20 12:00:00")
    assert catalog.ensure(str(path)) == file_id
    assert catalog.index_state(file_id)[:2] == (True, True)


def names(plan):
    return [(Path(a).name, Path(b).name) for a, b in plan]


def test_rename_templates():
    day, other = datetime(2024, 8, 20, 12), datetime(2024, 8, 21, 12)
    sources = [Source("/x/IMG-20240821-WA0000.jpg", other, False),
               Source("/x/IMG-20240820-WA0000.jpg", day, False),
               Source("/x/IMG-20240820-WA0001.jpg", day, False),
               Source("/x/DSCF1.RAF", datetime(2024, 8, 20, 9, 5, 1), True, "X-T5"),
               Source("/x/DSCF1.JPG", datetime(2024, 8, 20, 9, 5, 1), True, "X-T5"),
               Source("/x/DSCF2.JPG", datetime(2024, 8, 20, 9, 5, 1), True, "X-T5")]
    assert names(batch.plan_rename(sources, "{datum}_{zeit}")) == [
        ("DSCF1.RAF", "2024-08-20_09-05-01.RAF"), ("DSCF1.JPG", "2024-08-20_09-05-01.JPG"),
        ("DSCF2.JPG", "2024-08-20_09-05-01-2.JPG"),
        ("IMG-20240820-WA0000.jpg", "2024-08-20_001.jpg"),
        ("IMG-20240820-WA0001.jpg", "2024-08-20_002.jpg"),
        ("IMG-20240821-WA0000.jpg", "2024-08-21_001.jpg")]
    plan = dict(names(batch.plan_rename(sources, "{datum:kurz}_{tagnr:2}_{n}_{kamera}", 7)))
    assert plan["DSCF2.JPG"] == "20240820_02_8_X-T5.JPG"
    assert plan["IMG-20240821-WA0000.jpg"] == "20240821_01_11_Unbekannt.jpg"
    plan = names(batch.plan_rename(sources[:2], "{n}", by_date=False, taken_paths={"/x/1.jpg"}))
    assert [b for _, b in plan] == ["1-2.jpg", "2.jpg"]
    assert batch.plan_rename([Source("/x/a.jpg", day)], "a") == [("/x/a.jpg", "/x/a.jpg")]
