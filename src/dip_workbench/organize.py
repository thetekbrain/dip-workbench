"""Fotos und Videos nach einem Muster in Ordner verschieben, etwa nach Aufnahmedatum.

Das Muster beschreibt nur die Ordner, der Dateiname bleibt. Es nutzt dieselben Platzhalter wie das Umbenennen.
"""

from __future__ import annotations

import os
import re
import shutil
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from . import batch, metadata, sidecars
from .i18n import tr

DEFAULT = "{jahr}/{jahr}-{monat}-{tag}"
_DATED = {"datum", "datum:kurz", "zeit", "zeit:kurz", "jahr", "monat", "tag"}
_CAMERA = {"kamera"}


@dataclass(frozen=True)
class Move:
    source: str
    target: str
    missing: tuple[str, ...] = ()  # Platzhalter ohne Wert in der Datei: „datum“, „kamera“
    renamed: bool = False  # Der Name war am Ziel schon vergeben, die Datei bekommt „ (2)“ usw.


def _placeholders(pattern: str) -> set[str]:
    german = {v: k for k, v in batch._ENGLISH.items()}
    return {german.get(name, name) for name in re.findall(r"\{([^{}]*)\}", pattern)}


def folder(pattern: str, source: batch.Source) -> str:
    """Unterordner für eine Datei, Teile mit „/“ getrennt. Ein leerer Teil fällt weg."""
    parts = [part.strip() for part in pattern.replace("\\", "/").split("/")]
    if any(part in (".", "..") for part in parts):
        raise ValueError(tr("Das Ordnermuster darf nicht „.“ oder „..“ enthalten."))
    names = [batch.expand_pattern(part, source, batch.Numbers()) for part in parts if part]
    if not names:
        raise ValueError(tr("Das Ordnermuster ergibt keinen Ordner."))
    return os.path.join(*names)


def missing(pattern: str, source: batch.Source) -> tuple[str, ...]:
    used = _placeholders(pattern)
    return tuple(name for name, needed, known in (("datum", _DATED, source.dated), ("kamera", _CAMERA, source.camera))
                 if used & needed and not known)


def plan(sources: list[batch.Source], pattern: str | Callable[[batch.Source], str], root: str | Path,
         exists: Callable[[str], bool] = os.path.lexists) -> tuple[list[Move], int]:
    """(Verschiebungen, Zahl der Dateien, die schon am richtigen Ort liegen).

    Zusammengehörige Dateien (gleicher Ordner und Name, etwa RAF und JPG) landen im selben Ordner. Ist ein Name am
    Ziel vergeben, auf der Platte oder durch eine andere Datei des Plans, bekommt die Aufnahme „ (2)“ usw.
    Das Muster darf je Datei verschieden sein (Regeln eines Workflows); ein leeres heißt: liegen lassen.
    """
    root = Path(root)
    shots: dict[str, list[batch.Source]] = {}
    for source in sources:
        shots.setdefault(batch._key(os.path.splitext(source.path)[0]), []).append(source)
    moves, staying, used = [], 0, set()
    for group in shots.values():
        best = max(group, key=lambda s: (s.dated, s.has_time, bool(s.camera)))
        own = pattern(best) if callable(pattern) else pattern
        if not own and callable(pattern):
            continue
        target = root / folder(own, best)
        lacking = missing(own, best)
        if all(Path(s.path).parent == target for s in group):
            staying += len(group)
            continue
        number = 1
        while True:
            suffix = f" ({number})" if number > 1 else ""
            targets = [str(target / f"{Path(s.path).stem}{suffix}{Path(s.path).suffix}") for s in group]
            if not any(batch._key(t) in used or exists(t) for t in targets):
                break
            number += 1
        used.update(map(batch._key, targets))
        moves += [Move(s.path, t, lacking, number > 1) for s, t in zip(group, targets)]
    moves.sort(key=lambda move: batch._key(move.target))
    return moves, staying


_SOURCES: dict[tuple, tuple[batch.Source, dict[str, str], str]] = {}


def _read(path: str) -> tuple[batch.Source, dict[str, str], str] | None:
    """Aufnahmedaten, Bildtexte und Objektiv, gemerkt je Datei und Stand: Die Vorschau eines Workflows rechnet oft neu."""
    try:
        stat = os.stat(path)
    except OSError:
        return None
    key = path, stat.st_size, stat.st_mtime_ns
    if (known := _SOURCES.get(key)) is None:
        meta = metadata.read(path)
        known = _SOURCES[key] = batch.read_source(path, meta), dict(meta.texts), meta.fields.get("Objektiv", "")
    return known


def sources(paths: list[str]) -> list[batch.Source]:
    return [known[0] for path in paths if (known := _read(path))]


def details(path: str) -> tuple[dict[str, str], str]:
    """(Bildtexte, Objektiv) aus der Datei, für noch nicht erfasste Dateien."""
    known = _read(path)
    return (known[1], known[2]) if known else ({}, "")


def run(moves: list[tuple[str, str]], moved: Callable[[str, str], None],
        progress: Callable[[int, int], None] = lambda *a: None,
        cancelled: Callable[[], bool] = lambda: False) -> tuple[list[tuple[str, str]], list[tuple[str, str]]]:
    """Verschieben, nie überschreiben. Begleitdateien ziehen mit. Liefert (erledigt, [(Datei, Fehler), …])."""
    done, errors = [], []
    try:
        for number, (old, new) in enumerate(moves, 1):
            if cancelled():
                break
            progress(number, len(moves))
            try:
                if os.path.lexists(new):
                    raise FileExistsError(tr("{target} existiert bereits", target=new))
                os.makedirs(os.path.dirname(new), exist_ok=True)
                shutil.move(old, new)
            except OSError as error:
                errors.append((old, str(error) or type(error).__name__))
                continue
            moved(old, new)
            done.append((old, new))
    finally:
        sidecars.move(sidecars.plan(done))  # XMP und Sprachnotizen, auch nach einem Abbruch
    return done, errors


def inside(folder: str, roots: list[str]) -> bool:
    """Liegt der Ordner in einem Bibliotheksordner (oder ist einer)?"""
    path = Path(folder)
    return any(path == Path(root) or Path(root) in path.parents for root in roots)


def to_drop(paths: list[str], folder: str, roots: list[str]) -> list[str]:
    """Dateien, die beim Ablegen auf einen Ordner verschoben werden: nur in Bibliotheksordner, ohne die schon dort
    liegenden."""
    if not inside(folder, roots):
        return []
    return [path for path in dict.fromkeys(paths) if Path(path).parent != Path(folder) and os.path.isfile(path)]
