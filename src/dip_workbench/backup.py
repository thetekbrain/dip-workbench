"""Katalog in eine einzelne Datei sichern und daraus zurückspielen.

Eine Sicherung ist ein ZIP mit dem Katalog, den Einstellungen und einer kurzen Beschreibung. Fotos,
Vorschaubilder und KI-Modelle gehören nicht dazu. Zurückgespielt wird zuerst in eine Arbeitskopie: Erst
wenn dort alles stimmt, ersetzt sie den laufenden Katalog in einem Zug.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import sqlite3
import tempfile
import zipfile
from collections import defaultdict
from collections.abc import Callable
from contextlib import closing
from dataclasses import asdict, dataclass, field, replace
from datetime import datetime
from pathlib import Path

from . import workflows
from .catalog import SCHEMA_VERSION, Catalog
from .catalog_folder import BEFORE_MOVE
from .i18n import tr

SUFFIX = ".dipcat"
_OLD_SUFFIX = ".bildwerk"  # bis 0.10.0 hieß die App Bildwerk
OLD_NAME = "Bildwerk"
PATTERN = f"*{SUFFIX} *{_OLD_SUFFIX}"  # was sich zurückspielen lässt
KEEP = 5  # so viele Stände aus der Zeit vor einem Zurückspielen bleiben liegen
_FORMAT = 1  # Aufbau der Sicherungsdatei
_DB, _SETTINGS, _ABOUT = "catalog.db", "settings.ini", "sicherung.json"
_RESCUE = re.compile(rf"(?:Vor dem Zurückspielen|Before restoring) ([\d. -]+)"
                     rf"(?:{re.escape(SUFFIX)}|{re.escape(_OLD_SUFFIX)})")
_TABLES = {"files", "tags", "albums", "album_files", "persons", "faces", "roots", "kept_pairs"}
_PROBES = 200  # so viele Dateien je Ordner genügen, um zu sehen, ob er der richtige ist
_CLOCK = 2_000_000_000  # so grob (in ns) merken sich manche Laufwerke die Änderungszeit


class BackupError(Exception):
    """Verständliche Meldung für den Benutzer."""


@dataclass
class Summary:
    files: int = 0
    persons: int = 0  # mit Namen
    faces: int = 0
    albums: int = 0
    tags: int = 0
    rated: int = 0  # mit Sternen oder Farbe


@dataclass
class Place:
    """Ein Ordner aus der Sicherung und wo er jetzt liegt."""

    path: str
    files: int
    target: str
    found: float = 0  # Anteil der Dateien, die am jetzigen Ort liegen


@dataclass
class Backup:
    path: str
    created: datetime
    version: str
    summary: Summary
    folder: Path  # Arbeitskopie, gehört dem Aufrufer
    places: list[Place] = field(default_factory=list)

    @property
    def settings(self) -> Path | None:
        file = self.folder / _SETTINGS
        return file if file.is_file() else None


def adopt(folder: Path) -> Path:
    """Ordner der App unter ihrem früheren Namen übernehmen. Liefert den Ort, an dem die Daten jetzt liegen."""
    old = folder.with_name(OLD_NAME)
    catalog = old / _DB
    # Nach dem Umzug in den Katalogordner liegt hier nur noch die Kopie von vorher.
    if not old.is_dir() or (folder / _DB).exists() or (folder / BEFORE_MOVE).exists():
        return folder
    try:
        (folder / ".DS_Store").unlink(missing_ok=True)
        if folder.is_dir():
            if any(folder.iterdir()):
                return old if catalog.exists() else folder
            folder.rmdir()
        if catalog.exists():
            with closing(sqlite3.connect(catalog, timeout=1)) as db:
                db.execute("PRAGMA journal_mode=DELETE")  # scheitert, solange die alte App den Katalog offen hat
        old.rename(folder)
    except (OSError, sqlite3.Error):
        return old  # lieber dort weiterarbeiten als mit leerem Katalog beginnen
    return folder


# --- Sichern ---------------------------------------------------------------

def create(catalog: Catalog, settings: Path, target: str | Path, version: str) -> Summary:
    """Sicherung schreiben und zur Probe zurücklesen. Eine vorhandene Datei wird erst am Ende ersetzt."""
    target = Path(target)
    partial = target.with_name(target.name + ".teil")
    with tempfile.TemporaryDirectory(dir=catalog.path.parent, prefix="sicherung-") as folder:
        copy = Path(folder) / _DB
        catalog.copy_to(copy)
        summary = summarize(copy)
        about = {"format": _FORMAT, "schema": SCHEMA_VERSION, "version": version,
                 "created": datetime.now().isoformat(" ", "seconds"), "summary": asdict(summary)}
        try:
            with zipfile.ZipFile(partial, "w", zipfile.ZIP_DEFLATED) as archive:
                archive.writestr(_ABOUT, json.dumps(about, ensure_ascii=False, indent=2))
                archive.write(copy, _DB)
                if settings.is_file():
                    archive.write(settings, _SETTINGS)
            with zipfile.ZipFile(partial) as archive:
                if archive.testzip():
                    raise BackupError(tr("Die Sicherung ließ sich nicht fehlerfrei zurücklesen. Ist das Laufwerk "
                                         "in Ordnung?"))
            os.replace(partial, target)
        finally:
            partial.unlink(missing_ok=True)
    return summary


def summarize(database: Path) -> Summary:
    with closing(sqlite3.connect(database)) as db:
        return Summary(*(db.execute(f"SELECT COUNT(*) FROM {what}").fetchone()[0] for what in (
            "files", "persons WHERE name<>''", "faces", "albums", "(SELECT DISTINCT tag FROM tags)",
            "files WHERE rating>0 OR label>0")))


# --- Zurückspielen ---------------------------------------------------------

def open_backup(path: str | Path, folder: Path) -> Backup:
    """Sicherung in den leeren Arbeitsordner auspacken und prüfen. Der laufende Katalog bleibt unberührt."""
    broken = tr("Die Sicherung ist beschädigt und lässt sich nicht verwenden.")
    try:
        with zipfile.ZipFile(path) as archive:
            names = set(archive.namelist())
            if not {_DB, _ABOUT} <= names:
                raise BackupError(tr("Das ist keine Sicherung von DIP Workbench."))
            about = json.loads(archive.read(_ABOUT))
            if about["format"] > _FORMAT or about["schema"] > SCHEMA_VERSION:
                raise BackupError(tr("Die Sicherung stammt aus einer neueren Version ({version}). "
                                     "Aktualisiere zuerst DIP Workbench.", version=about["version"]))
            for name in (_DB, _SETTINGS):  # nur Bekanntes auspacken; prüft dabei die Prüfsummen
                if name in names:
                    with archive.open(name) as source, open(folder / name, "wb") as target:
                        shutil.copyfileobj(source, target)
        with closing(sqlite3.connect(folder / _DB)) as db:
            if db.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                raise BackupError(broken)
            tables = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            if not _TABLES <= tables:
                raise BackupError(broken)
        Catalog(folder / _DB).close()  # ältere Stände ergänzen
        backup = Backup(str(path), datetime.fromisoformat(about["created"]), about["version"],
                        summarize(folder / _DB), folder)
    except zipfile.BadZipFile as error:
        ours = str(path).endswith((SUFFIX, _OLD_SUFFIX))
        raise BackupError(broken if ours else tr("Das ist keine Sicherung von DIP Workbench.")) from error
    except (KeyError, ValueError, TypeError, sqlite3.DatabaseError) as error:
        raise BackupError(broken) from error
    home = str(Path.home())
    for place, files in _files_by_place(folder / _DB).items():
        target = place
        if not os.path.isdir(place):
            moved = re.sub(r"^(/Users|/home)/[^/]+(?=/|$)", lambda _: home, place)
            target = moved if os.path.isdir(moved) else place
        backup.places.append(Place(place, len(files), target, _share(files, place, target)))
    return backup


def relocate(backup: Backup, place: str, target: str) -> None:
    """Neuen Ort für einen Ordner setzen und fehlende andere Ordner, soweit möglich, genauso umstellen."""
    files = _files_by_place(backup.folder / _DB)
    for entry in backup.places:
        if entry.path == place:
            new = target
        elif entry.found or not (new := _likewise(entry.path, place, target)) or not os.path.isdir(new):
            continue
        entry.target, entry.found = new, _share(files[entry.path], entry.path, new)


def restore(catalog: Catalog, backup: Backup, settings: Path, rescue: Path, version: str,
            progress: Callable[[int, int], None] = lambda number, total: None) -> Path:
    """Laufenden Katalog durch die Sicherung ersetzen. Liefert die vorher angelegte Sicherung des alten."""
    _move_files(backup, progress)
    rescue.mkdir(parents=True, exist_ok=True)
    before = rescue / f"{tr('Vor dem Zurückspielen')} {datetime.now():%Y-%m-%d %H.%M.%S}{SUFFIX}"
    create(catalog, settings, before, version)
    catalog.replace_with(backup.folder / _DB)
    # Der Name hängt von der Sprache ab, die Reihenfolge deshalb nur vom Datum am Ende
    earlier = sorted((p for p in rescue.iterdir() if p != before and _RESCUE.fullmatch(p.name)),
                     key=lambda p: _RESCUE.fullmatch(p.name)[1])
    for old in earlier[:1 - KEEP]:
        old.unlink(missing_ok=True)
    return before


def new_path(path: str, places: list[Place]) -> str:
    for place in sorted(places, key=lambda p: len(p.path), reverse=True):
        if path == place.path or path.startswith(_inside(place.path)):
            return os.path.normpath(_inside(place.target) + path[len(_inside(place.path)):])
    return path


def _inside(folder: str) -> str:
    return folder.rstrip(os.sep) + os.sep


def _likewise(path: str, old: str, new: str) -> str:
    """Denselben Umzug auf einen anderen Ordner übertragen: /a/Fotos → /b/Fotos heißt auch /a/Filme → /b/Filme."""
    while os.path.basename(old) and os.path.basename(old) == os.path.basename(new):
        old, new = os.path.dirname(old), os.path.dirname(new)
    if old == os.sep or not path.startswith(_inside(old)):
        return ""
    return _inside(new) + path[len(_inside(old)):]


def _files_by_place(database: Path) -> dict[str, list[str]]:
    """Dateien je Bibliotheksordner, die übrigen je oberstem Ordner."""
    with closing(sqlite3.connect(database)) as db:
        roots = [row[0] for row in db.execute("SELECT path FROM roots ORDER BY path")]
        paths = [row[0] for row in db.execute("SELECT path FROM files ORDER BY path")]
    result: dict[str, list[str]] = {root: [] for root in roots}
    others = defaultdict(list)
    for path in paths:
        root = max((r for r in roots if path.startswith(_inside(r))), key=len, default=None)
        (result[root] if root else others[os.path.dirname(path)]).append(path)
    top = ""
    for folder in sorted(others, key=_inside):
        if not top or not folder.startswith(_inside(top)):
            top = folder
        result.setdefault(top, []).extend(others[folder])
    return result


def _share(files: list[str], old: str, new: str) -> float:
    """Geschätzter Anteil der Dateien, die am neuen Ort liegen. Ein leerer Ordner zählt als gefunden."""
    if not files:
        return float(os.path.isdir(new))
    some = files[::max(1, len(files) // _PROBES)]
    place = [Place(old, 0, new)]
    return sum(os.path.exists(new_path(p, place)) for p in some) / len(some)


def _move_files(backup: Backup, progress: Callable[[int, int], None]) -> None:
    """Pfade in der Arbeitskopie umstellen und die Dateien dort wiedererkennen."""
    with closing(sqlite3.connect(backup.folder / _DB)) as db:
        rows = db.execute("SELECT id,path,size,mtime_ns FROM files").fetchall()
        changes, seen = [], set()
        for number, (file_id, path, size, mtime) in enumerate(rows, 1):
            if number % 100 == 0 or number == len(rows):
                progress(number, len(rows))
            target = new_path(path, backup.places)
            if target in seen:
                raise BackupError(tr("Zwei Dateien aus der Sicherung hätten denselben Ort:\n{target}\n"
                                     "Wähle für jeden Ordner einen eigenen Ort.", target=target))
            seen.add(target)
            try:
                stat = os.stat(target)
            except OSError:
                pass
            else:
                # Beim Kopieren geht die Änderungszeit manchmal verloren. Ohne das würde DIP Workbench
                # jedes Foto für geändert halten und alles neu berechnen.
                if stat.st_size == size and (target != path or abs(stat.st_mtime_ns - mtime) <= _CLOCK):
                    mtime = stat.st_mtime_ns
            changes.append((target, mtime, file_id))
        roots = {new_path(row[0], backup.places) for row in db.execute("SELECT path FROM roots")}
        with db:
            # Über einen Zwischenstand, sonst stören sich Ordner, die ihre Plätze tauschen.
            db.execute("UPDATE files SET path='>' || id")
            # Die Schonfrist für fehlende Dateien beginnt neu: Vielleicht werden die Fotos erst noch kopiert.
            db.executemany("UPDATE files SET path=?,mtime_ns=?,missing_since=NULL WHERE id=?", changes)
            db.execute("DELETE FROM roots")
            db.executemany("INSERT INTO roots VALUES(?)", [(r,) for r in sorted(roots)])
            # Zielordner im Baustein „Verschieben“ ziehen mit, wenn sie in einem umgestellten Ordner liegen
            for workflow_id, position, value in db.execute(
                    "SELECT workflow_id,position,value FROM workflow_steps WHERE kind='move'").fetchall():
                if (move := workflows.load_move(value)) and move.root:
                    db.execute("UPDATE workflow_steps SET value=? WHERE workflow_id=? AND position=?",
                               (workflows.dump_move(replace(move, root=new_path(move.root, backup.places))),
                                workflow_id, position))
