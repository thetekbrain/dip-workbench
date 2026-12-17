"""Suche mit Feldern wie `sterne:>3 kamera:x-t3 person:"Anna" hund`.

Felder grenzen die Bibliothek ein, übrige Wörter suchen wie bisher nach Bildinhalten. Feldnamen und Werte gibt es auf
Deutsch und Englisch. Ein Minus davor kehrt ein Feld um: `-schlagwort:urlaub`.
"""

from __future__ import annotations

import re
import shlex
import unicodedata
from dataclasses import dataclass, field

from . import quality
from .catalog import LABELS

# Feldname in der Suche → Feld, auf Deutsch und Englisch
FIELDS = {
    "sterne": "rating", "stars": "rating", "rating": "rating", "bewertung": "rating",
    "farbe": "label", "color": "label", "colour": "label", "label": "label",
    "datum": "date", "date": "date", "jahr": "date", "year": "date",
    "kamera": "camera", "camera": "camera",
    "objektiv": "lens", "lens": "lens",
    "profil": "profile", "profile": "profile", "bildprofil": "profile",
    "schlagwort": "tag", "keyword": "tag", "tag": "tag",
    "person": "person", "personen": "person", "people": "person",
    "ort": "place", "place": "place", "land": "place", "country": "place",
    "sammlung": "album", "sammlungen": "album", "collection": "album", "album": "album",
    "typ": "kind", "type": "kind", "art": "kind",
    "name": "name", "datei": "name", "file": "name",
    "ordner": "folder", "folder": "folder",
    "ohne": "without", "without": "without",
    "ist": "is", "is": "is",
    "titel": "title", "title": "title", "überschrift": "headline", "headline": "headline",
    "beschreibung": "description", "description": "description", "caption": "description",
    "ersteller": "creator", "fotograf": "creator", "fotografin": "creator", "photographer": "creator", "creator": "creator",
    "autor": "creator", "author": "creator",
    "copyright": "copyright", "rechte": "copyright", "rights": "copyright",
    "anlass": "event", "event": "event",
    "text": "text", "bildtext": "text", "caption-text": "text",
}
TEXTS = ("headline", "title", "description", "creator", "copyright", "event")  # Bildtexte wie in metadata.TEXTS
# Feldnamen, die in der Hilfe stehen: deutsch, englisch
SHOWN = (("sterne", "stars"), ("farbe", "color"), ("datum", "date"), ("kamera", "camera"), ("objektiv", "lens"),
         ("profil", "profile"), ("schlagwort", "keyword"), ("person", "person"), ("ort", "place"), ("sammlung", "collection"),
         ("typ", "type"), ("name", "name"), ("ordner", "folder"), ("ohne", "without"), ("ist", "is"),
         ("titel", "title"), ("ersteller", "creator"), ("text", "text"))

KINDS = {"foto": "image", "fotos": "image", "bild": "image", "bilder": "image", "photo": "image", "image": "image",
         "raw": "raw", "video": "video", "videos": "video", "film": "video",
         "dokument": "doc", "document": "doc", "pdf": "doc", "psd": "doc", "tiff": "doc"}
COLORS = {**{name.casefold(): value for value, name in LABELS.items()},
          "red": 1, "yellow": 2, "gruen": 3, "green": 3, "blue": 4, "lila": 5, "purple": 5, "violet": 5}
WITHOUT = {"sammlung": "album", "collection": "album", "album": "album",
           "ort": "place", "place": "place", "schlagwort": "tag", "schlagwörter": "tag",
           "keyword": "tag", "keywords": "tag", "tag": "tag", "person": "person", "personen": "person",
           "people": "person", "sterne": "rating", "stars": "rating", "rating": "rating", "farbe": "label",
           "color": "label", "überschrift": "headline", "headline": "headline", "titel": "title", "title": "title", "beschreibung": "description",
           "description": "description", "ersteller": "creator", "fotograf": "creator", "photographer": "creator", "creator": "creator",
           "copyright": "copyright", "anlass": "event", "event": "event", "text": "text", "bildtext": "text"}
STATES = {"unscharf": "blurry", "blurry": "blurry", "augen-zu": "eyes", "augen_zu": "eyes", "augenzu": "eyes",
          "eyes-closed": "eyes", "eyes_closed": "eyes", "favorit": "favorite", "favorite": "favorite"}

_COMPARE = re.compile(r"^(>=|<=|>|<|=)?(.+)$")
_DAY = re.compile(r"^\d{4}(-\d{1,2}(-\d{1,2})?)?$")


@dataclass
class Condition:
    field: str
    value: str
    negated: bool = False


@dataclass
class Query:
    conditions: list[Condition] = field(default_factory=list)
    words: str = ""  # alles ohne Feld, für die Suche nach Bildinhalten
    problems: list[str] = field(default_factory=list)  # (Feldname, Wert), die sich nicht verstehen lassen


def _split(text: str) -> list[str]:
    """In Teile zerlegen; Anführungszeichen halten Wörter zusammen, auch „deutsche“."""
    text = text.replace("„", '"').replace("“", '"').replace("”", '"')
    lexer = shlex.shlex(text, posix=True)
    lexer.whitespace_split = True
    lexer.quotes = '"'
    lexer.commenters = ""
    try:
        return list(lexer)
    except ValueError:  # fehlendes schließendes Anführungszeichen
        return shlex.split(text + '"', posix=True)


def parse(text: str) -> Query:
    query, words = Query(), []
    for part in _split(text):
        negated = part.startswith("-") and ":" in part
        name, colon, value = part[1 if negated else 0:].partition(":")
        key = FIELDS.get(name.casefold()) if colon else None
        if not colon or not name or not name.replace("-", "").isalpha():
            words.append(part)  # etwa „12:30“ oder ein freies Wort
        elif key is None:
            query.problems.append(name)
        elif not value.strip():
            query.problems.append(name)
        else:
            condition = Condition(key, value.strip(), negated)
            if _valid(condition):
                query.conditions.append(condition)
            else:
                query.problems.append(f"{name}:{value}")
    query.words = " ".join(words)
    return query


def _valid(condition: Condition) -> bool:
    value = condition.value.casefold()
    match condition.field:
        case "rating":
            return _numbers(value) is not None
        case "label":
            return value in COLORS
        case "kind":
            return value in KINDS
        case "without":
            return value in WITHOUT
        case "is":
            return value in STATES
        case "date":
            return _dates(value) is not None
    return True


def _numbers(value: str) -> tuple[str, int, int] | None:
    """Vergleich für Sterne: (Zeichen, Zahl, bis) aus „3“, „>3“, „>=3“, „2..4“ oder „2-4“."""
    if match := re.fullmatch(r"([0-5])(?:\.\.|-)([0-5])", value):
        return "..", int(match[1]), int(match[2])
    match = _COMPARE.match(value)
    if match and match[2].isdigit() and int(match[2]) <= 5:
        return match[1] or "=", int(match[2]), 0
    return None


def _day(value: str) -> str | None:
    """„2026-4“ → „2026-04“; None, wenn es kein Datum ist."""
    if not _DAY.match(value):
        return None
    parts = value.split("-")
    return "-".join([parts[0], *(part.zfill(2) for part in parts[1:])])


def _dates(value: str) -> tuple[str, str, str] | None:
    """(Zeichen, von, bis) aus „2026“, „2026-04“, „>2026-03“ oder „2026-01..2026-03“."""
    if ".." in value:
        start, _, end = value.partition("..")
        start, end = _day(start) if start else "", _day(end) if end else ""
        return None if start is None or end is None or not (start or end) else ("..", start, end)
    match = _COMPARE.match(value)
    day = _day(match[2]) if match else None
    return None if day is None else (match[1] or "=", day, "")


def _fold(value: str) -> str:
    return unicodedata.normalize("NFC", value).casefold()


def _contains(value: str) -> str:
    value = _fold(value)
    return "%" + value.replace("!", "!!").replace("%", "!%").replace("_", "!_") + "%"


def _like(column: str) -> str:
    """Enthält, ohne auf Groß- und Kleinschreibung zu achten, auch bei Umlauten (`fold` stellt der Katalog)."""
    return f"fold(COALESCE({column},'')) LIKE ? ESCAPE '!'"


def _end(day: str) -> str:
    """Erster Text nach dem ganzen Zeitraum: alles mit „2026-04“ am Anfang liegt davor."""
    return day + "￿"


def where(query: Query) -> tuple[str, list]:
    """SQL-Bedingung über `files` für alle Felder außer dem Typ, der an der Dateiendung hängt."""
    parts, args = [], []
    for condition in query.conditions:
        sql, values = _condition(condition)
        if sql is None:
            continue
        parts.append(f"NOT ({sql})" if condition.negated else f"({sql})")
        args += values
    return " AND ".join(parts) or "1", args


def _condition(condition: Condition) -> tuple[str | None, list]:
    value = condition.value
    folded = value.casefold()
    match condition.field:
        case "rating":
            sign, number, end = _numbers(folded)
            if sign == "..":
                return "files.rating BETWEEN ? AND ?", [min(number, end), max(number, end)]
            return f"files.rating{sign}?", [number]
        case "label":
            return "files.label=?", [COLORS[folded]]
        case "date":
            sign, start, end = _dates(folded)
            taken = "COALESCE(files.taken,'')"
            if sign == "..":
                parts, args = [], []
                if start:
                    parts.append(f"{taken}>=?")
                    args.append(start)
                if end:
                    parts.append(f"{taken}<?")
                    args.append(_end(end))
                return " AND ".join(parts), args
            return {"=": (f"{taken}>=? AND {taken}<?", [start, _end(start)]),
                    ">": (f"{taken}>=?", [_end(start)]), ">=": (f"{taken}>=?", [start]),
                    "<": (f"{taken}<? AND {taken}<>''", [start]),
                    "<=": (f"{taken}<? AND {taken}<>''", [_end(start)])}[sign]
        case "camera" | "lens" | "profile":
            return _like(f"files.{condition.field}"), [_contains(value)]
        case "name":
            return _like("files.name"), [_contains(value)]
        case "place":
            return (f"({_like('files.city')} OR {_like('files.region')} OR {_like('files.country')})",
                    [_contains(value)] * 3)
        case "tag":
            return "EXISTS(SELECT 1 FROM tags WHERE tags.file_id=files.id AND fold(tags.tag)=?)", [_fold(value)]
        case "person":
            return ("EXISTS(SELECT 1 FROM faces JOIN persons ON persons.id=faces.person_id "
                    f"WHERE faces.file_id=files.id AND faces.rejected=0 AND {_like('persons.name')})"), \
                [_contains(value)]
        case "headline" | "title" | "description" | "creator" | "copyright" | "event":
            return ("EXISTS(SELECT 1 FROM texts WHERE texts.file_id=files.id AND texts.field=? "
                    f"AND {_like('texts.value')})"), [condition.field, _contains(value)]
        case "text":
            return f"EXISTS(SELECT 1 FROM texts WHERE texts.file_id=files.id AND {_like('caption_text(texts.field, texts.value)')})", \
                [_contains(value)]
        case "album":  # auch alles in darin liegenden Sammlungen: „thailand“ findet Bangkok
            return ("EXISTS(SELECT 1 FROM album_files WHERE album_files.file_id=files.id AND album_id IN ("
                    f"WITH RECURSIVE sub(id) AS (SELECT id FROM albums WHERE {_like('albums.name')} "
                    "UNION SELECT albums.id FROM albums JOIN sub ON albums.parent=sub.id) SELECT id FROM sub))"), \
                [_contains(value)]
        case "without":
            return {"album": ("NOT EXISTS(SELECT 1 FROM album_files WHERE album_files.file_id=files.id)", []),
                    "place": ("files.lat IS NULL AND COALESCE(files.city,'')='' AND COALESCE(files.country,'')=''",
                              []),
                    "tag": ("NOT EXISTS(SELECT 1 FROM tags WHERE tags.file_id=files.id)", []),
                    "person": ("NOT EXISTS(SELECT 1 FROM faces WHERE faces.file_id=files.id AND faces.rejected=0 "
                               "AND faces.person_id IS NOT NULL)", []),
                    "rating": ("files.rating=0", []), "label": ("files.label=0", []),
                    **{key: ("NOT EXISTS(SELECT 1 FROM texts WHERE texts.file_id=files.id AND texts.field=? "
                             "AND texts.value<>'')", [key]) for key in TEXTS},
                    "text": ("NOT EXISTS(SELECT 1 FROM texts WHERE texts.file_id=files.id AND texts.value<>'')", []),
                    }[WITHOUT[folded]]
        case "is":
            match STATES[folded]:
                case "blurry":
                    return "files.sharpness>=0 AND files.sharpness<?", [quality.BLURRY]
                case "eyes":
                    from .catalog import _CLOSED_EYES
                    return _CLOSED_EYES, [quality.EYES_CLOSED]
                case "favorite":
                    return "files.rating>=4", []
    return None, []


def folders(query: Query) -> list[tuple[str, bool]]:
    """(Ordnername, verneint) aus `ordner:`; geprüft wird unterhalb des Bibliotheksordners, nicht davor."""
    return [(_fold(c.value), c.negated) for c in query.conditions if c.field == "folder"]


def kinds(query: Query) -> tuple[set[str], set[str]]:
    """Gewünschte und ausgeschlossene Dateiarten aus `typ:`."""
    wanted, unwanted = set(), set()
    for condition in query.conditions:
        if condition.field == "kind":
            (unwanted if condition.negated else wanted).add(KINDS[condition.value.casefold()])
    return wanted, unwanted
