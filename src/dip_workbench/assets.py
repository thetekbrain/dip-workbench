"""Nachladbare Daten: KI-Modelle und Ortsdatenbank. Geladen wird nur auf Wunsch."""

from __future__ import annotations

import hashlib
import platform
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass
from importlib.metadata import version
from pathlib import Path

from .i18n import tr

_HF = "https://huggingface.co"
_FACES = f"{_HF}/immich-app/buffalo_l/resolve/d09715916a0778919a770c343533641e250b8699"
_CLIP = f"{_HF}/Xenova/clip-vit-base-patch32/resolve/6b7c523703ae26e39be4b03774966f8571c7f523"
_TEXT = (f"{_HF}/sentence-transformers/clip-ViT-B-32-multilingual-v1/resolve/"
         "58edf8cada9e398793dca955574a48cbb7f18be2")
_TAGS = f"{_HF}/anakhiu/ram-plus-onnx-int8/resolve/f5226bd4d7667a08fe475b95dcf0be66c86aa4fb"
_UPSCALE = f"{_HF}/julienkay/Real-ESRGAN-onnx/resolve/1ce5efdac214aba21df96f678ccbb8f823c4ab56"
_LANDMARKS = f"{_HF}/public-data/insightface/resolve/33c1063c49c785b7652d3fd529f86fa4f149392b"
_GEO = "https://download.geonames.org/export/dump"


@dataclass(frozen=True)
class Asset:
    name: str  # lokaler Dateiname
    url: str
    size: int  # Bytes, bei GeoNames ungefähr
    sha256: str | None = None


@dataclass(frozen=True)
class Bundle:
    key: str
    title: str
    source: str
    license: str
    files: tuple[Asset, ...]

    @property
    def size(self) -> int:
        return sum(f.size for f in self.files)


if platform.machine().lower() in ("arm64", "aarch64"):
    _text_model = Asset("clip_text.onnx", f"{_TEXT}/onnx/model_qint8_arm64.onnx", 135336307,
                        "3bed77e83926519660b5c0833cb3321cfde952331edec4f7d501c7d384b8a8a7")
else:
    _text_model = Asset("clip_text.onnx", f"{_TEXT}/onnx/model_quint8_avx2.onnx", 135377779,
                        "fbc8fbeaa5237d96bd1bf430057c70d34de8334a463e933a5faa305f6caeed9c")

BUNDLES = {
    "faces": Bundle(
        "faces", tr("Gesichtserkennung"), "huggingface.co/immich-app/buffalo_l",
        tr("InsightFace, nur nicht-kommerzielle Nutzung"),
        (Asset("face_detection.onnx", f"{_FACES}/detection/model.onnx", 16923827,
               "5838f7fe053675b1c7a08b633df49e7af5495cee0493c7dcf6697200b85b5b91"),
         Asset("face_recognition.onnx", f"{_FACES}/recognition/model.onnx", 174383860,
               "4c06341c33c2ca1f86781dab0e829f88ad5b64be9fba56e56bc9ebdefc619e43")),
    ),
    "clip": Bundle(
        "clip", tr("Suche nach Bildinhalten"),
        "huggingface.co/Xenova/clip-vit-base-patch32, "
        "huggingface.co/sentence-transformers/clip-ViT-B-32-multilingual-v1",
        "MIT, Apache 2.0",
        (Asset("clip_vision.onnx", f"{_CLIP}/onnx/vision_model.onnx", 351685709,
               "fd6e1402a588279d1723c7534d4bcba5bc0b14b47dfab0e46f8c47b8270d7d40"),
         _text_model,
         Asset("clip_tokenizer.json", f"{_TEXT}/tokenizer.json", 1961847),
         Asset("clip_dense.safetensors", f"{_TEXT}/2_Dense/model.safetensors", 1572984,
               "d12568dc7300970a4d3dbb49068ad16cd89b99840b74b026f8e48071e9414f74")),
    ),
    "tags": Bundle(
        "tags", tr("Schlagwörter vorschlagen"), "huggingface.co/anakhiu/ram-plus-onnx-int8 (RAM++, INT8)",
        "Apache 2.0",
        (Asset("tags.onnx", f"{_TAGS}/ram_plus_int8.onnx", 872789856,
               "44836da6724dcbdd7446632599c190426af96bd47d4457d47d876b019e10f8bd"),
         Asset("tags_names.txt", f"{_TAGS}/ram_tag_list.txt", 41904, "5d96d2f7225527480ad773aaac76b6e5c08a18adf6eae9ca7d2ab923d5e7bd8b"),
         Asset("tags_limits.txt", f"{_TAGS}/ram_tag_list_threshold.txt", 22016, "b6f81d0de1bc7f9c251af512c413eae976c77dbfbadf700d4e3d90510f4c6447")),
    ),
    "upscale": Bundle(
        "upscale", tr("Vergrößern mit KI"), "huggingface.co/julienkay/Real-ESRGAN-onnx (Real-ESRGAN x4plus)",
        "BSD-3-Clause",
        (Asset("upscale_x4.onnx", f"{_UPSCALE}/onnx/RealESRGAN_x4plus.onnx", 33732421,
               "249541812cd304f157c230e5019e2710c3ae91204e7f5bb292cd792b4a44cd0d"),),
    ),
    "eyes": Bundle(
        "eyes", tr("Geschlossene Augen erkennen"), "huggingface.co/public-data/insightface (2d106det aus buffalo_l)",
        tr("InsightFace, nur nicht-kommerzielle Nutzung"),
        (Asset("face_landmarks.onnx", f"{_LANDMARKS}/models/buffalo_l/2d106det.onnx", 5030888,
               "f001b856447c413801ef5c42091ed0cd516fcd21f2d6b79635b1e733a7109dbf"),),
    ),
    "geo": Bundle(
        "geo", tr("Ortsnamen zu GPS-Koordinaten"), "download.geonames.org", "GeoNames, CC BY 4.0",
        (Asset("cities500.zip", f"{_GEO}/cities500.zip", 13_000_000),
         Asset("admin1CodesASCII.txt", f"{_GEO}/admin1CodesASCII.txt", 150_000)),
    ),
}


def available(directory: Path, key: str) -> bool:
    return all((directory / f.name).is_file() for f in BUNDLES[key].files)


def download(directory: Path, key: str, progress: Callable[[int], None],
             cancelled: Callable[[], bool] = lambda: False) -> bool:
    """Paket laden und prüfen. ``progress`` bekommt die Summe geladener Bytes.

    Gibt False zurück, wenn abgebrochen wurde. Eine Datei erscheint erst unter
    ihrem endgültigen Namen, wenn sie vollständig und geprüft ist.
    """
    directory.mkdir(parents=True, exist_ok=True)
    done = 0
    for asset in BUNDLES[key].files:
        target = directory / asset.name
        if target.is_file():
            done += target.stat().st_size
            progress(done)
            continue
        partial = target.with_name(target.name + ".part")
        digest = hashlib.sha256()
        request = urllib.request.Request(asset.url, headers={"User-Agent": f"DIP-Workbench/{version('dip-workbench')}"})
        try:
            with urllib.request.urlopen(request, timeout=60) as response, open(partial, "wb") as out:
                expected = int(response.headers.get("Content-Length") or 0)
                received = 0
                while chunk := response.read(1 << 18):
                    if cancelled():
                        return False
                    out.write(chunk)
                    digest.update(chunk)
                    received += len(chunk)
                    progress(done + received)
            if expected and received != expected:
                raise OSError(tr("{name}: Download unvollständig", name=asset.name))
            if asset.sha256 and digest.hexdigest() != asset.sha256:
                raise OSError(tr("{name}: Prüfsumme stimmt nicht", name=asset.name))
            partial.replace(target)
            done += received
        finally:
            partial.unlink(missing_ok=True)
    return True
