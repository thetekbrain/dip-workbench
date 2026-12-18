"""Fotos und Videos aus dem Raster auf einen Ordner in der Seitenleiste ziehen."""

from __future__ import annotations

from collections.abc import Callable

from PySide6.QtCore import QEvent, QModelIndex, QObject, QPersistentModelIndex
from PySide6.QtWidgets import QAbstractItemView


class FolderDrop(QObject):
    """Nimmt Dateien aus der App auf Ordnern eines Baums an.

    folder_at(index) nennt den Ordner unter dem Zeiger oder "". usable(paths, folder) sagt, welche Dateien dorthin
    gingen; ohne solche wird nichts angenommen. dropped(paths, folder) erledigt den Rest.
    """

    def __init__(self, view: QAbstractItemView, folder_at: Callable[[QModelIndex], str],
                 usable: Callable[[list[str], str], list[str]], dropped: Callable[[list[str], str], None]):
        super().__init__(view)
        self._view, self._folder_at, self._usable, self._dropped = view, folder_at, usable, dropped
        self._before: QPersistentModelIndex | None = None
        view.viewport().setAcceptDrops(True)
        view.viewport().installEventFilter(self)

    def _target(self, event) -> tuple[QModelIndex, str, list[str]]:
        if not self._from_app(event) or not event.mimeData().hasUrls():
            return QModelIndex(), "", []
        index = self._view.indexAt(event.position().toPoint())
        folder = self._folder_at(index) if index.isValid() else ""
        paths = [url.toLocalFile() for url in event.mimeData().urls() if url.isLocalFile()]
        return index, folder, self._usable(paths, folder) if folder else []

    @staticmethod
    def _from_app(event) -> bool:
        """Nur Dateien aus der App, nicht aus dem Finder: Die kämen sonst ungefragt in die Bibliothek."""
        return event.source() is not None

    def _mark(self, index: QModelIndex) -> None:
        """Den Ordner unter dem Zeiger hervorheben; danach die vorige Auswahl zurück."""
        if self._before is None:
            self._before = QPersistentModelIndex(self._view.currentIndex())
        self._view.setCurrentIndex(index if index.isValid() else QModelIndex(self._before))

    def _restore(self) -> None:
        if self._before is not None:
            self._view.setCurrentIndex(QModelIndex(self._before))
            self._before = None

    def eventFilter(self, watched, event) -> bool:
        kind = event.type()
        if kind in (QEvent.Type.DragEnter, QEvent.Type.DragMove):
            index, _folder, paths = self._target(event)
            if paths:
                event.acceptProposedAction()  # das Raster bietet Kopieren an; verschoben wird hier selbst
                self._mark(index)
            elif kind == QEvent.Type.DragEnter and self._from_app(event) and event.mimeData().hasUrls():
                event.accept()  # weiter mitverfolgen, damit ein Ordner weiter unten noch greift
            else:
                event.ignore()
                self._restore()
            return True
        if kind == QEvent.Type.DragLeave:
            self._restore()
            return True
        if kind == QEvent.Type.Drop:
            _index, folder, paths = self._target(event)
            self._restore()
            if paths:
                event.acceptProposedAction()
                self._dropped(paths, folder)
            else:
                event.ignore()
            return True
        return super().eventFilter(watched, event)
