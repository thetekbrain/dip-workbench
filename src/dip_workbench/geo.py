"""Koordinaten offline in Ort, Region und Land übersetzen (GeoNames, CC BY 4.0)."""

from __future__ import annotations

import csv
import io
import zipfile
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from babel import Locale

MAX_DISTANCE_KM = 50
_EARTH_RADIUS_KM = 6371.0


@dataclass(frozen=True)
class Place:
    city: str
    region: str
    country: str


def _unit_vectors(lat, lon) -> np.ndarray:
    lat, lon = np.radians(lat), np.radians(lon)
    return np.stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)], axis=-1)


class Geocoder:
    def __init__(self, cities_zip: Path, admin1_file: Path, language: str = "de"):
        self._countries = Locale(language).territories
        self._regions = {}
        with open(admin1_file, encoding="utf-8") as f:
            for row in csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
                self._regions[row[0]] = row[1]
        self._cities: list[tuple[str, str, str]] = []
        coords = []
        with zipfile.ZipFile(cities_zip) as archive, archive.open("cities500.txt") as raw:
            lines = io.TextIOWrapper(raw, encoding="utf-8")
            for row in csv.reader(lines, delimiter="\t", quoting=csv.QUOTE_NONE):
                # Stadtteile (PPLX) und aufgegebene Orte würden den Ortsnamen verfälschen.
                if row[7] in ("PPLX", "PPLH", "PPLQ", "PPLW"):
                    continue
                self._cities.append((row[1], row[8], row[10]))
                coords.append((float(row[4]), float(row[5])))
        points = np.array(coords, dtype=np.float64)
        self._vectors = _unit_vectors(points[:, 0], points[:, 1]).astype(np.float32)

    def lookup(self, lat: float, lon: float) -> Place | None:
        """Nächstgelegener Ort, oder None weitab jeder Siedlung (z. B. auf See)."""
        target = _unit_vectors(lat, lon).astype(np.float32)
        delta = self._vectors - target
        squared = np.einsum("ij,ij->i", delta, delta)
        best = int(np.argmin(squared))
        if float(np.sqrt(squared[best])) * _EARTH_RADIUS_KM > MAX_DISTANCE_KM:
            return None
        name, country, admin1 = self._cities[best]
        return Place(name, self._regions.get(f"{country}.{admin1}", ""),
                     self._countries.get(country, country))
