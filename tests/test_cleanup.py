import os
import sqlite3
import time

import numpy as np
import pytest
from PIL import Image

from dip_workbench import cleanup, indexer, volumes
from dip_workbench.catalog import Catalog


@pytest.fixture
def library(tmp_path):
    root = tmp_path / "Bilder"
    (root / "unter").mkdir(parents=True)
    for i, name in enumerate(("a.jpg", "b.jpg", "c.jpg", "unter/d.jpg")):
        Image.new("RGB", (80 + i, 60), (i * 60, 90, 90)).save(root / name)
    catalog = Catalog(tmp_path / "catalog.db")
    catalog.add_root(str(root))
    assert index(catalog, tmp_path)
    yield catalog, root
    catalog.close()


def index(catalog, tmp_path, cancelled=lambda: False):
    return indexer.run(catalog, tmp_path / "models", lambda *_: None, cancelled)


def age(catalog, days):
    catalog._db.execute("UPDATE files SET missing_since=? WHERE missing_since IS NOT NULL",
                        (time.time() - days * 86400,))


def add_face(catalog, path, person):
    catalog._db.execute("INSERT OR IGNORE INTO persons(id,name) VALUES(?,?)", (person, f"P{person}"))
    catalog._db.execute("INSERT INTO faces(file_id,x,y,w,h,score,embedding,person_id) VALUES("
                        "(SELECT id FROM files WHERE path=?),0,0,1,1,1,?,?)",
                        (path, np.eye(1, 512, person, dtype=np.float32).tobytes(), person))


def test_hidden_then_purged(library, tmp_path):
    catalog, root = library
    a, b = str(root / "a.jpg"), str(root / "b.jpg")
    album = catalog.create_album("Album")
    catalog.add_to_album(album, [a, b])
    catalog.set_rating([a], 4)
    catalog._db.execute("UPDATE files SET lat=50,lon=10 WHERE path IN (?,?)", (a, b))
    add_face(catalog, a, 1), add_face(catalog, a, 2), add_face(catalog, b, 2)
    content, stamp = (root / "a.jpg").read_bytes(), os.stat(a)
    os.remove(a)
    index(catalog, tmp_path)
    assert catalog.missing() == [a]
    assert a not in catalog.library_paths() and catalog.folders()[str(root)][str(root)] == 3
    assert [p for p, *_ in catalog.located()] == [b]
    assert catalog.albums() == [(album, "Album", 1)] and catalog.album_paths(album) == [b]
    assert [(p.id, p.count, p.face_path) for p in catalog.persons()] == [(2, 1, b)]
    assert catalog.person_paths(1) == []
    # Aus dem Papierkorb zurückgelegt: alles wieder da
    (root / "a.jpg").write_bytes(content)
    os.utime(a, ns=(stamp.st_atime_ns, stamp.st_mtime_ns))
    index(catalog, tmp_path)
    assert not catalog.missing() and catalog.info([a])[a].rating == 4 and len(catalog.persons()) == 2
    os.remove(a)
    index(catalog, tmp_path)
    age(catalog, 29)
    index(catalog, tmp_path)
    assert a in catalog.all_paths()
    age(catalog, 31)
    index(catalog, tmp_path)
    assert a not in catalog.all_paths() and len(catalog.all_paths()) == 3
    assert [p.id for p in catalog.persons()] == [2]
    assert catalog._db.execute("SELECT COUNT(*) FROM persons").fetchone()[0] == 1


def test_moved_files_keep_their_notes(library, tmp_path):
    catalog, root = library
    a, new = str(root / "a.jpg"), str(root / "unter" / "a.jpg")
    catalog.set_rating([a], 5)
    os.remove(root / "b.jpg")
    cleanup.mark(catalog)
    os.rename(a, new)
    cleanup.mark(catalog)
    age(catalog, 99)
    assert not index(catalog, tmp_path, cancelled=lambda: True)  # abgebrochen: nichts löschen
    assert len(catalog.all_paths()) == 4
    assert index(catalog, tmp_path)
    assert catalog.info([new])[new].rating == 5 and new in catalog.library_paths()
    assert len(catalog.all_paths()) == 3


def test_unreachable_folders_stay_untouched(library, tmp_path, monkeypatch):
    catalog, root = library
    os.rename(root, tmp_path / "weg")  # Ordner fehlt
    assert cleanup.mark(catalog).unreachable == [str(root)]
    root.mkdir()  # leerer Einhängepunkt
    assert cleanup.mark(catalog).unreachable == [str(root)]
    assert not catalog.missing() and len(catalog.library_paths()) == 4
    root.rmdir()
    os.rename(tmp_path / "weg", root)
    os.remove(root / "a.jpg")
    os.chmod(root, 0)  # nicht lesbar
    try:
        assert not cleanup.mark(catalog).missing
    finally:
        os.chmod(root, 0o755)
    assert cleanup.mark(catalog).missing == [str(root / "a.jpg")]
    # Schonfrist um, aber das Laufwerk fehlt gerade
    age(catalog, 99)
    monkeypatch.setattr(volumes, "locate", lambda *_: volumes.Volume("/Volumes/X", "X", "external",
                                                                     connected=False))
    assert cleanup.purge_expired(catalog) == 0 and len(catalog.all_paths()) == 4
    monkeypatch.undo()
    assert cleanup.purge_expired(catalog) == 1


def test_disconnected_drive():
    result = cleanup.check(["/Volumes/Gibt Es Nicht 42/x.jpg"], ["/Volumes/Gibt Es Nicht 42"])
    assert not result.missing and result.unreachable == ["/Volumes/Gibt Es Nicht 42"]


def test_present_files_are_never_forgotten(library, tmp_path):
    catalog, root = library
    assert catalog.forget([str(root / "a.jpg")]) == 0
    db = sqlite3.connect(tmp_path / "alt.db")  # Katalog aus der vorigen Version
    db.executescript("CREATE TABLE files(id INTEGER PRIMARY KEY, path TEXT UNIQUE NOT NULL, name TEXT NOT NULL,"
                     "size INTEGER NOT NULL, mtime_ns INTEGER NOT NULL, rating INTEGER NOT NULL DEFAULT 0,"
                     "label INTEGER NOT NULL DEFAULT 0, meta_done INTEGER NOT NULL DEFAULT 0,"
                     "faces_done INTEGER NOT NULL DEFAULT 0, taken TEXT, lat REAL, lon REAL, city TEXT,"
                     "region TEXT, country TEXT, dhash BLOB, clip BLOB, probe BLOB, digest BLOB);"
                     "INSERT INTO files(path,name,size,mtime_ns,rating) VALUES('/x/a.jpg','a.jpg',1,1,3);"
                     "PRAGMA user_version=1")
    db.close()
    old = Catalog(tmp_path / "alt.db")
    assert old.info(["/x/a.jpg"])["/x/a.jpg"].rating == 3 and not old.missing()
    old.close()
