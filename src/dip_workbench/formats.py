"""Alle unterstützten Dateiformate in Pillow-Bilder laden (ohne Qt-Abhängigkeit)."""

from __future__ import annotations

import io
import threading
from pathlib import Path

import av
import pillow_heif
import pypdfium2 as pdfium
import rawpy
from PIL import Image, ImageCms, ImageOps

pillow_heif.register_heif_opener()
# Große Scans zulassen; Pillow bricht erst beim Doppelten dieses Werts ab.
Image.MAX_IMAGE_PIXELS = 400_000_000

IMAGE_EXT = {
    ".jpg", ".jpeg", ".jpe", ".png", ".heic", ".heif", ".hif", ".avif",
    ".webp", ".gif", ".bmp", ".ico", ".tga", ".ppm", ".pgm", ".jp2",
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
         camera_image: bool = False) -> Image.Image:
    """Datei als aufrecht gedrehtes sRGB-Bild (RGB oder RGBA) laden.

    Mit ``max_size`` wird auf diese Kantenlänge verkleinert und, wo möglich,
    eine schnellere Vorschau benutzt (z. B. das JPEG in RAW-Dateien).
    ``camera_image`` nimmt bei RAW immer dieses Kamerabild, statt zu entwickeln.
    """
    file_kind = kind(path)
    if file_kind == "raw":
        im = (raw_preview(path) if camera_image else None) or _load_raw(path, max_size)
    elif file_kind == "video":
        im = _load_video_frame(path)
    elif Path(path).suffix.lower() == ".pdf":
        im = _load_pdf(path, max_size, page)
    else:
        im = _load_pillow(path, max_size, page)
    if max_size:
        im.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
    return im


def _load_pillow(path, max_size, page) -> Image.Image:
    with Image.open(path) as im:
        if page:
            im.seek(page)
        if max_size and im.format == "JPEG":
            im.draft("RGB", (max_size, max_size))
        im.load()
        return to_srgb(ImageOps.exif_transpose(im))


def to_srgb(im: Image.Image) -> Image.Image:
    """Farbprofil anwenden und nach RGB bzw. RGBA wandeln."""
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
    if icc and im.mode in ("RGB", "RGBA", "CMYK", "L", "LAB"):
        alpha = im.getchannel("A") if im.mode == "RGBA" else None
        source = im.convert("RGB") if alpha else im
        try:
            profile = ImageCms.ImageCmsProfile(io.BytesIO(icc))
            im = ImageCms.profileToProfile(source, profile, _SRGB, outputMode="RGB")
            if alpha:
                im.putalpha(alpha)
        except (ImageCms.PyCMSError, OSError, ValueError):
            pass  # Defektes oder unpassendes Profil: Farben unverändert zeigen.
    if im.mode not in ("RGB", "RGBA"):
        im = im.convert("RGB")
    im.info.pop("icc_profile", None)
    return im


def raw_preview(path: str | Path) -> Image.Image | None:
    """Eingebettete Vorschau einer RAW-Datei, aufrecht gedreht."""
    with rawpy.imread(str(path)) as raw:
        return _embedded_preview(raw)


def _embedded_preview(raw, max_size: int | None = None) -> Image.Image | None:
    try:
        thumb = raw.extract_thumb()
    except (rawpy.LibRawNoThumbnailError, rawpy.LibRawUnsupportedThumbnailError):
        return None
    if thumb.format != rawpy.ThumbFormat.JPEG:
        im = Image.fromarray(thumb.data)
        return _apply_flip(im.convert("RGB"), raw.sizes.flip)
    im = Image.open(io.BytesIO(thumb.data))
    if max_size:
        # Für eine lange Kante von mindestens max_size die JPEG-Stufe vor dem Dekodieren wählen.
        ratio = max_size / max(im.size)
        im.draft("RGB", (max(1, round(im.width * ratio)), max(1, round(im.height * ratio))))
    # Manche Kameras schreiben die Drehung ins JPEG, andere nur in die RAW-Datei.
    if im.getexif().get(0x0112, 1) != 1:
        return to_srgb(ImageOps.exif_transpose(im))
    return _apply_flip(to_srgb(im), raw.sizes.flip)


def _apply_flip(im: Image.Image, flip: int) -> Image.Image:
    turn = {
        3: Image.Transpose.ROTATE_180,
        5: Image.Transpose.ROTATE_90,
        6: Image.Transpose.ROTATE_270,
    }.get(flip)
    return im.transpose(turn) if turn is not None else im


def _load_raw(path, max_size) -> Image.Image:
    with rawpy.imread(str(path)) as raw:
        if max_size:
            preview = _embedded_preview(raw, max_size)
            if preview and max(preview.size) >= max_size:
                return preview
        # Ohne Größenlimit (Betrachter, Stapel) wird aus den Rohdaten entwickelt.
        rgb = raw.postprocess(use_camera_wb=True, half_size=bool(max_size))
    return Image.fromarray(rgb)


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
