"""Katalog sichern, zurückspielen und dabei Ordner umstellen."""

import json
import os
import sqlite3
import threading
import zipfile
from pathlib import Path

import numpy as np
import pytest

from dip_workbench import backup, indexer
from dip_workbench.catalog import Catalog
from dip_workbench.ml import Face
from test_core import photo


def face(seed):
    vector = np.random.default_rng(seed).normal(size=512)
    return Face((0.1, 0.1, 0.3, 0.3), 0.9, (vector / np.linalg.norm(vector)).astype(np.float32))


def fill(path, folder):
    """Katalog mit allem, was verloren gehen könnte."""
    folder.mkdir(parents=True)
    files = [photo(folder / f"{n}.jpg", color) for n, color in enumerate(("red", "green", "blue"))]
    c = Catalog(path)
    c.add_root(str(folder))
    for file in files:
        file_id = c.ensure(file)
        c.save_metadata(file_id, "2024-05-17 14:30:00", None, None, b"12345678")
        c.save_gear(file_id, "X-T5", "")
        c.save_faces(file_id, [face(1)])
        c.save_clip(file_id, np.ones(512))
        c.save_sharpness(file_id, 0.7)
    c.assign_persons()
    c.rename_person(c.persons()[0].id, "Testperson")
    c.set_rating(files[:1], 5)
    c.set_label(files[1:2], 3)
    c.add_tags(files[:2], ["Urlaub"])
    c.add_to_album(c.create_album("Bestes"), files[1:])
    c.keep_all(files[:2])
    return c, files


def content(path):
    with sqlite3.connect(path) as db:
        return {t: sorted(map(repr, db.execute(f"SELECT * FROM {t}"))) for t in backup._TABLES}


@pytest.fixture
def saved(tmp_path):
    (tmp_path / "alt").mkdir(), (tmp_path / "neu").mkdir(), (tmp_path / "arbeit").mkdir()
    c, files = fill(tmp_path / "alt/catalog.db", tmp_path / "Mac alt/Fotos")
    settings = tmp_path / "alt/settings.ini"
    settings.write_text("[General]\nthumb_size=222\n")
    target = tmp_path / "Sicherung.dipcat"
    summary = backup.create(c, settings, target, "1.2.3")
    assert (summary.files, summary.persons, summary.faces, summary.albums, summary.tags, summary.rated) \
        == (3, 1, 3, 1, 1, 2)
    yield c, files, target
    c.close()


def play_back(tmp_path, target, *moves):
    c = Catalog(tmp_path / "neu/catalog.db")
    found = backup.open_backup(target, tmp_path / "arbeit")
    for old, new in moves:
        backup.relocate(found, str(old), str(new))
    backup.restore(c, found, tmp_path / "neu/settings.ini", tmp_path / "neu/backups", "1.2.3")
    return c, found


def test_backup_round_trip(tmp_path, saved):
    old, files, target = saved
    assert [p.name for p in (tmp_path / "alt").iterdir() if p.is_dir()] == []  # nichts liegen gelassen
    with zipfile.ZipFile(target) as archive:
        assert set(archive.namelist()) == {"catalog.db", "settings.ini", "sicherung.json"}
    new, found = play_back(tmp_path, target)
    assert found.version == "1.2.3" and "222" in found.settings.read_text()
    assert content(new.path) == content(old.path)
    new.set_rating(files[:1], 2)  # weiter benutzbar, auch nach einem Neustart
    new.close()
    new = Catalog(tmp_path / "neu/catalog.db")
    assert new.info(files)[files[0]].rating == 2
    assert new.persons()[0].name == "Testperson"
    new.close()


def test_backup_while_writing(tmp_path, saved):
    old, files, target = saved
    stop = threading.Event()

    def write():
        while not stop.is_set():
            old.set_rating(files, 3), old.set_label(files, 3)

    thread = threading.Thread(target=write)
    thread.start()
    try:
        for _ in range(5):
            backup.create(old, tmp_path / "fehlt.ini", target, "1")
    finally:
        stop.set(), thread.join()
    new, _ = play_back(tmp_path, target)
    assert len(new.persons()) == 1
    new.close()


def test_restore_moves_folders_without_new_analysis(tmp_path, saved, monkeypatch):
    old, files, target = saved
    new_folder = tmp_path / "Mac neu/Fotos"
    new_folder.parent.mkdir()
    (tmp_path / "Mac alt/Fotos").rename(new_folder)
    moved = [str(new_folder / Path(f).name) for f in files]
    os.utime(moved[0], (1, 1))  # beim Kopieren verlorene Änderungszeit
    new, found = play_back(tmp_path, target, (tmp_path / "Mac alt/Fotos", new_folder))
    assert found.places[0].found == 1
    assert new.roots() == [str(new_folder)]
    assert new.info(moved)[moved[0]].rating == 5
    monkeypatch.setattr(indexer.formats, "load", lambda *_: pytest.fail("neu berechnet"))
    assert indexer.run(new, tmp_path / "ohne-modelle", lambda *_: None, lambda: False)
    assert new.persons()[0].count == 3 and len(new.all_paths()) == 3
    assert new.index_state(new.ensure(moved[0]))[:5] == (True, True, True, True, False)
    new.close()


def test_restore_keeps_missing_files(tmp_path, saved):
    """Fehlen die Fotos noch, löscht auch der Abgleich nichts, selbst wenn sie schon vorher lange fehlten."""
    old, files, target = saved
    with old._write() as db:
        db.execute("UPDATE files SET missing_since=1")
    backup.create(old, tmp_path / "x", target, "1")
    for file in files[1:]:
        os.remove(file)  # nur ein Teil ist schon kopiert
    new, found = play_back(tmp_path, target)
    assert 0 < found.places[0].found < 1
    indexer.run(new, tmp_path / "m", lambda *_: None, lambda: False)
    assert len(new.all_paths()) == 3 and len(new.library_paths()) == 1
    assert new.persons()[0].name == "Testperson"
    new.close()


def test_restore_saves_current_catalog_first(tmp_path, saved):
    _, _, target = saved
    current, files = fill(tmp_path / "neu/catalog.db", tmp_path / "Anderes")
    current.rename_person(current.persons()[0].id, "Vorherige")
    rescue = tmp_path / "neu/backups"
    rescue.mkdir()
    for year in range(2010, 2017):
        name = "Before restoring" if year % 2 else "Vor dem Zurückspielen"  # die Sprache kann gewechselt haben
        (rescue / f"{name} {year}-01-01 10.00.00.{'bildwerk' if year < 2015 else 'dipcat'}").touch()
    (rescue / "eigene Datei.dipcat").touch()
    before = backup.restore(current, backup.open_backup(target, tmp_path / "arbeit"), tmp_path / "x", rescue, "1")
    assert current.persons()[0].name == "Testperson"
    kept = sorted(p.name.split("-")[0][-4:] for p in rescue.iterdir() if p.name != "eigene Datei.dipcat")
    assert kept[:-1] == ["2013", "2014", "2015", "2016"] and before.is_file()
    assert (rescue / "eigene Datei.dipcat").is_file()
    (tmp_path / "zurueck").mkdir()
    backup.restore(current, backup.open_backup(before, tmp_path / "zurueck"), tmp_path / "x", tmp_path / "b", "1")
    assert current.persons()[0].name == "Vorherige"
    current.close()


def test_other_folders_follow(tmp_path, saved):
    old, files, target = saved
    films, single = tmp_path / "Mac alt/Filme", tmp_path / "Mac alt/Einzeln"
    films.mkdir(), single.mkdir()
    old.add_root(str(films))
    old.set_rating([photo(single / "e.jpg")], 1)  # liegt außerhalb der Bibliothek
    backup.create(old, tmp_path / "x", target, "1")
    (tmp_path / "Mac alt").rename(tmp_path / "Mac neu")
    found = backup.open_backup(target, tmp_path / "arbeit")
    assert {(Path(p.path).name, p.files, p.found) for p in found.places} \
        == {("Fotos", 3, 0), ("Filme", 0, 0), ("Einzeln", 1, 0)}
    backup.relocate(found, str(tmp_path / "Mac alt/Fotos"), str(tmp_path / "Mac neu/Fotos"))
    assert all(p.found == 1 and "Mac neu" in p.target for p in found.places)


def test_home_folder_is_guessed(tmp_path, saved, monkeypatch):
    old, _, target = saved
    old.add_root("/Users/frueher/Bilder")
    backup.create(old, tmp_path / "x", target, "1")
    (tmp_path / "Bilder").mkdir()
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    found = backup.open_backup(target, tmp_path / "arbeit")
    assert next(p for p in found.places if p.path.startswith("/Users/fr")).target == str(tmp_path / "Bilder")


def test_two_folders_in_one_place(tmp_path, saved):
    old, files, target = saved
    second = tmp_path / "Zweiter"
    second.mkdir()
    old.add_root(str(second))
    old.ensure(photo(second / "0.jpg"))
    backup.create(old, tmp_path / "x", target, "1")
    current = Catalog(tmp_path / "neu/catalog.db")
    current.add_root("/bleibt")
    found = backup.open_backup(target, tmp_path / "arbeit")
    backup.relocate(found, str(second), str(tmp_path / "Mac alt/Fotos"))
    with pytest.raises(backup.BackupError, match="denselben Ort"):
        backup.restore(current, found, tmp_path / "x", tmp_path / "neu/backups", "1")
    assert current.roots() == ["/bleibt"]
    current.close()


def test_unusable_backups(tmp_path, saved):
    _, _, target = saved

    def refuse(path, text):
        work = tmp_path / f"w{len(list(tmp_path.iterdir()))}"
        work.mkdir()
        with pytest.raises(backup.BackupError, match=text):
            backup.open_backup(path, work)

    data = target.read_bytes()
    cut = tmp_path / "halb.dipcat"
    cut.write_bytes(data[:len(data) // 2])
    refuse(cut, "beschädigt")
    broken = tmp_path / "kaputt.dipcat"
    middle = len(data) // 2
    broken.write_bytes(data[:middle] + bytes(b ^ 255 for b in data[middle:middle + 50]) + data[middle + 50:])
    refuse(broken, "beschädigt")
    other = tmp_path / "anderes.zip"
    with zipfile.ZipFile(other, "w") as archive:
        archive.writestr("x.txt", "x")
    refuse(other, "keine Sicherung")
    newer = tmp_path / "neuer.dipcat"
    with zipfile.ZipFile(target) as source, zipfile.ZipFile(newer, "w") as archive:
        about = json.loads(source.read("sicherung.json")) | {"schema": 99, "version": "9.0"}
        archive.writestr("sicherung.json", json.dumps(about))
        archive.writestr("catalog.db", source.read("catalog.db"))
    refuse(newer, r"neueren Version \(9.0\)")


def test_older_backup_is_extended(tmp_path, saved):
    old, files, target = saved
    old.close()
    with sqlite3.connect(old.path) as db:
        for column in ("video_keys", "video_frames"):
            db.execute(f"ALTER TABLE files DROP COLUMN {column}")
    with zipfile.ZipFile(target) as source:
        about = source.read("sicherung.json")
    with zipfile.ZipFile(target, "w") as archive:
        archive.writestr("sicherung.json", about)
        archive.write(old.path, "catalog.db")
    new, _ = play_back(tmp_path, target)
    assert new.video_prints().keys() == set(files)
    new.close()


def test_failed_backup_keeps_previous(tmp_path, saved, monkeypatch):
    old, _, target = saved
    before = target.read_bytes()
    monkeypatch.setattr(backup.zipfile.ZipFile, "testzip", lambda self: "catalog.db")
    with pytest.raises(backup.BackupError):
        backup.create(old, tmp_path / "x", target, "1")
    assert target.read_bytes() == before
    assert not list(tmp_path.glob("*.teil"))


def test_data_of_the_former_app_name_moves_along(tmp_path, monkeypatch):
    old, new = tmp_path / "Bildwerk", tmp_path / "DIP Workbench"
    assert backup.adopt(new) == new and not new.exists()  # nichts zu übernehmen
    old.mkdir()
    catalog, _ = fill(old / "catalog.db", tmp_path / "Fotos")
    assert backup.adopt(new) == old  # die alte App läuft noch
    catalog.close()
    with monkeypatch.context() as patch:
        def fail(*_):
            raise PermissionError
        patch.setattr(Path, "rename", fail)
        assert backup.adopt(new) == old  # Umzug gescheitert: am alten Ort weiterarbeiten
    new.mkdir()
    (new / "models").mkdir()
    assert backup.adopt(new) == old  # nie mit leerem Katalog beginnen
    (new / "models").rmdir()
    (new / ".DS_Store").touch()
    assert backup.adopt(new) == new and not old.exists()
    moved = Catalog(new / "catalog.db")
    assert moved.persons()[0].name == "Testperson"
    moved.close()
    old.mkdir()
    (old / "catalog.db").touch()
    assert backup.adopt(new) == new and (new / "catalog.db").stat().st_size  # Vorhandenes bleibt


def test_cache_of_the_former_app_name_moves_along(tmp_path):
    (tmp_path / "Bildwerk/thumbs").mkdir(parents=True)
    new = tmp_path / "DIP Workbench"
    assert backup.adopt(new) == new and (new / "thumbs").is_dir()


def test_move_target_of_workflows_follows(tmp_path):
    from dip_workbench import workflows
    from dip_workbench.workflows import Move, Step
    (tmp_path / "neu").mkdir(), (tmp_path / "arbeit").mkdir()
    c, files = fill(tmp_path / "alt.db", tmp_path / "Mac alt/Fotos")
    old_target = str(tmp_path / "Mac alt/Fotos/Sortiert")
    elsewhere = str(tmp_path / "Woanders")
    for root in (old_target, elsewhere):
        c.save_workflow(None, root, (Step("move", workflows.dump_move(Move(root, (), "{jahr}"))),))
    target = tmp_path / "Sicherung.dipcat"
    backup.create(c, tmp_path / "fehlt.ini", target, "1")
    c.close()
    new_folder = tmp_path / "Mac neu/Fotos"
    new_folder.parent.mkdir()
    (tmp_path / "Mac alt/Fotos").rename(new_folder)
    new, _ = play_back(tmp_path, target, (tmp_path / "Mac alt/Fotos", new_folder))
    roots = {name: workflows.load_move(new.workflow_steps(wid)[0].value).root for wid, name in new.workflows()}
    assert roots == {old_target: str(new_folder / "Sortiert"), elsewhere: elsewhere}
    new.close()
