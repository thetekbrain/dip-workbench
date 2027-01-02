"""Scharfe Kanten der gezeigten Bilder im Hintergrund berechnen und als farbige Masken bereithalten.

Gerechnet wird immer nur ein Bild zur selben Zeit. Je Ansicht bleibt nur der letzte Wunsch stehen, und vor dem Start
wird geprüft, ob sie das Bild noch zeigt. Beim schnellen Blättern entsteht so keine Warteschlange.
"""

from __future__ import annotations

import weakref
from collections import OrderedDict
from dataclasses import dataclass

import numpy as np
from PySide6.QtCore import QObject, Signal
from PySide6.QtGui import QColor, QImage, QPainter, QPixmap
from shiboken6 import isValid

from .. import peaking
from .common import Tasks
from .theme import PEAKING

_KEPT = 6  # fertige Masken zum Zurückblättern, je 100 Megapixel rund 17 MB


@dataclass
class Overlay:
    """Maske in mehreren Größen, mit 1 Bit je Pixel, und der gefärbte Anteil."""

    levels: list[QImage]  # die erste so groß wie das Bild, jede weitere halb so groß
    share: float

    @property
    def empty(self) -> bool:
        return self.share < peaking.NOTHING


def _bitmap(mask: np.ndarray) -> QImage:
    bits = np.packbits(mask, axis=1)
    bits = np.pad(bits, ((0, 0), (0, -bits.shape[1] % 4)))  # Zeilen auf 4 Byte, wie Qt es verlangt
    image = QImage(bits.data, mask.shape[1], mask.shape[0], bits.shape[1], QImage.Format.Format_Mono)
    image.setColorTable([0, QColor(PEAKING).rgba()])
    return image.copy()


def analyze(image: QImage) -> Overlay:
    if image.hasAlphaChannel():
        # Durchsichtiges auf mittleres Grau legen, sonst verschwänden schwarze Linien auf durchsichtigem Grund
        flat = QImage(image.size(), QImage.Format.Format_RGB32)
        flat.fill(QColor(128, 128, 128))
        painter = QPainter(flat)
        painter.drawImage(0, 0, image)
        painter.end()
        image = flat
    gray = image.convertToFormat(QImage.Format.Format_Grayscale8)
    pixels = np.frombuffer(gray.constBits(), np.uint8).reshape(gray.height(), gray.bytesPerLine())[:, :gray.width()]
    mask = peaking.sharp_edges(pixels)
    return Overlay([_bitmap(level) for level in peaking.levels(mask)], float(mask.mean()))


class Peaking(QObject):
    ready = Signal(object, object)  # Schlüssel des Bilds, Overlay oder None nach einem Fehler

    def __init__(self, parent: QObject | None = None):
        super().__init__(parent)
        self._tasks = Tasks(self, 1)
        self._cache: OrderedDict[int, Overlay] = OrderedDict()
        self._wanted: dict[tuple[int, str], tuple[weakref.ref, int, QPixmap]] = {}
        self._running: int | None = None

    def get(self, key: int) -> Overlay | None:
        if key in self._cache:
            self._cache.move_to_end(key)
        return self._cache.get(key)

    def request(self, view, slot: str, key: int, pixmap: QPixmap) -> None:
        """Die Ansicht braucht die Maske zu `pixmap`. Ein älterer Wunsch an derselben Stelle verfällt."""
        self._wanted.pop((id(view), slot), None)
        if key != self._running:
            self._wanted[(id(view), slot)] = (weakref.ref(view), key, pixmap)
            self._next()

    def _next(self) -> None:
        while self._running is None and self._wanted:
            (_, slot), (ref, key, pixmap) = self._wanted.popitem()  # der neueste Wunsch zuerst
            view = ref()
            if view is None or not isValid(view) or not view.shows(slot, key) or key in self._cache:
                continue
            self._running = key
            image = pixmap.toImage()
            self._tasks.run(lambda: analyze(image), lambda result: self._finish(key, result),
                            lambda _: self._finish(key, None))

    def _finish(self, key: int, result: Overlay | None) -> None:
        self._running = None
        if result is not None:
            self._cache[key] = result
            while len(self._cache) > _KEPT:
                self._cache.popitem(last=False)
        self.ready.emit(key, result)
        self._next()

    def shutdown(self) -> None:
        self._wanted.clear()
        self._tasks.shutdown()
