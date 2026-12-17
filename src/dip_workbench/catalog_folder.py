"""Katalogordner wie bei Lightroom: Katalog, Miniaturen und Sicherungen liegen zusammen an einem wählbaren Ort.

Einstellungen und KI-Modelle bleiben im Datenordner unter `~/Library`, sie gehören zum Mac. Wo der Katalogordner liegt,
steht in den Einstellungen unter `catalog_folder`.
"""

from __future__ import annotations

import logging
import os
import shutil
import sqlite3
from contextlib import closing
from pathlib import Path

from .catalog import Catalog
from .i18n import tr

log = logging.getLogger(__name__)
DB = "catalog.db"
THUMBS = "Miniaturen"
BACKUPS = "backups"  # Stände aus der Zeit vor einem Zurückspielen
NAME = "DIP Workbench"
KEY = "catalog_folder"
BEFORE_MOVE = "catalog vor dem Umzug.db"  # bleibt nach dem ersten Umzug im Datenordner liegen


class FolderError(Exception):
    pass


def default_folder() -> Path:
    return Path.home() / "Pictures" / NAME


def target_for(chosen: str | Path) -> Path:
    """Ordner, den das Verschieben anlegt: der gewählte selbst, wenn er leer ist oder so heißt, sonst darin."""
    chosen = Path(chosen)
    if chosen.name == NAME or (chosen.is_dir() and not any(p for p in chosen.iterdir() if p.name != ".DS_Store")):
        return chosen
    return chosen / NAME


def adopt(data_dir: Path, folder: Path, old_thumbs: Path | None = None) -> bool:
    """Katalog aus dem Datenordner einmalig in den Katalogordner umziehen. Liefert, ob er dort jetzt liegt.

    Der alte Katalog bleibt unter `BEFORE_MOVE` liegen. Hat ihn noch eine andere App offen, passiert nichts.
    """
    old = data_dir / DB
    if (folder / DB).exists():
        return True
    if not old.exists():
        return False
    folder.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(old, timeout=1)) as db:
        db.execute("PRAGMA journal_mode=DELETE")  # scheitert, solange jemand anderes ihn offen hat
    _copy_checked(old, folder / DB)
    os.replace(old, data_dir / BEFORE_MOVE)
    _move_beside(data_dir / BACKUPS, folder / BACKUPS)
    if old_thumbs:
        _move_beside(old_thumbs, folder / THUMBS)
    return True


def move(catalog: Catalog, target: Path) -> None:
    """Laufenden Katalog mit seinen Sicherungen in einen anderen Ordner verschieben."""
    source = catalog.path.parent
    if target.resolve() == source.resolve():
        raise FolderError(tr("Der Katalog liegt schon dort."))
    if (target / DB).exists():
        raise FolderError(tr("In diesem Ordner liegt schon ein Katalog. Wähle einen anderen Ordner."))
    target.mkdir(parents=True, exist_ok=True)
    catalog.move_to(target / DB)
    if (source / BACKUPS).is_dir():
        try:
            shutil.move(source / BACKUPS, target / BACKUPS)
        except OSError as error:  # der Katalog ist schon umgezogen, die alten Stände sind Nebensache
            log.warning("Sicherungen nicht verschoben: %s", error)


def _copy_checked(source: Path, target: Path) -> None:
    partial = target.with_name(target.name + ".teil")
    partial.unlink(missing_ok=True)
    try:
        with closing(sqlite3.connect(source)) as db, closing(sqlite3.connect(partial)) as copy:
            db.backup(copy)
            copy.execute("PRAGMA journal_mode=DELETE")
            if copy.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                raise FolderError(tr("Die Kopie des Katalogs ist fehlerhaft. Ist das Laufwerk in Ordnung?"))
        os.replace(partial, target)
    finally:
        partial.unlink(missing_ok=True)


def _move_beside(source: Path, target: Path) -> None:
    """Nebendaten mitnehmen, wenn das ohne Kopieren geht. Sonst entstehen sie neu oder bleiben, wo sie sind."""
    if not source.is_dir() or target.exists():
        return
    try:
        os.rename(source, target)
    except OSError as error:
        log.info("%s bleibt liegen: %s", source, error)
