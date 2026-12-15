"""Hintergrundaufgaben und kleine Qt-Helfer."""

from __future__ import annotations

import logging
from collections.abc import Callable

from PIL import Image
from PySide6.QtCore import QObject, QRunnable, Qt, QThreadPool, Signal
from PySide6.QtGui import QImage

log = logging.getLogger(__name__)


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
