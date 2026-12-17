"""Alle unterstützten Dateiformate in Pillow-Bilder laden (ohne Qt-Abhängigkeit)."""

from __future__ import annotations

import io
import threading
from pathlib import Path

import av
import pillow_heif
import pillow_jxl  # noqa: F401  meldet JPEG XL bei Pillow an
import pypdfium2 as pdfium
import rawpy
from PIL import Image, ImageCms, ImageOps

pillow_heif.register_heif_opener()
# Große Scans zulassen; Pillow bricht erst beim Doppelten dieses Werts ab.
Image.MAX_IMAGE_PIXELS = 400_000_000

IMAGE_EXT = {
    ".jpg", ".jpeg", ".jpe", ".png", ".heic", ".heif", ".hif", ".avif",
    ".webp", ".gif", ".bmp", ".ico", ".tga", ".ppm", ".pgm", ".jp2", ".jxl",
}
DOC_EXT = {".tif", ".tiff", ".psd", ".pdf"}
RAW_EXT = {
    ".raf", ".cr2", ".cr3", ".crw", ".nef", ".nrw", ".arw", ".srf", ".sr2",
    ".dng", ".orf", ".rw2", ".pef", ".srw", ".3fr", ".fff", ".iiq", ".mrw",
    ".x3f", ".erf", ".kdc", ".dcr", ".mos", ".rwl",
}
VIDEO_EXT = {
    ".mp4", ".mov", ".m4v", ".avi", ".mkv", ".webm", ".mts", ".m2ts",
    ".mpg", ".mpeg", ".wmv", ".3gp",
}

PDF_DPI = 200
# PDFium ist nicht threadsicher.
_pdf_lock = threading.Lock()
_SRGB = ImageCms.createProfile("sRGB")
_wide: ImageCms.ImageCmsProfile | None = None  # Farbraum des Bildschirms für load(wide=True), meist Display P3


def set_wide_profile(icc: bytes) -> None:
    """Farbraum festlegen, in dem load(wide=True) liefert. Ohne ihn bleibt alles sRGB."""
    global _wide
    _wide = ImageCms.ImageCmsProfile(io.BytesIO(icc))


# Drehung aus dem Katalog: Bits 0 und 1 Vierteldrehungen im Uhrzeigersinn, Bit 2 vorher gespiegelt.
# Sie gilt zusätzlich zur Ausrichtung in der Datei, die Datei selbst bleibt unverändert.
MIRRORED = 4


def turn_after(turn: int, step: str) -> int:
    """Neue Drehung, wenn das gezeigte Bild nach rechts (``right``), links (``left``) gedreht oder gespiegelt wird."""
    quarters, mirrored = turn & 3, turn & MIRRORED
    if step == "right":
        return mirrored | (quarters + 1) % 4
    if step == "left":
        return mirrored | (quarters + 3) % 4
    # Spiegeln nach dem Drehen entspricht der Gegendrehung nach dem Spiegeln
    return (mirrored ^ MIRRORED) | (-quarters) % 4


def turn_image(im: Image.Image, turn: int) -> Image.Image:
    if turn & MIRRORED:
        im = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    step = {1: Image.Transpose.ROTATE_270, 2: Image.Transpose.ROTATE_180, 3: Image.Transpose.ROTATE_90}.get(turn & 3)
    return im.transpose(step) if step is not None else im


def turn_size(size: tuple[int, int], turn: int) -> tuple[int, int]:
    return (size[1], size[0]) if turn & 1 else size


def turn_box(box: tuple[float, float, float, float], turn: int) -> tuple[float, float, float, float]:
    """Rahmen (x, y, Breite, Höhe als Anteile) im ungedrehten Bild an dieselbe Stelle im gedrehten legen."""
    x, y, w, h = box
    if turn & MIRRORED:
        x = 1 - x - w
    for _ in range(turn & 3):
        x, y, w, h = 1 - y - h, x, h, w
    return x, y, w, h


def kind(path: str | Path) -> str | None:
    """'image', 'doc', 'raw', 'video' oder None bei unbekannter Endung."""
    ext = Path(path).suffix.lower()
    if ext in IMAGE_EXT:
        return "image"
    if ext in DOC_EXT:
        return "doc"
    if ext in RAW_EXT:
        return "raw"
    if ext in VIDEO_EXT:
        return "video"
    return None


def page_count(path: str | Path) -> int:
    """Seitenzahl von PDF und TIFF; alle anderen Formate haben eine Seite."""
    ext = Path(path).suffix.lower()
    if ext == ".pdf":
        with _pdf_lock, pdfium.PdfDocument(str(path)) as doc:
            return len(doc)
    if ext in (".tif", ".tiff"):
        with Image.open(path) as im:
            return getattr(im, "n_frames", 1)
    return 1


def pixel_size(path: str | Path) -> tuple[int, int] | None:
    """Breite und Höhe in Pixeln (aufrecht), ohne das Bild zu dekodieren."""
    file_kind = kind(path)
    if file_kind == "raw":
        with rawpy.imread(str(path)) as raw:
            width, height = raw.sizes.width, raw.sizes.height
            return (height, width) if raw.sizes.flip in (5, 6) else (width, height)
    if file_kind == "video" or Path(path).suffix.lower() == ".pdf":
        return None
    with Image.open(path) as im:
        turned = im.getexif().get(0x0112, 1) in (5, 6, 7, 8)
        return im.size[::-1] if turned else im.size


def page_sizes(path: str | Path) -> list[tuple[int, int]]:
    """Aufrechte Größe jeder Seite. Bei Videos die des Standbilds, bei PDF in Punkten (1/72 Zoll)."""
    ext = Path(path).suffix.lower()
    if ext == ".pdf":
        with _pdf_lock, pdfium.PdfDocument(str(path)) as doc:
            return [tuple(max(1, round(side)) for side in page.get_size()) for page in doc]
    if kind(path) == "video":
        return [_load_video_frame(path).size]
    if ext in (".tif", ".tiff"):
        sizes = []
        with Image.open(path) as im:
            for page in range(getattr(im, "n_frames", 1)):
                im.seek(page)
                sizes.append(im.size[::-1] if im.getexif().get(0x0112, 1) in (5, 6, 7, 8) else im.size)
        return sizes
    return [pixel_size(path)]


def load(path: str | Path, max_size: int | None = None, page: int = 0,
         camera_image: bool = False, wide: bool = False) -> Image.Image:
    """Datei als aufrecht gedrehtes sRGB-Bild (RGB oder RGBA) laden.

    ``wide`` liefert für den Bildschirm im Farbraum aus ``set_wide_profile``, damit Farben jenseits von sRGB
    erhalten bleiben. Für Export, Druck und Miniaturen bleibt es bei sRGB.

    Mit ``max_size`` wird auf diese Kantenlänge verkleinert und, wo möglich,
    eine schnellere Vorschau benutzt (z. B. das JPEG in RAW-Dateien).
    ``camera_image`` nimmt bei RAW immer dieses Kamerabild, statt zu entwickeln.
    """
    file_kind = kind(path)
    target = _wide if wide else None
    if file_kind == "raw":
        im = (raw_preview(path, target) if camera_image else None) or _load_raw(path, max_size, target)
    elif file_kind == "video":
        im = to_srgb(_load_video_frame(path), target)
    elif Path(path).suffix.lower() == ".pdf":
        im = to_srgb(_load_pdf(path, max_size, page), target)
    else:
        im = _load_pillow(path, max_size, page, target)
    if max_size:
        im.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
    return im


def _load_pillow(path, max_size, page, target=None) -> Image.Image:
    with Image.open(path) as im:
        if page:
            im.seek(page)
        if max_size and im.format == "JPEG":
            im.draft("RGB", (max_size, max_size))
        im.load()
        return to_srgb(ImageOps.exif_transpose(im), target)


def to_srgb(im: Image.Image, target: ImageCms.ImageCmsProfile | None = None) -> Image.Image:
    """Farbprofil anwenden und nach RGB bzw. RGBA wandeln, mit ``target`` in dessen Farbraum statt sRGB.

    Bilder ohne Profil gelten als sRGB.
    """
    icc = im.info.get("icc_profile")
    if im.mode in ("I;16", "I;16B", "I;16L", "I"):
        im = im.convert("I").point(lambda v: v * (1 / 257)).convert("L")
    elif im.mode == "F":
        low, high = im.getextrema()
        scale = 255 / ((high - low) or 1)
        im = im.point(lambda v: v * scale - low * scale).convert("L")

    has_alpha = im.mode in ("RGBA", "LA", "PA", "La", "RGBa") or "transparency" in im.info
    if im.mode in ("P", "PA", "LA", "La", "RGBa", "1") or (has_alpha and im.mode != "RGBA"):
        im = im.convert("RGBA" if has_alpha else "RGB")
    if (icc or target) and im.mode in ("RGB", "RGBA", "CMYK", "L", "LAB"):
        alpha = im.getchannel("A") if im.mode == "RGBA" else None
        source = im.convert("RGB") if alpha or (not icc and im.mode != "RGB") else im
        try:
            profile = ImageCms.ImageCmsProfile(io.BytesIO(icc)) if icc else _SRGB
            im = ImageCms.profileToProfile(source, profile, target or _SRGB, outputMode="RGB")
            if alpha:
                im.putalpha(alpha)
        except (ImageCms.PyCMSError, OSError, ValueError):
            pass  # Defektes oder unpassendes Profil: Farben unverändert zeigen.
    if im.mode not in ("RGB", "RGBA"):
        im = im.convert("RGB")
    im.info.pop("icc_profile", None)
    return im


def raw_preview(path: str | Path, target=None) -> Image.Image | None:
    """Eingebettete Vorschau einer RAW-Datei, aufrecht gedreht."""
    with rawpy.imread(str(path)) as raw:
        return _embedded_preview(raw, target=target)


def _embedded_preview(raw, max_size: int | None = None, target=None) -> Image.Image | None:
    try:
        thumb = raw.extract_thumb()
    except (rawpy.LibRawNoThumbnailError, rawpy.LibRawUnsupportedThumbnailError):
        return None
    if thumb.format != rawpy.ThumbFormat.JPEG:
        im = Image.fromarray(thumb.data)
        return _apply_flip(to_srgb(im.convert("RGB"), target), raw.sizes.flip)
    im = Image.open(io.BytesIO(thumb.data))
    if max_size:
        # Für eine lange Kante von mindestens max_size die JPEG-Stufe vor dem Dekodieren wählen.
        ratio = max_size / max(im.size)
        im.draft("RGB", (max(1, round(im.width * ratio)), max(1, round(im.height * ratio))))
    # Manche Kameras schreiben die Drehung ins JPEG, andere nur in die RAW-Datei.
    if im.getexif().get(0x0112, 1) != 1:
        return to_srgb(ImageOps.exif_transpose(im), target)
    return _apply_flip(to_srgb(im, target), raw.sizes.flip)


def _apply_flip(im: Image.Image, flip: int) -> Image.Image:
    turn = {
        3: Image.Transpose.ROTATE_180,
        5: Image.Transpose.ROTATE_90,
        6: Image.Transpose.ROTATE_270,
    }.get(flip)
    return im.transpose(turn) if turn is not None else im


def _load_raw(path, max_size, target=None) -> Image.Image:
    with rawpy.imread(str(path)) as raw:
        if max_size:
            preview = _embedded_preview(raw, max_size, target)
            if preview and max(preview.size) >= max_size:
                return preview
        # Ohne Größenlimit (Betrachter, Stapel) wird aus den Rohdaten entwickelt. Für den Bildschirm gleich in P3,
        # sonst gingen kräftige Farben schon hier verloren.
        wide = target is not None and ImageCms.getProfileDescription(target).strip() == "Display P3"
        rgb = raw.postprocess(use_camera_wb=True, half_size=bool(max_size),
                              output_color=rawpy.ColorSpace.P3D65 if wide else rawpy.ColorSpace.sRGB)
    im = Image.fromarray(rgb)
    return im if wide or target is None else to_srgb(im, target)


def _load_pdf(path, max_size, page) -> Image.Image:
    with _pdf_lock, pdfium.PdfDocument(str(path)) as doc:
        pdf_page = doc[page]
        scale = PDF_DPI / 72
        if max_size:
            scale = max_size / max(pdf_page.get_size())
        return pdf_page.render(scale=scale).to_pil().convert("RGB")


def video_samples(path: str | Path, count: int = 5) -> list[Image.Image]:
    """Einige über die Länge verteilte Bilder eines Videos, verkleinert."""
    images = []
    with av.open(str(path)) as container:
        stream = container.streams.video[0]
        for n in range(count):
            if container.duration:
                container.seek(container.duration * (2 * n + 1) // (2 * count))
            elif n:
                break
            try:
                frame = next(container.decode(stream))
            except (StopIteration, av.error.EOFError):
                continue
            im = _upright(frame)
            im.thumbnail((1440, 1440))
            images.append(im)
    return images or [_load_video_frame(path)]


def _upright(frame) -> Image.Image:
    im = frame.to_image()
    # PyAV meldet die Drehung in Grad gegen den Uhrzeigersinn.
    rotation = getattr(frame, "rotation", 0) or 0
    return im.rotate(rotation, expand=True) if rotation else im


def _load_video_frame(path) -> Image.Image:
    with av.open(str(path)) as container:
        stream = container.streams.video[0]
        # Ein Stück hinein springen, weil der Anfang oft schwarz ist.
        if container.duration and container.duration > 2 * av.time_base:
            container.seek(container.duration // 10)
        try:
            frame = next(container.decode(stream))
        except (StopIteration, av.error.EOFError):
            container.seek(0)
            frame = next(container.decode(stream))
        return _upright(frame)
