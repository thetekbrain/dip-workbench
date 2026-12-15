"""Fehlendes Aufnahmedatum aus dem Dateinamen in die Datei schreiben.

Der einzige Teil von DIP Workbench, der Bilddateien verändert. Bild- und Tondaten bleiben Byte für
Byte erhalten, ein vorhandenes Aufnahmedatum wird nie ersetzt.
"""

from __future__ import annotations

import os
import shutil
import struct
import uuid
from datetime import datetime
from pathlib import Path

from PIL import Image

from . import metadata
from .i18n import tr

JPEG = (".jpg", ".jpeg", ".jpe")
VIDEO = (".mp4", ".mov", ".m4v")
_EXIF_HEADER = b"Exif\x00\x00"
_EXIF_IFD, _ORIGINAL, _DIGITIZED, _MAKER_NOTE = 0x8769, 0x9003, 0x9004, 0x927C
# Sekunden zwischen dem MP4-Nullpunkt (1904) und dem Unix-Nullpunkt (1970)
_MP4_EPOCH = 2082844800
_CONTAINERS = (b"moov", b"trak", b"mdia")
_HEADERS = (b"mvhd", b"tkhd", b"mdhd")


def writable(path: str | Path) -> bool:
    return Path(path).suffix.lower() in JPEG + VIDEO


def missing_date(path: str | Path) -> tuple[datetime, bool] | None:
    """(Datum, Uhrzeit bekannt) aus dem Namen, wenn die Datei selbst kein Datum trägt."""
    found = metadata.date_from_name(path)
    return found if found and metadata.read(path).taken is None else None


def write(path: str, taken: datetime) -> None:
    """Datum eintragen und durch erneutes Lesen prüfen; bei Fehlern bleibt alles beim Alten."""
    if metadata.read(path).taken is not None:
        raise ValueError(tr("Die Datei hat schon ein Aufnahmedatum"))
    suffix = Path(path).suffix.lower()
    if suffix in JPEG:
        _write_jpeg(path, taken)
    elif suffix in VIDEO:
        _write_video(path, taken)
    else:
        raise ValueError(tr("In diesen Dateityp kann kein Datum geschrieben werden"))


def _check(path: str, taken: datetime) -> None:
    if metadata.read(path).taken != taken:
        raise ValueError(tr("Das Datum ließ sich nicht eintragen"))


def _write_jpeg(path: str, taken: datetime) -> None:
    data = jpeg_with_date(Path(path).read_bytes(), taken)
    # In die bestehende Datei schreiben, damit Finder-Tags und Rechte erhalten bleiben. Die
    # Sicherung liegt daneben, falls dabei etwas schiefgeht.
    backup = Path(path).with_name(f".{uuid.uuid4().hex}.sicherung")
    shutil.copyfile(path, backup)
    try:
        _overwrite(path, data)
        _check(path, taken)
    except BaseException:
        _overwrite(path, backup.read_bytes())
        backup.unlink()
        raise
    backup.unlink()


def _overwrite(path: str, data: bytes) -> None:
    with open(path, "r+b") as stream:
        stream.write(data)
        stream.truncate()
        stream.flush()
        os.fsync(stream.fileno())


def jpeg_with_date(data: bytes, taken: datetime) -> bytes:
    if data[:2] != b"\xff\xd8":
        raise ValueError(tr("Keine JPEG-Datei"))
    position = insert = 2
    old = None  # (Anfang, Ende) des vorhandenen EXIF-Blocks
    while position + 4 <= len(data) and data[position] == 0xFF:
        marker = data[position + 1]
        if marker == 0xFF:  # Füllbyte
            position += 1
            continue
        if marker == 0xDA or not 0xC0 <= marker <= 0xFE:
            break
        end = position + 2 + int.from_bytes(data[position + 2:position + 4])
        if marker == 0xE0 and position == insert:
            insert = end  # EXIF gehört hinter den JFIF-Block
        if marker == 0xE1 and data[position + 4:position + 10] == _EXIF_HEADER:
            old = (position, end)
            break
        position = end
    exif = Image.Exif()
    if old:
        exif.load(data[old[0] + 4:old[1]])
    details = dict(exif.get_ifd(_EXIF_IFD))
    if _MAKER_NOTE in details:
        raise ValueError(tr("Die Datei enthält Herstellerdaten, die dabei beschädigt würden"))
    details[_ORIGINAL] = details[_DIGITIZED] = taken.strftime("%Y:%m:%d %H:%M:%S")
    for tag in [0x8825, 0xA005]:  # GPS und Interop sonst nur als toter Verweis
        if tag in exif and (block := dict(exif.get_ifd(tag))):
            exif[tag] = block
    exif[_EXIF_IFD] = details
    block = _EXIF_HEADER + exif.tobytes().removeprefix(_EXIF_HEADER)
    if len(block) > 65533:
        raise ValueError(tr("Die vorhandenen Metadaten sind zu groß"))
    segment = b"\xff\xe1" + (len(block) + 2).to_bytes(2) + block
    start, end = old or (insert, insert)
    return data[:start] + segment + data[end:]


def _write_video(path: str, taken: datetime) -> None:
    seconds = int(taken.astimezone().timestamp()) + _MP4_EPOCH
    with open(path, "r+b") as stream:
        fields = list(_empty_dates(stream, 0, os.path.getsize(path)))
        if not fields:
            raise ValueError(tr("Kein Platz für das Datum in dieser Videodatei"))
        before = []
        try:
            for position, width in fields:
                stream.seek(position)
                before.append((position, stream.read(width)))
                stream.seek(position)
                stream.write(seconds.to_bytes(width))
            stream.flush()
            os.fsync(stream.fileno())
            _check(path, taken)
        except BaseException:
            for position, old in before:
                stream.seek(position)
                stream.write(old)
            raise


def _empty_dates(stream, start: int, end: int):
    """(Position, Breite) der nicht gesetzten Datumsfelder in mvhd, tkhd und mdhd."""
    position = start
    while position + 8 <= end:
        stream.seek(position)
        size, kind = struct.unpack(">I4s", stream.read(8))
        header = 8
        if size == 1:
            size, header = int.from_bytes(stream.read(8)), 16
        elif size == 0:
            size = end - position
        if size < header or position + size > end:
            return  # beschädigt
        if kind in _CONTAINERS:
            yield from _empty_dates(stream, position + header, position + size)
        elif kind in _HEADERS:
            width = 8 if stream.read(1) == b"\x01" else 4
            for field in (position + header + 4, position + header + 4 + width):
                stream.seek(field)
                if int.from_bytes(stream.read(width)) in (0, _MP4_EPOCH):
                    yield field, width
        position += size
