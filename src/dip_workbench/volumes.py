"""Auf welchem Laufwerk ein Ordner liegt, auch wenn es gerade nicht verbunden ist.

Fragt nur die Liste der eingehängten Laufwerke ab. Ein schlafendes oder verschwundenes
Netzlaufwerk kann die Oberfläche deshalb nicht blockieren.
"""

from __future__ import annotations

import ntpath
import os
import re
import subprocess
import sys
from dataclasses import dataclass

from .i18n import tr

_NETWORK = {"smbfs", "nfs", "afpfs", "webdav", "cifs", "smb3", "nfs4", "fuse.sshfs", "9p", "ftp"}
# Hier hängen macOS und Linux externe Laufwerke ein; der Ordner danach ist der Name.
_PLACES = re.compile(r"(/Volumes/[^/]+|/run/media/[^/]+/[^/]+|/media/[^/]+/[^/]+|/mnt/[^/]+)(?=/|$)")


@dataclass(frozen=True)
class Volume:
    mount: str
    name: str
    kind: str  # "internal", "external" oder "network"
    server: str = ""
    connected: bool = True

    @property
    def description(self) -> str:
        text = {"internal": tr("Internes Laufwerk"), "external": tr("Externes Laufwerk"),
                "network": tr("Netzlaufwerk")}[self.kind]
        if self.server:
            text += tr(" auf {server}", server=self.server)
        return text if self.connected else tr("{name} ist nicht verbunden", name=self.name)


def mounted() -> dict[str, tuple[str, str]]:
    """Einhängepunkt -> (Dateisystem, Quelle)."""
    if sys.platform == "win32":
        from PySide6.QtCore import QStorageInfo
        return {v.rootPath().replace("/", "\\"): (bytes(v.fileSystemType()).decode(), v.name())
                for v in QStorageInfo.mountedVolumes()}
    try:
        if sys.platform == "darwin":
            output = subprocess.run(["/sbin/mount"], capture_output=True, text=True, timeout=5).stdout
            return parse_mount(output)
        with open("/proc/mounts", encoding="utf-8") as stream:
            rows = [line.split() for line in stream]
        return {re.sub(r"\\([0-7]{3})", lambda m: chr(int(m[1], 8)), r[1]): (r[2], r[0]) for r in rows}
    except (OSError, subprocess.SubprocessError):
        return {}


def parse_mount(output: str) -> dict[str, tuple[str, str]]:
    return {m[2]: (m[3], m[1]) for m in
            re.finditer(r"^(.*?) on (/.*) \(([^,()]+)[^()]*\)$", output, re.M)}


def parse_hidden(output: str) -> set[str]:
    """Einhängepunkte, die auch der Finder nicht zeigt, z. B. „Recovery“."""
    return set(re.findall(r"^.*? on (/.*) \([^()]*\bnobrowse\b[^()]*\)$", output, re.M))


def drives(system: str) -> list[Volume]:
    """Verbundene Laufwerke zum Durchsehen, das Startlaufwerk zuerst."""
    if sys.platform == "darwin":
        try:
            output = subprocess.run(["/sbin/mount"], capture_output=True, text=True, timeout=5).stdout
        except (OSError, subprocess.SubprocessError):
            output = ""
        return browsable(parse_mount(output), system, parse_hidden(output))
    return browsable(mounted(), system)


def browsable(mounts: dict[str, tuple[str, str]], system: str, hidden: set[str] = frozenset()) -> list[Volume]:
    found = [locate(mount, mounts, system) for mount in mounts
             if mount not in hidden and not os.path.basename(mount).startswith(".")]
    found = [v for v in found if v.mount in mounts and v.kind != "internal" or ntpath.splitdrive(v.mount)[0]]
    if not any(ntpath.splitdrive(v.mount)[0] for v in found):
        found.append(locate("/", mounts, system))
    unique = {v.mount: v for v in found}.values()
    return sorted(unique, key=lambda v: (v.kind != "internal", v.name.casefold()))


def system_name() -> str:
    """Name des Startlaufwerks; macOS verlinkt ihn in /Volumes auf „/“."""
    try:
        with os.scandir("/Volumes") as entries:
            for entry in entries:
                if entry.is_symlink() and os.readlink(entry.path) == "/":
                    return entry.name
    except OSError:
        pass
    return tr("Dieser Computer")


def locate(path: str, mounts: dict[str, tuple[str, str]], system: str = tr("Dieser Computer")) -> Volume:
    if drive := ntpath.splitdrive(path)[0] if re.match(r"[A-Za-z]:|\\\\", path) else "":
        mount = drive + "\\"
        known = next((v for k, v in mounts.items() if k.casefold() == mount.casefold()), None)
        network = drive.startswith("\\\\")
        label = f"{known[1]} ({drive})" if known and known[1] else drive
        kind = "network" if network else "internal" if drive.casefold() == "c:" else "external"
        return Volume(mount, label, kind, connected=network or known is not None)
    place = _PLACES.match(path)
    if not place or place[0] == f"/Volumes/{system}":
        return Volume("/", system, "internal")
    mount = place[0]
    if mount not in mounts:
        return Volume(mount, os.path.basename(mount), "external", connected=False)
    filesystem, source = mounts[mount]
    if filesystem not in _NETWORK:
        return Volume(mount, os.path.basename(mount), "external")
    # „//name@server/freigabe“ oder „server:/pfad“; den Benutzernamen nicht zeigen
    server = re.sub(r"^(\w+:)?//", "", source).split("/")[0].rpartition("@")[2].split(":")[0]
    server = re.sub(r"(\._\w+)*(\.local)?$", "", server)
    return Volume(mount, os.path.basename(mount), "network", server)
