"""Scharfe Kanten finden (Focus Peaking), um sie im Betrachter farbig hervorzuheben.

Der Rechenweg folgt darktable, src/common/focus_peaking.h
(Copyright (C) 2019-2026 darktable developers, GNU GPL 3 oder neuer, https://github.com/darktable-org/darktable):
Vom Gradienten zu den Nachbarn im Abstand von einem Pixel wird ein Teil des Gradienten im Abstand von zwei Pixeln
abgezogen. Bei einer weichen Kante wächst der Unterschied mit dem Abstand, der Rest ist dann negativ, ganz gleich wie
kontrastreich sie ist. Nur bei einer Kante, die auf ein bis zwei Pixeln umschlägt, bleibt etwas übrig.

Anders als darktable, wo die Schwelle aus Mittelwert und Streuung des Bilds folgt und deshalb auch ein ganz
unscharfes Foto leuchtet, gelten hier feste Schwellen. Außerdem wird ganzzahlig und in Streifen gerechnet, damit auch
sehr große Bilder wenig Speicher brauchen.
"""

from __future__ import annotations

import numpy as np

# Helligkeitsstufen (0 bis 255), die vom nahen Gradienten nach Abzug von zwei Dritteln des fernen bleiben müssen.
# Eine harte Kante mit Hub H lässt rund 0,4 H stehen, eine mit 0,7 Pixeln Unschärfe (scharfes Kamerabild) 0,2 H, ab
# 1,2 Pixeln nichts mehr. 12 Stufen erreicht ein gutes Objektiv also schon bei mäßigem Kontrast.
THRESHOLD = 12
# Verrauschte Bilder heben die Schwelle auf dieses Vielfache der Rauschstärke; sie hebt sie nur, senkt sie nie
NOISE = 2.6
# Rauschsperre: So viele Pixel im Feld 3 × 3 müssen über der Schwelle liegen. Kanten bilden Linien, Rauschen Punkte.
NEIGHBOURS = 4
# Anteil gefärbter Pixel, unter dem „kaum scharfe Kanten“ gilt (bei 24 Megapixeln rund 2000 Pixel)
NOTHING = 0.0001
_STRIP = 128  # Zeilen je Streifen
_BORDER = 3  # zwei Pixel für den fernen Gradienten, eines für die Rauschsperre


def _magnitude(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Länge des Vektors, ganzzahlig genähert (größerer Anteil plus drei Achtel des kleineren)."""
    return np.maximum(a, b) + ((np.minimum(a, b) * 3) >> 3)


def _differences(g: np.ndarray, d: int) -> tuple[np.ndarray, ...]:
    """Beträge der Unterschiede im Abstand `d`: waagerecht, senkrecht, beide Diagonalen. Ohne 2 Pixel Rand."""
    h, w = g.shape

    def at(dy: int, dx: int) -> np.ndarray:
        return g[2 + dy:h - 2 + dy, 2 + dx:w - 2 + dx]

    return tuple(np.abs(at(dy, dx) - at(-dy, -dx)) for dy, dx in ((0, d), (d, 0), (d, d), (d, -d)))


def noise(gray: np.ndarray) -> float:
    """Stärke des Rauschens, geschätzt an den ruhigsten von vielen kleinen Feldern (Verfahren nach Immerkær)."""
    height, width = gray.shape
    size = min(64, height, width)
    values = []
    for top in np.linspace(0, height - size, 16).astype(int):
        for left in np.linspace(0, width - size, 16).astype(int):
            a = gray[top:top + size, left:left + size].astype(np.int16)
            across = a[:, :-2] - 2 * a[:, 1:-1] + a[:, 2:]
            values.append(np.abs(across[:-2] - 2 * across[1:-1] + across[2:]).mean())
    return float(np.percentile(values, 10) * np.sqrt(np.pi / 2) / 6)


def sharp_edges(gray: np.ndarray) -> np.ndarray:
    """Maske der scharfen Kanten zu einem Graubild (uint8, Zeilen × Spalten), gleich groß wie dieses.

    Verwackeln wird nicht eigens erkannt: Kanten längs zur Bewegung sind scharf abgebildet und zählen."""
    height, width = gray.shape
    mask = np.zeros((height, width), bool)
    if height <= 2 * _BORDER or width <= 2 * _BORDER:
        return mask
    limit = max(THRESHOLD, round(NOISE * noise(gray)))
    for top in range(_BORDER, height - _BORDER, _STRIP):
        bottom = min(top + _STRIP, height - _BORDER)
        g = gray[top - _BORDER:bottom + _BORDER].astype(np.int16)
        near, far = _differences(g, 1), _differences(g, 2)
        # Mittel aus Achsen und Diagonalen wie bei darktable; hier die Summe, deshalb die doppelte Schwelle
        rest = 3 * (_magnitude(near[0], near[1]) + _magnitude(near[2], near[3]))
        rest -= 2 * (_magnitude(far[0], far[1]) + _magnitude(far[2], far[3]))
        found = (rest > 6 * limit).view(np.uint8)
        around = found[:, :-2] + found[:, 1:-1] + found[:, 2:]
        around = around[:-2] + around[1:-1] + around[2:]
        mask[top:bottom, _BORDER:width - _BORDER] = (found[1:-1, 1:-1] > 0) & (around >= NEIGHBOURS)
    return mask


def levels(mask: np.ndarray) -> list[np.ndarray]:
    """Die Maske und ihre jeweils halb so großen Fassungen. Ein Feld ist gefärbt, wenn eines seiner Pixel es ist,
    damit feine Linien auch im eingepassten Bild stehen bleiben."""
    result = [mask]
    while max(mask.shape) > 64:
        height, width = mask.shape
        if height % 2 or width % 2:
            mask = np.pad(mask, ((0, height % 2), (0, width % 2)))
        rows = mask[0::2] | mask[1::2]
        mask = rows[:, 0::2] | rows[:, 1::2]
        result.append(mask)
    return result
