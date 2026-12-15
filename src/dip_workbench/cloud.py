"""Hochladen über ein installiertes rclone. Zugangsdaten bleiben bei rclone, DIP Workbench speichert davon nichts."""

from __future__ import annotations

import json
import os
import re
import shlex
import shutil
import subprocess
import tempfile
import threading
from collections.abc import Callable
from dataclasses import dataclass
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


def remote_types(rclone: str) -> dict[str, str]:
    """In rclone eingerichtete Ziele mit ihrer Art, etwa {"pcloud": "pcloud"}. Leer, wenn rclone nicht antwortet."""
    try:
        result = subprocess.run([rclone, "listremotes", "--json"], capture_output=True, text=True, timeout=15,
                                stdin=subprocess.DEVNULL)
        return {entry["name"]: entry.get("type", "") for entry in json.loads(result.stdout or "[]")}
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError, AttributeError):
        return {}


def remotes(rclone: str) -> list[str]:
    """Namen der in rclone eingerichteten Ziele, etwa „pcloud“."""
    return list(remote_types(rclone))


# --- Ziele einrichten --------------------------------------------------------

@dataclass(frozen=True)
class Field:
    """Ein Feld im Formular zum Einrichten. `kind`: text, password, number, check oder choice."""
    key: str
    label: str
    kind: str = "text"
    default: str = ""
    required: bool = False
    placeholder: str = ""  # kurzes Beispiel im leeren Feld
    hint: str = ""  # Erklärung als Tooltip
    choices: tuple[tuple[str, str], ...] = ()  # (Wert für rclone, Beschriftung)


@dataclass(frozen=True)
class Provider:
    key: str  # Art in rclone
    title: str
    fields: tuple[Field, ...] = ()
    browser: bool = False  # Anmeldung im Browser statt Formular


def _server(port: int) -> tuple[Field, ...]:
    return (Field("host", tr("Server"), required=True, placeholder="ftp.example.com",
                  hint=tr("Name oder Adresse des Servers, ohne ftp:// davor")),
            Field("port", tr("Port"), "number", str(port)),
            Field("user", tr("Benutzer")),
            Field("pass", tr("Passwort"), "password"))


PROVIDERS = (
    Provider("ftp", "FTP", _server(21) + (
        Field("explicit_tls", tr("Verschlüsselt (FTPS)"), "check", "true",
              hint=tr("Die meisten Anbieter können das. Ohne Verschlüsselung gehen Passwort und Fotos lesbar "
                      "durchs Netz.")),)),
    Provider("sftp", "SFTP (SSH)", _server(22) + (
        Field("key_file", tr("SSH-Schlüssel"), placeholder="~/.ssh/id_ed25519",
              hint=tr("Pfad zur Schlüsseldatei. Leer lassen, wenn du dich mit Passwort oder über den "
                      "ssh-agent anmeldest.")),)),
    Provider("webdav", "WebDAV", (
        Field("url", tr("Adresse"), required=True, placeholder="https://cloud.example.com/remote.php/dav/files/name/",
              hint=tr("Die WebDAV-Adresse steht bei Nextcloud unten links unter „Dateien-Einstellungen“.")),
        Field("vendor", tr("Server"), "choice", "nextcloud",
              choices=(("nextcloud", "Nextcloud"), ("owncloud", "ownCloud"), ("other", tr("Anderer WebDAV-Server")))),
        Field("user", tr("Benutzer")),
        Field("pass", tr("Passwort"), "password"))),
    Provider("pcloud", "pCloud", browser=True),
    Provider("drive", "Google Drive", browser=True),
    Provider("dropbox", "Dropbox", browser=True),
    Provider("onedrive", "Microsoft OneDrive", browser=True),
)
_NAME = re.compile(r"^[A-Za-z0-9_][A-Za-z0-9_.-]{0,39}$")


def suggest_name(provider: Provider, known) -> str:
    """Freier Name für ein neues Ziel: „ftp“, sonst „ftp2“, „ftp3“ …"""
    base, number = provider.key, 2
    name = base
    while name in known:
        name, number = f"{base}{number}", number + 1
    return name


def name_problem(name: str, known) -> str:
    """Warum `name` als Name für ein neues Ziel nicht geht, oder "" wenn er passt."""
    if not _NAME.match(name):
        return tr("Der Name darf nur Buchstaben ohne Umlaute, Ziffern, Punkt, Bindestrich und Unterstrich enthalten.")
    if name in known:
        return tr("Ein Ziel mit diesem Namen gibt es schon.")
    return ""


def _obscure(rclone: str, secret: str) -> str:
    """Passwort so, wie rclone es speichert. Über die Standardeingabe, damit es nicht in der Prozessliste steht."""
    result = subprocess.run([rclone, "obscure", "-"], input=secret, capture_output=True, text=True, timeout=15)
    if result.returncode or not result.stdout.strip():
        raise RuntimeError(_last_line(result.stderr) or tr("rclone meldet Fehler {code}", code=result.returncode))
    return result.stdout.strip()


_PREFIX = re.compile(r"^\d{4}/\d\d/\d\d \d\d:\d\d:\d\d \w+\s*: ")
_NOISE = re.compile(r'Failed to create file system for "[^"]*": |NewFs: |failed to make \w+ connection to "[^"]*": ')


def _last_line(text: str) -> str:
    """Letzte Meldung von rclone, ohne Datum, Stufe und technische Vorsätze."""
    lines = [line for line in text.strip().splitlines() if line.strip()]
    return _NOISE.sub("", _PREFIX.sub("", lines[-1])).strip() if lines else ""


def create(rclone: str, name: str, provider: Provider, values: dict[str, str],
           cancelled: Callable[[], bool] = lambda: False) -> bool:
    """Ziel in rclone anlegen. Bei Diensten mit Anmeldung im Browser öffnet rclone ihn selbst und wartet.

    Liefert False, wenn abgebrochen wurde; dann bleibt nichts zurück. Wirft RuntimeError bei einem Fehler.
    """
    arguments = []
    for field in provider.fields:
        value = values.get(field.key, "").strip() if field.kind != "password" else values.get(field.key, "")
        if not value:
            continue
        if field.kind == "password":
            value = _obscure(rclone, value)
        elif field.key == "key_file":
            value = str(Path(value).expanduser())
        arguments.append(f"{field.key}={value}")
    process = subprocess.Popen([rclone, "config", "create", name, provider.key, *arguments, "--no-obscure"],
                               stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    errors: list[str] = []
    reader = threading.Thread(target=lambda: errors.extend(process.stderr), daemon=True)
    reader.start()
    while process.poll() is None:
        if cancelled():
            process.terminate()
            process.wait()
            delete(rclone, name)  # falls rclone schon etwas geschrieben hat
            return False
        reader.join(0.2)
    reader.join(2)
    if process.returncode:
        raise RuntimeError(_last_line("".join(errors)) or tr("rclone meldet Fehler {code}", code=process.returncode))
    return True


def check(rclone: str, name: str) -> None:
    """Verbindung zu einem Ziel prüfen. Wirft RuntimeError mit der Meldung von rclone, wenn es nicht klappt."""
    try:
        result = subprocess.run([rclone, "lsf", "--max-depth", "1", "--dirs-only", f"{name}:",
                                 "--contimeout", "15s", "--timeout", "30s", "--low-level-retries", "1",
                                 "--retries", "1"], capture_output=True, text=True, timeout=60,
                                stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        raise RuntimeError(tr("Keine Antwort vom Server.")) from None
    if result.returncode:
        raise RuntimeError(_last_line(result.stderr) or tr("rclone meldet Fehler {code}", code=result.returncode))


def delete(rclone: str, name: str) -> None:
    """Ziel aus rclone entfernen. Die Dateien beim Anbieter bleiben unberührt."""
    subprocess.run([rclone, "config", "delete", name], capture_output=True, timeout=15, stdin=subprocess.DEVNULL)


def configure_in_terminal(rclone: str) -> None:
    """`rclone config` im Terminal öffnen, für Anbieter, die DIP Workbench nicht selbst einrichtet."""
    script = Path(tempfile.mkdtemp(prefix="dip-workbench-")) / "rclone-einrichten.command"
    script.write_text(f"#!/bin/sh\nexec {shlex.quote(rclone)} config\n")
    os.chmod(script, 0o700)
    subprocess.run(["open", str(script)], check=False, timeout=15)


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
        raise RuntimeError(_last_line(result.stderr) or tr("Kein Link erhalten"))
    return result.stdout.strip().splitlines()[-1]
