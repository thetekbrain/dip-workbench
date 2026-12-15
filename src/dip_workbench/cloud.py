"""Hochladen über ein installiertes rclone. Zugangsdaten bleiben bei rclone, DIP Workbench speichert davon nichts."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import threading
from collections.abc import Callable
from pathlib import Path

from .i18n import tr

# Programme aus dem Finder bekommen einen kurzen PATH, Homebrew liegt dort nicht
_PLACES = ("/opt/homebrew/bin/rclone", "/usr/local/bin/rclone", str(Path.home() / "bin" / "rclone"))
_TARGET = re.compile(r"^([\w][\w .-]*):(.*)$")


def find() -> str | None:
    """Pfad zu rclone oder None, wenn es nicht installiert ist."""
    if found := shutil.which("rclone"):
        return found
    return next((place for place in _PLACES if Path(place).is_file()), None)


def remotes(rclone: str) -> list[str]:
    """Namen der in rclone eingerichteten Ziele, etwa „pcloud“. Leer, wenn rclone nicht antwortet."""
    try:
        result = subprocess.run([rclone, "listremotes", "--json"], capture_output=True, text=True, timeout=15,
                                stdin=subprocess.DEVNULL)
        return [entry["name"] for entry in json.loads(result.stdout or "[]")]
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError):
        return []


def split(target: str, known: list[str]) -> tuple[str, str] | None:
    """„pcloud:Fotos/Urlaub“ als (Ziel, Ordner), wenn das Ziel in rclone eingerichtet ist."""
    match = _TARGET.match(target.strip())
    if match and match[1] in known:
        return match[1], match[2].strip("/")
    return None


def existing(rclone: str, target: str) -> set[str]:
    """Dateien, die am Ziel schon liegen, als Pfade relativ zum Zielordner. Leer, wenn es den Ordner noch nicht gibt."""
    result = subprocess.run([rclone, "lsf", "-R", "--files-only", target], capture_output=True, text=True,
                            timeout=120, stdin=subprocess.DEVNULL)
    if result.returncode and "not found" not in result.stderr:
        lines = [line for line in result.stderr.strip().splitlines() if line]
        raise RuntimeError(lines[-1] if lines else tr("rclone meldet Fehler {code}", code=result.returncode))
    return {line for line in result.stdout.splitlines() if line}


def make_room(folder: Path, taken: set[str]) -> None:
    """Dateien in `folder` umbenennen, deren Name am Ziel schon vergeben ist: „Bild (2).jpg“ wie beim Export."""
    for path in sorted(p for p in folder.rglob("*") if p.is_file()):
        relative = path.relative_to(folder)
        if relative.as_posix() not in taken:
            continue
        number = 2
        while True:
            candidate = relative.with_name(f"{relative.stem} ({number}){relative.suffix}")
            if candidate.as_posix() not in taken and not (folder / candidate).exists():
                break
            number += 1
        path.rename(folder / candidate)
        taken.add(candidate.as_posix())


def upload(rclone: str, folder: Path, target: str, progress: Callable[[int, int], None],
           cancelled: Callable[[], bool] = lambda: False) -> bool:
    """Inhalt von `folder` nach `target` kopieren, ohne dort etwas zu ersetzen. `progress` bekommt geladene und
    gesamte Bytes.

    Liefert False, wenn abgebrochen wurde. Wirft RuntimeError mit der Meldung von rclone bei einem Fehler.
    """
    make_room(folder, existing(rclone, target))
    # --ignore-existing: selbst wenn inzwischen jemand eine gleichnamige Datei abgelegt hat, bleibt sie unberührt
    process = subprocess.Popen(
        [rclone, "copy", str(folder), target, "--ignore-existing", "--use-json-log", "--stats", "1s",
         "--stats-log-level", "NOTICE", "--log-level", "NOTICE"], stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    messages: list[str] = []

    def watch() -> None:  # in eigenem Faden, damit Abbrechen nicht auf die nächste Zeile wartet
        for line in process.stderr:
            try:
                entry = json.loads(line)
            except ValueError:
                messages.append(line.strip())
                continue
            if stats := entry.get("stats"):
                progress(int(stats.get("bytes") or 0), int(stats.get("totalBytes") or 0))
            elif entry.get("level") in ("error", "critical"):
                messages.append(str(entry.get("msg", "")).strip())
    reader = threading.Thread(target=watch, daemon=True)
    reader.start()
    while process.poll() is None:
        if cancelled():
            process.terminate()
            process.wait()
            return False
        reader.join(0.2)
    reader.join(2)
    if process.returncode:
        raise RuntimeError(messages[-1] if messages else tr("rclone meldet Fehler {code}", code=process.returncode))
    return True


def link(rclone: str, target: str) -> str:
    """Öffentlicher Link zu einem Ordner, wenn der Anbieter das kann. Wirft sonst RuntimeError."""
    result = subprocess.run([rclone, "link", target], capture_output=True, text=True, timeout=60,
                            stdin=subprocess.DEVNULL)
    if result.returncode or not result.stdout.strip():
        lines = [line for line in result.stderr.strip().splitlines() if line]
        raise RuntimeError(lines[-1].split(": ", 2)[-1] if lines else tr("Kein Link erhalten"))
    return result.stdout.strip().splitlines()[-1]
