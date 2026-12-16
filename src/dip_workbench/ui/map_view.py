"""Weltkarte mit Fotogruppen und kleine Karte für ein einzelnes Bild.

Kartenbilder kommen nur nach Zustimmung aus dem Netz.
"""

from __future__ import annotations

import math
from collections import OrderedDict
from importlib.metadata import version
from pathlib import Path

from PySide6.QtCore import (QEasingCurve, QEvent, QMimeData, QObject, QPointF, QRect, QRectF, QSize, Qt, QUrl,
                            QVariantAnimation, Signal)
from PySide6.QtGui import QColor, QFont, QIcon, QPainter, QPainterPath, QPen, QPixmap, QPixmapCache
from PySide6.QtNetwork import (QNetworkAccessManager, QNetworkDiskCache, QNetworkReply,
                               QNetworkRequest)
from PySide6.QtWidgets import (QAbstractItemView, QComboBox, QHBoxLayout, QLabel, QLineEdit, QListView,
                               QListWidget, QListWidgetItem, QMenu, QPushButton, QToolTip, QVBoxLayout, QWidget)

from ..clusters import MAX_ZOOM, MIN_ZOOM, TILE, Clusters, Node, project
from ..i18n import tr
from .common import Tasks
from .theme import CONTROL, GAP, MAP, PAD, ROW, SMALL, TIGHT, theme
from .thumbs import Thumbnails
from .widgets import IconButton, role

_MARKER = 46  # Kantenlänge der Fotos auf der Karte
_STRIP = 96  # Kantenlänge der Fotos im Filmstreifen beim Verorten
_FOUND_ZOOM = 13  # so nah fliegt die Karte an einen gesuchten Ort


def unproject(x: float, y: float) -> tuple[float, float]:
    """Gegenstück zu `project`: Web-Mercator 0..1 zurück in Breite und Länge."""
    return math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * y)))), x * 360 - 180


class TileStore(QObject):
    """Kartenkacheln für alle Karten, im Speicher und auf der Platte zwischengespeichert."""

    loaded = Signal()
    permitted = Signal()

    def __init__(self, cache_dir: Path, allowed: bool, parent=None):
        super().__init__(parent)
        self.allowed = allowed
        self._tiles: OrderedDict[tuple, QPixmap] = OrderedDict()
        self._requested: set[tuple] = set()
        self._network = QNetworkAccessManager(self)
        cache = QNetworkDiskCache(self)
        cache.setCacheDirectory(str(cache_dir))
        cache.setMaximumCacheSize(200 * 1024 * 1024)
        self._network.setCache(cache)
        self._network.finished.connect(self._finished)

    def allow(self) -> None:
        self.allowed = True
        self.permitted.emit()

    def retry(self) -> None:
        """Fehlgeschlagene Kacheln beim nächsten Zeichnen erneut anfordern."""
        self._requested.clear()

    def get(self, key: tuple[int, int, int], request: bool = True) -> QPixmap | None:
        if key in self._tiles:
            self._tiles.move_to_end(key)
            return self._tiles[key]
        if request and self.allowed and key not in self._requested:
            self._requested.add(key)
            message = QNetworkRequest(QUrl("https://tile.openstreetmap.org/{}/{}/{}.png".format(*key)))
            message.setHeader(QNetworkRequest.KnownHeaders.UserAgentHeader, f"DIP-Workbench/{version('dip-workbench')}")
            message.setAttribute(QNetworkRequest.Attribute.CacheLoadControlAttribute,
                                 QNetworkRequest.CacheLoadControl.PreferCache)
            message.setAttribute(QNetworkRequest.Attribute.User, key)
            self._network.get(message)
        return None

    def _finished(self, reply: QNetworkReply) -> None:
        key = tuple(reply.request().attribute(QNetworkRequest.Attribute.User))
        pixmap = QPixmap()
        if reply.error() == QNetworkReply.NetworkError.NoError and pixmap.loadFromData(reply.readAll()):
            self._tiles[key] = pixmap
            self._requested.discard(key)
            while len(self._tiles) > 500:
                self._tiles.popitem(last=False)
            self.loaded.emit()
        # Fehlgeschlagene Kacheln bleiben vorgemerkt, damit keine Anfrageschleife entsteht.
        reply.deleteLater()


class _Canvas(QWidget):
    """Kartenhintergrund mit stufenlosem Zoom."""

    def __init__(self, tiles: TileStore, parent=None):
        super().__init__(parent)
        self.tiles = tiles
        self.center, self.zoom = (0.5, 0.37), 2.0
        tiles.loaded.connect(self.update)
        tiles.permitted.connect(self.update)

    def world(self) -> float:
        return TILE * 2 ** self.zoom

    def origin(self) -> tuple[float, float]:
        return (self.center[0] * self.world() - self.width() / 2,
                self.center[1] * self.world() - self.height() / 2)

    def paint_tiles(self, painter: QPainter) -> None:
        painter.fillRect(self.rect(), theme["canvas"])
        if not self.tiles.allowed:
            return
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        left, top = self.origin()
        level = max(0, min(19, round(self.zoom)))
        count = 2 ** level
        size = self.world() / count
        for ty in range(max(0, int(top // size)), min(count, int((top + self.height()) // size) + 1)):
            for tx in range(int(left // size), int((left + self.width()) // size) + 1):
                x, y = round(tx * size - left), round(ty * size - top)
                target = QRect(x, y, round((tx + 1) * size - left) - x, round((ty + 1) * size - top) - y)
                if pixmap := self.tiles.get((level, tx % count, ty)):
                    painter.drawPixmap(target, pixmap)
                    continue
                # Bis die Kachel da ist, den Ausschnitt einer gröberen zeigen
                for up in range(1, min(level, 6) + 1):
                    key = (level - up, (tx % count) >> up, ty >> up)
                    if pixmap := self.tiles.get(key, request=False):
                        part = TILE / 2 ** up
                        painter.drawPixmap(QRectF(target), pixmap, QRectF(
                            ((tx % count) % 2 ** up) * part, (ty % 2 ** up) * part, part, part))
                        break

    def paint_credit(self, painter: QPainter) -> None:
        if not self.tiles.allowed:
            return
        font = QFont(self.font())
        font.setPixelSize(SMALL)
        painter.setFont(font)
        text = tr("© OpenStreetMap-Mitwirkende")
        box = QRect(0, 0, painter.fontMetrics().horizontalAdvance(text) + 12, 18)
        box.moveBottomRight(self.rect().bottomRight())
        painter.fillRect(box, QColor(255, 255, 255, 200))
        painter.setPen(QColor(MAP["text"]))
        painter.drawText(box, Qt.AlignmentFlag.AlignCenter, text)


class MapView(_Canvas):
    """Große Karte: Fotos erscheinen als Gruppen, die sich beim Hineinzoomen teilen."""

    picked = Signal(list)  # Pfade, die als Raster gezeigt werden sollen
    moved = Signal()
    spot = Signal(float, float)  # beim Verorten: Klick auf diese Stelle (Breite, Länge)
    dropped = Signal(list, float, float)  # beim Verorten: Dateien auf diese Stelle gezogen

    def __init__(self, tiles: TileStore, thumbs: Thumbnails, tasks: Tasks, parent=None):
        super().__init__(tiles, parent)
        self._thumbs, self._tasks = thumbs, tasks
        self.clusters = Clusters()
        self._request = 0
        self._level = round(self.zoom)
        self._drawn: list[tuple[QRectF, Node]] = []
        self._focus = ""  # hervorgehobene Datei
        self._press = self._drag = None
        self.loading = False
        self.placing = False  # Verorten: ein Klick setzt den Ort statt eine Gruppe zu öffnen
        self.setAcceptDrops(True)
        self.setMouseTracking(True)
        self.setMinimumHeight(200)
        thumbs.ready.connect(lambda _: self.update())
        self._split = QVariantAnimation(self, duration=260, startValue=0.0, endValue=1.0)
        self._split.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._split.valueChanged.connect(lambda _: self.update())
        self._from = self._level  # Stufe, aus der die Gruppen gerade kommen
        self._flight = QVariantAnimation(self, duration=420, startValue=0.0, endValue=1.0)
        self._flight.setEasingCurve(QEasingCurve.Type.InOutCubic)
        self._flight.valueChanged.connect(self._fly)

        self._controls = QWidget(self, objectName="card")
        self._controls.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
        column = QVBoxLayout(self._controls)
        column.setContentsMargins(TIGHT, TIGHT, TIGHT, TIGHT)
        column.setSpacing(2)
        for icon, tip, slot in (("plus", tr("Hineinzoomen (+)"), lambda: self._step(1)),
                                ("minus", tr("Herauszoomen (−)"), lambda: self._step(-1)),
                                ("fit", tr("Alle Fotos zeigen"), self.fit_all)):
            column.addWidget(IconButton(icon, tip, slot, 32))
        self._consent = QWidget(self, objectName="card")
        self._consent.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
        layout = QVBoxLayout(self._consent)
        layout.setContentsMargins(PAD, PAD, PAD, PAD)
        layout.setSpacing(ROW)
        layout.addWidget(QLabel(
            tr("Für den Kartenhintergrund lädt DIP Workbench Kartenbilder von openstreetmap.org, hier\n"
            "und für die kleine Karte im Info-Bereich. Der Dienst sieht dabei deine IP-Adresse\n"
            "und den gezeigten Ausschnitt, nicht aber deine Fotos.")))
        button = QPushButton(tr("Kartenbilder laden"))
        button.clicked.connect(tiles.allow)
        layout.addWidget(button, alignment=Qt.AlignmentFlag.AlignLeft)
        self._consent.move(PAD, PAD)
        self._consent.setVisible(not tiles.allowed)
        tiles.permitted.connect(self._consent.hide)

    # --- Inhalt ------------------------------------------------------------

    def set_points(self, located: list[tuple[str, float, float]], fit: bool = True,
                   focus: str = "") -> None:
        self._request += 1
        request = self._request
        self.loading = True
        self._focus = focus
        self.moved.emit()

        def done(clusters):
            if request != self._request:
                return
            self.loading = False
            self.clusters = clusters
            self._split.stop()
            if focus in clusters.leaf_of:
                leaf = clusters.leaf_of[focus]
                self._jump((leaf.x, leaf.y), 16)
            elif fit and len(clusters):
                self._jump(*self._fitting(clusters.bounds(), 14))
            self.moved.emit()
            self.update()

        self._tasks.run(lambda: Clusters(located), done, priority=5)

    def _fitting(self, bounds, most: float = MAX_ZOOM) -> tuple[tuple[float, float], float]:
        left, top, right, bottom = bounds
        span = max((right - left) / max(self.width() - 160, 200),
                   (bottom - top) / max(self.height() - 160, 200), 1e-12)
        zoom = max(MIN_ZOOM, min(most, math.log2(1 / span / TILE)))
        return ((left + right) / 2, (top + bottom) / 2), zoom

    def fit_all(self) -> None:
        if len(self.clusters):
            self._travel(*self._fitting(self.clusters.bounds(), 14))

    def _visible_nodes(self) -> list[Node]:
        left, top = self.origin()
        world = self.world()
        return self.clusters.visible(MAX_ZOOM, left / world, top / world,
                                     (left + self.width()) / world, (top + self.height()) / world)

    def visible_count(self) -> int:
        return sum(node.count for node in self._visible_nodes())

    def visible_paths(self) -> list[str]:
        return [path for node in self._visible_nodes() for path in node.all_paths()]

    # --- Bewegung ----------------------------------------------------------

    def _jump(self, center: tuple[float, float], zoom: float) -> None:
        self.center = tuple(min(1.0, max(0.0, value)) for value in center)
        self.zoom = max(MIN_ZOOM, min(MAX_ZOOM, zoom))
        level = round(self.zoom)
        if level != self._level:
            self.tiles.retry()
            self._from, self._level = self._level, level
            self._split.stop()
            self._split.start()
        self.moved.emit()
        self.update()

    def _travel(self, center: tuple[float, float], zoom: float) -> None:
        self._flight.stop()
        self._route = (self.center, self.zoom, center, max(MIN_ZOOM, min(MAX_ZOOM, zoom)))
        self._flight.start()

    def _fly(self, t: float) -> None:
        (x0, y0), z0, (x1, y1), z1 = self._route
        zoom = z0 + (z1 - z0) * t
        # Den Zielpunkt gleichmäßig über den Bildschirm führen, nicht über die Welt
        rest = (1 - t) * 2 ** (z0 - zoom)
        self._jump((x1 + (x0 - x1) * rest, y1 + (y0 - y1) * rest), zoom)

    def _step(self, delta: float) -> None:
        goal = self._route[3] if self._flight.state() == QVariantAnimation.State.Running else self.zoom
        self._travel(self.center, goal + delta)

    def zoom_at(self, position: QPointF, delta: float) -> None:
        self._flight.stop()
        zoom = max(MIN_ZOOM, min(MAX_ZOOM, self.zoom + delta))
        left, top = self.origin()
        fx, fy = (left + position.x()) / self.world(), (top + position.y()) / self.world()
        world = TILE * 2 ** zoom
        self._jump((fx + (self.width() / 2 - position.x()) / world,
                    fy + (self.height() / 2 - position.y()) / world), zoom)

    # --- Zeichnen ----------------------------------------------------------

    def _markers(self) -> list[tuple[float, float, Node]]:
        """(x, y, Gruppe) im sichtbaren Bereich, während einer Teilung unterwegs."""
        left, top = self.origin()
        world, margin = self.world(), _MARKER
        moving = self._split.state() != QVariantAnimation.State.Stopped
        t = self._split.currentValue() if moving else 1.0
        # Beim Hineinzoomen starten die Teile bei ihrer Gruppe, beim Herauszoomen laufen sie hin.
        apart = self._level >= self._from
        level = self._level if apart or not moving else self._from
        # Während der Bewegung auch knapp außerhalb liegende Gruppen mitnehmen
        reach = margin + (max(self.width(), self.height()) / 2 if moving else 0)
        nodes = self.clusters.visible(level, (left - reach) / world, (top - reach) / world,
                                      (left + self.width() + reach) / world,
                                      (top + self.height() + reach) / world)
        result = []
        for node in nodes:
            x, y = node.x, node.y
            if moving:
                group = node.at(self._from if apart else self._level)
                part = t if apart else 1 - t
                x, y = group.x + (x - group.x) * part, group.y + (y - group.y) * part
            result.append((x * world - left, y * world - top, node))
        return result

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.paint_tiles(painter)
        focus = self.clusters.leaf_of.get(self._focus)
        markers = self._markers()
        markers.sort(key=lambda m: (bool(focus) and focus.at(m[2].level) is m[2], m[1]))
        self._drawn = []
        for x, y, node in markers:
            box = QRectF(x - _MARKER / 2, y - _MARKER / 2, _MARKER, _MARKER)
            self._paint_marker(painter, box, node, bool(focus) and focus.at(node.level) is node)
            self._drawn.append((box, node))
        if not len(self.clusters):
            painter.setPen(theme["text"])
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, tr("Karte wird vorbereitet …")
                             if self.loading else tr("Hier gibt es keine Fotos mit GPS-Koordinaten."))
        self.paint_credit(painter)

    def _paint_marker(self, painter: QPainter, box: QRectF, node: Node, focused: bool) -> None:
        # Kartenkacheln sind immer hell, deshalb sehen Marken in beiden Darstellungen gleich aus
        painter.setPen(QPen(QColor(MAP["ink" if focused else "line"]), 3 if focused else 1))
        painter.setBrush(QColor("white"))
        painter.drawRoundedRect(box, 7, 7)
        inner = box.adjusted(3, 3, -3, -3)
        if photo := self._cover(node.cover(), QSize(round(inner.width()), round(inner.height()))):
            painter.drawPixmap(inner.topLeft(), photo)
        else:
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(MAP["empty"]))
            painter.drawRoundedRect(inner, 5, 5)
        if node.count == 1:
            return
        font = QFont(self.font())
        font.setPixelSize(SMALL)
        font.setWeight(QFont.Weight.DemiBold)
        painter.setFont(font)
        text = str(node.count) if node.count < 10000 else f"{node.count // 1000}k"
        width = max(20, painter.fontMetrics().horizontalAdvance(text) + 12)
        badge = QRectF(box.right() + 7 - width, box.top() - 7, width, 20)
        painter.setPen(QPen(QColor("white"), 1.5))
        painter.setBrush(QColor(MAP["ink"]))
        painter.drawRoundedRect(badge, 10, 10)
        painter.drawText(badge, Qt.AlignmentFlag.AlignCenter, text)

    def _cover(self, path: str, size: QSize) -> QPixmap | None:
        source = self._thumbs.get(path)
        if not source:
            return None
        ratio = self.devicePixelRatioF()
        key = f"karte:{source.cacheKey()}:{size.width()}@{ratio}"
        found = QPixmapCache.find(key)
        if found and not found.isNull():
            return found
        edge = min(source.width(), source.height())
        part = source.copy((source.width() - edge) // 2, (source.height() - edge) // 2, edge, edge)
        part = part.scaled(size * ratio, Qt.AspectRatioMode.IgnoreAspectRatio,
                           Qt.TransformationMode.SmoothTransformation)
        result = QPixmap(part.size())
        result.fill(Qt.GlobalColor.transparent)
        painter = QPainter(result)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        shape = QPainterPath()
        shape.addRoundedRect(QRectF(result.rect()), 5 * ratio, 5 * ratio)
        painter.setClipPath(shape)
        painter.drawPixmap(0, 0, part)
        painter.end()
        result.setDevicePixelRatio(ratio)
        QPixmapCache.insert(key, result)
        return result

    # --- Bedienung ---------------------------------------------------------

    def coordinates(self, position: QPointF) -> tuple[float, float]:
        """Breite und Länge an dieser Stelle der Karte."""
        left, top = self.origin()
        x, y = (left + position.x()) / self.world(), (top + position.y()) / self.world()
        return unproject(x % 1.0, max(0.0, min(1.0, y)))

    def show_place(self, lat: float, lon: float) -> None:
        self._travel(project(lat, lon), max(self.zoom, _FOUND_ZOOM))

    def node_at(self, position: QPointF) -> Node | None:
        return next((node for box, node in reversed(self._drawn)
                     if box.adjusted(-2, -8, 8, 2).contains(position)), None)

    def open_node(self, node: Node) -> None:
        """Gruppe auseinanderziehen; liegt alles an einem Ort, ihre Fotos zeigen."""
        if self._stays_together(node):
            self.picked.emit(node.all_paths())
        else:
            center, zoom = self._fitting(node.bounds())
            self._travel(center, max(zoom, node.children[0].level))

    @staticmethod
    def _stays_together(node: Node) -> bool:
        """Auch auf der höchsten Zoomstufe noch eine einzige Gruppe."""
        return len({id(leaf.at(MAX_ZOOM)) for leaf in node.leaves()}) == 1

    def wheelEvent(self, event) -> None:
        delta = event.angleDelta().y()
        if delta:
            self.zoom_at(event.position(), max(-1.0, min(1.0, delta / 240)))
        event.accept()

    def event(self, event) -> bool:
        if (event.type() == QEvent.Type.NativeGesture
                and event.gestureType() == Qt.NativeGestureType.ZoomNativeGesture):
            self.zoom_at(event.position(), math.log2(max(0.2, 1 + event.value())))
            return True
        return super().event(event)

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self._flight.stop()
            self._press = self._drag = event.position()

    def mouseMoveEvent(self, event) -> None:
        if self._drag is None and self.placing:
            self.setCursor(Qt.CursorShape.CrossCursor)
            return
        if self._drag is None:
            node = self.node_at(event.position())
            self.setCursor(Qt.CursorShape.PointingHandCursor if node else Qt.CursorShape.ArrowCursor)
            if node:
                text = tr("{count} Fotos", count=node.count) if node.count > 1 else node.cover().rsplit("/", 1)[-1]
                if node.count > 1 and not self._stays_together(node):
                    text += tr(", Klick zieht sie auseinander")
                QToolTip.showText(event.globalPosition().toPoint(), text, self)
            else:
                QToolTip.hideText()
            return
        delta = event.position() - self._drag
        self._drag = event.position()
        self._jump((self.center[0] - delta.x() / self.world(),
                    self.center[1] - delta.y() / self.world()), self.zoom)

    def mouseReleaseEvent(self, event) -> None:
        if self._press is not None and (event.position() - self._press).manhattanLength() < 5:
            if self.placing:
                self.spot.emit(*self.coordinates(event.position()))
            elif node := self.node_at(event.position()):
                self.open_node(node)
        self._press = self._drag = None

    def dragEnterEvent(self, event) -> None:
        if self.placing and event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dragMoveEvent(self, event) -> None:
        if self.placing and event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event) -> None:
        paths = [url.toLocalFile() for url in event.mimeData().urls() if url.isLocalFile()]
        if self.placing and paths:
            event.acceptProposedAction()
            self.dropped.emit(paths, *self.coordinates(event.position()))

    def mouseDoubleClickEvent(self, event) -> None:
        if self.placing:
            return
        if not self.node_at(event.position()):
            self.zoom_at(event.position(), 1)

    def contextMenuEvent(self, event) -> None:
        if node := self.node_at(QPointF(event.pos())):
            menu = QMenu(self)
            menu.addAction(tr("{n:n} Fotos anzeigen", n=node.count),
                           lambda: self.picked.emit(node.all_paths()))
            menu.exec(event.globalPos())

    def resizeEvent(self, event) -> None:
        self._controls.adjustSize()
        self._controls.move(self.width() - self._controls.width() - PAD, PAD)
        self.moved.emit()


class MiniMap(_Canvas):
    """Kleine Karte für ein Bild; ein Klick öffnet die große."""

    clicked = Signal()

    def __init__(self, tiles: TileStore, lat: float, lon: float, parent=None):
        super().__init__(tiles, parent)
        self.center, self.zoom = project(lat, lon), 13.0
        self.setFixedHeight(150)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setToolTip(tr("Auf der großen Karte zeigen"))

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        shape = QPainterPath()
        shape.addRoundedRect(QRectF(self.rect()), 6, 6)
        painter.setClipPath(shape)
        self.paint_tiles(painter)
        middle = QRectF(self.rect()).center()
        painter.setPen(QPen(QColor("white"), 2.5))
        painter.setBrush(QColor(MAP["ink"]))
        painter.drawEllipse(middle, 8, 8)
        if not self.tiles.allowed:
            painter.setPen(theme["muted"])
            painter.drawText(self.rect().adjusted(PAD, 0, -PAD, -GAP), Qt.TextFlag.TextWordWrap
                             | Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom,
                             tr("Kartenbilder sind noch aus. Klick öffnet die große Karte."))
        self.paint_credit(painter)

    def mouseReleaseEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton and self.rect().contains(event.position().toPoint()):
            self.clicked.emit()


class MapPage(QWidget):
    """Weltkarte mit Auswahl des Bibliotheksordners. Im Modus Verorten mit Filmstreifen der Fotos ohne Ort."""

    folder_chosen = Signal(str)  # leer: alle Ordner
    closed = Signal()
    placing_changed = Signal(bool)  # Verorten an oder aus; das Hauptfenster füllt dann den Filmstreifen
    place = Signal(list, float, float)  # diese Dateien an diese Stelle setzen
    undo = Signal()

    def __init__(self, tiles: TileStore, thumbs: Thumbnails, tasks: Tasks, parent=None, find_place=None):
        super().__init__(parent)
        self._tasks, self._find_place, self._search_number = tasks, find_place, 0
        self.found_menu: QMenu | None = None  # Treffer der letzten Ortssuche
        self.map = MapView(tiles, thumbs, tasks)
        self.map.moved.connect(self._update_count)
        self.map.spot.connect(self._spot)
        self.map.dropped.connect(self.place.emit)
        self._info = role(QLabel(), "muted")
        headings = QVBoxLayout()
        headings.setSpacing(2)
        headings.addWidget(role(QLabel(tr("Karte")), "title"))
        headings.addWidget(self._info)
        self._folder = QComboBox()
        self._folder.setToolTip(tr("Nur Fotos aus diesem Bibliotheksordner zeigen"))
        self._folder.setMinimumWidth(200)
        self._folder.activated.connect(lambda i: self.folder_chosen.emit(self._folder.itemData(i)))
        self._show = QPushButton(tr("Fotos anzeigen"))
        self._show.setEnabled(False)
        self._show.setMinimumWidth(150)
        self._show.setToolTip(tr("Alle Fotos im sichtbaren Kartenausschnitt als Raster zeigen"))
        self._show.clicked.connect(lambda: self.map.picked.emit(self.map.visible_paths()))
        top = QHBoxLayout()
        top.setContentsMargins(PAD, ROW, PAD, ROW)
        top.setSpacing(GAP)
        top.addWidget(IconButton("back", tr("Zurück zur Übersicht (Esc)"), self.closed.emit, 32))
        top.addSpacing(GAP)
        top.addLayout(headings, 1)
        top.addWidget(self._folder)
        self._placing = QPushButton(tr("Verorten"), checkable=True)
        self._placing.setToolTip(tr("Fotos und Videos ohne Ort auf die Karte setzen"))
        self._placing.toggled.connect(self._toggle_placing)
        top.addWidget(self._placing)
        top.addWidget(self._show)
        head = QWidget(objectName="bar")
        head.setProperty("edge", "top")
        head.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
        head.setLayout(top)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(head)
        layout.addWidget(self.map, 1)
        layout.addWidget(self._placing_bar())
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

    def _placing_bar(self) -> QWidget:
        """Leiste unter der Karte beim Verorten: Hinweis, Ortssuche und Filmstreifen."""
        self.strip = FilmStrip(self.map._thumbs)
        self.strip.itemSelectionChanged.connect(self._update_hint)
        self._hint = role(QLabel(), "muted")
        self._search = QLineEdit(placeholderText=tr("Ort suchen …"), clearButtonEnabled=True)
        self._search.setToolTip(tr("Ortsname, zum Beispiel München oder Chiang Mai. Die Karte fliegt dorthin."))
        self._search.setFixedWidth(260)
        self._search.returnPressed.connect(self._start_search)
        self._search.setVisible(self._find_place is not None)
        row = QHBoxLayout()
        row.setSpacing(GAP)
        row.addWidget(self._hint, 1)
        row.addWidget(self._search)
        column = QVBoxLayout()
        column.setContentsMargins(PAD, ROW, PAD, ROW)
        column.setSpacing(ROW)
        column.addLayout(row)
        column.addWidget(self.strip)
        self._bar = QWidget(objectName="bar")
        self._bar.setProperty("edge", "bottom")
        self._bar.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
        self._bar.setLayout(column)
        self._bar.hide()
        return self._bar

    def placing(self) -> bool:
        return self._placing.isChecked()

    def start_placing(self, chosen: list[str] = ()) -> None:
        self._placing.setChecked(True)
        if chosen:
            wanted = set(chosen)
            self.strip.clearSelection()
            for row in range(self.strip.count()):
                item = self.strip.item(row)
                if item.data(Qt.ItemDataRole.UserRole) in wanted:
                    item.setSelected(True)
                    self.strip.scrollToItem(item)

    def set_unlocated(self, paths: list[str]) -> None:
        self.strip.set_paths(paths)
        self._update_hint()

    def _toggle_placing(self, on: bool) -> None:
        self.map.placing = on
        self.map.setCursor(Qt.CursorShape.CrossCursor if on else Qt.CursorShape.ArrowCursor)
        self._bar.setVisible(on)
        self.placing_changed.emit(on)

    def _update_hint(self) -> None:
        total, chosen = self.strip.count(), len(self.strip.selectedItems())
        if not total:
            text = tr("Alle Fotos und Videos haben einen Ort.")
        elif not chosen:
            text = tr("{n:n} ohne Ort. Wähle unten Fotos aus und klicke dann auf die Karte oder ziehe sie dorthin.",
                      n=total)
        else:
            text = tr("{n:n} ausgewählt. Klicke auf die Karte, um ihren Ort zu setzen. ⌘Z nimmt es zurück.",
                      n=chosen)
        self._hint.setText(text)

    def _spot(self, lat: float, lon: float) -> None:
        if paths := self.strip.selected_paths():
            self.place.emit(paths, lat, lon)

    def _start_search(self) -> None:
        text = self._search.text().strip()
        if not text or not self._find_place:
            return
        self._search_number += 1
        number = self._search_number

        def done(found) -> None:
            if number != self._search_number or not self.isVisible():
                return  # überholt
            self.found_menu = menu = QMenu(self)
            if not found:
                menu.addAction(tr("Nichts gefunden")).setEnabled(False)
            for place in found:
                label = ", ".join(part for part in (place.name, place.region, place.country) if part)
                menu.addAction(label, lambda place=place: self.map.show_place(place.lat, place.lon))
            menu.popup(self._search.mapToGlobal(self._search.rect().bottomLeft()))
        self._tasks.run(lambda: self._find_place(text), done)

    def set_folders(self, folders: list[tuple[str, str]], current: str) -> None:
        self._folder.clear()
        self._folder.addItem(tr("Alle Ordner"), "")
        for name, path in folders:
            self._folder.addItem(name, path)
            self._folder.setItemData(self._folder.count() - 1, path, Qt.ItemDataRole.ToolTipRole)
        self._folder.setCurrentIndex(max(0, self._folder.findData(current)))

    def _update_count(self) -> None:
        total, shown = len(self.map.clusters), self.map.visible_count()
        if self.map.loading:
            self._info.setText(tr("Wird geladen …"))
            self._show.setText(tr("Fotos anzeigen"))
            self._show.setEnabled(False)
            return
        self._info.setText(tr("{n:n} Fotos mit Ort", n=total))
        self._show.setText(tr("{n:n} Fotos anzeigen", n=shown))
        self._show.setEnabled(bool(shown))

    def keyPressEvent(self, event) -> None:
        match event.key():
            case Qt.Key.Key_Escape if self.placing():
                self._placing.setChecked(False)
            case Qt.Key.Key_Escape:
                self.closed.emit()
            case Qt.Key.Key_Z if event.modifiers() & Qt.KeyboardModifier.ControlModifier and self.placing():
                self.undo.emit()
            case Qt.Key.Key_Plus | Qt.Key.Key_Equal:
                self.map._step(1)
            case Qt.Key.Key_Minus:
                self.map._step(-1)
            case _:
                super().keyPressEvent(event)


def _square(pixmap: QPixmap) -> QIcon:
    """Vorschau mittig in ein Quadrat, damit Hoch- und Querformate im Streifen auf einer Linie stehen."""
    ratio = pixmap.devicePixelRatio() or 1
    side = round(_STRIP * ratio)
    scaled = pixmap.scaled(side, side, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
    canvas = QPixmap(side, side)
    canvas.fill(Qt.GlobalColor.transparent)
    painter = QPainter(canvas)
    painter.drawPixmap((side - scaled.width()) // 2, (side - scaled.height()) // 2, scaled)
    painter.end()
    canvas.setDevicePixelRatio(ratio)
    return QIcon(canvas)


class FilmStrip(QListWidget):
    """Fotos ohne Ort als Streifen unter der Karte. Ausgewählte lassen sich auf die Karte ziehen."""

    def __init__(self, thumbs: Thumbnails, parent=None):
        super().__init__(parent)
        self.setObjectName("filmstrip")
        self._thumbs = thumbs
        self._items: dict[str, QListWidgetItem] = {}
        self.setViewMode(QListView.ViewMode.IconMode)
        self.setFlow(QListView.Flow.LeftToRight)
        self.setWrapping(False)
        self.setMovement(QListView.Movement.Static)
        self.setIconSize(QSize(_STRIP, _STRIP))
        self.setGridSize(QSize(_STRIP + GAP, _STRIP + GAP))
        self.setFixedHeight(_STRIP + GAP + 2 * ROW)
        self.setSpacing(0)
        self.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.setDragEnabled(True)
        self.setDragDropMode(QAbstractItemView.DragDropMode.DragOnly)
        self.setHorizontalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        thumbs.ready.connect(self._ready)

    def set_paths(self, paths: list[str]) -> None:
        """Neu befüllen; was ausgewählt war und noch da ist, bleibt ausgewählt."""
        chosen = set(self.selected_paths())
        self.clear()
        self._items = {}
        for path in paths:
            item = QListWidgetItem(path.rsplit("/", 1)[-1])
            item.setData(Qt.ItemDataRole.UserRole, path)
            item.setToolTip(path.rsplit("/", 1)[-1])
            item.setText("")
            item.setSizeHint(QSize(_STRIP + GAP, _STRIP + GAP))
            self.addItem(item)
            self._items[path] = item
            item.setSelected(path in chosen)
            if pixmap := self._thumbs.get(path):
                item.setIcon(_square(pixmap))

    def selected_paths(self) -> list[str]:
        return [item.data(Qt.ItemDataRole.UserRole) for item in self.selectedItems()]

    def _ready(self, path: str) -> None:
        if (item := self._items.get(path)) and (pixmap := self._thumbs.get(path)):
            item.setIcon(_square(pixmap))

    def mimeData(self, items) -> QMimeData:
        data = QMimeData()
        data.setUrls([QUrl.fromLocalFile(item.data(Qt.ItemDataRole.UserRole)) for item in items])
        return data
