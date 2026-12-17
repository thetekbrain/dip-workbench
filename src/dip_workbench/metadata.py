"""Metadaten lesen (EXIF, IPTC, XMP, Video) und für Exporte bereinigen."""

from __future__ import annotations

import io
import json
import logging
import os
import re
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from xml.etree import ElementTree

import av
import exifread
import rawpy
from PIL import Image, IptcImagePlugin

from . import formats, i18n, iptc
from .i18n import tr

logging.getLogger("exifread").setLevel(logging.CRITICAL)

_EXIF_IFD, _GPS_IFD = 0x8769, 0x8825
# IFD0-Einträge, die unabhängig vom Dateiaufbau gültig bleiben.
_PORTABLE_TAGS = (0x010E, 0x010F, 0x0110, 0x0131, 0x0132, 0x013B, 0x8298)
# Nullpunkte von Unix und MP4: So steht „kein Datum“ in vielen Dateien.
_NO_DATE = (date(1970, 1, 1), date(1904, 1, 1))
_NAME_DATE = re.compile(
    r"(?<!\d)((?:19|20)\d\d)([-_.]?)(\d\d)\2(\d\d)"
    r"(?:(?:[-_ T.]+|\s(?:at|um)\s)?(\d\d)([-_.:]?)(\d\d)\6(\d\d)(?:[-_.]?\d{3})?(?!\d|\s?[AaPp][Mm]))?"
    r"(?!\d)")
_MAKER_NOTE, _INTEROP = 0x927C, 0xA005


# Bildtexte (IPTC): Feld → Bezeichnung. Gelesen aus EXIF, IPTC und XMP, auch aus einer XMP-Datei daneben
TEXTS = {key: spec.label for key, spec in iptc.FIELDS.items()}
_EXIF_TEXTS = {"description": "Image ImageDescription", "creator": "Image Artist", "copyright": "Image Copyright"}
_NS = {"Iptc4xmpCore": "http://iptc.org/std/Iptc4xmpCore/1.0/xmlns/",
       "plus": "http://ns.useplus.org/ldf/xmp/1.0/", "xmpRights": "http://ns.adobe.com/xap/1.0/rights/",
       "xmp": "http://ns.adobe.com/xap/1.0/", "exif": "http://ns.adobe.com/exif/1.0/",
       "dc": "http://purl.org/dc/elements/1.1/", "photoshop": "http://ns.adobe.com/photoshop/1.0/",
       "Iptc4xmpExt": "http://iptc.org/std/Iptc4xmpExt/2008-02-29/",
       "rdf": "http://www.w3.org/1999/02/22-rdf-syntax-ns#", "x": "adobe:ns:meta/"}
_VIDEO_TEXTS = {"title": ("title", "com.apple.quicktime.title"),
                "description": ("comment", "description", "com.apple.quicktime.description"),
                "creator": ("artist", "author", "com.apple.quicktime.author", "com.apple.quicktime.artist"),
                "copyright": ("copyright", "com.apple.quicktime.copyright")}


@dataclass
class Metadata:
    taken: datetime | None = None
    lat: float | None = None
    lon: float | None = None
    altitude: float | None = None
    label: str = ""  # XMP-Farbname, auch freie Bezeichnungen anderer Programme
    duration: float | None = None  # Sekunden, nur bei Videos
    keywords: list[str] = field(default_factory=list)
    texts: dict[str, str] = field(default_factory=dict)  # Bildtexte wie in TEXTS, nur gefüllte
    # Anzeigename -> Wert, in Anzeigereihenfolge
    fields: dict[str, str] = field(default_factory=dict)


def read(path: str | Path) -> Metadata:
    """Metadaten lesen. Unlesbare oder fehlende Angaben bleiben einfach leer."""
    meta = Metadata()
    if formats.kind(path) == "video":
        _read_video(path, meta)
        _read_sidecar(path, meta)
        return meta
    try:
        if size := formats.pixel_size(path):
            meta.fields["Auflösung"] = f"{size[0]} × {size[1]}"
    except Exception:
        pass
    tags = _exif_tags(path)
    _fill_from_exif(tags, meta)
    # Herstellerangaben kosten Zeit, deshalb nur bei Kameras, deren Bildprofil sich lesen lässt
    if (camera := meta.fields.get("Kamera", "").lower()).startswith(("fujifilm", "nikon")):
        try:
            if profile := _picture_profile(path, camera.startswith("fujifilm")):
                meta.fields["Bildprofil"] = profile
        except Exception:  # exifread wirft bei defekten Herstellerangaben beliebige Fehler
            pass
    if formats.kind(path) != "raw" and Path(path).suffix.lower() != ".pdf":
        _read_embedded_keywords(path, meta)
    if Path(path).suffix.lower() == ".png":
        try:
            with Image.open(path) as im:
                meta.fields.update(generation(im.info))
        except Exception:  # Pillow wirft bei defekten Blöcken je nach Art Verschiedenes
            pass
    _read_sidecar(path, meta)
    return meta


_PROMPT_LIMIT = 4000  # Zeichen; ganze Arbeitsabläufe würden den Info-Bereich sprengen


def generation(info: dict) -> dict[str, str]:
    """Angaben von KI-Bildgeneratoren aus den Textblöcken einer PNG-Datei, Anzeigename -> Text.

    Kennt Stable Diffusion WebUI und Forge („parameters“), ComfyUI („prompt“) und NovelAI („Description“, „Comment“).
    """
    out: dict[str, str] = {}
    if isinstance(text := info.get("parameters"), str) and text.strip():
        lines = text.strip().splitlines()
        settings = lines.pop() if len(lines) > 1 and lines[-1].startswith("Steps:") else ""
        prompt, _, negative = "\n".join(lines).partition("Negative prompt:")
        out["KI-Prompt"] = prompt.strip()
        out["Negativer Prompt"] = negative.strip()
        out["KI-Einstellungen"] = settings.strip()
    elif isinstance(text := info.get("prompt"), str) and text.lstrip().startswith("{"):
        try:
            nodes = json.loads(text)
        except ValueError:
            nodes = {}
        texts = [node["inputs"]["text"] for node in nodes.values() if isinstance(node, dict)
                 and "CLIPTextEncode" in str(node.get("class_type", ""))
                 and isinstance(node.get("inputs", {}).get("text"), str)]
        out["KI-Prompt"] = "\n\n".join(t.strip() for t in texts if t.strip())
    elif info.get("Software") == "NovelAI" and isinstance(text := info.get("Description"), str):
        out["KI-Prompt"] = text.strip()
        try:
            comment = json.loads(info.get("Comment", ""))
            out["Negativer Prompt"] = str(comment.get("uc", "")).strip()
            out["KI-Einstellungen"] = ", ".join(f"{key}: {comment[key]}" for key in
                                                  ("steps", "sampler", "scale", "seed") if key in comment)
        except (ValueError, AttributeError):
            pass
    return {name: value if len(value) <= _PROMPT_LIMIT else value[:_PROMPT_LIMIT] + " …"
            for name, value in out.items() if value}


def date_from_name(path: str | Path) -> tuple[datetime, bool] | None:
    """(Datum, Uhrzeit bekannt) aus Namen wie 20240920_142550 oder IMG-20240820-WA0000.

    Ohne Uhrzeit steht 12 Uhr, damit andere Programme beim Umrechnen von Zeitzonen nicht
    auf den Nachbartag rutschen.
    """
    for match in _NAME_DATE.finditer(Path(path).stem):
        year, _, month, day, hour, _, minute, second = match.groups()
        try:
            found = datetime(int(year), int(month), int(day), 12)
        except ValueError:
            continue
        if not 1990 <= found.year or found > datetime.now() + timedelta(days=1):
            continue
        try:
            return found.replace(hour=int(hour), minute=int(minute), second=int(second)), True
        except (TypeError, ValueError):
            return found, False
    return None


def capture(path: str | Path, meta: Metadata | None = None) -> tuple[datetime, bool]:
    """(Aufnahmedatum, Uhrzeit bekannt): aus der Datei, dem Namen oder dem Änderungsdatum."""
    taken, named = (meta or read(path)).taken, date_from_name(path)
    if taken:
        # 12:00:00 bei einem Namen mit nur dem Datum: von „Datum aus Dateinamen schreiben“
        return taken, not (named and named == (taken, False))
    return named or (datetime.fromtimestamp(os.path.getmtime(path)), True)


def capture_date(path: str | Path, meta: Metadata | None = None) -> datetime:
    return capture(path, meta)[0]


# Bildprofile der Kamera. Die RAW-Datei enthält nur Name und Regler, nicht das Aussehen selbst.
# Werte nach ExifTool (Fujifilm FilmMode 0x1401, Saturation 0x1003 für Schwarzweiß).
_FUJI_FILM = {
    0x000: "Provia/Standard", 0x100: "Studio Portrait", 0x110: "Studio Portrait Enhanced Saturation",
    0x120: "Astia/Soft", 0x130: "Studio Portrait Increased Sharpness", 0x200: "Velvia/Vivid",
    0x300: "Studio Portrait Ex", 0x400: "Velvia/Vivid", 0x500: "Pro Neg. Std", 0x501: "Pro Neg. Hi",
    0x600: "Classic Chrome", 0x700: "Eterna/Cinema", 0x800: "Classic Negative", 0x900: "Eterna Bleach Bypass",
    0xA00: "Nostalgic Neg.", 0xB00: "Reala Ace",
}
_FUJI_MONO = {
    0x300: "Monochrome", 0x301: "Monochrome + R Filter", 0x302: "Monochrome + Ye Filter",
    0x303: "Monochrome + G Filter", 0x310: "Sepia", 0x500: "Acros", 0x501: "Acros + R Filter",
    0x502: "Acros + Ye Filter", 0x503: "Acros + G Filter",
}


def fuji_profile(film_mode: int | None, saturation: int | None) -> str:
    """Name der Filmsimulation; Schwarzweiß steht bei Fujifilm in der Sättigung."""
    if saturation in _FUJI_MONO:
        return _FUJI_MONO[saturation]
    return _FUJI_FILM.get(film_mode, "") if film_mode is not None else ""


def nikon_profile(data: bytes) -> str:
    """Name der Picture Control. Ab Version 03xx steht der Name 4 Bytes weiter hinten."""
    if len(data) < 24 or not data[:4].isdigit():
        return ""
    start = 8 if data[:2] == b"03" else 4
    name = data[start:start + 20].split(b"\0", 1)[0].decode("ascii", "ignore").strip()
    # Nikon speichert eingebaute Profile in Großbuchstaben, eigene so, wie man sie benannt hat
    return name.title() if name.isupper() else name


def _picture_profile(path, fujifilm: bool) -> str:
    tags = _exif_tags(path, details=True)
    if fujifilm:
        def raw(name):
            values = getattr(tags.get(name), "values", None)
            return values[0] if values and isinstance(values[0], int) else None
        return fuji_profile(raw("MakerNote Tag 0x1401"), raw("MakerNote Saturation"))
    for name in ("MakerNote PictureControlData", "MakerNote PictureControl"):
        values = getattr(tags.get(name), "values", None)
        if values and all(isinstance(v, int) for v in values):
            if profile := nikon_profile(bytes(v & 0xFF for v in values)):
                return profile
    return ""


def _exif_tags(path, details: bool = False) -> dict:
    if Path(path).suffix.lower() == ".pdf":
        return {}
    tags = {}
    try:
        with open(path, "rb") as f:
            tags = exifread.process_file(f, details=details)
    except Exception:  # exifread wirft bei defekten Dateien beliebige Fehler
        pass
    if not tags and formats.kind(path) != "raw":
        # exifread kennt nicht jeden Container (WebP, AVIF, manche HEIC); Pillow schon.
        try:
            with Image.open(path) as im:
                block = im.info.get("exif", b"").removeprefix(b"Exif\x00\x00")
            if block:
                tags = exifread.process_file(io.BytesIO(block), details=details)
        except Exception:
            pass
    has_notes = not details or any(name.startswith("MakerNote") for name in tags)
    if formats.kind(path) == "raw" and ("EXIF DateTimeOriginal" not in tags or not has_notes):
        # RAF & Co.: die vollständigen Angaben stehen im eingebetteten JPEG.
        try:
            with rawpy.imread(str(path)) as raw:
                thumb = raw.extract_thumb()
            if thumb.format == rawpy.ThumbFormat.JPEG:
                inner = exifread.process_file(io.BytesIO(thumb.data), details=details)
                tags = {**tags, **inner}
        except Exception:
            pass
    return tags


def camera_name(make: str, model: str) -> str:
    """„NIKON CORPORATION“ und „NIKON Z 6“ ergeben „NIKON Z 6“, „samsung“ wird groß."""
    if not model:
        return ""
    name = model if not make or model.lower().startswith(make.split()[0].lower()) else f"{make} {model}"
    first, _, rest = name.partition(" ")
    return f"{first.capitalize()} {rest}" if first == make and first.islower() else name


def gear(meta: Metadata) -> tuple[str, str, str]:
    """(Kamera, Objektiv, Bildprofil) zum Gruppieren.

    Apple nennt dieselbe Linse je nach Aufnahmeart anders, z. B. „back camera“ und
    „back triple camera“; Brennweite und Lichtstärke sagen, welche es ist.
    """
    lens = " ".join(meta.fields.get("Objektiv", "").split())
    if match := re.fullmatch(r"(?:iPhone|iPad|iPod).* (back|front)\b.*camera (\d+\.?\d*)mm f/(\d+\.?\d*)", lens):
        side = "hinten" if match[1] == "back" else "vorne"
        lens = f"{float(match[2]):.1f}".removesuffix(".0").replace(".", ",") + f" mm f/{match[3].replace('.', ',')} ({side})"
    elif not lens.strip("-. 0"):  # Platzhalter wie „----“
        lens = ""
    return " ".join(meta.fields.get("Kamera", "").split()), lens, meta.fields.get("Bildprofil", "")


def _number(tag) -> float | None:
    try:
        value = tag.values[0]
        return float(value.num) / float(value.den) if hasattr(value, "num") else float(value)
    except (AttributeError, IndexError, TypeError, ValueError, ZeroDivisionError):
        return None


def _text(tags, name) -> str:
    return str(tags[name]).strip("\x00 ") if name in tags else ""


def _format_number(value: float) -> str:
    return i18n.decimal(f"{value:.1f}".removesuffix(".0"))


def _fill_from_exif(tags: dict, meta: Metadata) -> None:
    for name in ("EXIF DateTimeOriginal", "EXIF DateTimeDigitized", "Image DateTime"):
        try:
            taken = datetime.strptime(_text(tags, name)[:19], "%Y:%m:%d %H:%M:%S")
            if taken.date() not in _NO_DATE:
                meta.taken = taken
                break
        except ValueError:
            continue

    meta.lat = _coordinate(tags, "Latitude", "S", 90)
    meta.lon = _coordinate(tags, "Longitude", "W", 180)
    if meta.lat is None or meta.lon is None or (meta.lat == 0 and meta.lon == 0):
        meta.lat = meta.lon = None
    altitude = _number(tags.get("GPS GPSAltitude"))
    if altitude is not None and meta.lat is not None:
        below = _number(tags.get("GPS GPSAltitudeRef")) == 1
        meta.altitude = -altitude if below else altitude

    out = meta.fields
    make, model = _text(tags, "Image Make"), _text(tags, "Image Model")
    if camera := camera_name(make, model):
        out["Kamera"] = camera
    if lens := _text(tags, "EXIF LensModel"):
        out["Objektiv"] = lens
    if (exposure := _number(tags.get("EXIF ExposureTime"))):
        out["Belichtung"] = (
            f"1/{round(1 / exposure)} s" if exposure < 0.3 else f"{_format_number(exposure)} s"
        )
    if (aperture := _number(tags.get("EXIF FNumber"))):
        out["Blende"] = f"f/{_format_number(aperture)}"
    if iso := _text(tags, "EXIF ISOSpeedRatings"):
        out["ISO"] = iso
    if (focal := _number(tags.get("EXIF FocalLength"))):
        out["Brennweite"] = f"{_format_number(focal)} mm"
    for key, name in _EXIF_TEXTS.items():
        if value := _text(tags, name):
            meta.texts[key] = value


def _coordinate(tags, name, negative_ref, limit) -> float | None:
    tag = tags.get(f"GPS GPS{name}")
    try:
        degrees, minutes, seconds = (float(v.num) / float(v.den or 1) for v in tag.values)
    except (AttributeError, TypeError, ValueError):
        return None
    value = degrees + minutes / 60 + seconds / 3600
    if _text(tags, f"GPS GPS{name}Ref").upper().startswith(negative_ref):
        value = -value
    return value if abs(value) <= limit else None


def _read_embedded_keywords(path, meta: Metadata) -> None:
    found: list[str] = []
    try:
        with Image.open(path) as im:
            records = IptcImagePlugin.getiptcinfo(im) or {}
            xmp = im.info.get("xmp") or im.info.get("XML:com.adobe.xmp") or b""
    except Exception:
        return
    found += _iptc_values(records, (2, 25))
    for key, spec in iptc.FIELDS.items():
        if spec.iim and (items := [v.strip() for v in _iptc_values(records, (2, spec.iim)) if v.strip()]):
            value = "; ".join(items) if spec.array else items[0]
            if key == "dateCreated" and re.fullmatch(r"\d{8}", value):
                value = f"{value[:4]}-{value[4:6]}-{value[6:]}"
            meta.texts[key] = value
    found += _xmp_subjects(xmp)
    meta.texts.update(xmp_texts(xmp))
    meta.label = xmp_label(xmp) or meta.label
    meta.keywords = list(dict.fromkeys(k.strip() for k in found if k.strip()))


def _iptc_values(iptc: dict, number: tuple[int, int]) -> list[str]:
    values = iptc.get(number, [])
    result = []
    for raw in values if isinstance(values, list) else [values]:
        try:
            result.append(raw.decode("utf-8"))
        except UnicodeDecodeError:
            result.append(raw.decode("latin-1"))
    return result


def sidecar(path: str | Path) -> Path | None:
    """XMP-Datei neben der Datei, wie sie Lightroom und andere schreiben: „foto.xmp“ oder „foto.jpg.xmp“."""
    path = Path(path)
    for candidate in (Path(f"{path}.xmp"), Path(f"{path}.XMP"), path.with_suffix(".xmp"), path.with_suffix(".XMP")):
        if candidate.is_file():
            return candidate
    return None


def _read_sidecar(path, meta: Metadata) -> None:
    """Eine XMP-Datei daneben geht vor: Dort stehen meist die zuletzt bearbeiteten Angaben."""
    if not (found := sidecar(path)):
        return
    try:
        with found.open("rb") as stream:
            xmp = stream.read(4_000_000)
    except OSError:
        return
    meta.texts.update(xmp_texts(xmp))
    meta.label = xmp_label(xmp) or meta.label
    if subjects := [k.strip() for k in _xmp_subjects(xmp) if k.strip()]:
        meta.keywords = list(dict.fromkeys(meta.keywords + subjects))


def _xmp_root(xmp: bytes | str):
    text = xmp.decode("utf-8", "ignore") if isinstance(xmp, bytes) else xmp
    if not text or "<!DOCTYPE" in text or "<!ENTITY" in text:
        return None
    try:
        root = ElementTree.fromstring(text)
    except ElementTree.ParseError:
        return None
    return root if root.tag == "{%s}RDF" % _NS["rdf"] else root.find("rdf:RDF", _NS)


def xmp_label(xmp):
    root = _xmp_root(xmp)
    if root is not None:
        for node in root.findall("rdf:Description", _NS):
            value = node.get("{%s}Label" % _NS["xmp"]) or node.findtext("xmp:Label", "", _NS)
            if value:
                return value.strip()
    return ""


def _read_fields(node, schema):
    result = {}
    rdf = "{%s}" % _NS["rdf"]
    for key, spec in schema.items():
        prefix, name = spec.tag.split(":")
        tag = f"{{{_NS[prefix]}}}{name}"
        if spec.kind not in iptc.STRUCTURES and (value := node.get(tag, "").strip()):
            result[key] = value
        element = node.find(tag)
        if element is None:
            continue
        items = element.findall("*/rdf:li", _NS)
        if spec.kind in iptc.STRUCTURES:
            records = []
            for item in items or [element]:
                desc = item.find(f"{rdf}Description")
                fields = _read_fields(desc if desc is not None else item, iptc.STRUCTURES[spec.kind])
                if fields:
                    records.append(fields)
            if records:
                result[key] = records
        else:
            if spec.kind == "AltLang" and items:
                items = [next((i for i in items if i.get("{http://www.w3.org/XML/1998/namespace}lang")
                               == "x-default"), items[0])]
            values = [(i.get(f"{rdf}resource") or i.text or "").strip() for i in items or [element]]
            if value := "; ".join(filter(None, values)):
                result[key] = value
    return result


def xmp_texts(xmp: bytes | str) -> dict[str, str]:
    """Zusammengesetzte Felder bleiben als Liste im selben Katalogfeld erhalten."""
    root = _xmp_root(xmp) if xmp else None
    result = {}
    if root is not None:
        for node in root.findall("rdf:Description", _NS):
            for key, value in _read_fields(node, iptc.FIELDS).items():
                result[key] = json.dumps(value, ensure_ascii=False) if isinstance(value, list) else value
    return result


def _write_fields(values, schema, keep_gps):
    from xml.sax.saxutils import escape

    parts = []
    for key, value in values.items():
        spec = schema.get(key)
        if not value or not spec or (not keep_gps and spec.tag.startswith("exif:GPS")):
            continue
        if spec.kind in iptc.STRUCTURES:
            records = [_write_fields(row, iptc.STRUCTURES[spec.kind], keep_gps) for row in value]
            items = [f'<rdf:Description>{row}</rdf:Description>' for row in records if row]
        elif spec.kind == "AltLang":
            items = [f'<rdf:Alt><rdf:li xml:lang="x-default">{escape(value)}</rdf:li></rdf:Alt>']
        elif spec.array:
            items = [escape(s.strip()) for s in value.split(";") if s.strip()]
        else:
            items = [escape(value)]
        if not items:
            continue
        body = items[0]
        if spec.array:
            entries = "".join(f"<rdf:li>{item}</rdf:li>" for item in items)
            body = f"<rdf:{spec.array}>{entries}</rdf:{spec.array}>"
        parts.append(f"<{spec.tag}>{body}</{spec.tag}>")
    return "".join(parts)


def xmp_packet(texts: dict[str, str], keywords: list[str] = (), *, keep_gps=True, label="") -> bytes:
    """XMP mit Bildtexten und Schlagwörtern für eine exportierte Datei."""
    from xml.sax.saxutils import escape

    values = dict(texts)
    for key, spec in iptc.FIELDS.items():
        if spec.kind in iptc.STRUCTURES and values.get(key):
            values[key] = json.loads(values[key])
    parts = [_write_fields(values, iptc.FIELDS, keep_gps)]
    if label:
        parts.append(f"<xmp:Label>{escape(label)}</xmp:Label>")
    if keywords:
        items = "".join(f"<rdf:li>{escape(k)}</rdf:li>" for k in keywords)
        parts.append(f"<dc:subject><rdf:Bag>{items}</rdf:Bag></dc:subject>")
    if not any(parts):
        return b""
    spaces = " ".join(f'xmlns:{p}="{_NS[p]}"' for p in _NS if p not in ("rdf", "x"))
    return ('<?xpacket begin="\ufeff" id="W5M0MpCehiHzreSzNTczkc9d"?>'
            f'<x:xmpmeta xmlns:x="{_NS["x"]}"><rdf:RDF xmlns:rdf="{_NS["rdf"]}">'
            f'<rdf:Description rdf:about="" {spaces}>{"".join(parts)}</rdf:Description>'
            '</rdf:RDF></x:xmpmeta><?xpacket end="w"?>').encode("utf-8")


def _xmp_subjects(xmp: bytes | str) -> list[str]:
    if (root := _xmp_root(xmp)) is None:
        return []
    dc = "{http://purl.org/dc/elements/1.1/}"
    rdf = "{http://www.w3.org/1999/02/22-rdf-syntax-ns#}"
    return [li.text or "" for subject in root.iter(f"{dc}subject") for li in subject.iter(f"{rdf}li")]


def _read_video(path, meta: Metadata) -> None:
    try:
        with av.open(str(path)) as container:
            info = {k.lower(): v for k, v in container.metadata.items()}
            if container.duration:
                meta.duration = container.duration / av.time_base
                seconds = round(meta.duration)
                meta.fields["Dauer"] = f"{seconds // 60}:{seconds % 60:02d}"
            if container.streams.video:
                video = container.streams.video[0]
                meta.fields["Auflösung"] = f"{video.codec_context.width} × {video.codec_context.height}"
                meta.fields["Codec"] = video.codec_context.name
                if video.average_rate:
                    meta.fields["Bildrate"] = f"{_format_number(float(video.average_rate))} {tr('B/s')}"
    except (av.FFmpegError, OSError):
        return
    for key, names in _VIDEO_TEXTS.items():
        if value := next((info[n].strip() for n in names if str(info.get(n) or "").strip()), ""):
            meta.texts[key] = value
    apple = "com.apple.quicktime."
    if camera := camera_name(info.get(apple + "make", ""), info.get(apple + "model", "")):
        meta.fields["Kamera"] = camera
    if lens := info.get(apple + "camera.lens_model"):
        meta.fields["Objektiv"] = lens
    created = info.get("com.apple.quicktime.creationdate") or info.get("creation_time")
    if created:
        try:
            parsed = datetime.fromisoformat(created)
            if parsed.tzinfo and parsed.astimezone(timezone.utc).date() in _NO_DATE:
                pass
            elif info.get("com.apple.quicktime.creationdate"):
                meta.taken = parsed.replace(tzinfo=None)  # Ortszeit der Aufnahme
            else:
                meta.taken = parsed.astimezone().replace(tzinfo=None)
        except ValueError:
            pass
    # ISO 6709, z. B. "+48.1372+011.5756+519.000/"
    location = info.get("com.apple.quicktime.location.iso6709") or info.get("location") or ""
    if match := re.match(r"([+-]\d+\.?\d*)([+-]\d+\.?\d*)([+-]\d+\.?\d*)?", location):
        meta.lat, meta.lon = float(match[1]), float(match[2])
        meta.altitude = float(match[3]) if match[3] else None


def portable_exif(path: str | Path, keep_gps: bool = True) -> Image.Exif:
    """EXIF, das sich gefahrlos in eine neu geschriebene Datei übernehmen lässt.

    Verweise auf den alten Dateiaufbau, Herstellerdaten und die Drehung
    (die Pixel sind schon aufrecht) fallen weg.
    """
    result = Image.Exif()
    source = None
    try:
        with Image.open(path) as im:
            source = im.getexif()
            source.get_ifd(_EXIF_IFD), source.get_ifd(_GPS_IFD)
    except Exception:
        pass
    if formats.kind(path) == "raw" and not (source and source.get_ifd(_EXIF_IFD)):
        try:
            with rawpy.imread(str(path)) as raw:
                thumb = raw.extract_thumb()
            if thumb.format == rawpy.ThumbFormat.JPEG:
                with Image.open(io.BytesIO(thumb.data)) as im:
                    source = im.getexif()
                    source.get_ifd(_EXIF_IFD), source.get_ifd(_GPS_IFD)
        except Exception:
            pass
    if source is None:
        return result
    for tag in _PORTABLE_TAGS:
        if tag in source:
            result[tag] = source[tag]
    exif = {k: v for k, v in source.get_ifd(_EXIF_IFD).items() if k not in (_MAKER_NOTE, _INTEROP)}
    if exif:
        result[_EXIF_IFD] = exif
    gps = dict(source.get_ifd(_GPS_IFD))
    if gps and keep_gps:
        result[_GPS_IFD] = gps
    return result
