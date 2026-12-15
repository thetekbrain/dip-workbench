import os
import sqlite3
from datetime import datetime

import pytest

from dip_workbench import duplicates, ml
from dip_workbench.catalog import Catalog
from dip_workbench.duplicates import find_identical, removable
from test_core import catalog  # noqa: F401

SIZE = 300_000


@pytest.fixture
def library(tmp_path, catalog):  # noqa: F811
    root = tmp_path / "lib"
    root.mkdir()
    catalog.add_root(str(root))

    def add(name, data):
        path = root / name
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(data)
        catalog.ensure(str(path))
        return str(path)
    return root, add


def find(catalog, cancelled=lambda: False):  # noqa: F811
    return find_identical(catalog, lambda *a: None, cancelled)


def test_identical_across_types(catalog, library):  # noqa: F811
    root, add = library
    data = bytearray(os.urandom(SIZE))
    raw = add("a.raf", data)
    add("a.jpg", b"daneben")
    copy = add("sub/a Kopie.raf", data)
    data[100_000] ^= 1  # außerhalb der Stichprobe
    add("fast.raf", data)
    add("anders.raf", os.urandom(SIZE))
    add("leer1.mp4", b""), add("leer2.mp4", b"")
    assert find(catalog).groups == [[raw, copy]]


def test_links_are_not_copies(catalog, library):  # noqa: F811
    root, add = library
    original = add("a.jpg", b"x" * 1000)
    os.symlink(original, root / "link.jpg")
    os.link(original, root / "hart.jpg")
    catalog.ensure(str(root / "link.jpg")), catalog.ensure(str(root / "hart.jpg"))
    assert find(catalog).groups == []


def test_results_are_cached_and_invalidated(catalog, library, monkeypatch):  # noqa: F811
    root, add = library
    a, b = add("a.jpg", b"x" * 1000), add("b.jpg", b"x" * 1000)
    assert find(catalog).groups == [[a, b]]
    with monkeypatch.context() as patch:
        patch.setattr(duplicates, "open", lambda *a, **k: pytest.fail("erneut gelesen"), raising=False)
        assert find(catalog).groups == [[a, b]]
    (root / "b.jpg").write_bytes(b"y" * 1000)
    os.utime(b, ns=(1, 1))
    assert find(catalog).groups == []  # geändert, aber noch nicht neu erfasst
    catalog.ensure(b)
    assert find(catalog).groups == []
    os.remove(b)
    assert find(catalog).groups == []


def test_cancel_and_unreadable(catalog, library):  # noqa: F811
    _, add = library
    a, b, c = (add(n, b"x" * 1000) for n in ("a.jpg", "b.jpg", "c.jpg"))
    assert find(catalog, lambda: True) is None
    os.chmod(c, 0)
    result = find(catalog)
    assert (result.groups, result.unreadable) == ([[a, b]], 1)


def test_copies_with_own_notes_are_kept(catalog, library):  # noqa: F811
    _, add = library
    short, long, plain = (add(n, b"x" * 1000) for n in ("a.jpg", "a (1).jpg", "a (22).jpg"))
    catalog.add_tags([long], ["Urlaub", "Meer"])
    catalog.add_tags([short], ["urlaub"])
    groups = find(catalog).groups
    assert groups == [[long, short, plain]]  # meiste Angaben zuerst
    assert removable(catalog, groups) == ([short, plain], 0)
    catalog.add_to_album(catalog.create_album("Best"), [short])
    assert removable(catalog, [[long, short, plain]]) == ([plain], 1)


def test_old_catalog_is_extended(tmp_path):
    path = tmp_path / "alt.db"
    Catalog(path).close()
    db = sqlite3.connect(path)
    db.execute("ALTER TABLE files DROP COLUMN probe")
    db.execute("ALTER TABLE files DROP COLUMN digest")
    db.execute("INSERT INTO files(path,name,size,mtime_ns,rating) VALUES('/x/a.jpg','a.jpg',1,1,5)")
    db.commit(), db.close()
    c = Catalog(path)
    assert c.info(["/x/a.jpg"])["/x/a.jpg"].rating == 5
    c.add_root("/x")
    assert c.fingerprints() == [(1, "/x/a.jpg", 1, 1, None, None)]
    c.close()


def details(path, **changes):
    values = dict(size=5_000_000, width=3000, height=4000, taken=datetime(2024, 8, 5, 12, 32),
                  has_time=True, source="file", camera="S23") | changes
    return duplicates.Details(path, **values)


def test_recommendation():
    original = details("/a/20240805_123256.jpg")
    copy = details("/a/IMG-20240805-WA0003.jpg", size=600_000, width=1500, height=2000,
                   taken=datetime(2024, 8, 5, 12), has_time=False, source="name", camera="")
    advice = duplicates.recommend([copy, original])
    assert advice.best == 1 and not advice.doubts
    assert advice.reasons == ["höhere Auflösung", "genaueres Aufnahmedatum", "Kameradaten", "größere Datei"]
    bigger = details("/a/export.png", width=6000, height=8000, source="mtime", camera="")
    advice = duplicates.recommend([original, bigger])
    assert advice.best == 1 and len(advice.doubts) == 2
    cropped = details("/a/c.jpg", width=2990, height=4000, source="name")  # Pixel nur knapp weniger
    assert duplicates.recommend([details("/a/d.jpg", source="name", has_time=False), cropped]).best == 1
    raw = details("/b/x.raf", width=2000, height=2000)
    assert duplicates.recommend([original, raw]).best == 1
    same = duplicates.recommend([original, details("/z/b.jpg")])
    assert (same.best, same.reasons, same.doubts) == (0, [], [])


def test_inherit_notes_and_kept_pairs(catalog, library):  # noqa: F811
    _, add = library
    a, b, c = add("a.jpg", b"1"), add("b.jpg", b"2"), add("c.jpg", b"3")
    catalog.set_rating([a], 2), catalog.set_rating([b], 5), catalog.set_label([b], 3)
    catalog.add_tags([b], ["Garten"])
    album = catalog.create_album("Best")
    catalog.add_to_album(album, [b])
    catalog.inherit_notes(a, [b, c])
    info = catalog.info([a])[a]
    assert (info.rating, info.label, info.tags) == (2, 3, ("Garten",))
    assert a in catalog.album_paths(album)
    catalog.keep_all([b, a])
    kept = catalog.kept_pairs()
    assert kept == {frozenset((a, b))}
    paths = [a, b, c]
    apart = lambda i, j: frozenset((paths[i], paths[j])) in kept  # noqa: E731
    assert ml.group_duplicates([bytes(32)] * 2, apart=apart) == []
    assert ml.group_duplicates([bytes(32)] * 3, apart=apart) == [[0, 1, 2]]
    catalog.forget_kept_pairs()
    assert catalog.kept_pairs() == set()
