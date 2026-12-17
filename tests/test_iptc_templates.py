"""IPTC-Vorlagen für mehrere Dateien mit Vorschau und Schutz vor Änderungen."""

import json

import pytest

from dip_workbench import iptc_templates, metadata, xmp
from dip_workbench.catalog import Catalog


def test_apply_template_to_photo_and_video(tmp_path):
    photo, film = (str(tmp_path / name) for name in ("Foto.jpg", "Film.mov"))
    for path in (photo, film):
        with open(path, "wb") as stream:
            stream.write(b"Original")
    sidecar = tmp_path / "Film.mov.xmp"
    sidecar.write_bytes(metadata.xmp_packet({"creator": "Ada", "description": "Szene"}))
    contact = json.dumps([{"emailwork": "foto@example.com", "city": "Köln"}], ensure_ascii=False)
    template = {"creator": "Bea", "copyright": "", "creatorContactInfo": contact,
                "usageTerms": "Für Druck\nNur mit Namensnennung"}
    catalog = Catalog(tmp_path / "catalog.db")
    try:
        catalog.set_text([photo], "copyright", "© Ada")
        catalog.set_text([photo], "creator", "Ada")
        changes = iptc_templates.plan(catalog, [photo, film], template)
        assert len(changes) == 6
        assert [(c.path, c.before) for c in changes if c.field == "creator"] == [(photo, "Ada"), (film, "Ada")]
        catalog.set_text([photo], "creator", "Clara")
        with pytest.raises(ValueError):
            catalog.apply_iptc_template(changes)
        assert film not in catalog.texts([film])
        catalog.apply_iptc_template(iptc_templates.plan(catalog, [photo, film], template))
        result = catalog.texts([photo, film])
        assert result[photo]["copyright"] == "© Ada"
        for path in (photo, film):
            assert result[path]["creator"] == "Bea"
            assert json.loads(result[path]["creatorContactInfo"]) == json.loads(contact)
            assert result[path]["usageTerms"] == template["usageTerms"]
        assert not iptc_templates.plan(catalog, [photo, film], template)
        fields = tuple(field for field in template if template[field])
        xmp.prepare(catalog, film, field=fields).apply(catalog, confirmed=True)
        assert metadata.xmp_texts(sidecar.read_bytes())["description"] == "Szene"
        assert metadata.xmp_texts(sidecar.read_bytes())["creator"] == "Bea"
    finally:
        catalog.close()
