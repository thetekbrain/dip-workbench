"""Sammlungen, auch ineinander verschachtelt."""

import sqlite3

from PIL import Image

from dip_workbench import query
from dip_workbench.catalog import Catalog


def make_catalog(tmp_path):
    folder = tmp_path / "Bilder"
    folder.mkdir()
    paths = []
    for name in ("a.jpg", "b.jpg", "c.jpg"):
        Image.new("RGB", (8, 8)).save(folder / name)
        paths.append(str(folder / name))
    catalog = Catalog(tmp_path / "catalog.db")
    catalog.add_root(str(folder))
    for path in paths:
        catalog.ensure(path)
    return catalog, paths


def test_nested_collections(tmp_path):
    catalog, (a, b, c) = make_catalog(tmp_path)
    thailand = catalog.create_album("Thailand")
    bangkok = catalog.create_album("Bangkok", thailand)
    chiang_mai = catalog.create_album("Chiang Mai", thailand)
    catalog.add_to_album(thailand, [a])
    catalog.add_to_album(bangkok, [b])
    catalog.add_to_album(chiang_mai, [b, c])
    # Übergeordnete zeigt und zählt alles darin, jede Datei einmal
    assert catalog.albums() == [(thailand, "Thailand", 3), (bangkok, "Thailand › Bangkok", 1),
                                (chiang_mai, "Thailand › Chiang Mai", 2)]
    assert [(x.name, x.parent, x.depth) for x in catalog.album_tree()] == [
        ("Thailand", None, 0), ("Bangkok", thailand, 1), ("Chiang Mai", thailand, 1)]
    assert sorted(catalog.album_paths(thailand)) == [a, b, c]
    assert catalog.album_paths(bangkok) == [b]
    # Derselbe Name geht auf verschiedenen Ebenen, auf einer nur einmal
    assert catalog.create_album("Bangkok") != bangkok
    assert catalog.create_album("Bangkok", thailand) == bangkok
    assert not catalog.rename_album(chiang_mai, "Bangkok")
    assert catalog.rename_album(chiang_mai, "Chiangmai")
    # Nicht in sich selbst oder die eigenen Unterordnungen
    assert not catalog.move_album(thailand, thailand) and not catalog.move_album(thailand, bangkok)
    assert not catalog.move_album(bangkok, None)  # oben gibt es schon ein „Bangkok“
    assert catalog.move_album(chiang_mai, bangkok)
    assert [x.path for x in catalog.album_tree() if x.id == chiang_mai] == ["Thailand › Bangkok › Chiangmai"]
    # Herausnehmen gilt auch für die darin liegenden
    catalog.remove_from_album(thailand, [b])
    assert catalog.album_paths(chiang_mai) == [c] and catalog.album_paths(bangkok) == [c]
    # Löschen nimmt die darin liegenden mit, die Dateien bleiben
    catalog.delete_album(thailand)
    assert [x[1] for x in catalog.albums()] == ["Bangkok"]
    assert catalog.library_paths()


def test_search_finds_what_lies_inside(tmp_path):
    catalog, (a, b, c) = make_catalog(tmp_path)
    thailand = catalog.create_album("Thailand")
    catalog.add_to_album(catalog.create_album("Bangkok", thailand), [b])
    catalog.add_to_album(catalog.create_album("Vietnam"), [c])

    def find(text):
        return sorted(p.rsplit("/", 1)[1] for p in catalog.find(query.parse(text)))

    assert find("sammlung:thai") == ["b.jpg"]
    assert find("collection:bangkok") == ["b.jpg"]
    assert find("album:vietnam") == ["c.jpg"]  # alte Schreibweise geht weiter
    assert find("ohne:sammlung") == ["a.jpg"]


def test_older_catalog_keeps_its_albums(tmp_path):
    catalog, (a, b, _) = make_catalog(tmp_path)
    catalog.close()
    # Tabelle wie bis 0.20: Name überall eindeutig, keine Verschachtelung
    with sqlite3.connect(tmp_path / "catalog.db") as db:
        db.executescript("PRAGMA foreign_keys=OFF; DROP INDEX albums_name; DROP TABLE albums;"
                         "CREATE TABLE albums(id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL);"
                         "INSERT INTO albums VALUES(7,'Urlaub');"
                         "INSERT INTO album_files SELECT 7,id FROM files WHERE name IN ('a.jpg','b.jpg');")
    catalog = Catalog(tmp_path / "catalog.db")
    assert catalog.albums() == [(7, "Urlaub", 2)] and sorted(catalog.album_paths(7)) == [a, b]
    assert catalog.create_album("Strand", 7) != 7
    catalog.close()
