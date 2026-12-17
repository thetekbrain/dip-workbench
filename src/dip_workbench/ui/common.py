"""Hintergrundaufgaben und kleine Qt-Helfer."""

from __future__ import annotations

import logging
from collections.abc import Callable

from PIL import Image
from PySide6.QtCore import QObject, QRunnable, Qt, QThreadPool, Signal
from PySide6.QtGui import QColorSpace, QImage, QSurfaceFormat, QTransform

from .. import formats

log = logging.getLogger(__name__)


_SCREEN = QColorSpace(QColorSpace.NamedColorSpace.DisplayP3)
_wide = False  # erst nach use_wide_colors(), Tests bleiben bei sRGB


def use_wide_colors() -> None:
    """Fenster als Display P3 kennzeichnen, vor dem Anlegen der QApplication aufrufen.

    Ohne Kennzeichnung zeigt macOS die Werte ungeprüft im Farbraum des Bildschirms: sRGB wirkt auf P3-Bildschirmen
    zu kräftig, und Farben jenseits von sRGB gehen verloren. Mit ihr rechnet macOS auf jeden Bildschirm richtig um.
    Die Grautöne der Oberfläche sehen in beiden Farbräumen gleich aus.
    """
    global _wide
    surface = QSurfaceFormat.defaultFormat()
    surface.setColorSpace(_SCREEN)
    QSurfaceFormat.setDefaultFormat(surface)
    formats.set_wide_profile(bytes(_SCREEN.iccProfile()))
    _wide = True


def for_screen(image: QImage) -> QImage:
    """Bild mit sRGB-Werten in den Farbraum der Fenster umrechnen."""
    if not _wide or image.isNull():
        return image
    image.setColorSpace(QColorSpace(QColorSpace.NamedColorSpace.SRgb))
    return image.convertedToColorSpace(_SCREEN)


def turn_qimage(image: QImage, turn: int) -> QImage:
    """Drehung aus dem Katalog anwenden, wie formats.turn_image."""
    if image.isNull() or not turn:
        return image
    if turn & formats.MIRRORED:
        image = image.flipped(Qt.Orientation.Horizontal)
    if turn & 3:
        image = image.transformed(QTransform().rotate(90 * (turn & 3)))
    return image


def to_qimage(im: Image.Image) -> QImage:
    if im.mode == "RGBA":
        return QImage(im.tobytes(), im.width, im.height, im.width * 4,
                      QImage.Format.Format_RGBA8888).copy()
    im = im.convert("RGB")
    return QImage(im.tobytes(), im.width, im.height, im.width * 3,
                  QImage.Format.Format_RGB888).copy()


class _Job(QRunnable):
    def __init__(self, work: Callable, finish: Callable):
        super().__init__()
        self._work, self._finish = work, finish

    def run(self) -> None:
        try:
            result, error = self._work(), None
        except Exception as e:
            log.info("Hintergrundaufgabe: %s", e)
            result, error = None, e
        self._finish(result, error)


class Tasks(QObject):
    """Führt Funktionen im Hintergrund aus und meldet Ergebnisse im Oberflächen-Thread."""

    _finished = Signal(object, object, object)

    def __init__(self, parent: QObject | None = None, threads: int | None = None):
        super().__init__(parent)
        self.pool = QThreadPool(self)
        self._closed = False
        if threads:
            self.pool.setMaxThreadCount(threads)
        self._finished.connect(self._deliver, Qt.ConnectionType.QueuedConnection)

    def run(self, work: Callable, done: Callable | None = None,
            failed: Callable[[Exception], None] | None = None, priority: int = 0) -> None:
        def finish(result, error):
            try:
                self._finished.emit((done, failed), result, error)
            except RuntimeError:
                pass  # Programm wird gerade beendet

        self.pool.start(_Job(work, finish), priority)

    def _deliver(self, callbacks, result, error) -> None:
        if self._closed:
            return  # das Fenster und sein Katalog sind schon geschlossen
        done, failed = callbacks
        if error is None:
            if done:
                done(result)
        elif failed:
            failed(error)

    def shutdown(self) -> None:
        self._closed = True
        self.pool.clear()
        self.pool.waitForDone()
