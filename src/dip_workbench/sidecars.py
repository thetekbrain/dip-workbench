"""Begleitdateien neben Fotos und Videos: Sprachnotizen und XMP.

Kameras wie die von Nikon legen eine Sprachnotiz mit demselben Namen neben das Foto (`DSC_1234.WAV` neben
`DSC_1234.NEF`), Lightroom und andere eine XMP-Datei (`DSC_1234.xmp` oder `DSC_1234.NEF.xmp`). Die Verknüpfung ist nur
der Name. Benennt, verschiebt oder löscht DIP Workbench eine Datei, gehen ihre Begleitdateien deshalb mit.

Eine Begleitdatei mit dem Namen ohne Endung (`DSC_1234.WAV`) teilen sich alle Dateien dieser Aufnahme, etwa RAW und
JPG. Sie geht erst mit, wenn keine Datei der Aufnahme im alten Ordner zurückbleibt. Eine mit dem vollen Namen
(`DSC_1234.NEF.xmp`) gehört nur zu dieser einen Datei. Überschrieben wird nie etwas.
"""

from __future__ import annotations

import logging
import os
import shutil
from pathlib import Path

from . import formats

log = logging.getLogger(__name__)

SUFFIXES = {".wav", ".m4a", ".xmp"}  # Sprachnotizen und Metadaten


class _Folder:
    """Inhalt eines Ordners, einmal gelesen: Name ohne Endung (klein) → Dateinamen."""

    def __init__(self, folder: Path):
        self.by_stem: dict[str, list[str]] = {}
        try:
            names = os.listdir(folder)
        except OSError:
            names = []
        for name in names:
            self.by_stem.setdefault(Path(name).stem.casefold(), []).append(name)


class Finder:
    """Findet Begleitdateien; liest jeden Ordner nur einmal."""

    def __init__(self):
        self._folders: dict[Path, _Folder] = {}

    def _folder(self, folder: Path) -> _Folder:
        if folder not in self._folders:
            self._folders[folder] = _Folder(folder)
        return self._folders[folder]

    def own(self, path: str | Path) -> list[Path]:
        """Begleitdateien nur dieser Datei, etwa „DSC_1234.NEF.xmp“."""
        path = Path(path)
        names = self._folder(path.parent).by_stem.get(path.name.casefold(), [])
        return [path.parent / n for n in names if Path(n).suffix.casefold() in SUFFIXES]

    def shared(self, path: str | Path) -> list[Path]:
        """Begleitdateien der Aufnahme, etwa „DSC_1234.WAV“."""
        path = Path(path)
        names = self._folder(path.parent).by_stem.get(path.stem.casefold(), [])
        return [path.parent / n for n in names if Path(n).suffix.casefold() in SUFFIXES]

    def media(self, path: str | Path) -> list[Path]:
        """Fotos und Videos derselben Aufnahme im selben Ordner, die Datei selbst eingeschlossen."""
        path = Path(path)
        names = self._folder(path.parent).by_stem.get(path.stem.casefold(), [])
        return [path.parent / n for n in names if formats.kind(n)]


def _key(path: str | Path) -> str:
    return os.path.normcase(str(path)).casefold()


def plan(moves: list[tuple[str, str]], finder: Finder | None = None, copy: bool = False) -> list[tuple[str, str]]:
    """Begleitdateien, die mit diesen Umbenennungen oder Verschiebungen mitgehen: [(alt, neu), …].

    Geht auch, wenn die Dateien schon umgezogen sind: Was dann noch im alten Ordner liegt, bleibt dort.
    Beim Kopieren gehen geteilte Begleitdateien immer mit, das Original behält seine ja.
    """
    finder = finder or Finder()
    leaving = {_key(old) for old, _ in moves}
    result, seen = [], set()
    # Bekommen RAW und JPG verschiedene Namen, folgt die gemeinsame Notiz dem RAW
    for old, new in sorted(moves, key=lambda move: formats.kind(move[0]) != "raw"):
        old_path, new_path = Path(old), Path(new)
        for companion in finder.own(old):
            rest = companion.name[len(old_path.name):]  # „.xmp“
            result.append((companion, new_path.with_name(new_path.name + rest)))
        for companion in finder.shared(old):
            if _key(companion) in seen:
                continue
            if not copy and any(_key(m) not in leaving for m in finder.media(old)):
                continue  # eine andere Datei der Aufnahme bleibt hier und behält sie
            seen.add(_key(companion))
            result.append((companion, new_path.with_name(new_path.stem + companion.suffix)))
    return [(str(a), str(b)) for a, b in result if _key(a) != _key(b)]


def orphaned(paths: list[str], finder: Finder | None = None) -> list[str]:
    """Begleitdateien, die übrig blieben, wenn diese Dateien weg sind; sie gehen mit in den Papierkorb."""
    return [old for old, _ in plan([(p, os.path.join(os.path.dirname(p), "\0gone")) for p in paths], finder)]


def move(moves: list[tuple[str, str]], copy: bool = False) -> list[str]:
    """Begleitdateien mitnehmen, nachdem die Dateien selbst schon umgezogen sind. Liefert die Ziele.

    Klappt es bei einer nicht oder ist das Ziel schon belegt, bleibt sie, wo sie ist: Die Datei selbst ist dann trotzdem
    umbenannt, und nichts geht verloren.
    """
    done = []
    for old, new in moves:
        if os.path.lexists(new):
            log.info("%s bleibt, %s gibt es schon", old, new)
            continue
        try:
            (shutil.copy2 if copy else shutil.move)(old, new)
            done.append(new)
        except OSError as error:
            log.warning("%s nicht mitgenommen: %s", old, error)
    return done


