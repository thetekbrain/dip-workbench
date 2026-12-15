"""Einträge gelöschter Dateien erkennen und nach einer Schonfrist entfernen.

Ist ein Laufwerk nicht verbunden oder ein Ordner nicht lesbar oder leer, bleibt dort alles
unangetastet: Ein leerer Ordner kann auch ein Netzlaufwerk sein, das gerade fehlt.
"""

from __future__ import annotations

import os
from collections import defaultdict
from collections.abc import Collection
from dataclasses import dataclass, field

from . import volumes
from .catalog import Catalog

GRACE_DAYS = 30


@dataclass
class Result:
    present: list[str] = field(default_factory=list)
    missing: list[str] = field(default_factory=list)
    unreachable: list[str] = field(default_factory=list)  # Ordner, die nicht prüfbar waren


def _readable(folder: str) -> bool:
    try:
        with os.scandir(folder) as entries:
            return next(entries, None) is not None
    except OSError:
        return False


def _gone(path: str) -> bool:
    """Nur „gibt es nicht“ zählt; andere Fehler sagen nichts über die Datei."""
    try:
        os.lstat(path)
    except (FileNotFoundError, NotADirectoryError):
        return True
    except OSError:
        pass
    return False


def check(paths: Collection[str], roots: list[str], known: Collection[str] = ()) -> Result:
    """Dateien prüfen. „known“ sind Pfade, die eben schon gesehen wurden."""
    result = Result()
    known = set(known)
    roots = sorted(roots, key=len, reverse=True)
    absent = defaultdict(list)
    for path in paths:
        if path in known or not _gone(path):
            result.present.append(path)
        else:
            folder = next((r for r in roots if path.startswith(r.rstrip(os.sep) + os.sep)),
                          os.path.dirname(path))
            absent[folder].append(path)
    if not absent:
        return result
    # Erst jetzt nach den Laufwerken sehen: Sie könnten während der Prüfung verschwunden sein.
    mounts, system = volumes.mounted(), volumes.system_name()
    for folder, files in absent.items():
        connected = [p for p in files if volumes.locate(p, mounts, system).connected]
        if not _readable(folder):
            connected = []
        result.missing += connected
        if len(connected) < len(files):
            result.unreachable.append(folder)
    return result


def mark(catalog: Catalog, known: Collection[str] = ()) -> Result:
    """Fehlende Dateien ausblenden und wieder aufgetauchte einblenden."""
    result = check(catalog.all_paths(), catalog.roots(), known)
    catalog.set_missing(result.missing)
    catalog.set_present(result.present)
    return result


def purge_expired(catalog: Catalog) -> int:
    """Einträge löschen, deren Dateien seit Ablauf der Schonfrist fehlen."""
    result = check(catalog.missing(GRACE_DAYS), catalog.roots())
    catalog.set_present(result.present)
    return catalog.forget(result.missing)
