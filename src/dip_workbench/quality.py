"""Bildqualität: Schärfe messen (ohne KI-Modell) und geschlossene Augen erkennen.

Gemessen wird, wie viel Feinzeichnung ein leichtes Weichzeichnen kostet. Ein scharfes Bild verliert dabei viel, ein
unscharfes kaum etwas. Das Verhältnis hängt nicht vom Kontrast ab. Bewertet wird die schärfste Stelle, bei Porträts
das schärfste Gesicht, damit ein Porträt mit weichem Hintergrund nicht als unscharf gilt. Kleine Gesichter im
Hintergrund zählen nicht: Liegen sie im Bokeh, ist das gewollt und das Foto trotzdem scharf.
"""

from __future__ import annotations

from functools import lru_cache

import numpy as np
from PIL import Image, ImageFilter

SIZE = 1440  # Kantenlänge für die Messung, wie beim Abgleich; feste Größe, damit die Werte vergleichbar bleiben
GRID = 8  # Kacheln je Seite
MIN_DETAIL = 4.0  # Feinstruktur, unter der eine Kachel nichts aussagt (Himmel, Wand, Nebel, Farbverlauf)
BLURRY = 0.4  # darunter gilt ein Bild als vermutlich unscharf
UNKNOWN = -1.0  # nichts im Bild, woran sich Schärfe messen lässt
# Anteil an der Bildfläche, ab dem ein Gesicht das Motiv ist. Kleinere sind Leute im Hintergrund oder Figuren;
# liegen sie im Bokeh, galt das Foto sonst fälschlich als unscharf (an der Bibliothek des Benutzers geprüft).
SUBJECT_FACE = 0.01
EYES_CLOSED = 0.15  # Öffnung der Augen (Höhe durch Breite), darunter gelten sie als geschlossen; offen meist über 0,18
# Waagerecht, senkrecht und beide Diagonalen: Verwackeln macht nur eine Richtung weich
_DIRECTIONS = ((0, 1), (1, 0), (1, 1), (1, -1))


def _curvature(gray: np.ndarray, dy: int, dx: int) -> np.ndarray:
    """Quadrat der zweiten Ableitung in einer Richtung, ohne Rand. Quadrate, damit sich Rauschen herausrechnen lässt."""
    h, w = gray.shape
    center = gray[1:-1, 1:-1]
    before = gray[1 - dy:h - 1 - dy, 1 - dx:w - 1 - dx]
    after = gray[1 + dy:h - 1 + dy, 1 + dx:w - 1 + dx]
    return (2 * center - before - after) ** 2


@lru_cache(maxsize=1)
def _noise_energy() -> np.ndarray:
    """Was Rauschen der Stärke 1 je Richtung beiträgt, im Original und leicht weich (Zeilen)."""
    noise = np.random.default_rng(0).normal(128, 20, (256, 256)).astype(np.float32)
    gray = Image.fromarray(np.clip(noise, 0, 255).astype(np.uint8))
    plain = np.asarray(gray, dtype=np.float32)
    soft = np.asarray(gray.filter(ImageFilter.GaussianBlur(1)), dtype=np.float32)
    sigma = float((plain - 128).std())
    return np.array([[_curvature(layer, dy, dx).mean() / sigma ** 2 for dy, dx in _DIRECTIONS]
                     for layer in (plain, soft)])


def _noise(plain: np.ndarray, rows: int, cols: int) -> float:
    """Stärke des Rauschens, geschätzt an der ruhigsten Kachel (Verfahren nach Immerkær)."""
    h, w = plain.shape
    mask = (plain[:-2, :-2] - 2 * plain[:-2, 1:-1] + plain[:-2, 2:] - 2 * plain[1:-1, :-2] + 4 * plain[1:-1, 1:-1]
            - 2 * plain[1:-1, 2:] + plain[2:, :-2] - 2 * plain[2:, 1:-1] + plain[2:, 2:])
    mh, mw = mask.shape
    values = [float(np.abs(mask[r * mh // rows:(r + 1) * mh // rows, c * mw // cols:(c + 1) * mw // cols]).mean())
              for r in range(rows) for c in range(cols)]
    return float(np.percentile(values, 10)) * np.sqrt(np.pi / 2) / 6


def _scores(im: Image.Image) -> tuple[np.ndarray, np.ndarray]:
    """Je Kachel: Schärfe (0 bis 1) und wie viel Struktur sie hat."""
    gray = im.convert("L")
    scale = SIZE / max(gray.size)
    if scale < 1:
        gray = gray.resize((max(8, round(gray.width * scale)), max(8, round(gray.height * scale))),
                           Image.Resampling.BOX)
    plain = np.asarray(gray, dtype=np.float32)
    soft = np.asarray(gray.filter(ImageFilter.GaussianBlur(1)), dtype=np.float32)
    # Struktur bis etwa 16 Pixel Größe; ein gleichmäßiger Verlauf zählt nicht
    inner = (plain - np.asarray(gray.filter(ImageFilter.GaussianBlur(16)), dtype=np.float32))[1:-1, 1:-1]
    height, width = inner.shape
    rows, cols = min(GRID, height), min(GRID, width)
    noise = _noise(plain, rows, cols) ** 2 * _noise_energy()
    pairs = [(_curvature(plain, dy, dx), _curvature(soft, dy, dx)) for dy, dx in _DIRECTIONS]
    ratio, detail = np.zeros((rows, cols), np.float32), np.zeros((rows, cols), np.float32)
    for r in range(rows):
        for c in range(cols):
            area = (slice(r * height // rows, (r + 1) * height // rows),
                    slice(c * width // cols, (c + 1) * width // cols))
            detail[r, c] = float(inner[area].std())
            losses = []
            for d, (a, b) in enumerate(pairs):
                before = float(a[area].mean()) - noise[0, d]
                after = max(0.0, float(b[area].mean()) - noise[1, d])
                losses.append(1 - np.sqrt(after / before) if before > 1e-6 else 0.0)
            ratio[r, c] = max(0.0, min(losses))
    return ratio, detail


def sharpness(im: Image.Image, faces: list[tuple[float, float, float, float]] = ()) -> float:
    """Schärfe der schärfsten Stelle, 0 (ganz weich) bis 1, oder UNKNOWN ohne messbare Struktur.

    `faces`: Gesichter als (x, y, Breite, Höhe) relativ zum Bild. Ist eins groß genug für das Motiv (`SUBJECT_FACE`),
    zählt das schärfste davon; kleinere bleiben außen vor.
    """
    if faces := [face for face in faces if face[2] * face[3] >= SUBJECT_FACE]:
        values = []
        for x, y, w, h in faces:
            box = (round(x * im.width), round(y * im.height), round((x + w) * im.width), round((y + h) * im.height))
            if box[2] - box[0] >= 32 and box[3] - box[1] >= 32:
                ratio, detail = _scores(im.crop(box))
                if (usable := detail >= MIN_DETAIL).any():
                    values.append(float(np.percentile(ratio[usable], 75)))
        if values:
            return max(values)
    ratio, detail = _scores(im)
    usable = ratio[detail >= MIN_DETAIL]
    if usable.size == 0:
        return UNKNOWN
    # Die zweitschärfste Kachel, damit ein einzelner Glanzpunkt ein verwackeltes Bild nicht rettet
    return float(np.sort(usable)[-2] if usable.size > 1 else usable[0])


def is_blurry(value: float | None) -> bool:
    return value is not None and value != UNKNOWN and value < BLURRY
