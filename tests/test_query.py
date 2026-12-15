"""Suche mit Feldern."""

from PIL import Image

from dip_workbench import query
from dip_workbench.catalog import Catalog


def test_parse_fields_and_words():
    found = query.parse('sterne:>3 Kamera:"X-T3" -schlagwort:urlaub hund am strand 12:30 iso:800 farbe:lila')
    assert [(c.field, c.value, c.negated) for c in found.conditions] == [
        ("rating", ">3", False), ("camera", "X-T3", False), ("tag", "urlaub", True), ("label", "lila", False)]
    assert found.words == "hund am strand 12:30" and found.problems == ["iso"]
    english = query.parse("stars:2..4 date:2026-04 keyword:dog type:video without:album is:blurry")
    assert [c.field for c in english.conditions] == ["rating", "date", "tag", "kind", "without", "is"]
    assert not english.words and not english.problems
    assert query.parse("person:„Anna Maria“").conditions[0].value == "Anna Maria"
    assert query.parse("sterne:9 datum:gestern typ:katze ohne:datum").problems == [
        "sterne:9", "datum:gestern", "typ:katze", "ohne:datum"]
    assert query.parse('person:"offen').conditions[0].value == "offen"


def make_library(tmp_path):
    folder = tmp_path / "Bilder"
    (folder / "Urlaub").mkdir(parents=True)
    paths = {}
    for name in ("a.jpg", "b.jpg", "Urlaub/c.jpg", "d.raf", "e.mp4"):
        path = folder / name
        if path.suffix == ".jpg":
            Image.new("RGB", (8, 8)).save(path)
        else:
            path.write_bytes(b"x")
        paths[name] = str(path)
    catalog = Catalog(tmp_path / "catalog.db")
    catalog.add_root(str(folder))
    for path in paths.values():
        catalog.ensure(path)
    with catalog._write() as db:
        db.execute("UPDATE files SET rating=5,label=1,camera='X-T3',lens='XF35mmF2',profile='Classic Chrome',"
                   "taken='2026-04-12 10:00:00',city='Hamburg',country='Deutschland' WHERE path=?", (paths["a.jpg"],))
        db.execute("UPDATE files SET rating=2,camera='iPhone 15',taken='2025-12-31 23:00:00',sharpness=0.1,"
                   "country='Österreich' "
                   "WHERE path=?", (paths["b.jpg"],))
        db.execute("UPDATE files SET rating=4,taken='2026-03-01 08:00:00' WHERE path=?", (paths["Urlaub/c.jpg"],))
    catalog.add_tags([paths["a.jpg"], paths["b.jpg"]], ["Hund"])
    catalog.add_tags([paths["b.jpg"]], ["Übersee"])
    catalog.add_to_album(catalog.create_album("Sommer 2026"), [paths["a.jpg"]])
    catalog.add_person_to(paths["a.jpg"], "Anna Muster")
    return catalog, paths


def test_find_in_the_library(tmp_path):
    catalog, paths = make_library(tmp_path)

    def find(text):
        return sorted(p.split("Bilder/")[1] for p in catalog.find(query.parse(text)))

    assert find("sterne:>3") == ["Urlaub/c.jpg", "a.jpg"]
    assert find("stars:2..4") == ["Urlaub/c.jpg", "b.jpg"]
    assert find("sterne:5 farbe:rot") == ["a.jpg"]
    assert find("kamera:x-t3 objektiv:35") == ["a.jpg"]
    assert find("profil:chrome") == ["a.jpg"]
    assert find("datum:2026") == ["Urlaub/c.jpg", "a.jpg"]
    assert find("datum:2026-4") == ["a.jpg"]
    assert find("datum:<2026") == ["b.jpg"]
    assert find("datum:2026-01..2026-03") == ["Urlaub/c.jpg"]
    assert find("schlagwort:hund") == ["a.jpg", "b.jpg"]
    assert find("schlagwort:hund -kamera:iphone") == ["a.jpg"]
    assert find("person:anna") == ["a.jpg"] and find("album:sommer") == ["a.jpg"]
    assert find("ort:hamburg") == ["a.jpg"] and find("ort:deutsch") == ["a.jpg"]
    assert find("ordner:urlaub") == ["Urlaub/c.jpg"] and find("name:c.jp") == ["Urlaub/c.jpg"]
    assert find("ordner:urlau") == [] and find("ordner:bilder") == []  # ganzer Name, nur unterhalb der Bibliothek
    assert len(find("-ordner:urlaub")) == 4
    assert find("typ:video") == ["e.mp4"] and find("typ:raw") == ["d.raf"]
    assert find("-typ:foto -typ:video") == ["d.raf"]
    assert find("ohne:album typ:foto") == ["Urlaub/c.jpg", "b.jpg"]
    assert find("ohne:schlagwort -typ:foto") == ["d.raf", "e.mp4"]
    assert find("ort:ÖSTERREICH") == ["b.jpg"] and find("schlagwort:übersee") == ["b.jpg"]
    assert find("person:ANNA") == ["a.jpg"] and find("schlagwort:HUND") == ["a.jpg", "b.jpg"]
    assert find("ist:unscharf") == ["b.jpg"] and find("ist:favorit") == ["Urlaub/c.jpg", "a.jpg"]
    catalog.close()
