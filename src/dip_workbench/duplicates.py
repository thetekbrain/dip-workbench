"""Bitgleiche Dateien finden und fast gleiche bewerten. Liest nur, ändert keine Datei."""

from __future__ import annotations

import hashlib
import logging
import os
from collections import defaultdict
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from datetime import datetime
from itertools import combinations

from . import formats, metadata, ml, videos
from .catalog import Catalog
from .i18n import tr

log = logging.getLogger(__name__)
_SAMPLE = 64 * 1024
_BLOCK = 4 * 1024 * 1024


@dataclass
class Result:
    groups: list[list[str]] = field(default_factory=list)  # die zu behaltende Datei zuerst
    unreadable: int = 0


@dataclass
class _File:
    id: int
    path: str
    size: int
    mtime_ns: int
    probe: bytes | None
    digest: bytes | None


class _Cancelled(Exception):
    pass


def find_identical(catalog: Catalog, progress: Callable[[int, int], None],
                   cancelled: Callable[[], bool]) -> Result | None:
    """Gruppen bitgleicher Dateien; None, wenn abgebrochen wurde.

    Unkomprimierte RAW-Dateien einer Kamera sind alle gleich groß. Deshalb entscheidet nach
    der Größe erst eine Stichprobe, welche Dateien ganz gelesen werden.
    """
    result = Result()
    try:
        files = _current_files(catalog, cancelled)
        for step in (_probe, _digest):
            files = _narrow(catalog, files, step, progress, cancelled, result)
    except _Cancelled:
        return None
    for group in _same(files, lambda f: (f.size, f.digest)):
        result.groups.append([f.path for f in group])
    weights = catalog.notes([p for g in result.groups for p in g])
    for group in result.groups:
        group.sort(key=lambda p: (-len(weights.get(p, ())), len(os.path.basename(p)), p))
    result.groups.sort(key=lambda g: g[0])
    return result


def removable(catalog: Catalog, groups: Iterable[list[str]]) -> tuple[list[str], int]:
    """Entbehrliche Kopien und die Zahl derer, die eigene Angaben tragen.

    Bewertung, Farbe, Schlagwörter und Alben hängen am Pfad. Eine Kopie mit Angaben, die der
    ersten Datei der Gruppe fehlen, gilt deshalb nicht als entbehrlich.
    """
    groups = list(groups)
    notes = catalog.notes([p for g in groups for p in g])
    copies, kept = [], 0
    for first, *others in groups:
        for path in others:
            if notes.get(path, set()) <= notes.get(first, set()):
                copies.append(path)
            else:
                kept += 1
    return copies, kept


def _current_files(catalog: Catalog, cancelled) -> list[_File]:
    """Dateien mit mehrfach vorkommender Größe, abgeglichen mit dem Datenträger."""
    rows = [_File(*row) for row in catalog.fingerprints()]
    files, seen = [], set()
    for group in _same(rows, lambda f: f.size):
        for file in group:
            if cancelled():
                raise _Cancelled
            try:
                stat = os.lstat(file.path)
            except OSError:
                continue  # gelöscht oder Laufwerk nicht verbunden
            # Verknüpfungen und zweite Wege zur selben Datei sind keine Kopien: Wer sie
            # löscht, verliert womöglich das einzige Original.
            identity = (stat.st_dev, stat.st_ino)
            if os.path.islink(file.path) or (stat.st_ino and identity in seen):
                continue
            seen.add(identity)
            if (stat.st_size, stat.st_mtime_ns) == (file.size, file.mtime_ns):
                files.append(file)  # sonst seit dem letzten Abgleich geändert
    return files


def _narrow(catalog: Catalog, files: list[_File], step, progress, cancelled, result: Result):
    """Nur Dateien behalten, zu denen es nach diesem Schritt noch ein Gegenstück gibt."""
    groups = _same(files, lambda f: (f.size, f.probe) if step is _digest else f.size)
    candidates = [f for group in groups for f in group]
    name = step.__name__[1:]
    pending = [f for f in candidates if getattr(f, name) is None]
    for number, file in enumerate(pending, 1):
        progress(number, len(pending))
        try:
            value = step(file, cancelled)
            stat = os.stat(file.path)
            if (stat.st_size, stat.st_mtime_ns) != (file.size, file.mtime_ns):
                raise OSError(tr("Datei wurde während des Lesens geändert"))
        except OSError as error:
            log.warning("%s nicht geprüft: %s", file.path, error)
            result.unreadable += 1
            continue
        setattr(file, name, value)
        catalog.save_fingerprint(file.id, file.size, file.mtime_ns, **{name: value})
    return [f for f in candidates if getattr(f, name) is not None]


def _probe(file: _File, cancelled) -> bytes:
    if cancelled():
        raise _Cancelled
    digest = hashlib.sha256()
    with open(file.path, "rb", buffering=0) as stream:
        for start in (0, file.size // 2, max(0, file.size - _SAMPLE)):
            stream.seek(start)
            digest.update(stream.read(_SAMPLE))
    return digest.digest()


def _digest(file: _File, cancelled) -> bytes:
    digest = hashlib.sha256()
    with open(file.path, "rb", buffering=0) as stream:
        while block := stream.read(_BLOCK):
            if cancelled():
                raise _Cancelled
            digest.update(block)
    return digest.digest()


def _same(files: list[_File], key) -> list[list[_File]]:
    groups = defaultdict(list)
    for file in files:
        groups[key(file)].append(file)
    return [g for g in groups.values() if len(g) > 1]


def find_similar(catalog: Catalog, progress: Callable[[int, int], None],
                 cancelled: Callable[[], bool]) -> list[list[str]] | None:
    """Gruppen fast gleicher Bilder und Videos; None, wenn abgebrochen wurde."""
    kept = catalog.kept_pairs()
    rows = catalog.hashes()
    keep = set(ml.without_raw_pairs([p for p, _ in rows]))
    rows = [(p, h) for p, h in rows
            if p in keep and formats.kind(p) != "video" and os.path.exists(p)]
    groups = [[rows[i][0] for i in group] for group in ml.group_duplicates(
        [h for _, h in rows], apart=lambda i, j: frozenset((rows[i][0], rows[j][0])) in kept)]
    try:
        return groups + _similar_videos(catalog, kept, progress, cancelled)
    except _Cancelled:
        return None


def _similar_videos(catalog: Catalog, kept, progress, cancelled) -> list[list[str]]:
    """Schlüsselbilder wählen Paare vor, nur die werden ganz gelesen. Ergebnisse bleiben im Katalog."""
    prints = {p: value for p, value in sorted(catalog.video_prints().items())
              if formats.kind(p) == "video" and os.path.exists(p)}

    def complete(paths, name: str, number: int, read) -> dict[str, bytes]:
        result = {p: prints[p][number] for p in paths if prints[p][number] is not None}
        pending = [p for p in paths if p not in result]
        for count, path in enumerate(pending, 1):
            if cancelled():
                raise _Cancelled
            progress(count, len(pending))
            try:
                value = read(path, cancelled)
            except Exception as error:  # ein defektes Video darf die Suche nicht beenden
                log.warning("%s nicht verglichen: %s", path, error)
                continue
            if value is None:
                raise _Cancelled
            catalog.save_video_print(path, **{name: value})
            result[path] = value
        return result

    keys = complete(prints, "keys", 0, videos.keyframes)
    pairs = [(a, b) for a, b in combinations(keys, 2)
             if frozenset((a, b)) not in kept and videos.maybe_similar(keys[a], keys[b])]
    frames = complete(list(dict.fromkeys(p for pair in pairs for p in pair)), "frames", 1,
                      videos.fingerprint)
    group = {p: [p] for p in frames}
    for a, b in pairs:
        if cancelled():
            raise _Cancelled
        if a in frames and b in frames and group[a] is not group[b] \
                and videos.similar(frames[a], frames[b]):
            group[a] += group[b]
            for path in group[b]:
                group[path] = group[a]
    unique = {id(g): sorted(g) for g in group.values() if len(g) > 1}
    return sorted(unique.values())


@dataclass
class Details:
    """Angaben zu einer Datei, soweit sie für die Wahl zwischen ähnlichen Bildern zählen."""
    path: str
    size: int
    width: int
    height: int
    taken: datetime
    has_time: bool
    source: str  # Herkunft des Datums: "file", "name" oder "mtime"
    camera: str = ""
    lens: str = ""
    located: bool = False
    duration: str = ""  # nur bei Videos, ebenso die nächsten beiden
    seconds: float = 0.0
    rate: str = ""
    notes: frozenset = frozenset()

    @property
    def date_quality(self) -> int:
        if self.source == "mtime":
            return 0
        return 1 + self.has_time + (self.source == "file" and self.has_time)


def read_details(path: str, notes: Iterable[tuple] = ()) -> Details:
    meta = metadata.read(path)
    taken, has_time = metadata.capture(path, meta)
    source = "file" if meta.taken else "name" if metadata.date_from_name(path) else "mtime"
    try:
        width, height = map(int, meta.fields.get("Auflösung", "").split(" × "))
    except ValueError:
        width = height = 0
    return Details(path, os.path.getsize(path), width, height, taken, has_time, source,
                   meta.fields.get("Kamera", ""), meta.fields.get("Objektiv", ""),
                   meta.lat is not None, meta.fields.get("Dauer", ""),
                   meta.duration or 0.0, meta.fields.get("Bildrate", ""), frozenset(notes))


def is_shorter(file: Details, files: list[Details]) -> bool:
    """Umrechnen verändert die Länge um einzelne Bilder, das zählt nicht."""
    return file.seconds < max(f.seconds for f in files) - 0.3


@dataclass
class Advice:
    best: int
    reasons: list[str]
    doubts: list[str]  # was gegen den Vorschlag spricht


def recommend(files: list[Details]) -> Advice:
    """Welche Datei bleiben sollte. Die Kriterien zählen in dieser Reihenfolge."""
    most = max(f.width * f.height for f in files) or 1
    criteria = [
        (tr("RAW-Datei"), lambda f: formats.kind(f.path) == "raw"),
        (tr("längeres Video"), lambda f: not is_shorter(f, files)),
        # Wenige Pixel Unterschied, etwa durch Beschnitt am Rand, entscheiden nicht.
        (tr("höhere Auflösung"), lambda f: min(1.0, round(f.width * f.height / most / 0.95, 3))),
        (tr("genaueres Aufnahmedatum"), lambda f: f.date_quality),
        (tr("Kameradaten"), lambda f: bool(f.camera)),
        (tr("GPS-Koordinaten"), lambda f: f.located),
        (tr("größere Datei"), lambda f: f.size)]
    best = max(range(len(files)), key=lambda i: (
        *(value(files[i]) for _, value in criteria), len(files[i].notes), -i))
    reasons, doubts = [], []
    for name, value in criteria:
        own, others = value(files[best]), [value(f) for f in files if f is not files[best]]
        if any(other > own for other in others):
            if name != tr("größere Datei"):
                doubts.append(tr("{name} bei einer anderen Datei", name=name))
        elif any(other < own for other in others):
            reasons.append(name)
    if any(is_shorter(f, files) for f in files):
        doubts.append(tr("die Videos sind verschieden lang"))
    return Advice(best, reasons, doubts)
