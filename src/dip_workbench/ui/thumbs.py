"""Miniaturen im Hintergrund erzeugen und auf der Platte zwischenspeichern."""

from __future__ import annotations

import hashlib
import os
from collections import OrderedDict
from pathlib import Path

from PIL import Image
from PySide6.QtCore import QObject, Signal
from PySide6.QtGui import QImage, QPixmap

from .. import formats
from .common import Tasks, to_qimage

SIZE = 512
_MEMORY_ITEMS = 1000
_DISK_LIMIT = 2 * 1024**3


class Thumbnails(QObject):
    ready = Signal(str)

    def __init__(self, cache_dir: Path, parent=None):
        super().__init__(parent)
        self._dir = cache_dir
        self._dir.mkdir(parents=True, exist_ok=True)
        self._tasks = Tasks(self, max(2, (os.cpu_count() or 4) - 2))
        self._memory: OrderedDict[str, QPixmap | None] = OrderedDict()
        self._pending: set[str] = set()
        self._generation = 0
        self._sequence = 0
        self._tasks.run(self._prune)

    def get(self, path: str) -> QPixmap | None:
        """Miniatur, falls vorhanden; sonst None und im Hintergrund laden."""
        if path in self._memory:
            self._memory.move_to_end(path)
            return self._memory[path]
        if path not in self._pending:
            self._pending.add(path)
            self._sequence += 1  # zuletzt Angefordertes zuerst: das ist gerade sichtbar
            generation = self._generation
            self._tasks.run(lambda: self._load(path, generation),
                            lambda image: self._store(path, image),
                            lambda _: self._store(path, None), self._sequence)
        return None

    def failed(self, path: str) -> bool:
        return path in self._memory and self._memory[path] is None

    def drop_pending(self) -> None:
        """Offene Aufträge verwerfen, z. B. beim Ordnerwechsel."""
        self._generation += 1
        self._tasks.pool.clear()
        self._pending.clear()

    def invalidate(self, path: str) -> None:
        self._memory.pop(path, None)

    def shutdown(self) -> None:
        self._generation += 1
        self._tasks.shutdown()

    def _store(self, path: str, image) -> None:
        self._pending.discard(path)
        if image is False:  # verworfen, wird bei Bedarf neu angefordert
            return
        self._memory[path] = QPixmap.fromImage(image) if image is not None else None
        while len(self._memory) > _MEMORY_ITEMS:
            self._memory.popitem(last=False)
        self.ready.emit(path)

    def _load(self, path: str, generation: int) -> QImage | bool:
        if generation != self._generation:
            return False
        stat = os.stat(path)
        key = hashlib.sha1(f"{path}|{stat.st_size}|{stat.st_mtime_ns}|{SIZE}".encode()).hexdigest()
        cached = self._dir / key[:2] / f"{key}.jpg"
        if cached.is_file():
            image = QImage(str(cached))
            if not image.isNull():
                return image
        im = formats.load(path, SIZE)
        if im.mode == "RGBA":
            background = Image.new("RGB", im.size, (128, 128, 128))
            background.paste(im, mask=im.getchannel("A"))
            im = background
        cached.parent.mkdir(exist_ok=True)
        temporary = cached.with_suffix(f".{os.getpid()}-{id(im)}.tmp")
        im.save(temporary, "JPEG", quality=85)
        os.replace(temporary, cached)
        return to_qimage(im)

    def _prune(self) -> None:
        """Älteste Miniaturen löschen, wenn der Zwischenspeicher zu groß wird."""
        files = [(f.stat().st_mtime, f.stat().st_size, f) for f in self._dir.glob("*/*.jpg")]
        total = sum(size for _, size, _ in files)
        if total <= _DISK_LIMIT:
            return
        for _, size, file in sorted(files):
            if total <= _DISK_LIMIT * 0.8:
                break
            file.unlink(missing_ok=True)
            total -= size
