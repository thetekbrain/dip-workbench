"""Druckseiten aufteilen: welches Bild wohin kommt, wie viel davon zu sehen ist und ob die Auflösung reicht.

Alle Maße in Millimetern, gerechnet ab der linken oberen Ecke des Papiers.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from PIL import Image

from . import formats

SINGLE, GRID, FIXED, CONTACT = "single", "grid", "fixed", "contact"
RESOLUTION = 360  # mehr Punkte je Zoll sieht man auf Papier nicht
TOO_LOW = 150  # darunter wirkt ein Foto aus normalem Abstand unscharf
NAME_HEIGHT = 5.0  # Zeile für den Dateinamen im Kontaktabzug
INCH = 25.4
# So weit drucken Drucker randlos meist über das Papier hinaus; das fällt am Rand weg. Genau weiß es nur der Treiber.
OVERSPRAY = 3.0

Box = tuple[float, float, float, float]  # x, y, Breite, Höhe


@dataclass(frozen=True)
class Item:
    """Ein zu druckendes Bild: eine Datei oder eine Seite eines PDF oder TIFF."""
    path: str
    page: int = 0
    size: tuple[int, int] = (1, 1)  # aufrecht, mit der Drehung aus dem Katalog
    sharp: bool = False  # PDF wird in jeder Größe scharf
    turn: int = 0  # Drehung aus dem Katalog, siehe formats.turn_after


@dataclass(frozen=True)
class Setup:
    paper: tuple[float, float] = (210, 297)  # wie es im Hochformat liegt
    landscape: bool = False
    margins: Box = (10, 10, 10, 10)  # links, oben, rechts, unten auf der fertigen Seite
    mode: str = SINGLE
    gap: float = 5
    columns: int = 2
    rows: int = 2
    size: tuple[float, float] = (100, 150)  # Bildgröße bei FIXED
    fill: bool = False  # Feld ganz füllen, Überstehendes fällt weg
    turn: bool = True  # Bilder drehen, wenn sie so besser ins Feld passen
    borderless: bool = False  # randlos: am Rand fällt etwa OVERSPRAY weg

    @property
    def page(self) -> tuple[float, float]:
        return self.paper[::-1] if self.landscape else self.paper


@dataclass(frozen=True)
class Adjust:
    """Was an einem einzelnen Foto von Hand geändert wurde."""
    focus: tuple[float, float] = (0.5, 0.5)  # Lage des Ausschnitts, 0 links oder oben, 1 rechts oder unten
    zoom: float = 1.0  # ab 1: weiter hineingezoomt, es fällt mehr weg
    turned: bool | None = None  # None: drehen, wenn es so größer wird


@dataclass(frozen=True)
class Placement:
    box: Box  # bedruckte Fläche auf der Seite
    crop: Box  # sichtbarer Teil des aufrechten Bilds, als Anteile
    turned: bool  # um 90 Grad im Uhrzeigersinn gedreht


def safe_margins(wanted: float, least: Box, landscape: bool) -> Box:
    """Gewünschter Rand, aber nie kleiner als der des Druckers (`least` gilt für das Hochformat).

    Quer gilt an gegenüberliegenden Seiten der größere Wert, weil Drucker in beide Richtungen drehen.
    """
    left, top, right, bottom = least
    if landscape:
        left = right = max(least[1], least[3])
        top = bottom = max(least[0], least[2])
    return tuple(max(wanted, side) for side in (left, top, right, bottom))


def cells(setup: Setup) -> list[Box]:
    """Felder einer Seite, zeilenweise. Leer, wenn auf das Papier keines passt."""
    (left, top, right, bottom), (width, height) = setup.margins, setup.page
    width, height = width - left - right, height - top - bottom
    if setup.mode == FIXED:
        def fitting(size):
            # Ein Hundertstel Spielraum, weil Papiergrößen in Punkten gerundet sind
            return tuple(max(0, math.floor((space + setup.gap + 0.5) / (side + setup.gap)))
                         for space, side in zip((width, height), size))
        size = max((setup.size, setup.size[::-1]), key=lambda s: math.prod(fitting(s)))
        columns, rows = fitting(size)
    else:
        columns, rows = (1, 1) if setup.mode == SINGLE else (setup.columns, setup.rows)
        size = (width - (columns - 1) * setup.gap) / columns, (height - (rows - 1) * setup.gap) / rows
        if min(size) < (NAME_HEIGHT * 2 if setup.mode == CONTACT else 5):
            return []
    x = left + (width - columns * size[0] - (columns - 1) * setup.gap) / 2
    y = top + (height - rows * size[1] - (rows - 1) * setup.gap) / 2
    return [(x + column * (size[0] + setup.gap), y + row * (size[1] + setup.gap), *size)
            for row in range(rows) for column in range(columns)]


def page_count(number: int, setup: Setup) -> int:
    per_page = len(cells(setup))
    return math.ceil(number / per_page) if per_page else 0


def place(size: tuple[int, int], cell: Box, setup: Setup, focus: tuple[float, float] = (0.5, 0.5),
          zoom: float = 1.0, turned: bool | None = None) -> Placement:
    """Bild in ein Feld legen.

    `focus` verschiebt den Ausschnitt, wenn etwas wegfällt: 0 ist links oder oben, 1 rechts oder unten.
    `zoom` über 1 schneidet weiter zu, `turned` legt die Drehung fest statt sie zu wählen.
    """
    x, y, width, height = cell
    if setup.mode == CONTACT:
        height -= NAME_HEIGHT
        turned = False
    elif turned is None:
        turned = setup.turn and (size[0] - size[1]) * (width - height) < 0
    # Ab hier aus Sicht des aufrechten Bilds
    space = (height, width) if turned else (width, height)
    image, room = size[0] / size[1], space[0] / space[1]
    crop = (0.0, 0.0, 1.0, 1.0)
    if setup.fill and setup.mode != CONTACT:
        part = (min(1, room / image), min(1, image / room))
        used = space
    else:
        part = (1.0, 1.0)
        used = (space[0], space[0] / image) if image > room else (space[1] * image, space[1])
    if zoom > 1 and setup.mode != CONTACT:
        part = (part[0] / zoom, part[1] / zoom)
    if part != (1.0, 1.0):
        crop = ((1 - part[0]) * focus[0], (1 - part[1]) * focus[1], *part)
    if turned:
        used = used[::-1]
    return Placement((x + (width - used[0]) / 2, y + (height - used[1]) / 2, *used), crop, turned)


def full_size(placement: Placement) -> tuple[float, float]:
    """Breite und Höhe, die das ganze aufrechte Bild ohne Zuschnitt auf dem Papier hätte."""
    used = placement.box[2:][::-1] if placement.turned else placement.box[2:]
    return used[0] / placement.crop[2], used[1] / placement.crop[3]


def dpi(item: Item, placement: Placement) -> int | None:
    """Bildpunkte je Zoll auf dem Papier, None bei PDF."""
    return None if item.sharp else round(item.size[0] / full_size(placement)[0] * INCH)


def pixels(placement: Placement, resolution: int = RESOLUTION) -> int:
    """Lange Kante, in der das Bild für den Druck geladen werden muss."""
    return max(1, math.ceil(max(full_size(placement)) / INCH * resolution))


def probe(paths: list[str], cancelled=lambda: False,
          turns: dict[str, int] | None = None) -> tuple[list[list[Item]], list[str]]:
    """Alle Seiten jeder Datei mit ihrer Größe und die Dateien, die sich nicht lesen lassen."""
    files, unreadable = [], []
    for path in paths:
        if cancelled():
            break
        try:
            sharp = path.lower().endswith(".pdf")
            sizes = [_raw_size(path)] if formats.kind(path) == "raw" else formats.page_sizes(path)
            turn = (turns or {}).get(path, 0)
            files.append([Item(path, page, formats.turn_size(size, turn), sharp, turn)
                          for page, size in enumerate(sizes)])
        except Exception:  # die Lesebibliotheken werfen je nach Format Verschiedenes
            unreadable.append(path)
    return files, unreadable


GOOD = 300  # ab hier hält ein Abzug auch der Betrachtung aus der Nähe stand
# Gängige Größen für Fotoabzüge und Papier, im Hochformat in Millimetern
FORMATS = (("9 × 13 cm", (89, 127)), ("10 × 15 cm", (100, 150)), ("13 × 18 cm", (130, 180)), ("A4", (210, 297)),
           ("20 × 30 cm", (200, 300)), ("A3", (297, 420)), ("30 × 45 cm", (300, 450)), ("40 × 60 cm", (400, 600)),
           ("50 × 75 cm", (500, 750)), ("60 × 90 cm", (600, 900)))


@dataclass(frozen=True)
class Fit:
    name: str
    paper: tuple[float, float]  # Millimeter, im Hochformat
    dpi: int  # Punkte je Zoll, wenn das Foto das Papier ganz füllt
    cut: float  # Anteil des Fotos, der dabei wegfällt


def fits(size: tuple[int, int]) -> list[Fit]:
    """Wie gut ein Foto mit `size` Pixeln die gängigen Formate randlos füllt."""
    width, height = size
    result = []
    for name, paper in FORMATS:
        # Das Papier liegt so wie das Foto, quer oder hoch
        across, down = paper if (width <= height) else paper[::-1]
        step = max(across / width, down / height)  # Millimeter je Pixel
        result.append(Fit(name, paper, round(INCH / step), max(0.0, 1 - across * down / (width * height * step ** 2))))
    return result


def fits_on(paper: tuple[float, float], largest: tuple[float, float]) -> bool:
    """Passt das Format auf das größte Papier eines Druckers (in einer der beiden Lagen)?"""
    small, big = sorted(paper), sorted(largest)
    return small[0] <= big[0] + 2 and small[1] <= big[1] + 2


def photo_size(path: str) -> tuple[int, int] | None:
    """Pixel eines Fotos, wie es gedruckt würde; None bei Videos und PDF."""
    kind = formats.kind(path)
    if kind == "raw":
        return _raw_size(path)
    return None if kind == "video" else formats.pixel_size(path)  # PDF liefert None


def _same_shape(a: tuple[int, int], b: tuple[int, int]) -> bool:
    return abs(a[0] * b[1] / (a[1] * b[0]) - 1) < 0.01


def _raw_size(path: str) -> tuple[int, int]:
    """Größe der Rohdaten. War an der Kamera 1:1 oder 16:9 eingestellt, zählt ihr Bild, denn so zeigt es DIP Workbench."""
    size, preview = formats.pixel_size(path), formats.raw_preview(path)
    if preview and max(preview.size) >= 1000 and not _same_shape(preview.size, size):
        return preview.size
    return size


def load(item: Item, edge: int) -> Image.Image:
    """Bild mit höchstens `edge` Pixeln langer Kante, Durchsichtiges auf Weiß.

    RAW: das Bild der Kamera wie in der Ansicht, entwickelt wird nur, wenn es für die Größe nicht reicht.
    """
    if formats.kind(item.path) == "raw":
        im = formats.raw_preview(item.path)
        im = formats.turn_image(im, item.turn) if im is not None else None
        # Ein Bild in anderem Seitenverhältnis würde im Feld verzerrt
        if im is None or max(im.size) < min(edge, max(item.size)) or not _same_shape(im.size, item.size):
            im = formats.turn_image(formats.load(item.path), item.turn)
        im.thumbnail((edge, edge), Image.Resampling.LANCZOS)
    else:
        im = formats.turn_image(formats.load(item.path, edge, item.page), item.turn)
    if im.mode == "RGBA":
        background = Image.new("RGB", im.size, "white")
        background.paste(im, mask=im.getchannel("A"))
        im = background
    return im
