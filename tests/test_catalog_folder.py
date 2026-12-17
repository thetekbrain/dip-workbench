import os
import time
from pathlib import Path

import pytest
from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QApplication, QFileDialog, QMessageBox

from dip_workbench import catalog_folder
from dip_workbench.__main__ import _catalog_dir
from dip_workbench.catalog import Catalog


def _catalog(path: Path, root="/fotos/a") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    catalog = Catalog(path)
    catalog.add_root(root)
    catalog.close()


def _files(path: Path) -> list[str]:
    """Bibliotheksordner im Katalog: Daten, an denen sich ein Umzug prüfen lässt."""
    catalog = Catalog(path)
    try:
        return sorted(catalog.roots())
    finally:
        catalog.close()


def test_adopt_moves_catalog_backups_and_thumbnails(tmp_path):
    data, cache, folder = tmp_path / "data", tmp_path / "cache", tmp_path / "Bilder" / "DIP Workbench"
    _catalog(data / "catalog.db")
    (data / "backups").mkdir()
    (data / "backups" / "alt.dipcat").write_text("x")
    (cache / "thumbs" / "ab").mkdir(parents=True)
    (cache / "thumbs" / "ab" / "1.jpg").write_text("x")
    assert catalog_folder.adopt(data, folder, cache / "thumbs")
    assert _files(folder / "catalog.db") == ["/fotos/a"]
    assert not (data / "catalog.db").exists()
    assert _files(data / catalog_folder.BEFORE_MOVE) == ["/fotos/a"]  # Kopie von vorher bleibt
    assert (folder / "backups" / "alt.dipcat").is_file()
    assert (folder / "Miniaturen" / "ab" / "1.jpg").is_file()
    assert catalog_folder.adopt(data, folder)  # zweiter Start: nichts mehr zu tun


def test_target_for(tmp_path):
    empty, full = tmp_path / "leer", tmp_path / "voll"
    empty.mkdir()
    full.mkdir()
    (full / "etwas.txt").write_text("x")
    assert catalog_folder.target_for(empty) == empty
    assert catalog_folder.target_for(full) == full / "DIP Workbench"
    assert catalog_folder.target_for(tmp_path / "DIP Workbench") == tmp_path / "DIP Workbench"


def test_move_running_catalog(tmp_path):
    _catalog(tmp_path / "alt" / "catalog.db")
    (tmp_path / "alt" / "backups").mkdir()
    catalog = Catalog(tmp_path / "alt" / "catalog.db")
    catalog_folder.move(catalog, tmp_path / "neu")
    assert catalog.path == tmp_path / "neu" / "catalog.db"
    assert not (tmp_path / "alt" / "catalog.db").exists() and (tmp_path / "neu" / "backups").is_dir()
    catalog.add_root("/fotos/b")  # schreibt am neuen Ort weiter
    catalog.close()
    assert sorted(_files(tmp_path / "neu" / "catalog.db")) == ["/fotos/a", "/fotos/b"]
    other = Catalog(tmp_path / "neu" / "catalog.db")
    _catalog(tmp_path / "belegt" / "catalog.db")
    with pytest.raises(catalog_folder.FolderError):
        catalog_folder.move(other, tmp_path / "belegt")
    assert other.path == tmp_path / "neu" / "catalog.db"
    other.close()


def test_start_chooses_folder(tmp_path, monkeypatch):
    monkeypatch.setattr(catalog_folder, "default_folder", lambda: tmp_path / "Bilder" / "DIP Workbench")
    data, cache = tmp_path / "data", tmp_path / "cache"
    _catalog(data / "catalog.db")
    settings = QSettings(str(tmp_path / "settings.ini"), QSettings.Format.IniFormat)
    assert _catalog_dir(settings, data, cache, True) == (data, False)  # --data-dir: nichts umziehen
    folder, stored = _catalog_dir(settings, data, cache, False)
    assert folder == tmp_path / "Bilder" / "DIP Workbench" and not stored
    assert (folder / "catalog.db").is_file()
    assert _catalog_dir(settings, data, cache, False) == (folder, True)


def test_unreachable_folder(app, tmp_path, monkeypatch):
    from dip_workbench.ui.catalog_dialogs import ask_unreachable
    answer = ["Beenden"]
    monkeypatch.setattr(QMessageBox, "exec", lambda self: 0)
    monkeypatch.setattr(QMessageBox, "clickedButton",
                        lambda self: next(b for b in self.buttons() if b.text() == answer[0]))
    assert ask_unreachable(tmp_path / "fehlt") is None
    answer[0] = "Anderen Ordner wählen …"
    monkeypatch.setattr(QFileDialog, "getExistingDirectory", lambda *_: str(tmp_path))
    assert ask_unreachable(tmp_path / "fehlt") == tmp_path


def test_move_from_menu(app, tmp_path, monkeypatch):
    from dip_workbench.ui import catalog_dialogs
    from dip_workbench.ui.main_window import MainWindow
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "settings.ini").write_text(f"[General]\nfolder={tmp_path}\n")
    window = MainWindow(tmp_path / "data", tmp_path / "cache", tmp_path / "Katalog")
    window.catalog.add_root(str(tmp_path / "fotos"))
    (tmp_path / "Katalog" / "Miniaturen" / "ab").mkdir(parents=True)
    (tmp_path / "Katalog" / "Miniaturen" / "ab" / "1.jpg").write_text("x")
    target = tmp_path / "Extern"

    def run(dialog):
        dialog.move(target)
        end = time.monotonic() + 10
        while not dialog.moved:
            assert time.monotonic() < end
            QApplication.processEvents()
            time.sleep(0.01)
        if shot := os.environ.get("DIP_WORKBENCH_SHOT"):
            dialog.show()
            dialog.grab().save(shot)
        return 0

    monkeypatch.setattr(catalog_dialogs.CatalogFolderDialog, "exec", run)
    window.move_catalog()
    assert window.catalog.path == target / "catalog.db"
    assert window.settings.value("catalog_folder") == str(target)
    window.thumbs._tasks.pool.waitForDone()
    assert (target / "Miniaturen" / "ab" / "1.jpg").is_file() and not (tmp_path / "Katalog" / "Miniaturen").exists()
    window.close()


def test_restore_keeps_catalog_folder(app, tmp_path):
    from types import SimpleNamespace

    from dip_workbench.ui.backup_dialogs import RestoreDialog
    saved = tmp_path / "gesichert.ini"
    saved.write_text("[General]\ncatalog_folder=/Volumes/Alt/DIP Workbench\nauto_xmp=true\n")
    settings = QSettings(str(tmp_path / "settings.ini"), QSettings.Format.IniFormat)
    settings.setValue("catalog_folder", str(tmp_path / "Hier"))
    dialog = SimpleNamespace(backup=SimpleNamespace(settings=saved, places=[]), _settings=settings)
    RestoreDialog._take_settings(dialog)
    assert settings.value("catalog_folder") == str(tmp_path / "Hier")  # gehört zu diesem Mac
    assert settings.value("auto_xmp") == "true"
