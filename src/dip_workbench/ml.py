"""Lokale KI: Gesichter finden und beschreiben, Bilder und Texte vergleichen."""

from __future__ import annotations

import json
import os
import threading
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import onnxruntime as ort
from PIL import Image
from tokenizers import Tokenizer

from . import formats, keywords
from .i18n import tr

MIN_FACE_SCORE = 0.7
MIN_FACE_PIXELS = 24
_DETECT_SIZE = 640
_STRIDES = (8, 16, 32)
# Sollpositionen von Augen, Nase und Mundwinkeln im 112×112-Ausschnitt (ArcFace)
_FACE_TEMPLATE = np.array([[38.2946, 51.6963], [73.5318, 51.5014], [56.0252, 71.7366],
                           [41.5493, 92.3655], [70.7299, 92.2041]], dtype=np.float64)
_CLIP_MEAN = np.array([0.48145466, 0.4578275, 0.40821073], dtype=np.float32)
_CLIP_STD = np.array([0.26862954, 0.26130258, 0.27577711], dtype=np.float32)


@dataclass
class Face:
    box: tuple[float, float, float, float]  # x, y, Breite, Höhe relativ zum Bild (0..1)
    score: float
    embedding: np.ndarray


def _session(path: Path) -> ort.InferenceSession:
    options = ort.SessionOptions()
    options.log_severity_level = 3
    return ort.InferenceSession(str(path), options, providers=["CPUExecutionProvider"])


def normalize(vector: np.ndarray) -> np.ndarray:
    vector = np.asarray(vector, dtype=np.float32)
    norm = np.linalg.norm(vector, axis=-1, keepdims=True)
    return vector / np.maximum(norm, 1e-9)


class FaceModel:
    def __init__(self, directory: Path):
        self._detector = _session(directory / "face_detection.onnx")
        self._recognizer = _session(directory / "face_recognition.onnx")

    def analyze(self, im: Image.Image) -> list[Face]:
        im = im.convert("RGB")
        faces = []
        for box, score, points in self._detect(im):
            x1, y1, x2, y2 = box
            if min(x2 - x1, y2 - y1) < MIN_FACE_PIXELS:
                continue
            x1, y1 = max(0.0, x1), max(0.0, y1)
            x2, y2 = min(im.width, x2), min(im.height, y2)
            relative = (x1 / im.width, y1 / im.height, (x2 - x1) / im.width, (y2 - y1) / im.height)
            faces.append(Face(tuple(map(float, relative)), float(score), self._embed(im, points)))
        return faces

    def _detect(self, im: Image.Image):
        scale = _DETECT_SIZE / max(im.size)
        small = im.resize((max(1, round(im.width * scale)), max(1, round(im.height * scale))),
                          Image.Resampling.BILINEAR)
        canvas = Image.new("RGB", (_DETECT_SIZE, _DETECT_SIZE))
        canvas.paste(small)
        tensor = (np.asarray(canvas, dtype=np.float32) - 127.5) / 128
        outputs = self._detector.run(
            None, {self._detector.get_inputs()[0].name: tensor.transpose(2, 0, 1)[None]})
        boxes, scores, points = [], [], []
        for i, stride in enumerate(_STRIDES):
            score = outputs[i].reshape(-1)
            keep = score >= MIN_FACE_SCORE
            if not keep.any():
                continue
            cells = _DETECT_SIZE // stride
            ys, xs = np.mgrid[:cells, :cells]
            centers = np.stack([xs, ys], axis=-1).reshape(-1, 2).repeat(2, axis=0)[keep] * stride
            distance = outputs[i + 3].reshape(-1, 4)[keep] * stride
            offsets = outputs[i + 6].reshape(-1, 5, 2)[keep] * stride
            boxes.append(np.hstack([centers - distance[:, :2], centers + distance[:, 2:]]))
            points.append(centers[:, None] + offsets)
            scores.append(score[keep])
        if not boxes:
            return []
        boxes, scores = np.vstack(boxes) / scale, np.concatenate(scores)
        points = np.vstack(points) / scale
        return [(boxes[i], scores[i], points[i]) for i in non_max_suppression(boxes, scores, 0.4)]

    def _embed(self, im: Image.Image, points: np.ndarray) -> np.ndarray:
        # Pillow braucht die Abbildung vom Zielausschnitt zurück ins Bild.
        matrix = similarity_transform(_FACE_TEMPLATE, points.astype(np.float64))
        crop = im.transform((112, 112), Image.Transform.AFFINE, matrix[:2].reshape(-1).tolist(),
                            Image.Resampling.BILINEAR)
        tensor = (np.asarray(crop, dtype=np.float32) - 127.5) / 127.5
        output = self._recognizer.run(
            None, {self._recognizer.get_inputs()[0].name: tensor.transpose(2, 0, 1)[None]})
        return normalize(output[0][0])


class EyeModel:
    """Wie weit die Augen offen sind, aus 106 Punkten im Gesicht (InsightFace 2d106det)."""

    SIZE = 192
    # Punkte am Rand der Augen: beide Winkel, dann Oberlid und Unterlid paarweise übereinander
    # (am Modell nachgemessen; 34, 38, 88 und 92 sind die Pupillen)
    _EYES = ((35, 39, (41, 36), (40, 33), (42, 37)), (89, 93, (95, 90), (94, 87), (96, 91)))

    def __init__(self, directory: Path):
        self._model = _session(directory / "face_landmarks.onnx")

    def points(self, im: Image.Image, box: tuple[float, float, float, float]) -> np.ndarray:
        """106 Punkte (x, y) in Bildpixeln für ein Gesicht, `box` in Pixeln (x, y, Breite, Höhe)."""
        x, y, w, h = box
        step = max(w, h) * 1.5 / self.SIZE  # Bildpixel je Pixel im Ausschnitt
        left, top = x + w / 2 - step * self.SIZE / 2, y + h / 2 - step * self.SIZE / 2
        crop = im.transform((self.SIZE, self.SIZE), Image.Transform.AFFINE, (step, 0, left, 0, step, top),
                            Image.Resampling.BILINEAR)
        tensor = np.asarray(crop.convert("RGB"), dtype=np.float32).transpose(2, 0, 1)[None]
        output = self._model.run(None, {self._model.get_inputs()[0].name: tensor})[0]
        points = (output.reshape(-1, 2) + 1) * (self.SIZE / 2)
        return points * step + (left, top)

    def openness(self, im: Image.Image, faces: list[tuple[int, float, float, float, float]]) -> list[tuple[int, float]]:
        """[(Gesicht, Öffnung)] für Gesichter mit Kasten relativ zum Bild. Öffnung: Höhe durch Breite des
        offeneren Auges; -1, wenn sich das nicht beurteilen lässt (zu klein, stark zur Seite gedreht)."""
        im = im.convert("RGB")
        result = []
        for face_id, x, y, w, h in faces:
            box = (x * im.width, y * im.height, w * im.width, h * im.height)
            if min(box[2], box[3]) < MIN_EYE_FACE_PIXELS:
                result.append((face_id, -1.0))
                continue
            result.append((face_id, eye_openness(self.points(im, box), self._EYES)))
        return result


MIN_EYE_FACE_PIXELS = 48  # kleinere Gesichter zeigen die Lider nicht verlässlich


def eye_openness(points: np.ndarray, eyes) -> float:
    widths, values = [], []
    for outer, inner, *pairs in eyes:
        width = float(np.linalg.norm(points[outer] - points[inner]))
        height = float(np.mean([np.linalg.norm(points[a] - points[b]) for a, b in pairs]))
        widths.append(width)
        values.append(height / width if width > 0 else 0.0)
    if min(widths) < 0.5 * max(widths):
        return -1.0  # stark zur Seite gedreht: ein Auge ist kaum zu sehen
    # Zwinkern zählt nicht: Erst wenn beide zu sind, gelten die Augen als geschlossen.
    return max(values)


def non_max_suppression(boxes: np.ndarray, scores: np.ndarray, threshold: float) -> list[int]:
    order = np.argsort(-scores)
    area = np.prod(boxes[:, 2:] - boxes[:, :2], axis=1)
    keep = []
    while order.size:
        best, rest = order[0], order[1:]
        keep.append(int(best))
        overlap = np.clip(np.minimum(boxes[best, 2:], boxes[rest, 2:])
                          - np.maximum(boxes[best, :2], boxes[rest, :2]), 0, None)
        inter = overlap[:, 0] * overlap[:, 1]
        order = rest[inter / (area[best] + area[rest] - inter) <= threshold]
    return keep


def similarity_transform(source: np.ndarray, target: np.ndarray) -> np.ndarray:
    """3×3-Matrix (Drehung, Skalierung, Verschiebung), die source auf target legt (Umeyama)."""
    mean_s, mean_t = source.mean(axis=0), target.mean(axis=0)
    cs, ct = source - mean_s, target - mean_t
    u, sigma, vt = np.linalg.svd(ct.T @ cs / len(source))
    sign = np.array([1.0, np.sign(np.linalg.det(u) * np.linalg.det(vt)) or 1.0])
    rotation = u @ np.diag(sign) @ vt
    scale = (sigma * sign).sum() / cs.var(axis=0).sum()
    matrix = np.eye(3)
    matrix[:2, :2] = scale * rotation
    matrix[:2, 2] = mean_t - scale * rotation @ mean_s
    return matrix


class ClipModel:
    """CLIP-Bildmodell mit mehrsprachigem Textmodell im selben Vektorraum."""

    def __init__(self, directory: Path):
        self._dir = directory
        self._lock = threading.Lock()
        self._vision = self._text = None

    def embed_image(self, im: Image.Image) -> np.ndarray:
        with self._lock:
            if self._vision is None:
                self._vision = _session(self._dir / "clip_vision.onnx")
        im = im.convert("RGB")
        scale = 224 / min(im.size)
        im = im.resize((max(224, round(im.width * scale)), max(224, round(im.height * scale))),
                       Image.Resampling.BICUBIC)
        left, top = (im.width - 224) // 2, (im.height - 224) // 2
        pixels = np.asarray(im.crop((left, top, left + 224, top + 224)), dtype=np.float32) / 255
        tensor = ((pixels - _CLIP_MEAN) / _CLIP_STD).transpose(2, 0, 1)[None]
        output = self._vision.run(["image_embeds"], {"pixel_values": tensor})
        return normalize(output[0][0])

    def embed_text(self, text: str) -> np.ndarray:
        with self._lock:
            if self._text is None:
                self._tokenizer = Tokenizer.from_file(str(self._dir / "clip_tokenizer.json"))
                self._tokenizer.enable_truncation(128)
                self._tokenizer.no_padding()
                self._dense = read_safetensor(self._dir / "clip_dense.safetensors", "linear.weight")
                self._text = _session(self._dir / "clip_text.onnx")
        ids = np.array([self._tokenizer.encode(text).ids], dtype=np.int64)
        inputs = {"input_ids": ids, "attention_mask": np.ones_like(ids)}
        tokens = self._text.run(None, inputs)[0][0]
        return normalize(self._dense @ tokens.mean(axis=0))


class TagModel:
    """RAM++: erkennt, was auf einem Bild zu sehen ist. Geladen wird erst beim ersten Bild."""

    MOST = 8  # so viele Vorschläge je Datei, dazu höchstens je einer zu Personen und Himmel
    _SIZE = 384
    _MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
    _STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)

    def __init__(self, directory: Path):
        self._dir = directory
        self._lock = threading.Lock()
        self._model = None

    def _load(self) -> None:
        names = (self._dir / "tags_names.txt").read_text("utf-8").splitlines()
        self._limits = np.array((self._dir / "tags_limits.txt").read_text().split(), dtype=np.float32)
        if len(names) != len(self._limits):
            raise ValueError(tr("Begriffe und Schwellen des Modells passen nicht zusammen"))
        self._place = place = {name: n for n, name in enumerate(names)}
        self._terms = {key: [place[n] for n in terms if n in place] for key, terms in keywords.TERMS.items()}
        self._model = _session(self._dir / "tags.onnx")

    def suggest(self, images: list[Image.Image], faces: int = 0) -> list[tuple[str, float]]:
        """[(Schlüssel, Sicherheit 0 bis 1), …], das Passendste zuerst. Bei Videos zählen alle Bilder zusammen.

        faces: Zahl der Gesichter, die die Gesichtserkennung auf dem Bild gefunden hat."""
        with self._lock:
            if self._model is None:
                self._load()
        best = np.zeros(len(self._limits), dtype=np.float32)
        persons, skies = [], []
        for im in images:
            small = im.convert("RGB").resize((self._SIZE, self._SIZE), Image.Resampling.BICUBIC)
            pixels = np.asarray(small, dtype=np.float32) / 255
            tensor = ((pixels - self._MEAN) / self._STD).transpose(2, 0, 1)[None]
            logits = self._model.run(None, {self._model.get_inputs()[0].name: tensor})[0][0]
            values = 1 / (1 + np.exp(-logits))
            best = np.maximum(best, values)
            score = {name: float(values[n]) for name, n in self._place.items()}
            hits = {name for name, n in self._place.items() if values[n] > self._limits[n]}
            persons.append(people(hits, score, faces))
            skies.append(sky(hits, score, im))
        # „Personen“ geht vor „Person“; beim Himmel gilt, was auf den meisten Bildern zu sehen ist
        derived = [max(filter(None, persons), key=lambda p: (p[0] == "group", p[1]), default=None)]
        kinds = [s for s in skies if s]
        derived.append(max(kinds, key=lambda s: (sum(k[0] == s[0] for k in kinds), s[1]), default=None))
        derived = [d for d in derived if d]
        # Eine genaue Angabe zum Himmel macht das bloße „Himmel“ überflüssig
        terms = {key: places for key, places in self._terms.items() if not (key == "sky" and kinds)}
        return derived + choose(best, self._limits, terms, self.MOST)


# Abendrot und Nacht haben eigene Begriffe
_NOT_DAY = {name for key in ("night", "sunset", "sunrise", "dusk") for name in keywords.TERMS[key]}


def people(hits: set[str], score: dict[str, float], faces: int) -> tuple[str, float] | None:
    """„Person“ für genau eine, „Personen“ für mehrere, auch von hinten oder weit weg."""
    single = {"man", "woman", "child", "boy", "girl"} & hits
    if not faces and not single and not {"person", "crowd", "couple"} & hits:
        return None
    # Sieht das Modell nur „person“, aber keine einzelne, sind es fast immer mehrere kleine im Hintergrund
    several = faces > 1 or {"couple", "crowd"} & hits or {"man", "woman"} <= hits or not faces and not single
    return "group" if several else "person", 1.0 if faces else max(score[n] for n in single | {"person"})


def sky(hits: set[str], score: dict[str, float], im: Image.Image) -> tuple[str, float] | None:
    """Blauer Himmel, Himmel mit Wolken oder bedeckter Himmel.

    Die Schwellen des Modells sind hier zu streng. Deshalb genügt ein schwächerer Hinweis, wenn oben im Bild
    wirklich eine Himmelsfläche liegt, und die Art ergibt sich aus deren Farben."""
    if score["sky"] < 0.48 or _NOT_DAY & hits:
        return None
    area, blue = sky_area(im)
    if area < 0.17:
        return None
    return "blue sky" if blue > 0.75 else "cloudy" if blue < 0.25 else "partly cloudy", score["sky"]


def sky_area(im: Image.Image) -> tuple[float, float]:
    """(Anteil der Himmelsfläche am Bild, Anteil Blau daran). Himmel: glatt, blau oder hell, vom oberen Rand aus."""
    small = im.convert("RGB").resize((96, 96), Image.Resampling.BOX)
    hue, saturation, value = np.moveaxis(np.asarray(small.convert("HSV"), dtype=np.float32) / 255, 2, 0)
    gray = np.asarray(small.convert("L"), dtype=np.float32)
    edge = np.zeros_like(gray)
    edge[1:] = abs(np.diff(gray, axis=0))
    edge[:, 1:] = np.maximum(edge[:, 1:], abs(np.diff(gray, axis=1)))
    blue = (hue > 0.514) & (hue < 0.708) & (saturation > 0.2) & (value > 0.3)  # 185 bis 255 Grad
    pale = (saturation <= 0.2) & (value > 0.45)
    possible = (blue | pale) & (edge < 14)
    reached = np.zeros_like(possible)
    reached[0] = possible[0]
    while True:  # vom oberen Rand aus ausbreiten
        wider = reached.copy()
        wider[1:] |= reached[:-1]
        wider[:-1] |= reached[1:]
        wider[:, 1:] |= reached[:, :-1]
        wider[:, :-1] |= reached[:, 1:]
        wider &= possible
        if (wider == reached).all():
            break
        reached = wider
    return float(reached.mean()), float((blue & reached).sum() / max(1, reached.sum()))


def choose(values: np.ndarray, limits: np.ndarray, terms: dict[str, list[int]], most: int) -> list[tuple[str, float]]:
    """Begriffe über ihrer Schwelle, allgemeine wie „Himmel“ erst nach den genaueren."""
    found = []
    for key, places in terms.items():
        hits = [n for n in places if values[n] > limits[n]]
        if hits:
            lead = max((values[n] - limits[n]) / (1 - limits[n]) for n in hits)
            found.append((key in keywords.BROAD, -lead, key, float(max(values[n] for n in hits))))
    return [(key, score) for _, _, key, score in sorted(found)[:most]]


def read_safetensor(path: Path, name: str) -> np.ndarray:
    data = path.read_bytes()
    header_size = int.from_bytes(data[:8], "little")
    entry = json.loads(data[8:8 + header_size])[name]
    if entry["dtype"] != "F32":
        raise ValueError(tr("Unerwarteter Datentyp {kind}", kind=entry['dtype']))
    start, end = entry["data_offsets"]
    body = 8 + header_size
    return np.frombuffer(data[body + start:body + end], dtype="<f4").reshape(entry["shape"])


def difference_hash(im: Image.Image) -> bytes:
    """256-Bit-Fingerabdruck; ähnliche Bilder unterscheiden sich in wenigen Bits."""
    pixels = np.asarray(im.convert("L").resize((17, 16), Image.Resampling.LANCZOS), dtype=np.int16)
    return np.packbits(pixels[:, 1:] > pixels[:, :-1]).tobytes()


def without_raw_pairs(paths: list[str]) -> list[str]:
    """RAW-Dateien weglassen, neben denen dieselbe Aufnahme als Bilddatei liegt."""
    stems = {os.path.splitext(p)[0].casefold() for p in paths if formats.kind(p) == "image"}
    return [p for p in paths
            if formats.kind(p) != "raw" or os.path.splitext(p)[0].casefold() not in stems]


def group_duplicates(hashes: list[bytes], max_distance: int = 10,
                     apart: Callable[[int, int], bool] = lambda i, j: False) -> list[list[int]]:
    """Indizes von Bildern mit fast gleichem Fingerabdruck gruppieren.

    Paare, für die „apart“ wahr ist, gelten nicht als ähnlich.
    """
    if not hashes:
        return []
    table = np.frombuffer(b"".join(hashes), dtype=np.uint64).reshape(len(hashes), 4)
    parent = list(range(len(hashes)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i in range(len(hashes) - 1):
        distance = np.bitwise_count(table[i + 1:] ^ table[i]).sum(axis=1)
        for j in np.flatnonzero(distance <= max_distance):
            if not apart(i, i + 1 + int(j)):
                parent[root(i + 1 + int(j))] = root(i)
    groups: dict[int, list[int]] = {}
    for i in range(len(hashes)):
        groups.setdefault(root(i), []).append(i)
    return [g for g in groups.values() if len(g) > 1]


# --- Vergrößern ----------------------------------------------------------------

UPSCALE_MODEL = "upscale_x4.onnx"
UPSCALE_LIMIT = 50_000_000  # größtes Ergebnis in Pixeln: mehr dauert lange und braucht viel Speicher
_TILE, _OVERLAP = 192, 16  # Kacheln halten den Speicher klein, die Überlappung verhindert Nähte
_upscalers: dict[Path, ort.InferenceSession] = {}
_upscalers_lock = threading.Lock()


def upscale_factor(size: tuple[int, int], factor: float) -> float:
    """Gewünschter Faktor, so weit verkleinert, dass das Ergebnis unter `UPSCALE_LIMIT` bleibt."""
    return min(factor, (UPSCALE_LIMIT / (size[0] * size[1])) ** 0.5)


def _upscale_session(model: Path) -> ort.InferenceSession:
    """Auf dem Mac über CoreML (Grafik und Neural Engine), etwa viermal so schnell wie der Prozessor allein."""
    with _upscalers_lock:
        if model not in _upscalers:
            options = ort.SessionOptions()
            options.log_severity_level = 3
            try:
                _upscalers[model] = ort.InferenceSession(str(model), options, providers=[
                    ("CoreMLExecutionProvider", {"MLComputeUnits": "ALL", "ModelFormat": "MLProgram"}),
                    "CPUExecutionProvider"])
            except Exception:  # CoreML fehlt oder kann das Modell nicht
                _upscalers[model] = _session(model)
        return _upscalers[model]


def upscale(im: Image.Image, factor: float, model: Path,
            cancelled: Callable[[], bool] = lambda: False) -> Image.Image:
    """Mit Real-ESRGAN vergrößern. Das Modell rechnet immer vierfach, kleinere Faktoren werden danach verkleinert.

    Transparenz wird nur gewöhnlich vergrößert. Liefert das Bild unverändert, wenn es schon zu groß ist.
    """
    factor = upscale_factor(im.size, factor)
    if factor < 1.05:
        return im
    session = _upscale_session(model)
    name = session.get_inputs()[0].name
    rgb = np.asarray(im.convert("RGB"), dtype=np.float32) / 255
    height, width = rgb.shape[:2]
    # Alle Kacheln gleich groß: CoreML übersetzt das Modell sonst für jede neue Größe noch einmal
    rows, columns = -(-height // _TILE), -(-width // _TILE)
    padded = np.pad(rgb, ((_OVERLAP, rows * _TILE - height + _OVERLAP), (_OVERLAP, columns * _TILE - width + _OVERLAP),
                          (0, 0)), mode="reflect" if min(height, width) > _OVERLAP else "edge")
    out = np.empty((rows * _TILE * 4, columns * _TILE * 4, 3), np.uint8)
    edge, inner = _OVERLAP * 4, _TILE * 4
    for row in range(rows):
        for column in range(columns):
            if cancelled():
                raise InterruptedError
            y, x = row * _TILE, column * _TILE
            tile = np.ascontiguousarray(padded[y:y + _TILE + 2 * _OVERLAP, x:x + _TILE + 2 * _OVERLAP]
                                        .transpose(2, 0, 1)[None])
            result = session.run(None, {name: tile})[0][0].transpose(1, 2, 0)[edge:edge + inner, edge:edge + inner]
            out[y * 4:y * 4 + inner, x * 4:x * 4 + inner] = (np.clip(result, 0, 1) * 255 + 0.5).astype(np.uint8)
    big = Image.fromarray(out[:height * 4, :width * 4])
    size = (round(width * factor), round(height * factor))
    if big.size != size:
        big = big.resize(size, Image.Resampling.LANCZOS)
    if im.mode == "RGBA":
        big.putalpha(im.getchannel("A").resize(size, Image.Resampling.LANCZOS))
    return big
