"""Einzelbildansicht mit Zoom, Seiten und Videowiedergabe sowie Bildvergleich."""

from __future__ import annotations

import os
import weakref
from collections import OrderedDict
from dataclasses import dataclass
from math import ceil

from PIL import Image

from PySide6.QtCore import QEvent, QPoint, QPointF, QRect, QRectF, QSize, QSizeF, Qt, QTimer, QUrl, Signal
from PySide6.QtGui import QBrush, QColor, QFontMetricsF, QImage, QPainter, QPen, QPixmap
from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer, QtAudio
from PySide6.QtMultimediaWidgets import QVideoWidget
from shiboken6 import isValid

from PySide6.QtWidgets import (QGraphicsPixmapItem, QGraphicsScene, QGraphicsView, QGridLayout,
                               QHBoxLayout, QLabel, QSlider, QStackedWidget, QToolButton,
                               QVBoxLayout, QWidget)

from .. import formats
from ..i18n import tr
from .common import Tasks, to_qimage
from .filmstrip import FilmStrip, FilmStripGrip
from .peaking import Overlay, Peaking
from .theme import (CHECKER, FILMSTRIP_MAX, FILMSTRIP_MIN, FILMSTRIP_THUMB, GAP, PAD, PIXEL_GRID, ROW,
                    SPLIT, TIGHT, VIEWER, VIEWER_BACKGROUNDS)
from .thumbs import Thumbnails
from .widgets import ElidedLabel, IconButton, role

_CACHED_IMAGES = 4
_GRID_FROM = 8  # Bildschirmpixel je Bildpixel, ab denen das Raster erscheint


@dataclass
class ViewStyle:
    """Gilt für alle Bildansichten gemeinsam, wird im Menü Ansicht gewählt."""

    background: str = "dark"  # Schlüssel aus VIEWER_BACKGROUNDS
    pixels: bool = True  # über 100 % scharfe Pixel und ab _GRID_FROM ein Raster statt weich gerechnet
    peaking: bool = False  # scharfe Kanten farbig hervorheben


STYLE = ViewStyle()


def _checker() -> QBrush:
    size = GAP
    tile = QPixmap(2 * size, 2 * size)
    tile.fill(QColor(CHECKER[0]))
    painter = QPainter(tile)
    painter.fillRect(0, 0, size, size, QColor(CHECKER[1]))
    painter.fillRect(size, size, size, size, QColor(CHECKER[1]))
    painter.end()
    return QBrush(tile)


def _clock(milliseconds: int) -> str:
    minutes, seconds = divmod(milliseconds // 1000, 60)
    return f"{minutes}:{seconds:02}"


@dataclass(frozen=True)
class DisplaySample:
    image_key: int
    raster: QSize
    area: QRect

    def source_area(self, source: QSize) -> QRectF:
        x = source.width() / self.raster.width()
        y = source.height() / self.raster.height()
        return QRectF(self.area.x() * x, self.area.y() * y, self.area.width() * x, self.area.height() * y)


class ViewerPixmap(QGraphicsPixmapItem):
    """Zeichnet die verkleinerte Fassung in denselben Bildkoordinaten wie das Original."""

    def __init__(self):
        super().__init__()
        self.preview = QPixmap()
        self.preview_area = QRectF()

    def paint(self, painter, option, widget=None):
        if not self.preview.isNull():
            painter.drawPixmap(self.preview_area, self.preview, QRectF(self.preview.rect()))
            return
        ratio = widget.devicePixelRatioF() if widget else 1
        scale = painter.worldTransform().m11() * ratio
        sharp = STYLE.pixels and scale > 1.001
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, not sharp)
        painter.drawPixmap(self.offset(), self.pixmap())
        if sharp and scale >= _GRID_FROM and widget:
            self._paint_grid(painter, widget)

    def _paint_grid(self, painter, widget) -> None:
        visible = painter.worldTransform().inverted()[0].mapRect(QRectF(widget.rect()))
        area = visible.intersected(QRectF(self.offset(), QSizeF(self.pixmap().size())))
        if area.isEmpty():
            return
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, False)
        painter.setPen(QPen(QColor(PIXEL_GRID), 0))  # 0: immer eine Bildschirmlinie breit
        left, right = int(area.left()), ceil(area.right())
        top, bottom = int(area.top()), ceil(area.bottom())
        for x in range(left, right + 1):
            painter.drawLine(QPointF(x, top), QPointF(x, bottom))
        for y in range(top, bottom + 1):
            painter.drawLine(QPointF(left, y), QPointF(right, y))
        painter.restore()


class ImageView(QGraphicsView):
    """Zoombares Bild. Skala und Ausschnitt lassen sich mit anderen Ansichten teilen."""

    changed = Signal()
    face_clicked = Signal(object, QPoint)  # Person, Stelle auf dem Bildschirm
    peaking_changed = Signal()  # scharfe Kanten ein- oder ausgeschaltet oder fertig berechnet
    _all: weakref.WeakSet = weakref.WeakSet()

    def __init__(self, loader, parent=None):
        super().__init__(parent)
        ImageView._all.add(self)
        self.face_turn = 0  # Drehung des Bilds aus dem Katalog, für die Lage der Gesichter
        self._split_pixmap = QPixmap()  # zweites Bild beim Vergleich mit Schieberegler, links der Linie
        self.split = 0.5  # Lage der Linie, Anteil der Breite der Ansicht
        self._dragging_split = False
        self._loader = loader
        self._peaking: Peaking | None = loader.peaking if loader else None  # ohne Lader keine scharfen Kanten
        # Je Bild („base“, beim Schieberegler auch „split“): sein Schlüssel und die fertige Maske der scharfen Kanten
        self._sources: dict[str, int] = {}
        self._overlays: dict[str, tuple[int, Overlay | None]] = {}
        if self._peaking:
            self._peaking.ready.connect(self._peaking_ready)
        self._preview_key = None
        self._preview_timer = QTimer(self, singleShot=True, interval=100)
        self._preview_timer.timeout.connect(self._resample_view)
        self._resampling = False
        self._faces: list = []
        self._over_face = self._pressed_face = -1
        self._scene = QGraphicsScene(self)
        self._item = ViewerPixmap()
        self._item.setTransformationMode(Qt.TransformationMode.SmoothTransformation)
        self._scene.addItem(self._item)
        self.setScene(self._scene)
        self.setFrameShape(QGraphicsView.Shape.NoFrame)
        self.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)
        self.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.fitted = True
        self.horizontalScrollBar().valueChanged.connect(self.changed)
        self.verticalScrollBar().valueChanged.connect(self.changed)
        self.changed.connect(self._schedule_preview)

    @classmethod
    def set_style(cls, background: str | None = None, pixels: bool | None = None,
                  peaking: bool | None = None) -> None:
        """Hintergrund, Pixeldarstellung und scharfe Kanten für alle Bildansichten ändern."""
        if background in VIEWER_BACKGROUNDS:
            STYLE.background = background
        if pixels is not None:
            STYLE.pixels = pixels
        switched = peaking is not None and peaking != STYLE.peaking
        if switched:
            STYLE.peaking = peaking
        for view in list(cls._all):
            if isValid(view):
                if switched:
                    view._overlays.clear()
                    view._take_cached()
                    view.peaking_changed.emit()
                view.viewport().update()

    def drawBackground(self, painter, rect) -> None:
        painter.fillRect(rect, QColor(VIEWER_BACKGROUNDS.get(STYLE.background, VIEWER)))
        if STYLE.background == "checker" and not self._item.pixmap().isNull():
            # Im Bildschirmraster zeichnen, damit die Felder beim Zoomen gleich groß bleiben
            area = self.mapFromScene(self._scene.sceneRect()).boundingRect()
            painter.save()
            painter.resetTransform()
            painter.fillRect(area, _checker())
            painter.restore()

    def fit_scale(self, size: QSize, viewport: QSize) -> float:
        return min(viewport.width() / size.width(), viewport.height() / size.height(),
                   1 / self.devicePixelRatioF())

    def show_filtered(self, image: QImage, preview: QPixmap) -> None:
        self.set_pixmap(QPixmap.fromImage(image), source=image.cacheKey())
        target = self._preview_target()
        if target and target.raster == preview.size():
            self._preview_timer.stop()
            self._preview_key = target
            self._item.preview = preview
            self._item.preview_area = self._scene.sceneRect()
            self._item.update()

    def set_pixmap(self, pixmap: QPixmap, keep_view: bool = False, source: int | None = None,
                   analyze: bool = True) -> None:
        """`source` ist der Schlüssel des geladenen Bilds, damit seine Kanten beim Zurückblättern schon feststehen.
        Ohne `analyze` (Miniatur als Platzhalter) werden keine gesucht."""
        state = self.view_state() if keep_view and not self.fitted else None
        self._set_source("base", pixmap, source, analyze)
        self._clear_preview()
        self._item.setPixmap(pixmap)
        self._scene.setSceneRect(QRectF(pixmap.rect()))
        if state:
            self.apply_state(state)
        else:
            self.fit()

    def _set_source(self, slot: str, pixmap: QPixmap, source: int | None, analyze: bool = True) -> None:
        self._sources.pop(slot, None)
        self._overlays.pop(slot, None)
        if analyze and not pixmap.isNull():
            self._sources[slot] = pixmap.cacheKey() if source is None else source
            self._take_cached()

    def _take_cached(self) -> None:
        if STYLE.peaking and self._peaking:
            for slot, key in self._sources.items():
                if (overlay := self._peaking.get(key)) is not None:
                    self._overlays[slot] = (key, overlay)

    def shows(self, slot: str, key: int) -> bool:
        """Wird die Maske zu diesem Bild noch gebraucht?"""
        return STYLE.peaking and self._sources.get(slot) == key

    def _peaking_ready(self, key: int, overlay: Overlay | None) -> None:
        slots = [slot for slot in self._sources if self.shows(slot, key)]
        for slot in slots:
            self._overlays[slot] = (key, overlay)
        if slots:
            self.viewport().update()
            self.peaking_changed.emit()

    def peaking_empty(self) -> bool:
        """Eingeschaltet und gerechnet, aber so gut wie nichts zu färben."""
        held = self._overlays.get("base")
        return STYLE.peaking and held is not None and held[1] is not None and held[1].empty

    def _paint_peaking(self, painter, slot: str, target: QRectF) -> None:
        """Maske über das Bild in `target` (Bildkoordinaten) legen. Fehlt sie noch, wird sie erst jetzt angefordert:
        Verdeckte Ansichten rechnen so nichts."""
        key = self._sources.get(slot)
        if not STYLE.peaking or key is None or self._peaking is None:
            return
        held = self._overlays.get(slot)
        if held is None:
            pixmap = self._item.pixmap() if slot == "base" else self._split_pixmap
            self._peaking.request(self, slot, key, pixmap)
            return
        overlay = held[1]
        if overlay is None:
            return
        full = overlay.levels[0]
        # Gerätepixel je Maskenpixel. Verkleinert dient die passende Stufe mit dem Maximum, sonst fielen Linien weg.
        scale = painter.worldTransform().m11() * self.devicePixelRatioF() * target.width() / full.width()
        level = 0
        while level + 1 < len(overlay.levels) and scale * 2 ** level < 1:
            level += 1
        image = overlay.levels[level]
        size = QSizeF(target.width() * image.width() * 2 ** level / full.width(),
                      target.height() * image.height() * 2 ** level / full.height())
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, False)
        painter.setClipRect(target, Qt.ClipOperation.IntersectClip)
        painter.drawImage(QRectF(target.topLeft(), size), image)
        painter.restore()

    def fit(self) -> None:
        self.fitted = True
        rect = self._scene.sceneRect()
        if rect.isEmpty():
            return
        # Kleine Bilder nicht über 100 % vergrößern
        scale = self.fit_scale(rect.size().toSize(), self.viewport().size())
        self.resetTransform()
        self.scale(scale, scale)
        self.centerOn(rect.center())
        self.changed.emit()

    def _preview_target(self) -> DisplaySample | None:
        pixmap = self._item.pixmap()
        scale = self.transform().m11() * self.devicePixelRatioF()
        if pixmap.isNull() or scale >= 1:
            return None
        size = QSize(max(1, round(pixmap.width() * scale)), max(1, round(pixmap.height() * scale)))
        visible = self.viewportTransform().inverted()[0].mapRect(QRectF(self.viewport().rect()))
        x, y = size.width() / pixmap.width(), size.height() / pixmap.height()
        raster_rect = QRectF(visible.x() * x, visible.y() * y, visible.width() * x, visible.height() * y)
        area = raster_rect.toAlignedRect().intersected(QRect(QPoint(), size))
        return None if area.isEmpty() else DisplaySample(pixmap.cacheKey(), size, area)

    def _schedule_preview(self):
        target = self._preview_target()
        if self._preview_key != target:
            self._clear_preview()
            if target is not None:
                self._preview_timer.start()

    def _clear_preview(self):
        self._preview_timer.stop()
        self._preview_key = None
        if not self._item.preview.isNull():
            self._item.preview = QPixmap()
            self._item.update()

    def _resample_view(self):
        target = self._preview_target()
        if target is None or target == self._preview_key or self._resampling:
            return

        self._resampling = True

        def done(image):
            if not isValid(self):
                return
            self._resampling = False
            if target == self._preview_target():
                if not image.isNull():
                    self._preview_key = target
                    self._item.preview = QPixmap.fromImage(image)
                    self._item.preview_area = target.source_area(self._item.pixmap().size())
                    self._item.update()
            elif self._preview_target() is not None:
                self._preview_timer.start()

        self._loader.resample(self._item.pixmap().toImage(), target, done)

    def actual_size(self) -> None:
        self.zoom(1 / self.devicePixelRatioF() / self.transform().m11())

    def zoom(self, factor: float) -> None:
        scale = self.transform().m11() * factor
        if 0.01 <= scale <= 40:
            self.fitted = False
            self.scale(factor, factor)
            self.changed.emit()

    def percent(self) -> int:
        return round(self.transform().m11() * self.devicePixelRatioF() * 100)

    def view_state(self) -> tuple[float, float, float]:
        """(Skala relativ zur Bildbreite, Mittelpunkt x, y in 0..1)."""
        rect = self._scene.sceneRect()
        center = self.mapToScene(self.viewport().rect().center())
        return (self.transform().m11() * rect.width(),
                center.x() / max(rect.width(), 1), center.y() / max(rect.height(), 1))

    def apply_state(self, state: tuple[float, float, float]) -> None:
        rect = self._scene.sceneRect()
        if rect.isEmpty():
            return
        self.fitted = False
        scale = state[0] / rect.width()
        self.resetTransform()
        self.scale(scale, scale)
        self.centerOn(QPointF(state[1] * rect.width(), state[2] * rect.height()))
        self._schedule_preview()

    def set_faces(self, faces: list) -> None:
        """Gesichter (Person mit Lage in 0..1), die einen Rahmen bekommen."""
        if faces == self._faces:
            return
        self._faces = faces
        self._over_face = self._pressed_face = -1
        # Die Schilder sind beim Zoomen gleich groß, also immer alles neu zeichnen
        self.setViewportUpdateMode(QGraphicsView.ViewportUpdateMode.FullViewportUpdate if faces else
                                   QGraphicsView.ViewportUpdateMode.MinimalViewportUpdate)
        self.viewport().setMouseTracking(bool(faces))
        self.viewport().setCursor(Qt.CursorShape.OpenHandCursor)
        self.viewport().update()

    def face_frame(self, number: int) -> QRectF:
        """Rahmen in Punkten der Ansicht."""
        rect = self._scene.sceneRect()
        x, y, w, h = formats.turn_box(self._faces[number].face_box, self.face_turn)
        corners = (self.mapFromScene(QPointF(x * rect.width(), y * rect.height())),
                   self.mapFromScene(QPointF((x + w) * rect.width(), (y + h) * rect.height())))
        return QRectF(QPointF(corners[0]), QPointF(corners[1])).adjusted(-4, -4, 4, 4)

    def _face_label(self, number: int) -> tuple[QRectF, str]:
        frame, text = self.face_frame(number), self._faces[number].name or tr("Wer ist das?")
        metrics = QFontMetricsF(self.font())
        width, height = metrics.horizontalAdvance(text) + 2 * GAP, metrics.height() + 6
        area = QRectF(self.viewport().rect())
        x = min(max(frame.center().x() - width / 2, 4), area.width() - width - 4)
        y = frame.bottom() + 4
        if y + height > area.height() - 4:
            y = frame.top() - 4 - height if frame.top() > height + 8 else area.height() - height - 4
        return QRectF(x, y, width, height), text

    def face_at(self, position) -> int:
        """Nummer des Gesichts an dieser Stelle, sonst -1; das kleinste gewinnt."""
        point = QPointF(position)
        hits = [(frame.width(), n) for n in range(len(self._faces))
                if (frame := self.face_frame(n)).contains(point) or self._face_label(n)[0].contains(point)]
        return min(hits)[1] if hits else -1

    def set_split(self, pixmap: QPixmap | None, source: int | None = None) -> None:
        """Zweites Bild über das erste legen, links der Linie sichtbar. None schaltet ab."""
        self._split_pixmap = pixmap or QPixmap()
        self._set_source("split", self._split_pixmap, source)
        self.viewport().setMouseTracking(True)  # für den Zeiger über der Linie
        self.viewport().setCursor(Qt.CursorShape.OpenHandCursor)
        self.viewport().update()

    def split_x(self) -> float:
        return self.viewport().width() * self.split

    def _near_split(self, position) -> bool:
        return not self._split_pixmap.isNull() and abs(position.x() - self.split_x()) <= GAP

    def _paint_split(self, painter) -> None:
        base = self._scene.sceneRect()
        if base.isEmpty():
            return
        # Das zweite Bild füllt dieselbe Fläche, bei anderem Seitenverhältnis mittig eingepasst
        size = QSizeF(self._split_pixmap.size()).scaled(base.size(), Qt.AspectRatioMode.KeepAspectRatio)
        target = QRectF(QPointF(), size)
        target.moveCenter(base.center())
        line = self.split_x()
        left = self.mapToScene(QRect(0, 0, round(line), self.viewport().height())).boundingRect()
        painter.save()
        painter.setClipRect(left)
        scale = self.transform().m11() * self.devicePixelRatioF()
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, not (STYLE.pixels and scale > 1.001))
        painter.fillRect(left.intersected(base), QColor(VIEWER_BACKGROUNDS.get(STYLE.background, VIEWER)))
        painter.drawPixmap(target, self._split_pixmap, QRectF(self._split_pixmap.rect()))
        self._paint_peaking(painter, "split", target)
        painter.restore()
        painter.save()
        painter.resetTransform()
        for color, width in ((QColor(SPLIT[1]), 4), (QColor(SPLIT[0]), 2)):
            painter.setPen(QPen(color, width))
            painter.drawLine(QPointF(line, 0), QPointF(line, self.viewport().height()))
        painter.restore()

    def drawForeground(self, painter, rect) -> None:
        # Zuerst die Kanten, Vergleichsbild, Linie und Gesichtsrahmen liegen darüber
        self._paint_peaking(painter, "base", self._scene.sceneRect())
        if not self._split_pixmap.isNull():
            self._paint_split(painter)
        if not self._faces:
            return
        painter.save()
        painter.resetTransform()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setFont(self.font())
        order = sorted(range(len(self._faces)), key=lambda n: n == self._over_face)  # berührtes zuoberst
        for number in order:
            frame, over = self.face_frame(number), number == self._over_face
            painter.setBrush(Qt.BrushStyle.NoBrush)
            for color, width in ((QColor(0, 0, 0, 110), 4), (QColor(255, 255, 255, 255 if over else 200), 2)):
                painter.setPen(QPen(color, width))
                painter.drawRoundedRect(frame, 6, 6)
        for number in order:
            # Bei vielen kleinen Gesichtern würden sich die Schilder überdecken
            if number != self._over_face and self.face_frame(number).width() < 48:
                continue
            label, text = self._face_label(number)
            over = number == self._over_face
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(255, 255, 255) if over else QColor(0, 0, 0, 170))
            painter.drawRoundedRect(label, 6, 6)
            painter.setPen(QColor(0, 0, 0) if over else QColor(255, 255, 255))
            painter.drawText(label, Qt.AlignmentFlag.AlignCenter, text)
        painter.restore()

    def mouseMoveEvent(self, event) -> None:
        if self._dragging_split:
            width = max(self.viewport().width(), 1)
            self.split = min(max(event.position().x() / width, 0.0), 1.0)
            self.viewport().update()
            return
        if not self._split_pixmap.isNull() and not event.buttons():
            self.viewport().setCursor(Qt.CursorShape.SplitHCursor if self._near_split(event.position())
                                      else Qt.CursorShape.OpenHandCursor)
        if self._pressed_face >= 0:
            return
        if not event.buttons() and self._faces:
            over = self.face_at(event.position().toPoint())
            if over != self._over_face:
                self._over_face = over
                self.viewport().setCursor(Qt.CursorShape.PointingHandCursor if over >= 0
                                          else Qt.CursorShape.OpenHandCursor)
                self.viewport().update()
        super().mouseMoveEvent(event)

    def leaveEvent(self, event) -> None:
        if self._over_face >= 0:
            self._over_face = -1
            self.viewport().update()
        super().leaveEvent(event)

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton and self._near_split(event.position()):
            self._dragging_split = True
            return
        # Große Gesichter füllen vergrößert die Ansicht. Dann zieht die Maus wie gewohnt das
        # Bild, und nur das Schild öffnet das Menü.
        self._pressed_face = self._button_at(event) if event.button() == Qt.MouseButton.LeftButton else -1
        if self._pressed_face < 0:
            super().mousePressEvent(event)

    def mouseReleaseEvent(self, event) -> None:
        if self._dragging_split:
            self._dragging_split = False
            return
        pressed, self._pressed_face = self._pressed_face, -1
        if pressed < 0:
            super().mouseReleaseEvent(event)
        elif self._button_at(event) == pressed:
            self.face_clicked.emit(self._faces[pressed], event.globalPosition().toPoint())

    def _button_at(self, event) -> int:
        position = event.position().toPoint()
        number = self.face_at(position)
        if (number >= 0 and not self.fitted and self.face_frame(number).width() > self.viewport().width() / 3
                and not self._face_label(number)[0].contains(QPointF(position))):
            return -1
        return number

    def wheelEvent(self, event) -> None:
        # Trackpad wie in Vorschau: zwei Finger schieben, Zoomen geht mit Spreizen. Das Mausrad zoomt.
        if _from_trackpad(event):
            if not self.fitted:
                super().wheelEvent(event)
            return
        delta = event.angleDelta().y() or event.pixelDelta().y()
        if delta:
            self.zoom(1.0015 ** delta)

    def viewportEvent(self, event) -> bool:
        if event.type() == QEvent.Type.DevicePixelRatioChange:
            self.fit() if self.fitted else self._schedule_preview()
        if event.type() == QEvent.Type.NativeGesture:
            if event.gestureType() == Qt.NativeGestureType.ZoomNativeGesture:
                self.zoom(1 + event.value())
                return True
            if event.gestureType() == Qt.NativeGestureType.SmartZoomNativeGesture:  # Doppeltippen mit zwei Fingern
                self.actual_size() if self.fitted else self.fit()
                return True
        return super().viewportEvent(event)

    def mouseDoubleClickEvent(self, event) -> None:
        self.actual_size() if self.fitted else self.fit()

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        if self.fitted:
            self.fit()
        else:
            self._schedule_preview()


def _from_trackpad(event) -> bool:
    """Trackpad und Magic Mouse melden Phasen und genaue Pixel, ein Mausrad nur Rasten."""
    return event.phase() != Qt.ScrollPhase.NoScrollPhase or not event.pixelDelta().isNull()


def _resample(image: QImage, sample: DisplaySample) -> QImage:
    if sample.area == QRect(QPoint(), sample.raster):
        return image.scaled(sample.raster, Qt.AspectRatioMode.IgnoreAspectRatio,
                            Qt.TransformationMode.SmoothTransformation)

    source = sample.source_area(image.size())
    # Lanczos braucht Nachbarpixel über den Ausschnitt hinaus. Die Box bleibt am Raster des ganzen Bildes.
    dx = ceil(3 * image.width() / sample.raster.width())
    dy = ceil(3 * image.height() / sample.raster.height())
    crop = source.toAlignedRect().adjusted(-dx, -dy, dx, dy).intersected(image.rect())
    patch = image.copy(crop).convertToFormat(QImage.Format.Format_RGBA8888)
    pixels = Image.frombytes("RGBA", (patch.width(), patch.height()), bytes(patch.constBits()),
                             "raw", "RGBA", patch.bytesPerLine())
    box = (source.left() - crop.left(), source.top() - crop.top(),
           min(patch.width(), source.right() - crop.left()), min(patch.height(), source.bottom() - crop.top()))
    return to_qimage(pixels.resize((sample.area.width(), sample.area.height()), Image.Resampling.LANCZOS, box))


class ImageLoader:
    """Lädt volle Bilder im Hintergrund und hält die letzten im Speicher."""

    def __init__(self, parent):
        self._tasks = Tasks(parent, 3)
        self.peaking = Peaking(parent)
        self._cache: OrderedDict[tuple, QImage] = OrderedDict()
        self._waiting: dict[tuple, list] = {}
        self.turns: dict[str, int] = {}  # Drehung aus dem Katalog je Datei, vom Hauptfenster geteilt

    def load(self, path: str, page: int = 0, done=None, failed=None, develop: bool = False) -> None:
        try:
            turn = self.turns.get(path, 0)
            key = (path, page, develop, os.stat(path).st_mtime_ns, turn)
        except OSError as error:
            if failed:
                failed(error)
            return
        if key in self._cache:
            self._cache.move_to_end(key)
            if done:
                done(self._cache[key])
            return
        if key in self._waiting:
            self._waiting[key].append((done, failed))
            return
        self._waiting[key] = [(done, failed)]

        def finished(image):
            self._cache[key] = image
            while len(self._cache) > _CACHED_IMAGES:
                self._cache.popitem(last=False)
            for callback, _ in self._waiting.pop(key):
                if callback:
                    callback(image)

        def broken(error):
            for _, callback in self._waiting.pop(key):
                if callback:
                    callback(error)

        self._tasks.run(lambda: to_qimage(formats.turn_image(
            formats.load(path, page=page, camera_image=not develop, wide=True), turn)), finished, broken,
                        priority=1 if done else 0)

    def resample(self, image: QImage, sample: DisplaySample, done) -> None:
        self._tasks.run(lambda: _resample(image, sample), done, lambda _: done(QImage()))

    def shutdown(self) -> None:
        self.peaking.shutdown()
        self._tasks.shutdown()


def _edge_bar(edge: str, layout) -> QWidget:
    """Leiste am oberen oder unteren Rand, mit Trennlinie zum Bild."""
    bar = QWidget(objectName="bar")
    bar.setProperty("edge", edge)
    bar.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
    layout.setContentsMargins(PAD, ROW, PAD, ROW)
    bar.setLayout(layout)
    return bar


class Viewer(QWidget):
    closed = Signal()
    fullscreen_requested = Signal()
    current_changed = Signal(str)
    faces_toggled = Signal(bool)
    peaking_toggled = Signal(bool)
    filmstrip_size_changed = Signal(int)

    def __init__(self, thumbs: Thumbnails, loader: ImageLoader, parent=None):
        super().__init__(parent)
        self._thumbs, self._loader = thumbs, loader
        self._page_request = 0
        self._fitted_images: OrderedDict[tuple, QPixmap] = OrderedDict()
        self._paths: list[str] = []
        self._index = 0
        self._page = self._pages = 0
        self._developed = self._developing = False
        self._faces_on = True
        self._chrome = True
        self._bar_fit: tuple | None = None  # Stand, für den die obere Leiste zuletzt eingepasst wurde
        self._filmstrip_size = FILMSTRIP_THUMB
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

        self.image = ImageView(loader)
        self.image.changed.connect(self._update_status)
        self.image.peaking_changed.connect(self._update_status)
        self._video = QVideoWidget()
        self._audio = QAudioOutput(self)
        self._player = QMediaPlayer(self)
        self._player.setAudioOutput(self._audio)
        self._player.setVideoOutput(self._video)
        self._message = QLabel(objectName="message", alignment=Qt.AlignmentFlag.AlignCenter)
        self._stack = QStackedWidget()
        for widget in (self.image, self._video, self._message):
            self._stack.addWidget(widget)

        # Links Navigation, in der Mitte der Dateiname, rechts Ansicht
        back = IconButton("back", tr("Zurück zur Übersicht (Esc)"), self.closed.emit, 32)
        previous = IconButton("previous", tr("Vorheriges Bild (←)"), lambda: self.step(-1), 32)
        following = IconButton("next", tr("Nächstes Bild (→)"), lambda: self.step(1), 32)
        self._counter = role(QLabel(), "muted")
        self._name = ElidedLabel()
        # Hinweise liegen unten auf dem Bild: In der Leiste reicht der Platz bei 1280 Breite nicht für sie
        self._note = QLabel(objectName="overlay")
        self._note.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        overlay = QVBoxLayout(self.image)
        overlay.setContentsMargins(PAD, PAD, PAD, PAD)
        overlay.addWidget(self._note, 0, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom)
        self._raw = QToolButton(checkable=True, focusPolicy=Qt.FocusPolicy.NoFocus,
                                text=tr("RAW"), toolTip=tr("Aus den Rohdaten entwickeln statt "
                                "das Bild der Kamera zeigen (R)"))
        # Die Beschriftung ist kurz, damit bei 1280 Breite der Dateiname Platz hat
        self._raw.setAccessibleName(tr("RAW aus den Rohdaten entwickeln"))
        self._raw.setProperty("wide", True)
        self._raw.setFixedHeight(32)
        self._raw.clicked.connect(lambda _=False: self.toggle_developed())
        self._page_back = IconButton("previous", tr("Vorherige Seite (Bild ↑)"), lambda: self.step_page(-1), 32)
        self._page_label = role(QLabel(), "muted")
        self._page_next = IconButton("next", tr("Nächste Seite (Bild ↓)"), lambda: self.step_page(1), 32)
        # RAW-Knopf und Seitenpfeile kommen nie zusammen vor. Versteckt zählen sie nicht zur Mindestbreite
        for widget in (self._note, self._raw, self._page_back, self._page_label, self._page_next):
            widget.hide()
        self._percent = QLabel(alignment=Qt.AlignmentFlag.AlignCenter)
        self._percent.setMinimumWidth(48)
        self._zoom = (IconButton("minus", tr("Verkleinern (−)"), lambda: self.image.zoom(0.8), 32),
                      self._percent,
                      IconButton("plus", tr("Vergrößern (+)"), lambda: self.image.zoom(1.25), 32),
                      IconButton("fit", tr("Einpassen oder 100 % (Z)"), self._toggle_fit, 32))
        self._faces: list = []
        self._frames = IconButton("people", tr("Gesichter zeigen (G)"), self.toggle_faces, 32)
        self._frames.setCheckable(True)
        self._frames.setChecked(True)
        self._peaks = IconButton("peaking", tr("Scharfe Kanten zeigen (K)"), self.toggle_peaking, 32)
        self._peaks.setCheckable(True)
        self._slides = IconButton("slideshow", tr("Diashow"), self.toggle_slideshow, 32)
        self._slides.setCheckable(True)
        self._strip_button = IconButton("film", tr("Filmstreifen ein- oder ausblenden"), self._update_filmstrip)
        self._strip_button.setCheckable(True)
        self._strip_button.setChecked(True)
        self._strip_button.hide()
        fullscreen = IconButton("fullscreen", tr("Vollbild (F)"), self.fullscreen_requested.emit, 32)

        self._play = IconButton("pause", tr("Abspielen oder anhalten (Leertaste)"), self.toggle_play, 32)
        self._position = QSlider(Qt.Orientation.Horizontal, focusPolicy=Qt.FocusPolicy.NoFocus)
        self._time = role(QLabel(), "muted")
        self._mute = IconButton("volume", "", self.toggle_mute, 32)
        self._volume = QSlider(Qt.Orientation.Horizontal, focusPolicy=Qt.FocusPolicy.NoFocus)
        self._volume.setRange(0, 100)
        self._volume.setFixedWidth(100)
        self._volume.valueChanged.connect(self._volume_moved)
        self._audio.mutedChanged.connect(self._update_volume)
        self._player.hasAudioChanged.connect(self._update_volume)
        self._player.mediaStatusChanged.connect(self._update_volume)
        self.set_volume(100, False)
        self._position.sliderMoved.connect(self._player.setPosition)
        self._player.durationChanged.connect(lambda d: self._position.setRange(0, d))
        self._player.positionChanged.connect(self._video_position)
        self._player.playbackStateChanged.connect(lambda state: self._play.set_icon(
            "pause" if state == QMediaPlayer.PlaybackState.PlayingState else "play"))
        self._player.errorOccurred.connect(lambda *_: self._show_message(
            tr("Video kann nicht abgespielt werden:\n{error}", error=self._player.errorString())))
        bar = QHBoxLayout()
        bar.setContentsMargins(0, 0, 0, 0)
        bar.setSpacing(GAP)

        def group(*widgets, spacing=2) -> None:
            row = QHBoxLayout()
            row.setSpacing(spacing)
            for widget in widgets:
                row.addWidget(widget)
            bar.addLayout(row)
            bar.addSpacing(GAP)

        group(back)
        group(previous, following)
        bar.addWidget(self._counter)
        bar.addSpacing(GAP)
        bar.addWidget(self._name, 1)
        bar.addSpacing(GAP)
        # Eine Gruppe, damit keine leere Gruppe Breite kostet
        group(self._page_back, self._page_label, self._page_next, self._raw, spacing=TIGHT)
        group(self._frames, self._peaks, *self._zoom)
        group(self._strip_button, self._slides, fullscreen)
        bar.takeAt(bar.count() - 1)  # kein Abstand hinter der letzten Gruppe, rechts derselbe Rand wie links
        video = QHBoxLayout()
        video.setSpacing(PAD)
        for widget in (self._play, self._position, self._time):
            video.addWidget(widget)
        sound = QHBoxLayout()
        sound.setSpacing(GAP)
        sound.addWidget(self._mute)
        sound.addWidget(self._volume)
        video.addLayout(sound)
        # Zurück und Werkzeuge oben, Wiedergabe und Filmstreifen unter dem Bild
        self._bar = _edge_bar("top", bar)
        self._transport = _edge_bar("bottom", video)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(self._bar)
        layout.addWidget(self._stack, 1)
        layout.addWidget(self._transport)
        self.strip = FilmStrip(thumbs, navigation=True)
        self.strip.setAccessibleName(tr("Filmstreifen"))
        self.strip.itemClicked.connect(lambda item: self.step(self.strip.row(item) - self._index))
        self._strip_grip = FilmStripGrip()
        self._strip_grip.moved.connect(self._resize_filmstrip)
        strip_layout = QVBoxLayout()
        strip_layout.setSpacing(0)
        strip_layout.addWidget(self._strip_grip)
        strip_layout.addWidget(self.strip)
        self._filmstrip = _edge_bar("bottom", strip_layout)
        strip_layout.setContentsMargins(PAD, TIGHT, PAD, TIGHT)
        layout.addWidget(self._filmstrip)
        self._filmstrip.hide()

        self._slideshow = QTimer(self, interval=4000)
        self._slideshow.timeout.connect(lambda: self.step(1, wrap=True))

    @property
    def path(self) -> str | None:
        return self._paths[self._index] if self._paths else None

    def open(self, paths: list[str], path: str) -> None:
        self._paths, self._index = list(paths), paths.index(path)
        self.strip.set_paths(self._paths)
        self._show()

    def remove_current(self) -> None:
        """Nach dem Löschen zum nächsten Bild gehen."""
        self._paths.pop(self._index)
        self.strip.set_paths(self._paths)
        if not self._paths:
            self._update_filmstrip()
            self.closed.emit()
            return
        self._index = min(self._index, len(self._paths) - 1)
        self._show()

    def set_faces(self, faces: list) -> None:
        """Gesichter des gezeigten Fotos."""
        self._faces = faces
        self._update_faces()

    def toggle_faces(self) -> None:
        self.show_faces(not self._faces_on)
        self.faces_toggled.emit(self._faces_on)

    def show_faces(self, on: bool) -> None:
        self._faces_on = on
        self._frames.setChecked(on)
        self._update_faces()

    def toggle_peaking(self) -> None:
        ImageView.set_style(peaking=not STYLE.peaking)
        self.peaking_toggled.emit(STYLE.peaking)

    def _update_faces(self) -> None:
        # Die Lage gilt für das Kamerabild, nicht für ein selbst entwickeltes RAW
        show = self._faces_on and not self._developed and not self._page and not self._slideshow.isActive()
        self.image.face_turn = self._loader.turns.get(self.path, 0) if self.path else 0
        self.image.set_faces(self._faces if show else [])

    def replace_path(self, old: str, new: str) -> None:
        self._paths = [new if p == old else p for p in self._paths]
        self.strip.set_paths(self._paths)
        self._update_filmstrip()

    def stop(self) -> None:
        self._page_request += 1
        self._slideshow.stop()
        self._player.stop()
        self._player.setSource(QUrl())
        self.set_faces([])

    def set_chrome_visible(self, visible: bool) -> None:
        self._chrome = visible
        self._bar.setVisible(visible)
        self._transport.setVisible(visible and formats.kind(self.path or "") == "video")
        self._update_filmstrip()

    def _update_filmstrip(self) -> None:
        multiple = len(self._paths) > 1
        self._strip_button.setVisible(multiple)
        self._filmstrip.setVisible(multiple and self._chrome and self._strip_button.isChecked())
        if self.path:
            self.strip.select_path(self.path)

    def _filmstrip_limit(self) -> int:
        return max(FILMSTRIP_MIN, min(FILMSTRIP_MAX, self.height() // 3))

    def set_filmstrip_size(self, size: int) -> None:
        self._filmstrip_size = max(FILMSTRIP_MIN, min(FILMSTRIP_MAX, size))
        self._apply_filmstrip_size()

    def _apply_filmstrip_size(self) -> None:
        self.strip.set_thumbnail_size(min(self._filmstrip_size, self._filmstrip_limit()))
        if self.path:
            self.strip.select_path(self.path)

    def _resize_filmstrip(self, delta: int) -> None:
        current = self.strip.iconSize().width()
        size = max(FILMSTRIP_MIN, min(self._filmstrip_limit(), current + delta))
        if size != current:
            self.set_filmstrip_size(size)
            self.filmstrip_size_changed.emit(size)

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self._apply_filmstrip_size()
        self._fit_bar()

    def _fit_bar(self) -> None:
        """Passt der ganze Dateiname nicht in die Leiste, etwa bei RAW oder mehreren Seiten, weicht der Zähler."""
        # _update_status läuft auch bei jedem Schritt beim Verschieben. Neu einpassen nur, wenn sich die Breite,
        # eine Beschriftung oder die sichtbaren Knöpfe ändern. Ob der Zähler gerade sichtbar ist, zählt nicht dazu
        widgets = self._bar.findChildren(QWidget, options=Qt.FindChildOption.FindDirectChildrenOnly)
        state = (self.width(), *((w.sizeHint().width(), w is not self._counter and w.isHidden()) for w in widgets))
        if state == self._bar_fit:
            return
        self._bar_fit = state
        layout = self._bar.layout()
        self._counter.show()
        layout.activate()
        self._counter.setVisible(layout.sizeHint().width() <= self.width())

    def toggle_slideshow(self) -> None:
        self._slideshow.stop() if self._slideshow.isActive() else self._slideshow.start()
        self._update_status()

    def step(self, delta: int, wrap: bool = False) -> None:
        target = self._index + delta
        if wrap:
            target %= len(self._paths)
        if 0 <= target < len(self._paths) and target != self._index:
            self._index = target
            self._show()

    def refresh(self) -> None:
        """Gezeigtes Bild neu laden, etwa nach dem Drehen."""
        if self.path and formats.kind(self.path) != "video":
            self._load_page(show_thumbnail=True)
            self.strip.viewport().update()
            self._update_faces()

    def step_page(self, delta: int) -> None:
        if 0 <= self._page + delta < self._pages:
            self._page += delta
            self._load_page()

    def toggle_developed(self) -> None:
        """RAW: zwischen Kamerabild und Entwicklung aus den Rohdaten wechseln."""
        if self.path and formats.kind(self.path) == "raw":
            self._developed = not self._developed
            self._developing = True  # Ausschnitt beim Wechsel behalten
            self._load_page()

    def _show(self) -> None:
        path = self.path
        self._player.stop()
        self._player.setSource(QUrl())
        is_video = formats.kind(path) == "video"
        self._transport.setVisible(is_video and self._chrome)
        self._update_filmstrip()
        self._page = 0
        self._pages = 1
        self._developed = self._developing = False
        self._faces = []
        self.current_changed.emit(path)
        if is_video:
            self._page_request += 1
            self._stack.setCurrentWidget(self._video)
            self._player.setSource(QUrl.fromLocalFile(path))
            self._player.play()
            self._update_status()
            return
        try:
            self._pages = formats.page_count(path)
        except Exception:
            pass  # das Laden selbst meldet den Fehler
        self._load_page(show_thumbnail=True)
        for neighbor in (self._index + 1, self._index - 1):
            if 0 <= neighbor < len(self._paths) and formats.kind(self._paths[neighbor]) != "video":
                self._loader.load(self._paths[neighbor])

    def _load_page(self, show_thumbnail: bool = False) -> None:
        self._page_request += 1
        request = self._page_request
        waiting = True

        def current() -> bool:
            return request == self._page_request

        def display(image, preview=None):
            if not current():
                return
            self._stack.setCurrentWidget(self.image)
            if preview is None:
                self.image.set_pixmap(QPixmap.fromImage(image), keep_view=self._developing, source=image.cacheKey())
            else:
                self.image.show_filtered(image, preview)
            self._developing = False
            self._update_status()

        def done(image):
            nonlocal waiting
            waiting = False
            if not current():
                return
            if self._developing and not self.image.fitted:
                display(image)
                return
            # Schon vor dem ersten Zeichnen auf Bildschirmgröße filtern.
            scale = self.image.fit_scale(image.size(), self._stack.contentsRect().size()) * self.image.devicePixelRatioF()
            if scale >= 1:
                display(image)
                return
            size = QSize(max(1, round(image.width() * scale)), max(1, round(image.height() * scale)))
            key = image.cacheKey(), size.width(), size.height()
            if key in self._fitted_images:
                self._fitted_images.move_to_end(key)
                display(image, self._fitted_images[key])
                return

            def filtered(result):
                if not current():
                    return
                if result.isNull():
                    display(image)
                    return
                preview = QPixmap.fromImage(result)
                self._fitted_images[key] = preview
                while len(self._fitted_images) > _CACHED_IMAGES:
                    self._fitted_images.popitem(last=False)
                display(image, preview)

            sample = DisplaySample(image.cacheKey(), size, QRect(QPoint(), size))
            self._loader.resample(image, sample, filtered)

        def failed(error):
            nonlocal waiting
            waiting = False
            if current():
                self._show_message(tr("Datei kann nicht angezeigt werden:\n{error}", error=error))

        self._update_status()
        self._loader.load(self.path, self._page, done, failed, self._developed)
        if show_thumbnail and waiting:
            preview = self._thumbs.get(self.path)
            if preview:
                self._stack.setCurrentWidget(self.image)
                self.image.set_pixmap(preview, analyze=False)
            else:
                self._show_message(tr("Lädt …"))

    def _show_message(self, text: str) -> None:
        self._message.setText(text)
        self._stack.setCurrentWidget(self._message)

    def _video_position(self, position: int) -> None:
        if not self._position.isSliderDown():
            self._position.setValue(position)
        self._time.setText(f"{_clock(position)} / {_clock(self._player.duration())}")

    def toggle_play(self) -> None:
        playing = self._player.playbackState() == QMediaPlayer.PlaybackState.PlayingState
        self._player.pause() if playing else self._player.play()

    @property
    def volume(self) -> tuple[int, bool]:
        """Reglerstellung von 0 bis 100 und ob stummgeschaltet ist."""
        return self._volume.value(), self._audio.isMuted()

    def set_volume(self, percent: int, muted: bool) -> None:
        self._volume.setValue(percent)
        self._volume_moved(self._volume.value())
        self._audio.setMuted(muted)
        self._update_volume()

    def toggle_mute(self) -> None:
        if not self._player.hasAudio():
            return
        if self._audio.isMuted() or not self._volume.value():
            self._volume.setValue(self._volume.value() or 50)
            self._audio.setMuted(False)
        else:
            self._audio.setMuted(True)

    def _volume_moved(self, percent: int) -> None:
        # Das Ohr hört logarithmisch: Halbe Reglerstellung soll halb so laut klingen.
        self._audio.setVolume(QtAudio.convertVolume(
            percent / 100, QtAudio.VolumeScale.LogarithmicVolumeScale,
            QtAudio.VolumeScale.LinearVolumeScale))
        self._audio.setMuted(False)
        self._update_volume()

    def _update_volume(self, *_) -> None:
        percent, muted = self.volume
        silent = muted or not percent
        self._mute.set_icon("muted" if silent else "volume")
        has_audio = self._player.hasAudio()
        self._mute.setEnabled(has_audio)
        self._volume.setEnabled(has_audio)
        tip = tr("Ton einschalten (M)") if silent else tr("Ton ausschalten (M)")
        self._mute.setToolTip(tip if has_audio else tr("Dieses Video hat keinen Ton"))
        self._mute.setAccessibleName(self._mute.toolTip())
        self._volume.setToolTip(tr("Lautstärke: {percent} %", percent=percent) if has_audio else self._mute.toolTip())

    def _toggle_fit(self) -> None:
        self.image.actual_size() if self.image.fitted else self.image.fit()

    def _update_status(self) -> None:
        if not self._paths:
            return
        self._name.setText(os.path.basename(self.path))
        self._name.setToolTip(os.path.basename(self.path))
        self._counter.setText(tr("{number} von {n}", number=self._index + 1, n=len(self._paths)))
        for widget in (self._page_back, self._page_label, self._page_next):
            widget.setVisible(self._pages > 1)
        # Kurz, damit bei 1280 Breite der Dateiname erkennbar bleibt
        self._page_label.setText(f"{self._page + 1} / {self._pages}")
        self._page_label.setToolTip(tr("Seite {number} von {pages}", number=self._page + 1, pages=self._pages))
        is_raw = formats.kind(self.path) == "raw"
        self._raw.setVisible(is_raw)
        self._raw.setChecked(self._developed)
        is_video = formats.kind(self.path) == "video"
        self._peaks.setEnabled(not is_video)
        self._peaks.setChecked(STYLE.peaking and not is_video)
        if is_raw and self._developed and self._developing:
            note = tr("RAW wird entwickelt …")
        elif not is_video and self._stack.currentWidget() is self.image and self.image.peaking_empty():
            note = tr("Kaum scharfe Kanten gefunden")
        else:
            note = ""
        self._note.setText(note)
        self._note.setVisible(bool(note))
        for widget in self._zoom:
            widget.setVisible(not is_video)
        self._frames.setVisible(not is_video)
        self._update_faces()
        self._percent.setText(f"{self.image.percent()} %")
        self._slides.setChecked(self._slideshow.isActive())
        self._fit_bar()

    def keyPressEvent(self, event) -> None:
        is_video = formats.kind(self.path) == "video" if self.path else False
        match event.key():
            case Qt.Key.Key_Left | Qt.Key.Key_Up:
                self.step(-1)
            case Qt.Key.Key_Right | Qt.Key.Key_Down:
                self.step(1)
            case Qt.Key.Key_Space:
                self.toggle_play() if is_video else self.step(1)
            case Qt.Key.Key_PageUp:
                self.step_page(-1)
            case Qt.Key.Key_PageDown:
                self.step_page(1)
            case Qt.Key.Key_Plus | Qt.Key.Key_Equal:
                self.image.zoom(1.25)
            case Qt.Key.Key_Minus:
                self.image.zoom(0.8)
            case Qt.Key.Key_Z:
                self._toggle_fit()
            case Qt.Key.Key_M if is_video:
                self.toggle_mute()
            case Qt.Key.Key_G if not is_video:
                self.toggle_faces()
            case Qt.Key.Key_R:
                self.toggle_developed()
            case Qt.Key.Key_Escape | Qt.Key.Key_Return | Qt.Key.Key_Enter:
                self.closed.emit()
            case _:
                super().keyPressEvent(event)


class CompareView(QWidget):
    """Zwei bis vier Bilder nebeneinander; Zoom und Ausschnitt laufen gemeinsam.

    Zwei Bilder lassen sich auch übereinanderlegen: Links der verschiebbaren Linie liegt das erste, rechts das zweite.
    """

    closed = Signal()

    def __init__(self, loader: ImageLoader, parent=None):
        super().__init__(parent)
        self._loader = loader
        self._views: list[ImageView] = []
        self._syncing = False
        self._token = 0
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._title = QLabel()
        self._slider = QToolButton(checkable=True, focusPolicy=Qt.FocusPolicy.NoFocus, text=tr("Schieberegler"),
                                   toolTip=tr("Zwei Bilder übereinanderlegen und mit einer Linie vergleichen (S)"))
        self._slider.setProperty("wide", True)
        self._slider.setFixedHeight(32)
        self._slider.clicked.connect(lambda _=False: self.toggle_slider())
        top = QHBoxLayout()
        top.setSpacing(GAP)
        top.addWidget(IconButton("back", tr("Zurück zur Übersicht (Esc)"), self.closed.emit, 32))
        top.addSpacing(GAP)
        top.addWidget(self._title, 1)
        top.addWidget(self._slider)
        images = QWidget()
        self._grid = QGridLayout(images)
        self._grid.setContentsMargins(0, 0, 0, 0)
        self._grid.setSpacing(2)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(_edge_bar("top", top))
        layout.addWidget(images, 1)
        self._paths: list[str] = []
        self.slider = False

    def open(self, paths: list[str], slider: bool | None = None) -> None:
        self._token += 1
        token = self._token
        while self._grid.count():
            self._grid.takeAt(0).widget().deleteLater()
        self._views = []
        self._paths = list(paths)
        if slider is not None:
            self.slider = slider
        self._title.setText(tr("{count} Bilder im Vergleich", count=len(paths)))
        self._slider.setVisible(len(paths) == 2)
        self._slider.setChecked(self.slider and len(paths) == 2)
        if self.slider and len(paths) == 2:
            self._open_slider(paths, token)
            return
        columns = len(paths) if len(paths) < 4 else 2
        for number, path in enumerate(paths):
            view = ImageView(self._loader)
            caption = QLabel(os.path.basename(path), objectName="caption", alignment=Qt.AlignmentFlag.AlignCenter)
            view.changed.connect(lambda v=view: self._sync(v))
            box = QWidget()
            layout = QVBoxLayout(box)
            layout.setContentsMargins(0, 0, 0, 0)
            layout.setSpacing(0)
            layout.addWidget(view, 1)
            layout.addWidget(caption)
            self._grid.addWidget(box, number // columns, number % columns)
            self._views.append(view)

            def done(image, v=view):
                if token == self._token:
                    v.set_pixmap(QPixmap.fromImage(image), source=image.cacheKey())

            def failed(error, c=caption, name=os.path.basename(path)):
                if token == self._token:
                    c.setText(tr("{name}: nicht lesbar ({error})", name=name, error=error))

            self._loader.load(path, 0, done, failed)

    def _open_slider(self, paths: list[str], token: int) -> None:
        view = ImageView(self._loader)
        names = QWidget(objectName="caption")
        row = QHBoxLayout(names)
        row.setContentsMargins(0, 0, 0, 0)
        captions = []
        for path, alignment in zip(paths, (Qt.AlignmentFlag.AlignLeft, Qt.AlignmentFlag.AlignRight)):
            caption = ElidedLabel(os.path.basename(path))
            caption.setObjectName("caption")
            caption.setAlignment(alignment | Qt.AlignmentFlag.AlignVCenter)
            row.addWidget(caption, 1)
            captions.append(caption)
        box = QWidget()
        layout = QVBoxLayout(box)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(view, 1)
        layout.addWidget(names)
        self._grid.addWidget(box, 0, 0)
        self._views.append(view)

        def base(image):
            if token == self._token:
                view.set_pixmap(QPixmap.fromImage(image), source=image.cacheKey())

        def overlay(image):
            if token == self._token:
                view.set_split(QPixmap.fromImage(image), source=image.cacheKey())

        for path, done, caption in zip(reversed(paths), (base, overlay), reversed(captions)):
            def failed(error, c=caption, name=os.path.basename(path)):
                if token == self._token:
                    c.setText(tr("{name}: nicht lesbar ({error})", name=name, error=error))
            self._loader.load(path, 0, done, failed)

    def toggle_slider(self) -> None:
        """Zwischen nebeneinander und übereinander mit Schieberegler wechseln, nur bei zwei Bildern."""
        if len(self._paths) == 2:
            self.open(self._paths, not self.slider)

    def _sync(self, source: ImageView) -> None:
        if self._syncing:
            return
        self._syncing = True
        try:
            for view in self._views:
                if view is not source:
                    view.fit() if source.fitted else view.apply_state(source.view_state())
        finally:
            self._syncing = False

    def keyPressEvent(self, event) -> None:
        first = self._views[0] if self._views else None
        match event.key():
            case Qt.Key.Key_Escape | Qt.Key.Key_Return:
                self.closed.emit()
            case Qt.Key.Key_Plus | Qt.Key.Key_Equal if first:
                first.zoom(1.25)
            case Qt.Key.Key_Minus if first:
                first.zoom(0.8)
            case Qt.Key.Key_Z if first:
                first.actual_size() if first.fitted else first.fit()
            case Qt.Key.Key_S:
                self.toggle_slider()
            case _:
                super().keyPressEvent(event)
