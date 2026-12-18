"""Dateien organisieren: nach einem Ordnermuster verschieben, nie überschreiben, Begleitdateien ziehen mit."""

import os
from datetime import datetime
from pathlib import Path

import pytest

from dip_workbench import batch, organize
from dip_workbench.catalog import Catalog
from test_core import photo


def source(path, day=datetime(2024, 5, 3, 10, 15), **kwargs):
    return batch.Source(str(path), day, **kwargs)


def test_plan_by_date(tmp_path):
    library = tmp_path / "Bibliothek"
    sources = [source(tmp_path / "a" / "x.jpg"), source(tmp_path / "a" / "x.raf"),
               source(tmp_path / "a" / "y.mov", datetime(2025, 1, 2, 8)),
               source(tmp_path / "b" / "x.jpg", datetime(2024, 5, 3, 18))]
    moves, staying = organize.plan(sources, organize.DEFAULT, library, lambda path: False)
    targets = {Path(m.source).relative_to(tmp_path).as_posix(): Path(m.target).relative_to(library).as_posix()
               for m in moves}
    # RAW und JPG bleiben zusammen; eine zweite x.jpg am selben Tag bekommt „ (2)“
    assert targets == {"a/x.jpg": "2024/2024-05-03/x.jpg", "a/x.raf": "2024/2024-05-03/x.raf",
                       "b/x.jpg": "2024/2024-05-03/x (2).jpg", "a/y.mov": "2025/2025-01-02/y.mov"}
    assert [m.renamed for m in moves if m.source.endswith("b/x.jpg")] == [True] and staying == 0


def test_plan_marks_missing_values_and_skips_placed_files(tmp_path):
    placed = tmp_path / "2024" / "2024-05-03" / "schon.jpg"
    sources = [source(placed), source(tmp_path / "ohne.jpg", dated=False),
               source(tmp_path / "kamera.jpg", camera="X-T3")]
    moves, staying = organize.plan(sources, organize.DEFAULT, tmp_path, lambda path: False)
    assert staying == 1
    assert {os.path.basename(m.source): m.missing for m in moves} == {"ohne.jpg": ("datum",), "kamera.jpg": ()}
    moves, _ = organize.plan(sources, "{camera}/{year}", tmp_path, lambda path: False)  # englische Platzhalter
    assert {os.path.basename(m.target): Path(m.target).parent.relative_to(tmp_path).as_posix() for m in moves} == {
        "schon.jpg": "Unbekannt/2024", "ohne.jpg": "Unbekannt/2024", "kamera.jpg": "X-T3/2024"}
    assert {os.path.basename(m.source): m.missing for m in moves}["ohne.jpg"] == ("datum", "kamera")


def test_plan_rejects_bad_patterns(tmp_path):
    for pattern in ("", "/", "{jahr}/../x", "{quatsch}"):
        with pytest.raises(ValueError):
            organize.plan([source(tmp_path / "a.jpg")], pattern, tmp_path)


def test_plan_avoids_existing_files(tmp_path):
    (tmp_path / "2024" / "2024-05-03").mkdir(parents=True)
    (tmp_path / "2024" / "2024-05-03" / "a.jpg").write_bytes(b"anders")
    moves, _ = organize.plan([source(tmp_path / "neu" / "a.jpg")], organize.DEFAULT, tmp_path)
    assert os.path.basename(moves[0].target) == "a (2).jpg" and moves[0].renamed


def test_run_moves_companions_and_catalog(tmp_path):
    inbox = tmp_path / "Eingang"
    inbox.mkdir()
    image = photo(inbox / "DSC_1.jpg")
    (inbox / "DSC_1.jpg.xmp").write_text("<x/>")
    (inbox / "DSC_1.wav").write_bytes(b"Notiz")
    catalog = Catalog(tmp_path / "catalog.db")
    catalog.set_rating([image], 4)
    blocked = tmp_path / "2024" / "frei.jpg"
    blocked.parent.mkdir()
    blocked.write_bytes(b"da")
    target = tmp_path / "2024" / "2024-05-17" / "DSC_1.jpg"
    done, errors = organize.run([(image, str(target)), (str(inbox / "fehlt.jpg"), str(blocked))], catalog.moved)
    assert done == [(image, str(target))] and [os.path.basename(p) for p, _ in errors] == ["fehlt.jpg"]
    assert sorted(os.listdir(target.parent)) == ["DSC_1.jpg", "DSC_1.jpg.xmp", "DSC_1.wav"]
    assert os.listdir(inbox) == [] and blocked.read_bytes() == b"da"
    assert catalog.info([str(target)])[str(target)].rating == 4


def test_default_root():
    from dip_workbench.ui.organize_dialog import default_root
    assert default_root(["/Fotos/Reise/a.jpg"], ["/Fotos", "/Fotos/Reise", "/Andere"]) == "/Fotos/Reise"
    assert default_root(["/Lose/a.jpg"], ["/Fotos"]) == "/Lose"


def test_drop_only_into_library_folders(tmp_path):
    library, outside = tmp_path / "Bibliothek", tmp_path / "Woanders"
    (library / "Urlaub").mkdir(parents=True)
    outside.mkdir()
    files = [library / "a.jpg", library / "Urlaub" / "b.mov"]
    for path in files:
        path.write_bytes(b"x")
    paths = [str(path) for path in files] + [str(library / "fehlt.jpg")]
    roots = [str(library)]
    assert organize.inside(str(library / "Urlaub"), roots) and organize.inside(str(library), roots)
    assert not organize.inside(str(outside), roots) and not organize.inside(str(tmp_path / "Bibliothek2"), roots)
    # Was schon dort liegt oder fehlt, bleibt weg; außerhalb der Bibliothek gar nichts
    assert organize.to_drop(paths, str(library / "Urlaub"), roots) == [str(files[0])]
    assert organize.to_drop(paths + paths, str(library), roots) == [str(files[1])]
    assert organize.to_drop(paths, str(outside), roots) == []
