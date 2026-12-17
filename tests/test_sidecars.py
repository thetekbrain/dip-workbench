"""Sprachnotizen und XMP gehen mit, wenn Dateien umbenannt, verschoben, kopiert oder gelöscht werden."""

from pathlib import Path

from dip_workbench import batch, sidecars


def files(folder: Path, *names: str) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    for name in names:
        (folder / name).write_bytes(name.encode())


def names(folder: Path) -> list[str]:
    return sorted(p.name for p in folder.iterdir())


def test_rename_takes_companions(tmp_path):
    files(tmp_path, "DSC_1.NEF", "DSC_1.JPG", "DSC_1.WAV", "DSC_1.NEF.xmp", "DSC_2.JPG", "DSC_2.m4a")
    moves = [(str(tmp_path / "DSC_1.NEF"), str(tmp_path / "Strand.NEF")),
             (str(tmp_path / "DSC_1.JPG"), str(tmp_path / "Strand.JPG"))]
    batch.rename(moves, lambda *_: None)
    assert names(tmp_path) == ["DSC_2.JPG", "DSC_2.m4a", "Strand.JPG", "Strand.NEF", "Strand.NEF.xmp", "Strand.WAV"]
    assert (tmp_path / "Strand.WAV").read_bytes() == b"DSC_1.WAV"
    # Wird nur das JPG umbenannt, bleibt die geteilte Notiz beim RAW; die eigene XMP-Datei des RAW sowieso
    files(tmp_path, "DSC_3.NEF", "DSC_3.JPG", "DSC_3.WAV", "DSC_3.NEF.xmp")
    batch.rename([(str(tmp_path / "DSC_3.JPG"), str(tmp_path / "Allein.JPG"))], lambda *_: None)
    assert {"DSC_3.NEF", "DSC_3.WAV", "DSC_3.NEF.xmp", "Allein.JPG"} <= set(names(tmp_path))
    assert "Allein.WAV" not in names(tmp_path)


def test_swap_keeps_each_note(tmp_path):
    files(tmp_path, "a.jpg", "a.wav", "b.jpg")
    batch.rename([(str(tmp_path / "a.jpg"), str(tmp_path / "b.jpg")),
                  (str(tmp_path / "b.jpg"), str(tmp_path / "a.jpg"))], lambda *_: None)
    # Die Notiz von a hätte b.wav werden müssen; b.wav war frei, also zieht sie mit
    assert (tmp_path / "b.wav").read_bytes() == b"a.wav" and (tmp_path / "b.jpg").read_bytes() == b"a.jpg"


def test_shared_note_follows_the_raw(tmp_path):
    files(tmp_path, "DSC_1.JPG", "DSC_1.NEF", "DSC_1.WAV")
    batch.rename([(str(tmp_path / "DSC_1.JPG"), str(tmp_path / "1.JPG")),
                  (str(tmp_path / "DSC_1.NEF"), str(tmp_path / "2.NEF"))], lambda *_: None)
    assert names(tmp_path) == ["1.JPG", "2.NEF", "2.WAV"]


def test_never_overwrites(tmp_path):
    files(tmp_path, "a.jpg", "a.wav", "b.wav")
    batch.rename([(str(tmp_path / "a.jpg"), str(tmp_path / "b.jpg"))], lambda *_: None)
    assert (tmp_path / "b.wav").read_bytes() == b"b.wav" and (tmp_path / "a.wav").exists()


def test_move_and_copy(tmp_path):
    source, target = tmp_path / "Karte", tmp_path / "Ziel"
    files(source, "DSC_1.NEF", "DSC_1.JPG", "DSC_1.WAV", "DSC_2.JPG", "DSC_2.xmp")
    files(target, "DSC_2.JPG")
    batch.transfer([str(source / "DSC_1.JPG")], target, False, lambda *_: None)
    assert names(target) == ["DSC_1.JPG", "DSC_1.WAV", "DSC_2.JPG"] and "DSC_1.WAV" in names(source)
    batch.transfer([str(source / "DSC_1.NEF"), str(source / "DSC_2.JPG")], target, True, lambda *_: None)
    # Das kopierte JPG liegt dort schon mit Notiz; DSC_2 bekommt einen neuen Namen, die XMP-Datei auch
    assert names(target) == ["DSC_1.JPG", "DSC_1.NEF", "DSC_1.WAV", "DSC_2 (2).JPG", "DSC_2 (2).xmp", "DSC_2.JPG"]
    assert names(source) == ["DSC_1.JPG", "DSC_1.WAV"]  # das JPG bleibt, also auch die Notiz


def test_orphaned_go_to_the_trash(tmp_path):
    files(tmp_path, "a.NEF", "a.JPG", "a.WAV", "a.NEF.xmp", "b.JPG", "b.WAV")
    assert sorted(Path(p).name for p in sidecars.orphaned([str(tmp_path / "a.NEF")])) == ["a.NEF.xmp"]
    both = [str(tmp_path / "a.NEF"), str(tmp_path / "a.JPG"), str(tmp_path / "b.JPG")]
    assert sorted(Path(p).name for p in sidecars.orphaned(both)) == ["a.NEF.xmp", "a.WAV", "b.WAV"]


def test_rename_one(tmp_path):
    import pytest
    files(tmp_path, "a.nef", "b.nef", "a.xmp", "c.xmp")
    source = str(tmp_path / "a.nef")
    for bad in ("", " ", ".unsichtbar", "../a", "a:b", "a/b"):
        with pytest.raises(ValueError):
            batch.rename_one(source, bad, lambda *_: None)
    for conflict in ("b", "c"):
        with pytest.raises(FileExistsError):
            batch.rename_one(source, conflict, lambda *_: None)
    assert names(tmp_path) == ["a.nef", "a.xmp", "b.nef", "c.xmp"]
    batch.rename_one(source, "See {n}", lambda *_: None)
    assert names(tmp_path) == ["See {n}.nef", "See {n}.xmp", "b.nef", "c.xmp"]
