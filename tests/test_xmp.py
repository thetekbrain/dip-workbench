"""XMP mit anderen Programmen austauschen, ohne die Originale zu verändern."""

from pathlib import Path
from xml.etree import ElementTree

import pytest
from PIL import Image

from dip_workbench import indexer, metadata, xmp
from dip_workbench.catalog import Catalog


@pytest.fixture
def catalog(tmp_path):
    db = Catalog(tmp_path / "c.db")
    yield db
    db.close()


@pytest.mark.parametrize("filename,sidecar", [("Bild.nef", "Bild.xmp"), ("Bild.jpg", "Bild.jpg.xmp"),
                                              ("Bild.mov", "Bild.mov.xmp")])
def test_write_and_read(tmp_path, catalog, filename, sidecar):
    source = tmp_path / filename
    source.write_bytes(b"Original")
    path = str(source)
    catalog.set_text([path], "creator", "Ada; Bea")
    catalog.set_rating([path], 4)
    catalog.set_label([path], 3)
    catalog.add_tags([path], ["Bäume", "A & B"])
    xmp.prepare(catalog, path).apply(catalog)
    target = tmp_path / sidecar
    assert target.exists() and source.read_bytes() == b"Original"
    assert not xmp.prepare(catalog, path).changes
    meta = metadata.read(path)
    assert meta.label == "Green" and meta.texts["imageRating"] == "4"
    assert meta.texts["creator"] == "Ada; Bea" and sorted(meta.keywords) == ["A & B", "Bäume"]
    target.write_bytes(metadata.xmp_packet({"title": "Bucht", "imageRating": "2"}, ["Meer"], label="Rot"))
    plan = xmp.prepare(catalog, path, reading=True)
    assert set(plan.conflicts) == {"label", "imageRating"}
    with pytest.raises(ValueError):
        plan.apply(catalog)
    assert catalog.info([path])[path].rating == 4
    plan.apply(catalog, confirmed=True)
    info = catalog.info([path])[path]
    assert info.rating == 2 and info.label == 1 and set(info.tags) == {"A & B", "Bäume", "Meer"}
    assert catalog.texts([path])[path]["title"] == "Bucht"


def test_merge_foreign_xmp(tmp_path, catalog):
    source = tmp_path / "a.jpg"
    source.touch()
    target = tmp_path / "a.XMP"
    target.write_text("""<x:xmpmeta xmlns:x="adobe:ns:meta/" xmlns:abc="urn:foreign">
    <rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">
    <rdf:Description xmlns:m="http://ns.adobe.com/xap/1.0/" m:Rating="2" abc:Version="1"
     xmlns:dc="http://purl.org/dc/elements/1.1/"><abc:Edit>Blau</abc:Edit>
     <dc:title><rdf:Alt><rdf:li xml:lang="x-default">Alt</rdf:li>
     <rdf:li xml:lang="fr">Bonjour</rdf:li></rdf:Alt></dc:title>
    </rdf:Description></rdf:RDF></x:xmpmeta>""")
    path = str(source)
    catalog.set_text([path], "title", "Neu")
    catalog.set_rating([path], 5)
    plan = xmp.prepare(catalog, path)
    assert set(plan.conflicts) == {"imageRating", "title"}
    plan.apply(catalog, confirmed=True)
    root = ElementTree.parse(target)
    assert root.find(".//{urn:foreign}Edit").text == "Blau"
    assert root.find(".//*[@{urn:foreign}Version]").get("{urn:foreign}Version") == "1"
    assert "Bonjour" in target.read_text()
    assert metadata.read(source).texts == {"title": "Neu", "imageRating": "5"}
    assert not xmp.prepare(catalog, path).changes


def test_recheck_and_refuse_invalid(tmp_path, catalog):
    path = str(tmp_path / "a.jpg")
    Path(path).touch()
    target = tmp_path / "a.xmp"
    target.write_bytes(metadata.xmp_packet({"creator": "Bea"}))
    catalog.set_text([path], "title", "Neu")
    plan = xmp.prepare(catalog, path)
    target.write_bytes(metadata.xmp_packet({"creator": "Ada"}))
    with pytest.raises(ValueError):
        plan.apply(catalog)
    assert metadata.xmp_texts(target.read_bytes()) == {"creator": "Ada"}
    target.write_bytes(b"kein XML")
    with pytest.raises(ValueError):
        xmp.prepare(catalog, path)
    assert target.read_bytes() == b"kein XML"


def test_shared_and_private(tmp_path, catalog):
    raw, jpeg = tmp_path / "a.nef", tmp_path / "a.jpg"
    raw.touch()
    jpeg.touch()
    shared = tmp_path / "a.xmp"
    shared.write_bytes(metadata.xmp_packet({"title": "Gemeinsam", "creator": "Bea"}))
    catalog.set_text([str(jpeg)], "title", "JPEG")
    xmp.prepare(catalog, str(jpeg)).apply(catalog, confirmed=True)
    assert metadata.read(jpeg).texts["creator"] == "Bea"
    assert metadata.read(raw).texts["title"] == "Gemeinsam"
    assert metadata.read(jpeg).texts["title"] == "JPEG"
    assert (tmp_path / "a.jpg.xmp").exists()


def test_index_marks_once(tmp_path, catalog):
    path = str(tmp_path / "a.jpg")
    packet = metadata.xmp_packet({"imageRating": "4"}, ["Stadt"], label="Blue")
    Image.new("RGB", (40, 30)).save(path, xmp=packet)
    indexer._index_file(catalog, path, None, None)
    info = catalog.info([path])[path]
    assert (info.rating, info.label, info.tags) == (4, 4, ("Stadt",))
    catalog.set_rating([path], 0)
    catalog.set_label([path], 0)
    catalog.remove_tag([path], "Stadt")
    catalog.import_marks(catalog.ensure(path), 5, 1, ["Stadt"])
    info = catalog.info([path])[path]
    assert (info.rating, info.label, info.tags) == (0, 0, ())


def test_clear_fields_and_keep_unknown(tmp_path, catalog):
    source = tmp_path / "c.jpg"
    source.touch()
    path = str(source)
    target = tmp_path / "c.jpg.xmp"
    target.write_bytes(metadata.xmp_packet({"title": "Alt", "creator": "Bea"}, ["Urlaub"], label="Green"))
    xmp.prepare(catalog, path, reading=True).apply(catalog)
    catalog.set_text([path], "title", "")
    catalog.remove_tag([path], "Urlaub")
    catalog.set_label([path], 0)
    plan = xmp.prepare(catalog, path)
    assert set(plan.conflicts) == {"label", "title", "keywords"}
    plan.apply(catalog, confirmed=True)
    assert xmp._properties(target.read_bytes()) == {"creator": "Bea"}


def test_no_overwrite_after_preview(tmp_path, catalog):
    source = tmp_path / "a.mp4"
    source.touch()
    path = str(source)
    catalog.set_label([path], 2)
    plan = xmp.prepare(catalog, path)
    plan.target.write_bytes(b"Neu")
    with pytest.raises(FileExistsError):
        plan.apply(catalog)
    assert plan.target.read_bytes() == b"Neu"


def test_unknown_nested_properties_are_safe(tmp_path, catalog):
    source = tmp_path / "a.nef"
    source.touch()
    path = str(source)
    target = tmp_path / "a.xmp"
    data = metadata.xmp_packet({"creatorContactInfo": '[{"city":"Bonn"}]'}).replace(
        b"<Iptc4xmpCore:CiAdrCity>", b'<f:extra xmlns:f="urn:f">Wert</f:extra><Iptc4xmpCore:CiAdrCity>')
    target.write_bytes(data)
    catalog.set_text([path], "creatorContactInfo", '[{"city":"Kiel"}]')
    with pytest.raises(ValueError):
        xmp.prepare(catalog, path).apply(catalog, confirmed=True)
    assert target.read_bytes() == data
