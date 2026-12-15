"""Einzelbildansicht mit Zoom, Seiten und Videowiedergabe sowie Bildvergleich."""

from __future__ import annotations

import os
from collections import OrderedDict

from PySide6.QtCore import QEvent, QPoint, QPointF, QRectF, Qt, QTimer, QUrl, Signal
from PySide6.QtGui import QColor, QFontMetricsF, QImage, QPainter, QPen, QPixmap
from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer, QtAudio
from PySide6.QtMultimediaWidgets import QVideoWidget
from PySide6.QtWidgets import (QGraphicsPixmapItem, QGraphicsScene, QGraphicsView, QGridLayout,
                               QHBoxLayout, QLabel, QSlider, QStackedWidget, QToolButton,
                               QVBoxLayout, QWidget)

from .. import formats
from ..i18n import tr
from .common import Tasks, to_qimage
from .theme import GAP, PAD, ROW, TIGHT, VIEWER
from .thumbs import Thumbnails
from .widgets import ElidedLabel, IconButton, role

_CACHED_IMAGES = 4


def _clock(milliseconds: int) -> str:
    minutes, seconds = divmod(milliseconds // 1000, 60)
    return f"{minutes}:{seconds:02}"


class ImageView(QGraphicsView):
    """Zoombares Bild. Skala und Ausschnitt lassen sich mit anderen Ansichten teilen."""

    changed = Signal()
    face_clicked = Signal(object, QPoint)  # Person, Stelle auf dem Bildschirm

    def __init__(self, parent=None):
        super().__init__(parent)
        self._faces: list = []
        self._over_face = self._pressed_face = -1
        self._scene = QGraphicsScene(self)
        self._item = QGraphicsPixmapItem()
        self._item.setTransformationMode(Qt.TransformationMode.SmoothTransformation)
        self._scene.addItem(self._item)
        self.setScene(self._scene)
        self.setBackgroundBrush(QColor(VIEWER))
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

    def set_pixmap(self, pixmap: QPixmap, keep_view: bool = False) -> None:
        state = self.view_state() if keep_view and not self.fitted else None
        self._item.setPixmap(pixmap)
        self._scene.setSceneRect(QRectF(pixmap.rect()))
        if state:
            self.apply_state(state)
        else:
            self.fit()

    def fit(self) -> None:
        self.fitted = True
        rect = self._scene.sceneRect()
        if rect.isEmpty():
            return
        # Kleine Bilder nicht über 100 % vergrößern
        ratio = self.devicePixelRatioF()
        size = self.viewport().size()
        scale = min(size.width() / rect.width(), size.height() / rect.height(), 1 / ratio)
        self.resetTransform()
        self.scale(scale, scale)
        self.centerOn(rect.center())
        self.changed.emit()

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
        x, y, w, h = self._faces[number].face_box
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

    def drawForeground(self, painter, rect) -> None:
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
        # Große Gesichter füllen vergrößert die Ansicht. Dann zieht die Maus wie gewohnt das
        # Bild, und nur das Schild öffnet das Menü.
        self._pressed_face = self._button_at(event) if event.button() == Qt.MouseButton.LeftButton else -1
        if self._pressed_face < 0:
            super().mousePressEvent(event)

    def mouseReleaseEvent(self, event) -> None:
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
        delta = event.angleDelta().y() or event.pixelDelta().y()
        if delta:
            self.zoom(1.0015 ** delta)

    def viewportEvent(self, event) -> bool:
        if (event.type() == QEvent.Type.NativeGesture
                and event.gestureType() == Qt.NativeGestureType.ZoomNativeGesture):
            self.zoom(1 + event.value())
            return True
        return super().viewportEvent(event)

    def mouseDoubleClickEvent(self, event) -> None:
        self.actual_size() if self.fitted else self.fit()

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        if self.fitted:
            self.fit()


class ImageLoader:
    """Lädt volle Bilder im Hintergrund und hält die letzten im Speicher."""

    def __init__(self, parent):
        self._tasks = Tasks(parent, 3)
        self._cache: OrderedDict[tuple, QImage] = OrderedDict()
        self._waiting: dict[tuple, list] = {}

    def load(self, path: str, page: int = 0, done=None, failed=None, develop: bool = False) -> None:
        try:
            key = (path, page, develop, os.stat(path).st_mtime_ns)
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

        self._tasks.run(lambda: to_qimage(formats.load(path, page=page, camera_image=not develop)), finished, broken,
                        priority=1 if done else 0)

    def shutdown(self) -> None:
        self._tasks.shutdown()


class Viewer(QWidget):
    closed = Signal()
    fullscreen_requested = Signal()
    current_changed = Signal(str)
    faces_toggled = Signal(bool)

    def __init__(self, thumbs: Thumbnails, loader: ImageLoader, parent=None):
        super().__init__(parent)
        self._thumbs, self._loader = thumbs, loader
        self._paths: list[str] = []
        self._index = 0
        self._page = self._pages = 0
        self._developed = self._developing = False
        self._faces_on = True
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

        self.image = ImageView()
        self.image.changed.connect(self._update_status)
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
        self._note = role(QLabel(), "muted")
        self._raw = QToolButton(checkable=True, focusPolicy=Qt.FocusPolicy.NoFocus,
                                text=tr("RAW entwickeln"), toolTip=tr("Aus den Rohdaten entwickeln statt "
                                "das Bild der Kamera zeigen (R)"))
        self._raw.setProperty("wide", True)
        self._raw.setFixedHeight(32)
        self._raw.clicked.connect(lambda _=False: self.toggle_developed())
        self._page_back = IconButton("previous", tr("Vorherige Seite (Bild ↑)"), lambda: self.step_page(-1), 32)
        self._page_label = role(QLabel(), "muted")
        self._page_next = IconButton("next", tr("Nächste Seite (Bild ↓)"), lambda: self.step_page(1), 32)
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
        self._slides = IconButton("slideshow", tr("Diashow"), self.toggle_slideshow, 32)
        self._slides.setCheckable(True)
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
        bar.addWidget(self._note)
        bar.addSpacing(GAP)
        group(self._page_back, self._page_label, self._page_next, spacing=TIGHT)
        group(self._raw)
        group(self._frames, *self._zoom)
        group(self._slides, fullscreen)
        video = QHBoxLayout()
        video.setSpacing(PAD)
        for widget in (self._play, self._position, self._time):
            video.addWidget(widget)
        sound = QHBoxLayout()
        sound.setSpacing(GAP)
        sound.addWidget(self._mute)
        sound.addWidget(self._volume)
        video.addLayout(sound)
        video.addSpacing(GAP)
        self._bar = QWidget(objectName="bar")
        self._bar.setProperty("edge", "bottom")
        self._bar.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
        rows = QVBoxLayout(self._bar)
        rows.setContentsMargins(PAD, ROW, PAD, ROW)
        rows.setSpacing(GAP)
        rows.addLayout(video)
        rows.addLayout(bar)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(self._stack, 1)
        layout.addWidget(self._bar)

        self._slideshow = QTimer(self, interval=4000)
        self._slideshow.timeout.connect(lambda: self.step(1, wrap=True))

    @property
    def path(self) -> str | None:
        return self._paths[self._index] if self._paths else None

    def open(self, paths: list[str], path: str) -> None:
        self._paths, self._index = list(paths), paths.index(path)
        self._show()

    def remove_current(self) -> None:
        """Nach dem Löschen zum nächsten Bild gehen."""
        self._paths.pop(self._index)
        if not self._paths:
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

    def _update_faces(self) -> None:
        # Die Lage gilt für das Kamerabild, nicht für ein selbst entwickeltes RAW
        show = self._faces_on and not self._developed and not self._page and not self._slideshow.isActive()
        self.image.set_faces(self._faces if show else [])

    def replace_path(self, old: str, new: str) -> None:
        self._paths = [new if p == old else p for p in self._paths]

    def stop(self) -> None:
        self._slideshow.stop()
        self._player.stop()
        self._player.setSource(QUrl())
        self.set_faces([])

    def set_chrome_visible(self, visible: bool) -> None:
        self._bar.setVisible(visible)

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
        self._play.setVisible(is_video)
        self._position.setVisible(is_video)
        for widget in (self._time, self._mute, self._volume):
            widget.setVisible(is_video)
        self._page = 0
        self._pages = 1
        self._developed = self._developing = False
        self._faces = []
        self.current_changed.emit(path)
        if is_video:
            self._stack.setCurrentWidget(self._video)
            self._player.setSource(QUrl.fromLocalFile(path))
            self._player.play()
            self._update_status()
            return
        try:
            self._pages = formats.page_count(path)
        except Exception:
            pass  # das Laden selbst meldet den Fehler
        preview = self._thumbs.get(path)
        if preview:
            self._stack.setCurrentWidget(self.image)
            self.image.set_pixmap(preview)
        else:
            self._show_message(tr("Lädt …"))
        self._load_page()
        for neighbor in (self._index + 1, self._index - 1):
            if 0 <= neighbor < len(self._paths) and formats.kind(self._paths[neighbor]) != "video":
                self._loader.load(self._paths[neighbor])

    def _load_page(self) -> None:
        wanted = (self.path, self._page, self._developed)

        def current() -> bool:
            return (self.path, self._page, self._developed) == wanted

        def done(image):
            if current():
                self._stack.setCurrentWidget(self.image)
                self.image.set_pixmap(QPixmap.fromImage(image), keep_view=self._developing)
                self._developing = False
                self._update_status()

        def failed(error):
            if current():
                self._show_message(tr("Datei kann nicht angezeigt werden:\n{error}", error=error))

        self._loader.load(self.path, self._page, done, failed, self._developed)
        self._update_status()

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
        self._counter.setText(tr("{number} von {n}", number=self._index + 1, n=len(self._paths)))
        for widget in (self._page_back, self._page_label, self._page_next):
            widget.setVisible(self._pages > 1)
        self._page_label.setText(tr("Seite {number} von {pages}", number=self._page + 1, pages=self._pages))
        is_raw = formats.kind(self.path) == "raw"
        self._raw.setVisible(is_raw)
        self._raw.setChecked(self._developed)
        self._note.setText(tr("RAW wird entwickelt …") if is_raw and self._developed and self._developing
                           else "")
        is_video = formats.kind(self.path) == "video"
        for widget in self._zoom:
            widget.setVisible(not is_video)
        self._frames.setVisible(not is_video)
        self._update_faces()
        self._percent.setText(f"{self.image.percent()} %")
        self._slides.setChecked(self._slideshow.isActive())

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
    """Zwei bis vier Bilder nebeneinander; Zoom und Ausschnitt laufen gemeinsam."""

    closed = Signal()

    def __init__(self, loader: ImageLoader, parent=None):
        super().__init__(parent)
        self._loader = loader
        self._views: list[ImageView] = []
        self._syncing = False
        self._token = 0
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._grid = QGridLayout(self)
        self._grid.setContentsMargins(0, 0, 0, 0)
        self._grid.setSpacing(2)

    def open(self, paths: list[str]) -> None:
        self._token += 1
        token = self._token
        while self._grid.count():
            self._grid.takeAt(0).widget().deleteLater()
        self._views = []
        columns = len(paths) if len(paths) < 4 else 2
        for number, path in enumerate(paths):
            view = ImageView()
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
                    v.set_pixmap(QPixmap.fromImage(image))

            def failed(error, c=caption, name=os.path.basename(path)):
                if token == self._token:
                    c.setText(tr("{name}: nicht lesbar ({error})", name=name, error=error))

            self._loader.load(path, 0, done, failed)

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
            case _:
                super().keyPressEvent(event)
