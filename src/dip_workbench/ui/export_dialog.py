"""Export: einzelne Dateien mit Vorschau und Zuschnitt, Auswahlen und ganze Sammlungen."""

from __future__ import annotations

import os
import shutil
import tempfile
import threading
from datetime import datetime
from pathlib import Path

from PySide6.QtCore import QLocale, QPointF, QRectF, QSize, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QImage, QPainter, QPen
from PySide6.QtWidgets import (QApplication, QCheckBox, QComboBox, QDialog, QDialogButtonBox, QDoubleSpinBox, QFileDialog, QGroupBox,
                               QHBoxLayout, QLabel, QLineEdit, QListWidget, QListWidgetItem, QMenu, QMessageBox,
                               QProgressBar, QPushButton, QSizePolicy, QSlider, QSpinBox, QVBoxLayout, QWidget)

from .. import apple_photos, batch, cloud, formats, ml
from ..catalog import Catalog
from ..i18n import tr
from .cloud_dialogs import RemotesDialog
from .common import Tasks, for_screen, to_qimage
from .dialogs import _PATTERN_HELP, _button_box, _form, _layout
from .theme import CONTROL, GAP, GROUP, PAD, ROW, theme
from .widgets import ElidedLabel, natural_scrolling, role

_PREVIEW = 1200  # Kantenlänge der Vorschau in Pixeln
_GRIP = 12  # so nah muss der Zeiger an Rand oder Ecke sein
_SIDE = 340  # Breite der linken Spalte
_RATIOS = {"1:1": 1.0, "3:2": 3 / 2, "4:3": 4 / 3, "16:9": 16 / 9}


def _size(number: int) -> str:
    return QLocale().formattedDataSize(number, 1, QLocale.DataSizeFormat.DataSizeSIFormat)


class CropView(QWidget):
    """Vorschau, in der sich ein Ausschnitt ziehen lässt. Er steht als Anteil am Bild in `crop`."""

    changed = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setMinimumSize(_SIDE, _SIDE)
        self.setMouseTracking(True)
        self.setAccessibleName(tr("Vorschau"))
        self.text = tr("Vorschau wird geladen …")
        self.crop: QRectF | None = None
        self._image = QImage()
        self._pixels = QSize()
        self._ratio: float | None = None  # Breite zu Höhe in Pixeln, None heißt frei
        self._grab = None

    def set_image(self, image: QImage, pixels: tuple[int, int]) -> None:
        self._image, self._pixels, self.text = image, QSize(*pixels), ""
        self.update()

    def show_text(self, text: str) -> None:
        self._image, self.text = QImage(), text
        self.update()

    def start_crop(self, ratio: float | None) -> None:
        """Größtmöglichen Ausschnitt in diesem Verhältnis in die Mitte legen; bei freiem bleibt der bisherige."""
        self._ratio = ratio
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        if ratio is None:
            self.crop = self.crop or QRectF(0, 0, 1, 1)
        else:
            self.crop = QRectF(*batch.centered(self._pixels.toTuple(), ratio))
        self.update()
        self.changed.emit()

    def stop_crop(self) -> None:
        self.crop = None
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.unsetCursor()
        self.update()
        self.changed.emit()

    def _part(self) -> float:
        """Das Verhältnis in Anteilen des Bilds statt in Pixeln."""
        return self._ratio * self._pixels.height() / self._pixels.width()

    def _area(self) -> QRectF:
        size = self._image.size().scaled(self.size(), Qt.AspectRatioMode.KeepAspectRatio)
        return QRectF((self.width() - size.width()) / 2, (self.height() - size.height()) / 2,
                      size.width(), size.height())

    def _frame(self) -> QRectF:
        area, crop = self._area(), self.crop
        return QRectF(area.x() + crop.x() * area.width(), area.y() + crop.y() * area.height(),
                      crop.width() * area.width(), crop.height() * area.height())

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.fillRect(self.rect(), theme["canvas"])
        if self._image.isNull():
            painter.setPen(theme["muted"])
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter | Qt.TextFlag.TextWordWrap, self.text)
            return
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        area = self._area()
        painter.drawImage(area, self._image)
        if not self.crop:
            return
        frame = self._frame()
        shade = QColor(Qt.GlobalColor.black)
        shade.setAlphaF(0.6)
        for part in (QRectF(area.left(), area.top(), area.width(), frame.top() - area.top()),
                     QRectF(area.left(), frame.bottom(), area.width(), area.bottom() - frame.bottom()),
                     QRectF(area.left(), frame.top(), frame.left() - area.left(), frame.height()),
                     QRectF(frame.right(), frame.top(), area.right() - frame.right(), frame.height())):
            painter.fillRect(part, shade)
        painter.setPen(QPen(Qt.GlobalColor.black, 3))  # dunkel um hell bleibt auf jedem Foto sichtbar
        painter.drawRect(frame)
        painter.setPen(QPen(Qt.GlobalColor.white, 1))
        painter.drawRect(frame)
        for corner in (frame.topLeft(), frame.topRight(), frame.bottomLeft(), frame.bottomRight()):
            painter.setPen(Qt.GlobalColor.black)
            painter.setBrush(Qt.GlobalColor.white)
            painter.drawRect(QRectF(corner.x() - 4, corner.y() - 4, 8, 8))

    def _hit(self, position: QPointF) -> tuple[int, int] | None:
        """Gegriffene Seiten (-1, 0, 1) waagerecht und senkrecht, (0, 0) für das Innere."""
        if not self.crop or self._image.isNull():
            return None
        frame = self._frame()
        if not frame.adjusted(-_GRIP, -_GRIP, _GRIP, _GRIP).contains(position):
            return None

        def side(value, low, high):
            near, other = abs(value - low), abs(value - high)
            return 0 if min(near, other) > _GRIP else -1 if near < other else 1
        x, y = side(position.x(), frame.left(), frame.right()), side(position.y(), frame.top(), frame.bottom())
        if self._ratio and not (x and y):
            x = y = 0  # mit festem Verhältnis nur an den Ecken
        return x, y

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton and (hit := self._hit(event.position())) is not None:
            self._grab = hit, event.position(), QRectF(self.crop)

    def mouseMoveEvent(self, event) -> None:
        if not self._grab:
            hit = self._hit(event.position())
            shape = Qt.CursorShape
            self.setCursor(shape.ArrowCursor if hit is None else shape.SizeAllCursor if hit == (0, 0) else
                           shape.SizeVerCursor if not hit[0] else shape.SizeHorCursor if not hit[1] else
                           shape.SizeFDiagCursor if hit[0] == hit[1] else shape.SizeBDiagCursor)
            return
        (x, y), start, before = self._grab
        area, way = self._area(), event.position() - start
        self.drag(x, y, way.x() / area.width(), way.y() / area.height(), before)

    def mouseReleaseEvent(self, event) -> None:
        self._grab = None

    def keyPressEvent(self, event) -> None:
        keys = {Qt.Key.Key_Left: (-1, 0), Qt.Key.Key_Right: (1, 0), Qt.Key.Key_Up: (0, -1), Qt.Key.Key_Down: (0, 1)}
        if self.crop and event.key() in keys:
            x, y = keys[event.key()]
            self.drag(0, 0, x / 100, y / 100, QRectF(self.crop))
        else:
            super().keyPressEvent(event)

    def drag(self, x: int, y: int, right: float, down: float, before: QRectF) -> None:
        """Ausschnitt `before` verschieben oder an der gegriffenen Seite ziehen, immer innerhalb des Bilds."""
        if not x and not y:
            self.crop = QRectF(min(1 - before.width(), max(0, before.x() + right)),
                               min(1 - before.height(), max(0, before.y() + down)), before.width(), before.height())
        else:
            least = 0.05
            left, top, width, height = before.getRect()
            # Platz von der festgehaltenen Seite bis zum Bildrand
            wide = 1 - left if x > 0 else left + width
            high = 1 - top if y > 0 else top + height
            new_width = min(wide, max(least, width + x * right)) if x else width
            new_height = min(high, max(least, height + y * down)) if y else height
            if self._ratio:
                part = self._part()
                new_width = min(max(new_width, new_height * part), wide, high * part)
                new_height = new_width / part
            self.crop = QRectF(left if x >= 0 else left + width - new_width,
                               top if y >= 0 else top + height - new_height, new_width, new_height)
        self.update()
        self.changed.emit()


class ExportDialog(QDialog):
    """Für ausgewählte Dateien (`paths`) oder ganze Alben, dann mit Liste zum Anhaken (`albums`)."""

    _progress = Signal(int, int, str)
    _uploaded = Signal(int, int)  # geladene und gesamte Bytes beim Hochladen
    _handed = Signal(int, int)  # an Apple Fotos übergebene und gesamte Dateien

    def __init__(self, tasks: Tasks, settings, parent=None, paths: list[str] = (),
                 catalog: Catalog | None = None, chosen: tuple[int, ...] = (), model_dir: Path | None = None,
                 notes=None, location=None, turn=None):
        super().__init__(parent)
        self._turn_of = turn  # Drehung aus dem Katalog je Datei, siehe batch.Options.turn
        self._notes = notes  # Bildtexte und Schlagwörter je Datei, siehe batch.Options.notes
        self._location = location  # von Hand gesetzter Ort je Datei, siehe batch.Options.location
        model = model_dir / ml.UPSCALE_MODEL if model_dir else None
        self._upscale_model = model if model and model.is_file() else None
        self.setWindowTitle(tr("Sammlungen exportieren") if catalog else tr("{n} Dateien exportieren", n=len(paths)))
        self._tasks, self._settings = tasks, settings
        self._cancel = threading.Event()
        self._running = False
        self._open = True
        self._unreachable: list[str] = []
        self._check = 0  # nur die jüngste Prüfung zählt
        self._load = 0  # ebenso beim Laden der Vorschau
        self._image = None  # volles Bild für die Vorschau der Dateigröße
        self._estimating = self._outdated = False
        self._crop_again = False  # Zuschnitt der Vorlage ruht, solange „Original unverändert“ gewählt ist
        self._albums = {a: (name, catalog.album_paths(a)) for a, name, _ in catalog.albums()} \
            if catalog else {}
        self._paths = list(paths)
        everything = self._paths + [p for _, album in self._albums.values() for p in album]
        kinds = {formats.kind(p) for p in everything}
        self._single = len(self._paths) == 1 and kinds != {"video"}

        standard = Path.home() / "Pictures" / "Export" if catalog else Path(self._paths[0]).parent / "Export"
        self._folder = QLineEdit(settings.value("batch/folder", str(standard)))
        self._folder.editingFinished.connect(self._typed_target)
        # Gewähltes Ziel aus rclone steht fest vor dem Feld, nur der Ordner darin lässt sich ändern
        self._remote, self._prefix = "", QLabel()
        self._target_label = QLabel(tr("Zielordner"))
        self._prefix.setToolTip(tr("Ziel aus rclone. Ändern kannst du es über „Wählen …“."))
        self._prefix.hide()
        self._rclone, self._remotes = cloud.find(), []
        self._standard = str(standard)
        # Apple Fotos gibt es nur auf dem Mac; anderswo erscheint das Ziel gar nicht
        self._photos_app, self._to_photos = apple_photos.available(), False
        self._by_album = catalog is not None
        if self._rclone:  # Ziele im Hintergrund abfragen, rclone kann einen Moment brauchen
            self._folder.setToolTip(tr("Ordner auf dem Mac. Zum Hochladen wählst du unter „Wählen …“ ein Ziel."))
            saved = self._folder.text()
            if not saved.startswith(("/", "~")) and (target := cloud.split(saved, [saved.split(":", 1)[0]])):
                self._set_remote(*target)  # vom letzten Mal; Ordner auf dem Mac stehen immer mit vollem Pfad
            tasks.run(lambda: cloud.remotes(self._rclone), self._found_remotes)
        if self._photos_app and settings.value("batch/target", "") == "photos":
            self._set_photos(settings.value("batch/photos_album", ""))
        self._choose = choose = QPushButton(tr("Wählen …"))
        choose.clicked.connect(self._choose_folder)
        self._template = QComboBox()
        self._template.addItem(tr("Eigene Einstellungen"), None)
        for template in batch.TEMPLATES:
            self._template.addItem(f"{tr(template.name)} ({template.box[0]} × {template.box[1]})", template)
        self._template.insertSeparator(1)
        self._template.setToolTip(tr("Stellt Format, Größe und Zuschnitt ein und lässt EXIF und Aufnahmeort weg. "
                                     "Danach kannst du alles noch ändern."))
        self._template.setEnabled(kinds != {"video"})
        self._format = QComboBox()
        for name in batch.FORMATS:
            self._format.addItem(name, name)
        self._format.addItem(tr("Original unverändert"), batch.ORIGINAL)
        if kinds == {"video"}:
            self._format.setCurrentIndex(self._format.findData(batch.ORIGINAL))
            self._format.setEnabled(False)  # Videos lassen sich nur kopieren
        else:
            self._format.setCurrentIndex(max(0, self._format.findData(settings.value("batch/format", "JPEG"))))
        self._quality = QSpinBox(minimum=1, maximum=100, value=int(settings.value("batch/quality", 90)))
        self._slider = QSlider(Qt.Orientation.Horizontal, minimum=1, maximum=100, value=self._quality.value())
        self._slider.setAccessibleName(tr("Qualität"))
        self._slider.valueChanged.connect(self._quality.setValue)
        self._quality.valueChanged.connect(self._slider.setValue)

        self._resize = QComboBox()
        for key, text in (("", tr("Originalgröße")), ("max_edge", tr("Lange Kante")),
                          ("max_box", tr("Breite × Höhe")), ("percent", tr("Prozent")),
                          ("megapixels", tr("Megapixel"))):
            self._resize.addItem(text, key)
        self._resize.setToolTip(tr("Kleinere Bilder werden nie vergrößert"))
        self._edge = QSpinBox(minimum=16, maximum=30000, value=2048, suffix=" px")
        self._width = QSpinBox(minimum=16, maximum=30000, value=1920)
        self._height = QSpinBox(minimum=16, maximum=30000, value=1080)
        self._width.setToolTip(tr("Höchstens so breit"))
        self._height.setToolTip(tr("Höchstens so hoch"))
        self._percent = QSpinBox(minimum=1, maximum=100, value=50, suffix=" %")
        self._megapixels = QDoubleSpinBox(minimum=0.1, maximum=500, value=12, decimals=1, suffix=" MP")
        self._sizes = {"max_edge": (self._edge,), "max_box": (self._width, self._height),
                       "percent": (self._percent,), "megapixels": (self._megapixels,)}
        self._sharpen = QComboBox()
        for key, text in (("", tr("Nicht nachschärfen")), ("light", tr("Schwach nachschärfen")),
                          ("normal", tr("Normal nachschärfen")), ("strong", tr("Stark nachschärfen"))):
            self._sharpen.addItem(text, key)
        self._sharpen.setAccessibleName(tr("Schärfen"))
        self._sharpen.setCurrentIndex(max(0, self._sharpen.findData(settings.value("batch/sharpen", ""))))
        self._sharpen.setToolTip(tr("Verkleinern macht Kanten weich. Leichtes Nachschärfen danach gleicht das für "
                                    "Bildschirme aus."))
        self._upscale = QComboBox()
        for factor, text in ((1, tr("Nicht vergrößern")), (2, tr("KI: 2× größer")), (4, tr("KI: 4× größer"))):
            self._upscale.addItem(text, factor)
        self._upscale.setAccessibleName(tr("Vergrößern mit KI"))
        self._upscale.setToolTip(
            tr("Vergrößert vor dem Anpassen der Größe mit Real-ESRGAN, etwa für kleine Ausschnitte oder alte "
               "Handyfotos. Die KI ergänzt dabei Details, die so nicht im Foto waren. Ergebnis höchstens 50 Megapixel.")
            if self._upscale_model else
            tr("Dafür fehlt noch das Modell. Du lädst es im Menü Datei unter „KI-Modelle und Ortsdaten …“."))
        self._upscale.setEnabled(self._upscale_model is not None)
        if self._upscale_model:
            self._upscale.setCurrentIndex(max(0, self._upscale.findData(int(settings.value("batch/upscale", 1)))))
        self._limit = QCheckBox(tr("Höchstens"))
        self._limit.setToolTip(tr("DIP Workbench senkt dafür die Qualität. Reicht das nicht, wird das Bild kleiner."))
        self._limit_size = QDoubleSpinBox(minimum=0.1, maximum=500, value=2, decimals=1, singleStep=0.5, suffix=" MB")
        self._pattern = QLineEdit("{name}")
        self._pattern.setToolTip(_PATTERN_HELP)
        self._pages = QCheckBox(tr("Alle Seiten von PDF und TIFF (sonst nur die erste)"))
        self._camera = QCheckBox(tr("RAW: Bild der Kamera nehmen statt zu entwickeln"))
        self._camera.setToolTip(tr("Schnell und mit den Farben der Kamera, aber je nach Modell kleiner "
                                "als die volle Auflösung"))
        self._metadata = QCheckBox(tr("EXIF-Angaben"), checked=True)
        self._gps = QCheckBox(tr("GPS-Koordinaten"), checked=True)
        self._metadata.setMinimumHeight(CONTROL)  # steht auf einer Höhe mit der Beschriftung

        form = _form()
        form.addRow(tr("Vorlage"), self._template)
        form.addRow(self._target_label, self._row(self._prefix, (self._folder, 1), choose))
        # Vergrößern steht hier, weil die Zeile Größe voll ist und das Fenster unter 720 hoch bleiben muss
        form.addRow(tr("Format"), self._row(self._format, None, self._upscale))
        # Nachschärfen steht hier und nicht in einer eigenen Zeile: Das Fenster muss unter 720 hoch bleiben
        form.addRow(tr("Qualität"), self._row((self._slider, 1), self._quality, self._sharpen))
        form.addRow(tr("Größe"), self._row(self._resize, *(w for group in self._sizes.values() for w in group), None))
        form.addRow(tr("Dateigröße"), self._row(self._limit, self._limit_size, None))
        form.addRow(tr("Dateiname"), self._pattern)
        # Alle Platzhalter nennt der Hinweis am Feld, hier ist nur Platz für die wichtigsten
        hint = QLabel(tr("Platzhalter: {name}, {datum}, {zeit}, {kamera}, {n:3} …"))
        hint.setToolTip(_PATTERN_HELP)
        role(hint, "muted")
        form.addRow("", hint)
        form.addRow(tr("Übernehmen"), self._row(self._metadata, self._gps, None))
        if any(p.lower().endswith((".pdf", ".tif", ".tiff")) for p in everything):
            form.addRow("", self._pages)
        if "raw" in kinds:
            form.addRow("", self._camera)

        self._mark = QGroupBox(tr("Wasserzeichen"), checkable=True, checked=False)
        mark_form = _form(self._mark)
        mark_form.setContentsMargins(GAP, GAP, GAP, GAP)
        self._mark_text = QLineEdit(settings.value("batch/watermark", ""))
        self._mark_position = QComboBox()
        for name in batch.POSITIONS:
            self._mark_position.addItem(tr(name), name)
        self._mark_opacity = QSpinBox(minimum=5, maximum=100, value=50, suffix=" %")
        self._mark_size = QSpinBox(minimum=1, maximum=30, value=4, suffix=" %")
        self._mark_size.setToolTip(tr("Anteil an der kurzen Kante des Bilds"))
        self._mark_position.setAccessibleName(tr("Position"))
        self._mark_position.setToolTip(tr("Position"))
        mark_form.addRow(tr("Text"), self._row((self._mark_text, 1), self._mark_position))
        mark_form.addRow(tr("Deckkraft"), self._row(self._mark_opacity, None, QLabel(tr("Schriftgröße")),
                                                    self._mark_size))

        self._note = role(QLabel(wordWrap=True), "muted")
        self._show_missing = QPushButton(tr("Anzeigen …"))
        self._show_missing.clicked.connect(self._list_missing)
        self._show_missing.hide()
        self._bar = QProgressBar()
        self._bar.hide()
        self._buttons = _button_box()
        self._start = self._buttons.addButton(tr("Exportieren"), QDialogButtonBox.ButtonRole.AcceptRole)
        self._buttons.addButton(tr("Abbrechen"), QDialogButtonBox.ButtonRole.RejectRole)
        self._buttons.accepted.connect(self._run)
        self._buttons.rejected.connect(self.reject)
        self._progress.connect(self._show_progress)
        self._uploaded.connect(self._show_upload)
        self._handed.connect(self._show_handed)

        right = QVBoxLayout()
        right.setSpacing(PAD)
        right.addLayout(form)
        right.addWidget(self._mark)
        right.addStretch(1)
        columns = QHBoxLayout()
        columns.setSpacing(GROUP)
        if side := self._albums_side(chosen) if catalog else self._picture_side() if self._single else None:
            columns.addLayout(side, 1)
        columns.addLayout(right)
        layout = _layout(self)
        layout.addLayout(columns)
        layout.addLayout(self._row((self._note, 1), self._show_missing))
        layout.addWidget(self._bar)
        layout.addWidget(self._buttons)
        self.setMinimumWidth(540 + (_SIDE + GROUP if side else 0))
        self._pattern.setMinimumWidth(390)

        self._timer = QTimer(self, singleShot=True, interval=250)
        self._timer.timeout.connect(self._estimate)
        for signal in (self._format.currentIndexChanged, self._resize.currentIndexChanged,
                       self._limit.toggled, self._metadata.toggled, self._gps.toggled, self._mark.toggled):
            signal.connect(self._update_enabled)
        for signal in (self._upscale.currentIndexChanged, self._sharpen.currentIndexChanged, self._quality.valueChanged, self._limit_size.valueChanged, self._edge.valueChanged,
                       self._width.valueChanged, self._height.valueChanged, self._percent.valueChanged,
                       self._megapixels.valueChanged, self._mark_text.textChanged,
                       self._mark_position.currentIndexChanged, self._mark_opacity.valueChanged,
                       self._mark_size.valueChanged, self._pages.toggled):
            signal.connect(lambda *_: self._timer.start())
        self._camera.toggled.connect(self._load_image)
        self._template.currentIndexChanged.connect(self._use_template)
        self._update_enabled()
        self._files_changed()
        if self._single:
            self._load_image()

    @staticmethod
    def _row(*parts) -> QHBoxLayout:
        """Zeile aus Elementen, (Element, Anteil) oder None für freien Platz."""
        row = QHBoxLayout()
        row.setSpacing(GAP)
        for part in parts:
            if part is None:
                row.addStretch(1)
            else:
                row.addWidget(*(part if isinstance(part, tuple) else (part,)))
        return row

    # --- Linke Spalte ------------------------------------------------------

    def _picture_side(self) -> QVBoxLayout:
        self._view = CropView()
        self._view.changed.connect(lambda: self._timer.start())
        self._ratio = QComboBox()
        for text, value in ((tr("Ohne Zuschnitt"), ""), (tr("Frei"), "free"), (tr("Wie das Original"), "same"),
                            *((name, name) for name in _RATIOS)):
            self._ratio.addItem(text, value)
        self._ratio.setAccessibleName(tr("Zuschnitt"))
        self._ratio.setEnabled(False)  # bis das Bild geladen ist
        self._turn = QPushButton(tr("Hoch/Quer"))
        self._turn.setToolTip(tr("Zwischen Hochformat und Querformat wechseln"))
        self._turned = False
        self._turn.clicked.connect(lambda: self._set_ratio(turn=True))
        self._ratio.currentIndexChanged.connect(lambda _: self._set_ratio())
        self._result = role(QLabel(" "), "muted")
        side = QVBoxLayout()
        side.setSpacing(ROW)
        side.addWidget(self._view, 1)
        side.addWidget(self._result)
        side.addLayout(self._row((self._ratio, 1), self._turn))
        return side

    def _albums_side(self, chosen: tuple[int, ...]) -> QVBoxLayout:
        self._list = QListWidget()
        natural_scrolling(self._list)
        self._list.setMinimumWidth(_SIDE)
        for album, (name, paths) in self._albums.items():
            short = self._list.fontMetrics().elidedText(name, Qt.TextElideMode.ElideMiddle, _SIDE - 100)
            entry = QListWidgetItem(f"{short} ({len(paths)})")
            entry.setToolTip(name)
            entry.setData(Qt.ItemDataRole.UserRole, album)
            entry.setFlags(Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsUserCheckable)
            entry.setCheckState(Qt.CheckState.Checked if album in chosen else Qt.CheckState.Unchecked)
            self._list.addItem(entry)
        self._list.itemChanged.connect(lambda _: self._files_changed())
        side = QVBoxLayout()
        side.setSpacing(GAP)
        side.addWidget(role(QLabel(tr("Sammlungen")), "section"))
        side.addWidget(self._list, 1)
        hint = ElidedLabel(tr("Jede Sammlung bekommt einen eigenen Unterordner."), Qt.TextElideMode.ElideRight)
        side.addWidget(role(hint, "muted"))
        return side

    def _use_template(self, *_) -> None:
        template = self._template.currentData()
        self._crop_again = False
        fallback = self._settings.value("batch/format", "JPEG")
        self._format.setCurrentIndex(max(0, self._format.findData("JPEG" if template else fallback)))
        self._quality.setValue(template.quality if template else int(self._settings.value("batch/quality", 90)))
        sharpen = template.sharpen if template else self._settings.value("batch/sharpen", "")
        self._sharpen.setCurrentIndex(max(0, self._sharpen.findData(sharpen)))
        self._resize.setCurrentIndex(self._resize.findData("max_box" if template else ""))
        if template:
            self._width.setValue(template.box[0])
            self._height.setValue(template.box[1])
        limit = template.max_bytes if template else None
        self._limit.setChecked(bool(limit))
        if limit:
            self._limit_size.setValue(limit / 1_000_000)
        self._metadata.setChecked(not template)
        self._gps.setChecked(not template)
        self._apply_ratio()
        self._update_enabled()

    def _apply_ratio(self) -> None:
        """Zuschnitt der Vorlage in die Vorschau legen; den Ausschnitt kann man danach verschieben."""
        if not self._single or not self._image:
            return
        template = self._template.currentData()
        if (old := self._ratio.findData("template")) >= 0:
            self._ratio.removeItem(old)
        if template and template.ratio and batch.fit_ratio(self._image.size, template.ratio):
            self._ratio.addItem(tr("Wie die Vorlage"), "template")
            self._ratio.setCurrentIndex(self._ratio.count() - 1)
        else:
            self._ratio.setCurrentIndex(0)
        self._set_ratio()

    def _set_ratio(self, turn: bool = False) -> None:
        choice = self._ratio.currentData()
        if not choice or not self._image:
            self._view.stop_crop()
        elif choice == "template":
            self._view.start_crop(batch.fit_ratio(self._image.size, self._template.currentData().ratio))
        else:
            width, height = self._image.size
            ratio = width / height if choice == "same" else _RATIOS.get(choice)
            if ratio and choice != "same" and height > width:
                ratio = 1 / ratio  # Hochformat bleibt zunächst Hochformat
            self._turned = not self._turned if turn else False
            if ratio and self._turned:
                ratio = 1 / ratio
            self._view.start_crop(ratio)
        self._update_turn()

    def _update_turn(self) -> None:
        fixed = self._ratio.currentData() in ("", "free", "1:1", "template")
        self._turn.setEnabled(self._ratio.isEnabled() and not fixed)

    def _load_image(self, *_) -> None:
        """Vorschau laden, RAW-Dateien je nach Häkchen entwickelt oder als Bild der Kamera."""
        if not self._single:
            return
        self._load += 1
        number, options = self._load, batch.Options(Path(), camera_image=self._camera.isChecked())
        self._image = None
        self._ratio.setEnabled(False)
        self._turn.setEnabled(False)
        self._view.show_text(tr("Vorschau wird geladen …"))

        def work():
            im = batch.load(self._paths[0], options)
            small = im.copy()
            small.thumbnail((_PREVIEW, _PREVIEW))
            return im, for_screen(to_qimage(small))

        def done(result):
            if number != self._load or not self._open:
                return
            self._image, image = result
            self._view.set_image(image, self._image.size)
            if self._template.currentData() and self._ratio.currentData() in ("", "template"):
                self._apply_ratio()
            self._update_enabled()

        def failed(error):
            if number == self._load and self._open:
                self._view.show_text(tr("Keine Vorschau möglich"))
                self._update_enabled()
        self._tasks.run(work, done, failed)

    def _estimate(self) -> None:
        """Voraussichtliche Dateigröße: Das Bild wird wie beim Export umgewandelt, nur nicht gespeichert."""
        if not self._single or not self._open:
            return
        if self._estimating:
            self._outdated = True
            return
        options, image, path = self.options(), self._image, self._paths[0]
        if options.format != batch.ORIGINAL and (image is None or options.all_pages):
            self._result.setText(" ")
            return
        self._estimating, self._outdated = True, False

        def work():
            if options.format == batch.ORIGINAL:
                return os.path.getsize(path), image.size if image else None
            data, size = batch.render(image, path, options, preview=True)
            return len(data), size

        def finish(text):
            self._estimating = False
            if not self._open:
                return
            if self._outdated:
                self._estimate()
            else:
                self._result.setText(text)

        def done(result):
            number, size = result
            about = _size(number) if options.format == batch.ORIGINAL else tr("Etwa {size}", size=_size(number))
            finish(about + (tr(", {width} × {height} Pixel", width=size[0], height=size[1]) if size else ""))
        self._tasks.run(work, done, lambda error: finish(str(error)))

    # --- Auswahl und Hinweise ----------------------------------------------

    def _groups(self) -> list[tuple[str, list[str]]]:
        if not self._albums:
            return [("", self._paths)]
        entries = [self._list.item(i) for i in range(self._list.count())]
        return [self._albums[e.data(Qt.ItemDataRole.UserRole)] for e in entries
                if e.checkState() == Qt.CheckState.Checked]

    def _files_changed(self) -> None:
        """Vorher prüfen, welche Dateien fehlen, etwa auf einer abgezogenen Festplatte."""
        self._check += 1
        number, paths = self._check, list(dict.fromkeys(p for _, group in self._groups() for p in group))
        self._unreachable = []
        self._update_note()
        self._start.setEnabled(bool(paths) and not self._running)

        def done(missing):
            if number == self._check and self._open:
                self._unreachable = missing
                self._start.setEnabled(len(missing) < len(paths) and not self._running)
                self._update_note()
        if paths:
            self._tasks.run(lambda: [p for p in paths if not os.path.exists(p)], done)

    def _update_note(self) -> None:
        original = self._format.currentData() == batch.ORIGINAL
        paths = {p for _, group in self._groups() for p in group}
        videos = sum(formats.kind(p) == "video" for p in paths)
        lines = []
        if self._unreachable:
            lines.append(tr("{n} Dateien sind nicht zu finden und fehlen im Export, zum Beispiel weil eine Festplatte "
                            "nicht verbunden ist.", n=len(self._unreachable)))
        if original:
            lines.append(tr("Kopien enthalten alle Angaben der Originale, auch den Aufnahmeort."))
        elif videos:
            lines.append(tr("{n} Videos werden unverändert kopiert, mit allen Angaben und dem Aufnahmeort.", n=videos))
        template = self._template.currentData()
        if template and template.ratio and not original and not self._single:
            lines.append(tr("Passt das Seitenverhältnis nicht, wird aus der Mitte zugeschnitten."))
        if self._to_photos:
            lines.append(tr("Fotos legt eigene Kopien in seiner Mediathek an. Originale bleiben unverändert."))
        else:
            lines.append(tr("Originale bleiben unverändert, vorhandene Dateien werden nicht überschrieben."))
        self._note.setText("\n".join(lines))
        width = self.minimumWidth() - 2 * GROUP
        self._show_missing.setVisible(bool(self._unreachable))
        if self._unreachable:
            width -= self._show_missing.sizeHint().width() + GAP
        self._note.ensurePolished()
        self._note.setMinimumHeight(self._note.heightForWidth(width))

    def _list_missing(self) -> None:
        box = QMessageBox(QMessageBox.Icon.Information, tr("Nicht gefundene Dateien"),
                          "\n".join(self._unreachable[:15]), parent=self)
        box.setTextFormat(Qt.TextFormat.PlainText)
        if (more := len(self._unreachable) - 15) > 0:
            box.setInformativeText(tr("und {n} weitere", n=more))
        box.exec()

    def _update_enabled(self, *_) -> None:
        chosen = self._format.currentData()
        original, lossy = chosen == batch.ORIGINAL, chosen not in batch.LOSSLESS
        for widget in (self._quality, self._slider, self._limit):
            widget.setEnabled(lossy and not original)
        self._limit_size.setEnabled(self._limit.isChecked() and lossy and not original)
        self._resize.setEnabled(not original)
        for key, widgets in self._sizes.items():
            for widget in widgets:
                widget.setVisible(key == self._resize.currentData())
                widget.setEnabled(not original)
        self._upscale.setEnabled(not original and self._upscale_model is not None)
        for widget in (self._pages, self._camera, self._mark, self._sharpen):
            widget.setEnabled(not original)
        self._metadata.setEnabled(not original and chosen != "PDF")
        self._gps.setEnabled(self._metadata.isEnabled() and self._metadata.isChecked())
        self._metadata.setToolTip(tr("PDF-Dateien enthalten keine EXIF-Angaben") if chosen == "PDF" else
                                  tr("Kameradaten, Bildtexte und Schlagwörter mitgeben"))
        if self._single:
            if original and self._ratio.currentIndex():
                self._crop_again = self._ratio.currentData() == "template"
                self._ratio.setCurrentIndex(0)
            elif not original and self._crop_again:
                self._crop_again = False
                self._apply_ratio()
            self._ratio.setEnabled(not original and self._image is not None)
            self._update_turn()
        self._update_note()
        self._timer.start()

    # --- Ausführen ---------------------------------------------------------

    def _found_remotes(self, names: list[str]) -> None:
        if self._open:
            self._remotes = names
            if self._remote and self._remote not in names:  # inzwischen aus rclone entfernt
                self._set_remote("", self._standard)
            self._typed_target()

    def _set_remote(self, name: str, folder: str = "") -> None:
        """Auf ein Ziel aus rclone umstellen, oder mit "" zurück auf einen Ordner auf dem Mac."""
        self._remote, self._to_photos = name, False
        self._folder.setEnabled(True)
        self._target_label.setText(tr("Zielordner"))
        self._prefix.setText(f"{name}:")
        self._prefix.setToolTip(tr("Ziel aus rclone. Ändern kannst du es über „Wählen …“."))
        self._prefix.setVisible(bool(name))
        self._folder.setPlaceholderText(tr("Ordner bei {name}, leer für die oberste Ebene", name=name) if name
                                        else "")
        self._folder.setToolTip(tr("Ordner bei {name}. Gibt es ihn noch nicht, wird er angelegt. Unterordner "
                                   "trennst du mit /.", name=name) if name
                                else tr("Ordner auf dem Mac. Zum Hochladen wählst du unter „Wählen …“ ein Ziel."))
        self._folder.setText(folder)
        if hasattr(self, "_note"):
            self._update_note()

    def _set_photos(self, album: str = "") -> None:
        """Auf Apple Fotos umstellen. Statt des Ordners steht im Feld das Album."""
        self._remote, self._to_photos = "", True
        self._target_label.setText(tr("Album"))
        self._prefix.setText(tr("Apple Fotos:"))
        self._prefix.setToolTip(tr("Die Dateien gehen in die Mediathek von Fotos. Ändern kannst du das über "
                                   "„Wählen …“."))
        self._prefix.show()
        if self._by_album:  # jedes gewählte Album wird ein Album in Fotos
            self._folder.setText("")
            self._folder.setPlaceholderText(tr("Jede Sammlung wird ein Album in Fotos"))
            self._folder.setToolTip(tr("Fehlt ein Album in Fotos, wird es angelegt."))
            self._folder.setEnabled(False)
        else:
            self._folder.setText(album)
            self._folder.setPlaceholderText(tr("Album in Fotos, leer für keins"))
            self._folder.setToolTip(tr("Gibt es das Album in Fotos noch nicht, wird es angelegt."))
        if hasattr(self, "_note"):
            self._update_note()

    def _choose_photos(self) -> None:
        self._set_photos(self._settings.value("batch/photos_album", ""))
        self._folder.setFocus()
        self._folder.selectAll()

    def _typed_target(self) -> None:
        """Eingetipptes „pcloud:Fotos“ in Ziel und Ordner aufteilen, wenn es das Ziel gibt."""
        if not self._remote and not self._to_photos and (target := cloud.split(self._folder.text(), self._remotes)):
            self._set_remote(*target)

    def _target(self) -> tuple[str, str] | None:
        """(Ziel, Ordner), wenn ein Ziel aus rclone gewählt ist."""
        self._typed_target()
        if not self._remote:
            return None
        folder = self._folder.text().strip()
        folder = folder.removeprefix(f"{self._remote}:")  # „pcloud:“ noch einmal eingetippt
        return self._remote, folder.strip("/")

    def _choose_folder(self) -> None:
        if self._rclone or self._photos_app:  # Ordner auf dem Mac, Apple Fotos oder ein Ziel zum Hochladen
            menu = QMenu(self)
            menu.addAction(tr("Ordner auf dem Mac …"), self._choose_local)
            if self._photos_app:
                menu.addAction(tr("Apple Fotos"), self._choose_photos)
            if not self._rclone:
                menu.exec(self._choose.mapToGlobal(self._choose.rect().bottomLeft()))
                return
            menu.addSeparator()
            for name in self._remotes:
                menu.addAction(tr("Hochladen nach {name}", name=name), lambda name=name: self._choose_remote(name))
            if self._remotes:
                menu.addSeparator()
            menu.addAction(tr("Ziele zum Hochladen …"), self._manage_remotes)
            menu.exec(self._choose.mapToGlobal(self._choose.rect().bottomLeft()))
        else:
            self._choose_local()

    def _manage_remotes(self) -> None:
        dialog = RemotesDialog(self._tasks, self)
        dialog.exec()
        if dialog.changed:
            self._remotes = cloud.remotes(self._rclone)

    def _choose_local(self) -> None:
        start = "" if self._remote or self._to_photos else self._folder.text()
        if folder := QFileDialog.getExistingDirectory(self, tr("Zielordner"), start):
            self._set_remote("", folder)

    def _choose_remote(self, name: str) -> None:
        self._set_remote(name, self._settings.value(f"batch/remote/{name}", "DIP Workbench"))
        self._folder.setFocus()
        self._folder.selectAll()  # Ordner gleich überschreibbar

    def options(self) -> batch.Options:
        crop, template = self._view.crop if self._single else None, self._template.currentData()
        sizes = {"max_edge": self._edge.value(), "max_box": (self._width.value(), self._height.value()),
                 "percent": self._percent.value(), "megapixels": self._megapixels.value()}
        size = {key: sizes[key]} if (key := self._resize.currentData()) else {}
        return batch.Options(
            output_dir=Path(self._folder.text()).expanduser(), format=self._format.currentData(),
            quality=self._quality.value(), **size,
            max_bytes=round(self._limit_size.value() * 1_000_000) if self._limit.isChecked() else None,
            crop=crop.getRect() if crop else None,
            # Vor dem Laden der Vorschau gibt es noch keinen Ausschnitt, dann gilt die Mitte
            ratio=template.ratio if template and (not self._single or self._image is None or
                                                  self._ratio.currentData() == "template") else None,
            pattern=self._pattern.text(), all_pages=self._pages.isChecked(),
            camera_image=self._camera.isChecked(), sharpen=self._sharpen.currentData(),
            upscale=self._upscale.currentData() if self._upscale.isEnabled() else 1,
            upscale_model=self._upscale_model,
            keep_metadata=self._metadata.isChecked(), keep_gps=self._gps.isChecked(),
            watermark=self._mark_text.text() if self._mark.isChecked() else "",
            watermark_position=self._mark_position.currentData(),
            watermark_opacity=self._mark_opacity.value(), watermark_size=self._mark_size.value(),
            notes=self._notes, location=self._location, turn=self._turn_of)

    def _run(self) -> None:
        lost = set(self._unreachable)  # schon gemeldet, am Ende nicht noch einmal als Fehler
        groups = [(name, [p for p in paths if p not in lost]) for name, paths in self._groups()]
        if not any(paths for _, paths in groups):
            return
        target = self._target()
        if not target and self._rclone and ":" in self._folder.text() and not self._folder.text().startswith("/") \
                and not self._remotes:
            self._remotes = cloud.remotes(self._rclone)  # Abfrage im Hintergrund noch nicht fertig
            target = self._target()
        photos = self._to_photos
        if photos and self._format.currentData() == "PDF":
            QMessageBox.warning(self, tr("Apple Fotos"), tr("Fotos nimmt keine PDF-Dateien an. Wähle bitte ein "
                                                            "anderes Format."))
            return
        if not target and not photos and not Path(self._folder.text()).expanduser().is_absolute():
            QMessageBox.warning(self, tr("Zielordner"), tr("Bitte einen vollständigen Ordnerpfad angeben."))
            return
        options = self.options()
        try:
            batch.expand_pattern(options.pattern, batch.Source("x.jpg", datetime.now()), batch.Numbers())
        except (ValueError, OSError) as error:
            QMessageBox.warning(self, tr("Dateiname"), str(error))
            return
        folder = f"{target[0]}:{target[1]}" if target else self._folder.text()
        self._settings.setValue("batch/target", "photos" if photos else "")
        if photos:
            if not self._by_album:
                self._settings.setValue("batch/photos_album", self._folder.text().strip())
        else:
            self._settings.setValue("batch/folder", folder)
        self._settings.setValue("batch/watermark", self._mark_text.text())
        if not self._template.currentData():  # die Werte einer Vorlage sollen nicht die eigenen ersetzen
            self._settings.setValue("batch/quality", options.quality)
            self._settings.setValue("batch/sharpen", options.sharpen)
            if self._upscale.isEnabled():  # ohne Modell die frühere Wahl nicht überschreiben
                self._settings.setValue("batch/upscale", options.upscale)
            if self._format.isEnabled():
                self._settings.setValue("batch/format", options.format)
        self._running = True
        self._start.setEnabled(False)
        if self._albums:
            self._list.setEnabled(False)
        self._bar.setMaximum(sum(len(paths) for _, paths in groups))
        self._bar.show()
        if target:
            self._settings.setValue(f"batch/remote/{target[0]}", target[1])
        self._upload_target = f"{target[0]}:{target[1]}" if target else ""
        rclone, cancelled = self._rclone, self._cancel.is_set

        self._photos_target = photos
        album = self._folder.text().strip()

        def work():
            if photos:
                return self._export_to_photos(groups, options, album, cancelled)
            if not target:
                return (*batch.export(groups, options, self._progress.emit, cancelled), False)
            # Erst in einen eigenen Zwischenordner exportieren, dann hochladen und aufräumen
            options.output_dir = Path(tempfile.mkdtemp(prefix="dip-workbench-export-"))
            try:
                written, errors = batch.export(groups, options, self._progress.emit, cancelled)
                done = bool(written) and not cancelled() and cloud.upload(
                    rclone, options.output_dir, self._upload_target, self._uploaded.emit, cancelled)
                return written, errors, done
            finally:
                shutil.rmtree(options.output_dir, ignore_errors=True)
        self._tasks.run(work, self._done, self._failed)

    def _export_to_photos(self, groups, options: batch.Options, album: str, cancelled):
        """Im Hintergrund: in einen Zwischenordner exportieren, an Fotos geben, aufräumen."""
        options.output_dir = Path(tempfile.mkdtemp(prefix="dip-workbench-fotos-"))
        try:
            written, errors = batch.export(groups, options, self._progress.emit, cancelled)
            folders = batch.folder_names([name for name, _ in groups])
            albums = {options.output_dir / folder: name if self._by_album else album
                      for folder, (name, _) in zip(folders, groups)}
            handed: dict[Path, list[Path]] = {}
            for path in written:
                if apple_photos.accepts(path):
                    handed.setdefault(path.parent, []).append(path)
                else:
                    errors.append((str(path), tr("Fotos nimmt dieses Format nicht an")))
            if cancelled() or not handed:
                return written, errors, None
            count = apple_photos.send([(albums.get(folder, album), files) for folder, files in handed.items()],
                                      self._handed.emit, cancelled)
            return written, errors, count
        finally:
            shutil.rmtree(options.output_dir, ignore_errors=True)

    def _show_handed(self, done: int, total: int) -> None:
        self._bar.setMaximum(total)
        self._bar.setValue(done)
        self._bar.setFormat(tr("An Fotos übergeben: {done} von {total}", done=done, total=total))

    def _show_progress(self, number: int, total: int, path: str) -> None:
        self._bar.setValue(number - 1)
        self._bar.setFormat(tr("{number} von {total}: {name}", number=number, total=total, name=os.path.basename(path)))

    def _show_upload(self, done: int, total: int) -> None:
        self._bar.setMaximum(1000)
        self._bar.setValue(round(1000 * done / total) if total else 0)
        locale = QLocale()
        self._bar.setFormat(tr("Hochladen: {done} von {total}", done=locale.formattedDataSize(done),
                               total=locale.formattedDataSize(total)))

    def _done(self, result) -> None:
        self._running = False
        written, errors, uploaded = result
        text = tr("{n} Dateien exportiert.", n=len(written))
        if self._photos_target:
            text = tr("{n} Dateien an Apple Fotos übergeben.", n=uploaded) if uploaded is not None else \
                tr("Abgebrochen. Nichts wurde an Fotos übergeben.") if self._cancel.is_set() else \
                tr("Nichts wurde an Fotos übergeben.")
            uploaded = False
        elif uploaded:
            text = tr("{n} Dateien nach {target} hochgeladen.", n=len(written), target=self._upload_target)
        elif self._upload_target and written:
            text = tr("Abgebrochen. Nichts wurde vollständig hochgeladen.")
        elif self._cancel.is_set():
            text = tr("Abgebrochen. {n} Dateien waren schon exportiert.", n=len(written))
        box = QMessageBox(QMessageBox.Icon.Warning if errors else QMessageBox.Icon.Information,
                          "Export", text, parent=self)
        if errors:
            box.setInformativeText(tr("{n} Dateien konnten nicht exportiert werden.", n=len(errors)))
            box.setDetailedText("\n".join(f"{os.path.basename(p)}: {e}" for p, e in errors))
        share = box.addButton(tr("Link kopieren"), QMessageBox.ButtonRole.ActionRole) if uploaded else None
        box.addButton(QMessageBox.StandardButton.Ok)
        box.exec()
        if share and box.clickedButton() is share:
            self._copy_link()
        self.accept()

    def _copy_link(self) -> None:
        """Öffentlichen Link zum Zielordner holen, sofern der Anbieter das kann."""
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            url = cloud.link(self._rclone, self._upload_target)
        except Exception as error:
            QApplication.restoreOverrideCursor()
            QMessageBox.warning(self, tr("Link kopieren"), tr("Der Anbieter gibt keinen Link heraus: {error}",
                                                              error=error))
            return
        QApplication.restoreOverrideCursor()
        QApplication.clipboard().setText(url)
        QMessageBox.information(self, tr("Link kopieren"), tr("Der Link ist in der Zwischenablage:\n{url}", url=url))

    def _failed(self, error: Exception) -> None:
        self._running = False
        self._start.setEnabled(True)
        if self._albums:
            self._list.setEnabled(True)
        self._bar.hide()
        QMessageBox.critical(self, "Export", str(error))

    def reject(self) -> None:
        if self._running:
            self._cancel.set()  # _done schließt den Dialog
        else:
            super().reject()

    def done(self, result: int) -> None:
        self._open = False
        self._timer.stop()
        self._image = None  # das volle Bild braucht viel Speicher
        super().done(result)
