"""Miniaturen im Hintergrund erzeugen und auf der Platte zwischenspeichern."""

from __future__ import annotations

import hashlib
import logging
import os
import shutil
import tempfile
import time
from collections import OrderedDict, deque
from pathlib import Path

from PIL import Image
from PySide6.QtCore import QObject, Signal
from PySide6.QtGui import QImage, QPixmap

from .. import formats
from .common import Tasks, for_screen, to_qimage, turn_qimage

log = logging.getLogger(__name__)
SIZE = 512
_MEMORY_ITEMS = 1000
_MIN_DISK = 2 * 1024**3
_BYTES_PER_FILE = 64 * 1024
_FREE_RESERVE = 1024**3


def _disk_limit(count: int) -> int:
    return max(_MIN_DISK, count * _BYTES_PER_FILE)


def _touch(cached: Path) -> None:
    """Benutzte Miniaturen jünger machen: Aufgeräumt wird, was am längsten nicht gebraucht wurde."""
    try:
        if time.time() - cached.stat().st_mtime > 86400:  # höchstens einmal am Tag schreiben
            os.utime(cached)
    except OSError:
        pass


def _move_files(old: Path, new: Path) -> None:
    # Einzeln, damit das Raster währenddessen weiter aus beiden Orten bedient wird. Fehlt etwas, entsteht es neu.
    for file in old.glob("*/*.jpg"):
        target = new / file.parent.name / file.name
        try:
            target.parent.mkdir(exist_ok=True)
            if not target.exists():
                shutil.move(file, target)
        except OSError as error:
            log.debug("Miniatur nicht verschoben: %s", error)
    shutil.rmtree(old, ignore_errors=True)


class Thumbnails(QObject):
    ready = Signal(str)

    def __init__(self, cache_dir: Path, parent=None, *, library_size=None):
        super().__init__(parent)
        self._dir = cache_dir
        self._dir.mkdir(parents=True, exist_ok=True)
        self._workers = max(2, (os.cpu_count() or 4) - 2)
        self._tasks = Tasks(self, self._workers)
        self._memory: OrderedDict[str, QPixmap | None] = OrderedDict()
        self._pending: set[str] = set()
        self._visible = deque()
        self._ahead = deque()
        self._generation = 0
        self.revision = 0  # steigt, wenn das Raster seine Wünsche neu stellen muss
        self.turns: dict[str, int] = {}  # Drehung aus dem Katalog je Datei, vom Hauptfenster geteilt
        self._library_size = library_size
        self.prune()

    def get(self, path: str) -> QPixmap | None:
        """Einzelanforderung, etwa für Karte oder Betrachter."""
        if path not in self._memory and path not in self._pending:
            self._start(path, 1)
        return self.lookup(path)

    def lookup(self, path: str) -> QPixmap | None:
        if path in self._memory:
            self._memory.move_to_end(path)
            return self._memory[path]
        return None

    def request_grid(self, visible: list[str], ahead: list[str]) -> None:
        # Nur laufende Aufträge liegen im Pool. Der nächste Bildausschnitt ersetzt den Rest.
        self._visible = deque(visible)
        self._ahead = deque(ahead)
        self._dispatch()

    def _dispatch(self) -> None:
        # Beim Vorausladen die Hälfte der Plätze für neu sichtbare Dateien freihalten.
        for queue, limit in ((self._visible, self._workers), (self._ahead, self._workers // 2)):
            while queue and len(self._pending) < limit:
                path = queue.popleft()
                if path not in self._memory and path not in self._pending:
                    self._start(path, 0)

    def _start(self, path: str, priority: int) -> None:
        self._pending.add(path)
        generation = self._generation

        def finished(image):
            if generation != self._generation:
                return
            self._pending.discard(path)
            self._memory[path] = (QPixmap.fromImage(turn_qimage(image, self.turns.get(path, 0)))
                                  if image is not None else None)
            while len(self._memory) > _MEMORY_ITEMS:
                self._memory.popitem(last=False)
            self.ready.emit(path)
            self._dispatch()

        self._tasks.run(lambda: self._load(path), finished, lambda _: finished(None), priority)

    def failed(self, path: str) -> bool:
        return path in self._memory and self._memory[path] is None

    def drop_pending(self) -> None:
        """Offene Aufträge verwerfen, z. B. beim Ordnerwechsel."""
        self._generation += 1
        self.revision += 1
        self._visible.clear()
        self._ahead.clear()
        self._pending.clear()

    @property
    def folder(self) -> Path:
        return self._dir

    def move_to(self, folder: Path) -> None:
        """Ab sofort dort speichern und vorhandene Miniaturen im Hintergrund mitnehmen."""
        old, self._dir = self._dir, folder
        folder.mkdir(parents=True, exist_ok=True)
        self.drop_pending()
        self._tasks.run(lambda: _move_files(old, folder), priority=-1)

    def invalidate(self, path: str) -> None:
        self._memory.pop(path, None)
        self.revision += 1

    def shutdown(self) -> None:
        self.drop_pending()
        self._tasks.shutdown()

    def _cache_path(self, path: str) -> Path:
        stat = os.stat(path)
        key = hashlib.sha1(f"{path}|{stat.st_size}|{stat.st_mtime_ns}|{SIZE}".encode()).hexdigest()
        return self._dir / key[:2] / f"{key}.jpg"

    def _load(self, path: str) -> QImage:
        cached = self._cache_path(path)
        if cached.is_file():
            image = QImage(str(cached))
            if not image.isNull():
                _touch(cached)
                return for_screen(image)
        im = formats.load(path, SIZE)
        try:
            self._save(cached, im)
        except OSError as error:
            log.debug("Miniatur nicht gespeichert: %s", error)
        return for_screen(to_qimage(im))

    def prepare(self, path: str, image: Image.Image | None) -> None:
        """Im Abgleich auf der Platte ergänzen, ohne den Arbeitsspeicher des Rasters zu füllen."""
        try:
            cached = self._cache_path(path)
            if cached.is_file() or shutil.disk_usage(self._dir).free < _FREE_RESERVE:
                return
            if image is None:
                image = formats.load(path, SIZE)
            else:
                image = image.copy()
                image.thumbnail((SIZE, SIZE), Image.Resampling.LANCZOS)
            self._save(cached, image)
        except Exception as error:
            log.debug("Miniatur nicht vorbereitet: %s", error)

    @staticmethod
    def _save(cached: Path, im: Image.Image) -> None:
        if im.mode == "RGBA":
            background = Image.new("RGB", im.size, (128, 128, 128))
            background.paste(im, mask=im.getchannel("A"))
            im = background
        cached.parent.mkdir(exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=cached.parent, delete=False) as handle:
            temporary = Path(handle.name)
        try:
            im.save(temporary, "JPEG", quality=85)
            os.replace(temporary, cached)
        finally:
            temporary.unlink(missing_ok=True)

    def prune(self) -> None:
        self._tasks.run(self._prune, priority=-1)

    def _prune(self) -> None:
        """Älteste Miniaturen löschen, wenn der Zwischenspeicher zu groß wird."""
        limit = _disk_limit(self._library_size() if self._library_size else 0)
        files = []
        for path in self._dir.glob("*/*.jpg"):
            try:
                stat = path.stat()
            except FileNotFoundError:
                continue
            files.append((stat.st_mtime, stat.st_size, path))
        total = sum(size for _, size, _ in files)
        if total <= limit:
            return
        for _, size, file in sorted(files):
            if total <= limit * 0.9:
                break
            file.unlink(missing_ok=True)
            total -= size
