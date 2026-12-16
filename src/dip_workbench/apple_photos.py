"""Fertig exportierte Dateien an Apple Fotos übergeben.

Läuft über AppleScript (`osascript`), so wie Automator Bilder an Fotos gibt. macOS fragt beim ersten Mal, ob
DIP Workbench Fotos steuern darf. Fotos legt eigene Kopien in seiner Mediathek an, die übergebenen Dateien
bleiben liegen und lassen sich danach löschen.
"""

from __future__ import annotations

import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

from .i18n import tr

APP = Path("/System/Applications/Photos.app")
# Dateien, die Fotos annimmt. PDF nimmt es nicht.
SUFFIXES = {".jpg", ".jpeg", ".png", ".heic", ".heif", ".tif", ".tiff", ".webp", ".avif", ".gif", ".bmp",
            ".dng", ".nef", ".nrw", ".cr2", ".cr3", ".crw", ".arw", ".srf", ".sr2", ".raf", ".orf", ".rw2",
            ".pef", ".srw", ".3fr", ".iiq", ".erf", ".x3f", ".raw",
            ".mov", ".mp4", ".m4v", ".3gp", ".avi"}
_CHUNK = 25  # so viele Dateien je Aufruf, damit Fortschritt und Abbrechen funktionieren
_DENIED = "-1743"  # macOS hat das Steuern von Fotos nicht erlaubt

# Argumente: Albumname (leer für keins), dann die Dateien. So muss nichts in AppleScript eingesetzt werden.
# „skip check duplicates“ heißt: nicht nachfragen, sonst bliebe Fotos bei Doppelten mit einem Dialog stehen.
_SCRIPT = """
on run argv
    set albumName to item 1 of argv
    set theFiles to {}
    repeat with i from 2 to count of argv
        set end of theFiles to (POSIX file (item i of argv)) as alias
    end repeat
    with timeout of 3600 seconds
        tell application "Photos"
            if albumName is "" then
                set imported to import theFiles skip check duplicates true
            else
                if not (exists album albumName) then make new album named albumName
                set imported to import theFiles into album albumName skip check duplicates true
            end if
        end tell
    end timeout
    return count of imported
end run
"""


def available() -> bool:
    return sys.platform == "darwin" and APP.exists()


def accepts(path: str | Path) -> bool:
    return Path(path).suffix.lower() in SUFFIXES


def send(groups: list[tuple[str, list[Path]]], progress: Callable[[int, int], None] = lambda *a: None,
         cancelled: Callable[[], bool] = lambda: False) -> int:
    """Gruppen [(Album, Dateien), …] an Fotos geben, ein leerer Albumname legt kein Album an.

    Liefert, wie viele Dateien Fotos übernommen hat. Fehler von Fotos oder macOS kommen als RuntimeError.
    """
    total, done, imported = sum(len(files) for _, files in groups), 0, 0
    for album, files in groups:
        for start in range(0, len(files), _CHUNK):
            if cancelled():
                return imported
            chunk = [str(f) for f in files[start:start + _CHUNK]]
            result = subprocess.run(["osascript", "-", album.strip(), *chunk], input=_SCRIPT,
                                    capture_output=True, text=True)
            if result.returncode:
                if _DENIED in result.stderr:
                    raise RuntimeError(tr("macOS erlaubt DIP Workbench nicht, Fotos zu steuern. Du erlaubst es in "
                                          "den Systemeinstellungen unter Datenschutz & Sicherheit › Automation."))
                raise RuntimeError(tr("Fotos hat die Dateien nicht übernommen: {error}",
                                      error=result.stderr.strip() or result.returncode))
            imported += int(result.stdout.strip() or 0)
            done += len(chunk)
            progress(done, total)
    return imported
