"""Stapelweise konvertieren, skalieren, mit Wasserzeichen versehen und umbenennen."""

from __future__ import annotations

import io
import math
import os
import re
import shutil
import unicodedata
import uuid
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, PngImagePlugin, TiffImagePlugin

from . import formats, i18n, metadata, ml, sidecars
from .i18n import tr

# Anzeigename -> (Pillow-Format, Endung)
FORMATS = {
    "JPEG": ("JPEG", ".jpg"), "PNG": ("PNG", ".png"), "WebP": ("WEBP", ".webp"),
    "AVIF": ("AVIF", ".avif"), "HEIC": ("HEIF", ".heic"), "TIFF": ("TIFF", ".tif"), "PDF": ("PDF", ".pdf"),
}
_EXIF_TEXTS = {"description": 0x010E, "creator": 0x013B, "copyright": 0x8298}  # Bildtexte, die EXIF auch kennt
_XMP_TAG = 700  # XMP in TIFF
_GPS_IFD = 0x8825
ORIGINAL = "original"  # statt eines Formats: Dateien unverändert kopieren
LOSSLESS = ("PNG", "TIFF")  # ohne Qualitätsstufe
_LOWEST = 40  # darunter wird ein Foto lieber kleiner als noch schlechter
POSITIONS = {
    "Unten rechts": (1, 1), "Unten links": (0, 1), "Oben rechts": (1, 0),
    "Oben links": (0, 0), "Mitte": (0.5, 0.5),
}
# Nachschärfen nach dem Verkleinern: Radius, Stärke in Prozent, Schwelle. Für Bildschirme, ähnlich der
# Ausgabeschärfung „Bildschirm“ in Lightroom. Verkleinern macht Kanten weich, Schärfen davor ginge verloren.
SHARPEN = {"light": (0.6, 40, 2), "normal": (0.8, 70, 2), "strong": (1.0, 110, 2)}
_FONTS = ("Arial.ttf", "arial.ttf", "DejaVuSans.ttf", "LiberationSans-Regular.ttf", "Helvetica.ttc")
_FORBIDDEN = re.compile(r'[<>:"/\\|?*\x00-\x1f]')


@dataclass(frozen=True)
class Template:
    """Fertige Einstellungen für ein Ziel: JPEG in sRGB ohne EXIF und Aufnahmeort, nachgeschärft."""
    name: str
    box: tuple[int, int]
    ratio: tuple[float, float] | None  # kleinstes und größtes Verhältnis von Breite zu Höhe
    max_bytes: int | None = None
    quality: int = 85
    sharpen: str = "normal"


# Stand 15.12.2026. Instagram: help.instagram.com/1631821640426723 (1080 Pixel breit, 1,91:1 bis 3:4).
# Facebook: Titelbild laut facebook.com/help/125379114252045. Für Beiträge nennt Facebook keine Maße mehr, 4:5 mit
# 1080 × 1350 empfehlen die gängigen Übersichten. 2048 Pixel nannte Facebook früher selbst als größte Breite, heute
# ist dafür keine Quelle mehr zu finden.
# Qualität 85 und leichtes Schärfen nach dem Verkleinern raten die gängigen Anleitungen für Lightroom (80 bis 90,
# Schärfen für Bildschirm). Instagram komprimiert ohnehin neu und nennt selbst keine Werte. Mehr Qualität macht die
# Datei nur größer.
TEMPLATES = (
    Template("Instagram: möglichst ganzes Foto", (1080, 1440), (3 / 4, 1.91)),
    Template("Instagram: Hochformat 3:4", (1080, 1440), (3 / 4, 3 / 4)),
    Template("Instagram: Hochformat 4:5", (1080, 1350), (4 / 5, 4 / 5)),
    Template("Instagram: Quadrat", (1080, 1080), (1, 1)),
    Template("Instagram: Story 9:16", (1080, 1920), (9 / 16, 9 / 16)),
    Template("Facebook: ganzes Foto", (2048, 2048), None),
    Template("Facebook: Hochformat 4:5", (1080, 1350), (4 / 5, 4 / 5)),
    Template("Facebook: Quadrat", (1080, 1080), (1, 1)),
    Template("Facebook: Story 9:16", (1080, 1920), (9 / 16, 9 / 16)),
    Template("Facebook: Titelbild einer Seite", (851, 315), (851 / 315, 851 / 315), 100_000),
)


@dataclass
class Options:
    output_dir: Path
    format: str = "JPEG"
    quality: int = 90
    # Höchstens eine Größenangabe; vergrößert wird nie
    max_edge: int | None = None  # lange Kante in Pixeln
    max_box: tuple[int, int] | None = None  # Breite und Höhe, in die das Bild passen muss
    percent: int | None = None
    megapixels: float | None = None
    max_bytes: int | None = None  # größte Datei, nicht bei PNG und TIFF
    crop: tuple[float, float, float, float] | None = None  # x, y, Breite, Höhe als Anteile des Bilds
    # Verhältnis in diesem Bereich, ohne passenden `crop` aus der Mitte geschnitten
    ratio: tuple[float, float] | None = None
    pattern: str = "{name}"
    start: int = 1
    keep_metadata: bool = True
    keep_gps: bool = True
    all_pages: bool = False
    camera_image: bool = False  # RAW: eingebettetes Kamerabild statt Entwicklung
    sharpen: str = ""  # Schlüssel aus SHARPEN, leer für nicht schärfen
    upscale: int = 1  # mit KI vergrößern (2 oder 4), vor dem Anpassen der Größe
    upscale_model: Path | None = None
    watermark: str = ""
    watermark_position: str = "Unten rechts"
    watermark_opacity: int = 50  # Prozent
    watermark_size: int = 4  # Prozent der kurzen Bildkante
    # Bildtexte und Schlagwörter aus dem Katalog je Datei, für die Metadaten der neuen Datei
    notes: Callable[[str], tuple[dict[str, str], list[str]]] | None = None
    # Von Hand gesetzter Ort aus dem Katalog je Datei, für Dateien ohne GPS
    location: Callable[[str], tuple[float, float] | None] | None = None
    # Drehung aus dem Katalog je Datei (formats.turn_after). Beim unveränderten Kopieren bleibt die Datei, wie sie ist.
    turn: Callable[[str], int] | None = None


@dataclass
class Source:
    """Was ein Namensmuster über eine Datei wissen muss."""
    path: str
    taken: datetime
    has_time: bool = True
    camera: str = ""
    dated: bool = True  # Datum aus der Datei oder dem Namen; sonst gilt das Änderungsdatum


@dataclass
class Numbers:
    number: int = 1  # {n}
    of_day: int = 1  # {tagnr}
    untimed: int = 1  # ersetzt {zeit}, wenn die Uhrzeit unbekannt ist


class Counter:
    """Zählt fortlaufend, je Tag und je Tag unter den Dateien ohne Uhrzeit."""

    def __init__(self, start: int = 1):
        self._next = start
        self._days: dict[tuple, int] = {}

    def count(self, source: Source) -> Numbers:
        day = source.taken.date()
        result = Numbers(self._next)
        self._next += 1
        result.of_day = self._days[day, "alle"] = self._days.get((day, "alle"), 0) + 1
        if not source.has_time:
            result.untimed = self._days[day, "ohne"] = self._days.get((day, "ohne"), 0) + 1
        return result


def read_source(path: str, meta: metadata.Metadata | None = None) -> Source:
    meta = meta or metadata.read(path)
    return Source(path, *metadata.capture(path, meta), meta.fields.get("Kamera", ""),
                  bool(meta.taken or metadata.date_from_name(path)))


# Platzhalter auf Englisch. Beide Sprachen gelten immer, gespeicherte Vorlagen gehen nach einem Wechsel weiter.
_ENGLISH = {"datum": "date", "datum:kurz": "date:short", "zeit": "time", "zeit:kurz": "time:short", "jahr": "year",
            "monat": "month", "tag": "day", "tagnr": "daynr", "kamera": "camera"}


def localize(pattern: str) -> str:
    """Platzhalter in der Sprache der Oberfläche schreiben."""
    names = _ENGLISH if i18n.language == "en" else {v: k for k, v in _ENGLISH.items()}

    def replace(match: re.Match) -> str:
        key, _, form = match[1].partition(":")
        return f"{{{names.get(match[1]) or names.get(key, key) + (':' + form if form else '')}}}"
    return re.sub(r"\{([^{}]*)\}", replace, pattern)


def expand_pattern(pattern: str, source: Source, numbers: Numbers) -> str:
    """Platzhalter ersetzen: {name}, {datum}, {zeit}, {n:3}, {tagnr:3}, {kamera} usw."""
    taken = source.taken
    untimed = f"{numbers.untimed:03d}"
    values = {
        "name": Path(source.path).stem, "kamera": source.camera or tr("Unbekannt"),
        "datum": taken.strftime("%Y-%m-%d"), "datum:kurz": taken.strftime("%Y%m%d"),
        "zeit": taken.strftime("%H-%M-%S") if source.has_time else untimed,
        "zeit:kurz": taken.strftime("%H%M%S") if source.has_time else untimed,
        "jahr": taken.strftime("%Y"), "monat": taken.strftime("%m"), "tag": taken.strftime("%d")}
    counters = {"n": numbers.number, "tagnr": numbers.of_day}
    german = {v: k for k, v in _ENGLISH.items()}

    def replace(match: re.Match) -> str:
        word = german.get(match[1], match[1])
        key, _, form = word.partition(":")
        key = german.get(key, key)
        if key in counters and (not form or form.isdecimal() and len(form) == 1):
            return str(counters[key]).zfill(int(form or 1))
        if word not in values:
            raise ValueError(tr("Unbekannter Platzhalter: {placeholder}", placeholder=match[0]))
        return values[word]

    name = re.sub(r"\{([^{}]*)\}", replace, pattern)
    name = _FORBIDDEN.sub("_", name).strip(" .")
    if not name:
        raise ValueError(tr("Das Namensmuster ergibt einen leeren Dateinamen"))
    return name


def unique_path(path: Path) -> Path:
    """Pfad, der noch nicht existiert; hängt bei Bedarf „ (2)“ usw. an."""
    candidate, number = path, 2
    while os.path.lexists(candidate):
        candidate = path.with_name(f"{path.stem} ({number}){path.suffix}")
        number += 1
    return candidate


def convert(paths: list[str], options: Options,
            progress: Callable[[int, int, str], None] = lambda *a: None,
            cancelled: Callable[[], bool] = lambda: False) -> tuple[list[Path], list[tuple[str, str]]]:
    """Dateien in den Zielordner exportieren, siehe `export`."""
    return export([("", paths)], options, progress, cancelled)


def export(groups: list[tuple[str, list[str]]], options: Options,
           progress: Callable[[int, int, str], None] = lambda *a: None,
           cancelled: Callable[[], bool] = lambda: False) -> tuple[list[Path], list[tuple[str, str]]]:
    """Gruppen [(Unterordner, Dateien), …] exportieren, jede zählt für sich.

    Originale und vorhandene Dateien bleiben unangetastet. Videos werden immer unverändert kopiert.
    Liefert (geschriebene Dateien, [(Quelldatei, Fehler), …]).
    """
    written, errors = [], []
    total, index = sum(len(paths) for _, paths in groups), 0
    for folder, (_, paths) in zip(folder_names([name for name, _ in groups]), groups):
        target, counter = options.output_dir / folder, Counter(options.start)
        for path in paths:
            if cancelled():
                return written, errors
            index += 1
            progress(index, total, path)
            try:
                source = read_source(path)
                name = expand_pattern(options.pattern, source, counter.count(source))
                target.mkdir(parents=True, exist_ok=True)
                if options.format == ORIGINAL or formats.kind(path) == "video":
                    written.append(_store(target, name + Path(path).suffix, lambda part: shutil.copy2(path, part)))
                    continue
                pages = formats.page_count(path) if options.all_pages else 1
                for page in range(pages):
                    suffix = f"_S{page + 1:03d}" if pages > 1 else ""
                    data, _ = render(load(path, options, page), path, options, cancelled=cancelled)
                    written.append(_store(target, name + suffix + FORMATS[options.format][1],
                                          lambda part: part.write_bytes(data)))
            except InterruptedError:  # beim Vergrößern abgebrochen
                return written, errors
            except Exception as error:
                errors.append((path, str(error) or type(error).__name__))
    return written, errors


def folder_names(names: list[str]) -> list[str]:
    """Albumnamen als Ordnernamen. Gleich geschriebene bekommen „ (2)“ usw., ein leerer Name bleibt leer."""
    result, used = [], set()
    for name in names:
        base = (_FORBIDDEN.sub("_", name).strip(" .") or "_") if name else ""
        folder, number = base, 2
        while folder and _key(folder) in used:
            folder = f"{base} ({number})"
            number += 1
        used.add(_key(folder))
        result.append(folder)
    return result


def _store(folder: Path, name: str, write: Callable[[Path], object]) -> Path:
    """Erst unter einem Zwischennamen schreiben, damit nie eine halbe Datei liegen bleibt."""
    temporary = folder / f".{uuid.uuid4().hex}.part"
    try:
        write(temporary)
        target = unique_path(folder / name)
        temporary.rename(target)
    finally:
        temporary.unlink(missing_ok=True)
    return target


def load(path: str, options: Options, page: int = 0) -> Image.Image:
    im = formats.load(path, page=page, camera_image=options.camera_image)
    return formats.turn_image(im, options.turn(path)) if options.turn else im


def target_size(size: tuple[int, int], options: Options) -> tuple[int, int]:
    """Größe nach dem Verkleinern. Das Seitenverhältnis bleibt, vergrößert wird nie."""
    width, height = size
    factor = 1.0
    if options.max_edge:
        factor = options.max_edge / max(size)
    elif options.max_box:
        factor = min(options.max_box[0] / width, options.max_box[1] / height)
    elif options.percent:
        factor = options.percent / 100
    elif options.megapixels:
        factor = math.sqrt(options.megapixels * 1_000_000 / (width * height))
    if factor >= 1:
        return size
    size = max(1, round(width * factor)), max(1, round(height * factor))
    if options.max_box:
        # Der Zuschnitt rundet auf ganze Pixel, das Ergebnis soll trotzdem genau 1080 × 1350 sein
        return tuple(limit if abs(side - limit) <= 2 else side for side, limit in zip(size, options.max_box))
    return size


def fit_ratio(size: tuple[int, int], ratio: tuple[float, float]) -> float | None:
    """Verhältnis, auf das zugeschnitten werden muss, oder None, wenn das Bild schon passt."""
    own = size[0] / size[1]
    wanted = min(max(own, ratio[0]), ratio[1])
    return None if abs(own / wanted - 1) < 0.002 else wanted


def centered(size: tuple[int, int], ratio: float) -> tuple[float, float, float, float]:
    """Größter Ausschnitt in diesem Verhältnis aus der Mitte, als Anteile."""
    part = ratio * size[1] / size[0]
    width, height = (1, 1 / part) if part >= 1 else (part, 1)
    return (1 - width) / 2, (1 - height) / 2, width, height


def crop_box(size: tuple[int, int], crop: tuple[float, float, float, float]) -> tuple[int, int, int, int]:
    """Ausschnitt aus Anteilen in Pixel umrechnen, mindestens ein Pixel groß und immer im Bild."""
    (width, height), (x, y, w, h) = size, crop
    w, h = (min(side, max(1, round(part * side))) for part, side in ((w, width), (h, height)))
    left, top = (min(side - length, max(0, round(start * side)))
                 for start, length, side in ((x, w, width), (y, h, height)))
    return left, top, left + w, top + h


def sharpen(im: Image.Image, radius: float, percent: int, threshold: int) -> Image.Image:
    """Unscharf maskieren. Die Transparenz bleibt, wie sie ist."""
    unsharp = ImageFilter.UnsharpMask(radius, percent, threshold)
    if im.mode == "RGBA":
        sharp = im.convert("RGB").filter(unsharp)
        sharp.putalpha(im.getchannel("A"))
        return sharp
    return im.filter(unsharp) if im.mode in ("RGB", "L") else im


def render(im: Image.Image, path: str, options: Options, preview: bool = False,
           cancelled: Callable[[], bool] = lambda: False) -> tuple[bytes, tuple[int, int]]:
    """Zuschneiden, verkleinern, beschriften und umwandeln. Liefert die fertige Datei und die Bildgröße.

    `preview` schätzt nur: Statt mit KI zu vergrößern, wird gewöhnlich vergrößert, das geht viel schneller.
    """
    # Das übergebene Bild bleibt unberührt, die Vorschau im Fenster benutzt es mehrfach.
    crop = options.crop
    if options.ratio:
        left, top, right, bottom = crop_box(im.size, crop or (0, 0, 1, 1))
        ratio = fit_ratio((right - left, bottom - top), options.ratio)
        # Der Ausschnitt gilt für die erste Seite, andere Seiten können eine andere Form haben. Rundung zählt nicht
        if ratio and (not crop or abs((right - left) - ratio * (bottom - top)) > 2):
            ratio = fit_ratio(im.size, options.ratio)
            crop = centered(im.size, ratio) if ratio else None
    im = im.crop(crop_box(im.size, crop)) if crop else im.copy()
    if options.upscale > 1 and options.upscale_model:
        if preview:
            factor = ml.upscale_factor(im.size, options.upscale)
            if factor >= 1.05:
                im = im.resize((round(im.width * factor), round(im.height * factor)), Image.Resampling.LANCZOS)
        else:
            im = ml.upscale(im, options.upscale, options.upscale_model, cancelled)
    if (size := target_size(im.size, options)) != im.size:
        im = im.resize(size, Image.Resampling.LANCZOS)
    if options.sharpen in SHARPEN:
        im = sharpen(im, *SHARPEN[options.sharpen])
    if options.watermark:
        im = draw_watermark(im, options)
    pillow_format = FORMATS[options.format][0]
    if pillow_format in ("JPEG", "PDF") and im.mode == "RGBA":
        background = Image.new("RGB", im.size, "white")
        background.paste(im, mask=im.getchannel("A"))
        im = background
    arguments: dict = {}
    if pillow_format == "PDF":
        arguments["resolution"] = 300
    elif options.keep_metadata:
        exif = metadata.portable_exif(path, options.keep_gps)
        texts, keywords = options.notes(path) if options.notes and not preview else ({}, [])
        for key, tag in _EXIF_TEXTS.items():
            if key in texts:  # leer: hier gelöscht, dann auch nicht aus der Datei übernehmen
                if texts[key]:
                    exif[tag] = texts[key].encode("utf-8")  # als Text schriebe Pillow „©“ und Umlaute als „?“
                elif tag in exif:
                    del exif[tag]
        if options.keep_gps and options.location and not preview and _GPS_IFD not in exif:
            if spot := options.location(path):
                exif[_GPS_IFD] = gps_tags(*spot)
        if len(exif):
            arguments["exif"] = exif.tobytes()
        if xmp := metadata.xmp_packet(texts, keywords, keep_gps=options.keep_gps):
            if pillow_format == "PNG":
                info = PngImagePlugin.PngInfo()
                info.add_itxt("XML:com.adobe.xmp", xmp.decode("utf-8"))
                arguments["pnginfo"] = info
            elif pillow_format == "TIFF":
                arguments["tiffinfo"] = {_XMP_TAG: xmp}
            else:
                arguments["xmp"] = xmp
    if pillow_format == "TIFF" and "exif" not in arguments:
        # libtiff kann beim Komprimieren keine EXIF-Verzeichnisse schreiben.
        arguments["compression"] = "tiff_lzw"
    # Pillow übernimmt sonst ungefragt Angaben aus der Quelldatei.
    im.info = {}

    def encode(quality: int) -> bytes:
        stream = io.BytesIO()
        im.save(stream, format=pillow_format, **arguments, **({} if options.format in LOSSLESS else
                                                            {"quality": quality}))
        return stream.getvalue()

    data = encode(options.quality)
    if not options.max_bytes or options.format in LOSSLESS:
        return data, im.size
    while len(data) > options.max_bytes:
        # Beste Qualität suchen, die noch passt; reicht auch die niedrigste nicht, das Bild verkleinern
        low, high = min(_LOWEST, options.quality), options.quality
        smallest = encode(low)
        if len(smallest) <= options.max_bytes:
            data = smallest
            while high - low > 1:
                middle = (low + high) // 2
                attempt = encode(middle)
                if len(attempt) <= options.max_bytes:
                    data, low = attempt, middle
                else:
                    high = middle
            break
        factor = min(0.9, math.sqrt(options.max_bytes / len(smallest)))
        size = tuple(round(side * factor) for side in im.size)
        if min(size) < 16:
            raise ValueError(tr("Das Bild lässt sich nicht auf die gewünschte Dateigröße bringen"))
        im = im.resize(size, Image.Resampling.LANCZOS)
        data = encode(options.quality)
    return data, im.size


def gps_tags(lat: float, lon: float) -> dict[int, object]:
    """EXIF-Angaben für einen Ort: Richtung und Grad, Minuten, Sekunden."""
    def parts(value: float) -> tuple:
        value = abs(value)
        degrees, rest = divmod(value * 3600, 3600)
        minutes, seconds = divmod(rest, 60)
        return (TiffImagePlugin.IFDRational(int(degrees), 1), TiffImagePlugin.IFDRational(int(minutes), 1),
                TiffImagePlugin.IFDRational(round(seconds * 1000), 1000))
    return {0: b"\x02\x03\x00\x00", 1: "N" if lat >= 0 else "S", 2: parts(lat),
            3: "E" if lon >= 0 else "W", 4: parts(lon)}


def _font(size: int):
    for name in _FONTS:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default(size)


def draw_watermark(im: Image.Image, options: Options) -> Image.Image:
    short = min(im.size)
    font = _font(max(8, round(short * options.watermark_size / 100)))
    layer = Image.new("RGBA", im.size, (255, 255, 255, 0))
    draw = ImageDraw.Draw(layer)
    left, top, right, bottom = draw.textbbox((0, 0), options.watermark, font=font)
    margin = round(short * 0.03)
    fx, fy = POSITIONS[options.watermark_position]
    x = margin + fx * (im.width - 2 * margin - (right - left)) - left
    y = margin + fy * (im.height - 2 * margin - (bottom - top)) - top
    alpha = round(255 * options.watermark_opacity / 100)
    shadow = max(1, round(font.size / 20)) if hasattr(font, "size") else 1
    draw.text((x + shadow, y + shadow), options.watermark, font=font, fill=(0, 0, 0, alpha // 2))
    draw.text((x, y), options.watermark, font=font, fill=(255, 255, 255, alpha))
    result = Image.alpha_composite(im.convert("RGBA"), layer)
    return result if im.mode == "RGBA" else result.convert("RGB")


def _key(path: str | Path) -> str:
    """Vergleichsform: macOS und Windows unterscheiden Groß- und Kleinschreibung meist nicht."""
    return unicodedata.normalize("NFC", str(path)).casefold()


def occupied(paths: list[str]) -> set[str]:
    """Schon vergebene Pfade in den Ordnern der Dateien, ohne die Dateien selbst."""
    return {_key(os.path.join(folder, name)) for folder in {os.path.dirname(p) for p in paths}
            for name in os.listdir(folder or ".")} - {_key(p) for p in paths}


def plan_rename(sources: list[Source], pattern: str, start: int = 1, by_date: bool = True,
                taken_paths: set[str] = frozenset()) -> list[tuple[str, str]]:
    """[(alt, neu), …]. Gleiche Namen bekommen „-2“, „-3“ usw. angehängt.

    Zusammengehörige Dateien (gleicher Ordner und Name, etwa RAF und JPG oder Foto und
    Live-Video) behalten einen gemeinsamen Namen und zählen als eine Aufnahme.
    """
    groups: dict[tuple, list[Source]] = {}
    for source in sources:
        stem, extension = os.path.splitext(source.path)
        number = 0
        while any(_key(os.path.splitext(s.path)[1]) == _key(extension)
                  for s in groups.get((_key(stem), number), ())):
            number += 1
        groups.setdefault((_key(stem), number), []).append(source)
    # Innerhalb einer Aufnahme zählen die Angaben der Datei mit bekannter Uhrzeit
    shots = [(max(group, key=lambda s: s.has_time), group) for group in groups.values()]
    if by_date:
        shots.sort(key=lambda shot: shot[0].taken)
    plan, used, counter = [], set(taken_paths), Counter(start)
    for best, group in shots:
        name = expand_pattern(pattern, best, counter.count(best))
        suffix, number = "", 1
        while True:
            targets = [str(Path(s.path).with_name(name + suffix + Path(s.path).suffix)) for s in group]
            if not any(_key(t) in used for t in targets):
                break
            number += 1
            suffix = f"-{number}"
        used.update(map(_key, targets))
        plan += [(s.path, target) for s, target in zip(group, targets)]
    return plan


def rename_one(path: str, stem: str, moved: Callable[[str, str], None]) -> str:
    """Wörtlicher Name ohne Muster oder Nummerierung. Die Dateiendung bleibt erhalten."""
    stem = stem.strip()
    if not stem or stem.startswith(".") or any(c in "/:\x00" for c in stem):
        raise ValueError(tr("Gib einen Namen ohne Schrägstrich, Doppelpunkt oder führenden Punkt ein."))
    source = Path(path)
    target = str(source.with_name(stem + source.suffix))
    if target == path:
        return path
    if _key(target) in occupied([path]):
        raise FileExistsError(tr("{target} existiert bereits", target=target))
    for old, new in sidecars.plan([(path, target)]):
        if os.path.lexists(new) and not os.path.samefile(old, new):
            raise FileExistsError(tr("{target} existiert bereits", target=new))
    rename([(path, target)], moved)
    return target


def rename(plan: list[tuple[str, str]], moved: Callable[[str, str], None]) -> int:
    """Plan ausführen; bei einem Fehler wird alles zurückgenommen.

    Zwei Schritte über Zwischennamen, damit auch Tauschen (a->b, b->a) klappt.
    """
    plan = [(old, new) for old, new in plan if old != new]
    companions = sidecars.plan(plan)  # vorher: beim Tauschen lägen danach fremde Dateien unter den alten Namen
    steps: list[tuple[str, str]] = []
    middle = [(old, str(Path(old).with_name(f".{uuid.uuid4().hex}{Path(old).suffix}")), new)
              for old, new in plan]
    try:
        for source, target in ([(o, m) for o, m, _ in middle] + [(m, n) for _, m, n in middle]):
            if os.path.lexists(target):
                raise FileExistsError(tr("{target} existiert bereits", target=target))
            os.rename(source, target)
            steps.append((source, target))
    except OSError:
        for source, target in reversed(steps):
            os.rename(target, source)
        raise
    # Auch im Katalog über Zwischennamen, sonst überschreiben sich Einträge beim Tauschen.
    for old, temporary, _ in middle:
        moved(old, temporary)
    for _, temporary, new in middle:
        moved(temporary, new)
    sidecars.move(companions)
    return len(plan)


def transfer(paths: list[str], folder: Path, move: bool,
             moved: Callable[[str, str], None]) -> list[str]:
    """Dateien in einen Ordner kopieren oder verschieben, ohne etwas zu überschreiben."""
    results, pairs = [], []
    try:
        for path in paths:
            if move and Path(path).parent == folder:
                continue
            target = unique_path(folder / Path(path).name)
            if move:
                shutil.move(path, target)
                moved(path, str(target))
            else:
                shutil.copy2(path, target)
            results.append(str(target))
            pairs.append((path, str(target)))
    finally:
        # Sprachnotizen und XMP mitnehmen, auch wenn unterwegs etwas schiefging
        sidecars.move(sidecars.plan(pairs, copy=not move), copy=not move)
    return results
