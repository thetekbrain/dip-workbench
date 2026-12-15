"""Bildtexte (IPTC): lesen, im Katalog ändern, suchen und beim Export mitgeben."""

import io
import struct

from PIL import Image

from dip_workbench import batch, indexer, metadata, query
from dip_workbench.catalog import Catalog


def iptc_segment(records: dict[tuple[int, int], str]) -> bytes:
    """APP13-Abschnitt, wie ihn Photoshop für IPTC schreibt."""
    data = b"".join(b"\x1c" + bytes(number) + struct.pack(">H", len(value.encode())) + value.encode()
                    for number, value in records.items())
    if len(data) % 2:
        data += b"\0"
    resource = b"8BIM\x04\x04\0\0" + struct.pack(">I", len(data)) + data
    payload = b"Photoshop 3.0\0" + resource
    return b"\xff\xed" + struct.pack(">H", len(payload) + 2) + payload


def photo_with_texts(path) -> str:
    exif = Image.Exif()
    exif[0x013B], exif[0x8298] = "Aus Exif", "© Exif".encode()
    xmp = metadata.xmp_packet({"title": "Titel aus XMP", "event": "Sommerfest"})
    stream = io.BytesIO()
    Image.new("RGB", (40, 30), "green").save(stream, "JPEG", exif=exif.tobytes(), xmp=xmp)
    data = stream.getvalue()
    iptc = iptc_segment({(2, 120): "Bildunterschrift äöü", (2, 80): "Anna Muster"})
    path.write_bytes(data[:2] + iptc + data[2:])
    return str(path)


def test_read_texts(tmp_path):
    path = photo_with_texts(tmp_path / "a.jpg")
    texts = metadata.read(path).texts
    # IPTC geht vor EXIF, XMP vor IPTC
    assert texts == {"creator": "Anna Muster", "copyright": "© Exif", "description": "Bildunterschrift äöü",
                     "title": "Titel aus XMP", "event": "Sommerfest"}
    # Eine XMP-Datei daneben gilt vor allem in der Datei, auch für Videos und RAW
    (tmp_path / "a.xmp").write_bytes(metadata.xmp_packet({"copyright": "© Lightroom"}, ["Wald"]))
    meta = metadata.read(path)
    assert meta.texts["copyright"] == "© Lightroom" and "Wald" in meta.keywords
    (tmp_path / "b.mov.xmp").write_text(
        '<x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">'
        '<rdf:Description xmlns:photoshop="http://ns.adobe.com/photoshop/1.0/" photoshop:Headline="Am See"/>'
        '</rdf:RDF></x:xmpmeta>')
    (tmp_path / "b.mov").write_bytes(b"")
    assert metadata.read(tmp_path / "b.mov").texts == {"title": "Am See"}


def test_texts_in_the_catalog(tmp_path):
    path = photo_with_texts(tmp_path / "a.jpg")
    other = photo_with_texts(tmp_path / "b.jpg")
    catalog = Catalog(tmp_path / "catalog.db")
    catalog.add_root(str(tmp_path))
    try:
        indexer._index_file(catalog, path, None, None)
        indexer._index_file(catalog, other, None, None)
        assert catalog.texts([path])[path]["creator"] == "Anna Muster"
        catalog.set_text([path], "creator", "Bea Beispiel")
        catalog.set_text([path], "copyright", "")  # gelöscht, obwohl es in der Datei steht
        # Erneutes Lesen der Datei ersetzt nur, was nicht hier geändert wurde
        catalog.save_file_texts(catalog.ensure(path), {"creator": "Anna Muster", "copyright": "© Exif",
                                                        "title": "Neu"})
        texts = catalog.texts([path])[path]
        assert texts["creator"] == "Bea Beispiel" and texts["copyright"] == "" and texts["title"] == "Neu"
        assert "description" not in texts  # steht nicht mehr in der Datei
        assert catalog.text_values("creator") == ["Anna Muster", "Bea Beispiel"]

        def find(text):
            return sorted(p.rsplit("/", 1)[1] for p in catalog.find(query.parse(text)))
        assert find("fotograf:bea") == ["a.jpg"] and find("photographer:muster") == ["b.jpg"]
        assert find("titel:neu") == ["a.jpg"] and find("text:BILDUNTERSCHRIFT") == ["b.jpg"]
        assert find("ohne:copyright") == ["a.jpg"] and find("-anlass:sommer") == ["a.jpg"]
        # Löschen der Kopie: Texte wandern mit, ohne vorhandene zu ersetzen
        catalog.set_text([path], "event", "Sommerfest")
        catalog.set_text([other], "event", "Hochzeit")
        catalog.inherit_notes(path, [other])
        texts = catalog.texts([path])[path]
        assert texts["event"] == "Sommerfest" and texts["description"] == "Bildunterschrift äöü"
        # Übernommene Texte bleiben, auch wenn die Datei neu gelesen wird
        catalog.save_file_texts(catalog.ensure(path), {})
        assert catalog.texts([path])[path]["description"] == "Bildunterschrift äöü"
        # Selbst eingetragene Bildtexte zählen beim Markieren von Kopien
        assert ("text", "event", "hochzeit") in catalog.notes([other])[other]
    finally:
        catalog.close()


def test_export_writes_texts(tmp_path):
    path = photo_with_texts(tmp_path / "a.jpg")
    texts = {"title": "Neuer Titel", "creator": "Bea Beispiel", "copyright": ""}
    for name in ("JPEG", "PNG", "TIFF", "WebP"):
        options = batch.Options(tmp_path, format=name, notes=lambda _: (texts, ["Wald", "See"]))
        data, _ = batch.render(Image.open(path), path, options)
        with Image.open(io.BytesIO(data)) as im:
            im.load()
            xmp = im.info.get("xmp") or im.info.get("XML:com.adobe.xmp") or im.tag_v2.get(700) \
                if name == "TIFF" else im.info.get("xmp") or im.info.get("XML:com.adobe.xmp")
            found = metadata.xmp_texts(xmp)
            assert found["title"] == "Neuer Titel" and found["creator"] == "Bea Beispiel", name
            assert "copyright" not in found, name
            assert metadata._xmp_subjects(xmp) == ["Wald", "See"], name
            assert 0x8298 not in im.getexif(), name
        written = tmp_path / f"out.{name.lower()}"
        written.write_bytes(data)
        if name != "PNG":  # exifread liest kein EXIF aus PNG
            assert metadata.read(written).texts["creator"] == "Bea Beispiel", name
    # Ohne Metadaten gehen auch keine Bildtexte mit
    options = batch.Options(tmp_path, keep_metadata=False, notes=lambda _: (texts, ["Wald"]))
    with Image.open(io.BytesIO(batch.render(Image.open(path), path, options)[0])) as im:
        assert "xmp" not in im.info and not len(im.getexif())


def test_older_catalog_reads_texts_again(tmp_path):
    path = photo_with_texts(tmp_path / "a.jpg")
    catalog = Catalog(tmp_path / "catalog.db")
    catalog.save_gear(catalog.ensure(path), "Kamera", "")
    with catalog._write() as db:
        db.execute("DROP TABLE texts")  # so sah ein Katalog vor 0.20.0 aus
    catalog.close()
    catalog = Catalog(tmp_path / "catalog.db")
    try:
        assert catalog.index_state(catalog.ensure(path))[3] is False  # Kameradaten und Bildtexte neu lesen
        indexer._index_file(catalog, path, None, None)
        assert catalog.texts([path])[path]["creator"] == "Anna Muster"
    finally:
        catalog.close()
