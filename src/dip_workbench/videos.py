"""Ähnliche Videos erkennen: Fingerabdrücke über die ganze Länge, auch gegeneinander verschoben."""

from __future__ import annotations

import struct
import sys
from collections.abc import Callable

import av
import numpy as np
from av.codec.hwaccel import HWAccel
from PIL import Image

from .ml import difference_hash

STEP = 0.1  # Sekunden zwischen zwei Bildern. Bei 0,5 gingen um krumme Werte gekürzte Videos verloren
_MAX_SAMPLES = 6000  # über 10 Minuten wird gröber abgetastet
_STRIDE = 5  # vom kürzeren Video genügt jedes fünfte Bild
_KEY_GAP = 0.5  # Mindestabstand der Schlüsselbilder in Sekunden
_SEEK_STEP = 4.0  # ab diesem Abstand springen statt alles zu dekodieren
_FLAT = 4.0  # Helligkeitsstreuung, unter der ein Bild nichts aussagt (schwarz, einfarbig)
_NEAR = 44  # abweichende Bits von 256, bis zu denen zwei Bilder zusammengehören
_ROUGHLY, _ROUGH_SHARE = 70, 0.2  # dasselbe für die Vorauswahl, absichtlich großzügig
_SHARE = 0.75  # so viele müssen es sein. Gemessen: gleiche Videos ab 0,85, gleicher Anfang bis 0,57
_OVERLAP = 0.5  # kürzere Ausschnitte eines Videos gelten nicht als dasselbe Video


def keyframes(path, cancelled: Callable[[], bool] = lambda: False) -> bytes | None:
    """Schneller Fingerabdruck nur aus Schlüsselbildern, für die Vorauswahl. Aufbau wie unten."""
    hashes, last = [], -_KEY_GAP
    with _open(path, False) as container:
        stream = container.streams.video[0]
        stream.codec_context.skip_frame = "NONKEY"
        for frame in container.decode(stream):
            if cancelled():
                return None
            if frame.time is not None and frame.time >= last + _KEY_GAP:
                last = frame.time
                hashes.append(_frame_hash(frame))
                if len(hashes) >= _MAX_SAMPLES:
                    break
        duration = (container.duration or 0) / av.time_base
    return struct.pack("<f", duration) + b"".join(hashes)


def maybe_similar(first: bytes, second: bytes) -> bool:
    """Grobe Vorauswahl nach Schlüsselbildern. Sie liegen nach dem Umrechnen an anderen Stellen."""
    (length_a, a), (length_b, b) = _unpack(first), _unpack(second)
    if min(length_a, length_b) < _OVERLAP * max(length_a, length_b) - _KEY_GAP:
        return False
    a, b = a[a.any(axis=1)], b[b.any(axis=1)]
    if not len(a) or not len(b):
        return False
    near = np.bitwise_count(a[:, None] ^ b[None]).sum(axis=2) <= _ROUGHLY
    return max(near.any(axis=0).mean(), near.any(axis=1).mean()) >= _ROUGH_SHARE


def _open(path, hardware: bool):
    if hardware and sys.platform == "darwin":
        return av.open(str(path), hwaccel=HWAccel("videotoolbox"))
    return av.open(str(path))


def _is_large(path) -> bool:
    with av.open(str(path)) as container:
        context = container.streams.video[0].codec_context
        return context.width * context.height > 3_000_000


def fingerprint(path, cancelled: Callable[[], bool] = lambda: False) -> bytes | None:
    """Abstand in Sekunden und je Bild 32 Byte; lauter Nullen heißt: Bild ohne Aussage.

    None, wenn abgebrochen wurde.
    """
    with _open(path, _is_large(path)) as container:  # bei 4K rechnet die Grafikeinheit schneller
        stream = container.streams.video[0]
        stream.codec_context.thread_type = "AUTO"
        duration = (container.duration or 0) / av.time_base
        step = STEP
        while duration / step > _MAX_SAMPLES:
            step *= 2
        start = float((stream.start_time or 0) * stream.time_base)
        hashes = []
        frames = (_jumping(container, stream, start, duration, step) if step >= _SEEK_STEP
                  else container.decode(stream))
        for frame in frames:
            if cancelled():
                return None
            if frame.time is None or frame.time - start < len(hashes) * step - 1e-3:
                continue
            value = _frame_hash(frame)
            # Lücken im Video füllen, damit die Zeiten stimmen
            missing = int((frame.time - start + 1e-3) / step) - len(hashes) + 1
            hashes += [value] * min(missing, _MAX_SAMPLES * 2 - len(hashes))
            if len(hashes) >= _MAX_SAMPLES * 2:
                break
    return struct.pack("<f", step) + b"".join(hashes)


def _jumping(container, stream, start: float, duration: float, step: float):
    for number in range(int(duration / step) + 1):
        container.seek(int((start + number * step) / stream.time_base), stream=stream)
        for frame in container.decode(stream):
            if frame.time is not None and frame.time - start >= number * step - 1e-3:
                yield frame
                break


def _frame_hash(frame) -> bytes:
    pixels = frame.reformat(width=136, height=128, format="gray").to_ndarray()
    if pixels.std() < _FLAT:
        return bytes(32)
    rotation = getattr(frame, "rotation", 0) or 0  # Grad gegen den Uhrzeigersinn
    im = Image.fromarray(pixels)
    return difference_hash(im.rotate(rotation, expand=True) if rotation else im)


def _unpack(value: bytes) -> tuple[float, np.ndarray]:
    return struct.unpack("<f", value[:4])[0], np.frombuffer(value[4:], dtype=np.uint64).reshape(-1, 4)


def similar(first: bytes, second: bytes) -> bool:
    """Ob beide dasselbe Video zeigen, auch kleiner gerechnet oder an den Enden gekürzt."""
    return match(first, second)[0] >= _SHARE


def match(first: bytes, second: bytes) -> tuple[float, int]:
    """Bester Anteil zusammengehörender Bilder und die Verschiebung dazu."""
    (step_a, a), (step_b, b) = _unpack(first), _unpack(second)
    step = max(step_a, step_b)
    a, b = a[::round(step / step_a)], b[::round(step / step_b)]
    if len(a) < len(b):
        a, b = b, a
    if not len(b) or len(b) < _OVERLAP * len(a):
        return 0.0, 0
    places = np.arange(0, len(b), _STRIDE)
    best = (0.0, 0)
    # Das kürzere darf an den Enden etwas überstehen, weil die Längen nicht genau aufgehen.
    for shift in range(-_STRIDE, len(a) - len(b) + _STRIDE + 1):
        inside = places[(places + shift >= 0) & (places + shift < len(a))]
        one, two = a[inside + shift], b[inside]
        telling = one.any(axis=1) & two.any(axis=1)
        if telling.sum() >= max(1, 0.5 * len(places)):
            near = np.bitwise_count(one ^ two).sum(axis=1) <= _NEAR
            best = max(best, (float(near[telling].mean()), shift))
    return best
