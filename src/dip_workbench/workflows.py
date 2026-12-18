"""Gespeicherte Arbeitsabläufe, ihre Bedingungen und ihre Vorschau.

Bausteine mit mehreren Angaben („filter“, „move“) speichern sie als JSON-Text in `Step.value`, damit ein Baustein
unveränderlich und vergleichbar bleibt.
"""

from __future__ import annotations

import json
from dataclasses import dataclass

# Feld -> erlaubte Vergleiche. Die Namen bleiben im Katalog gespeichert, also nicht umbenennen.
FIELDS = {
    "kind": ("is",),  # photo, raw, video
    "rating": ("ge", "le", "eq"),
    "label": ("is",),  # 0 bis 5, siehe catalog.LABELS
    "camera": ("contains", "is"),
    "lens": ("contains", "is"),
    "year": ("eq", "ge", "le"),
    "tag": ("has",),
    "name": ("contains",),
    "iptc": ("contains", "is", "present"),  # Bildtext; welcher, steht in Condition.key
}
# Bildtexte, nach denen Bedingungen fragen können (Schlüssel aus iptc.CORE)
TEXT_FIELDS = ("title", "headline", "description", "creator", "copyright", "creditLine", "source", "usageTerms",
               "jobid", "instructions", "captionWriter", "sublocationName", "cityName", "provinceState",
               "countryName")
# Felder, die eine IPTC-Vorlage setzt (wie iptc_templates.FIELDS)
TEMPLATE_FIELDS = ("creator", "copyright", "creatorContactInfo", "usageTerms")
KINDS = ("photo", "raw", "video")
_NUMBERS = {"rating", "label", "year"}


@dataclass(frozen=True)
class Step:
    kind: str
    value: int | str | None

    def valid(self) -> bool:
        match self.kind, self.value:
            case "rating", int(stars):
                return 0 <= stars <= 5
            case "album", int(album):
                return album > 0
            case "tag", str(tag):
                return bool(tag.strip())
            case "filter", str(text):
                return _valid_conditions(load_conditions(text), at_least_one=True)
            case "iptc", str(text):
                template = load_template(text)
                return bool(template and any(template[1].get(key) for key in TEMPLATE_FIELDS))
            case "move", str(text):
                move = load_move(text)
                return bool(move and move.root.strip() and all(
                    _valid_conditions(rule.conditions, at_least_one=True) and rule.pattern.strip()
                    for rule in move.rules) and (move.rules or move.otherwise.strip()))
        return False


@dataclass(frozen=True)
class Condition:
    field: str = "rating"
    op: str = "ge"
    value: int | str = 4
    negate: bool = False  # NICHT
    join: str = "and"  # Verknüpfung mit der Bedingung davor: „and“ (UND) oder „or“ (ODER)
    key: str = ""  # bei „iptc“: welcher Bildtext


@dataclass(frozen=True)
class Rule:
    """WENN alle Bedingungen zutreffen, DANN in diesen Ordner."""
    conditions: tuple[Condition, ...] = (Condition(),)
    pattern: str = ""


@dataclass(frozen=True)
class Move:
    root: str = ""
    rules: tuple[Rule, ...] = ()
    otherwise: str = ""  # SONST-Ordner; leer: Dateien ohne passende Regel bleiben liegen


@dataclass(frozen=True)
class Facts:
    """Was eine Bedingung über eine Datei wissen kann."""
    kind: str = "photo"
    rating: int = 0
    label: int = 0
    camera: str = ""
    year: int = 0
    tags: tuple[str, ...] = ()
    name: str = ""
    lens: str = ""
    texts: tuple[tuple[str, str], ...] = ()  # Bildtexte (Schlüssel, Wert)


def kind_of(format_kind: str | None) -> str:
    return {"raw": "raw", "video": "video"}.get(format_kind or "", "photo")


def _valid_conditions(conditions: tuple[Condition, ...] | None, at_least_one: bool = False) -> bool:
    if conditions is None or (at_least_one and not conditions):
        return False
    for condition in conditions:
        if condition.field not in FIELDS or condition.op not in FIELDS[condition.field] or \
                condition.join not in ("and", "or"):
            return False
        if condition.field == "iptc" and condition.key not in TEXT_FIELDS:
            return False
        if condition.op == "present":
            continue
        if condition.field in _NUMBERS:
            if not isinstance(condition.value, int) or isinstance(condition.value, bool):
                return False
        elif not isinstance(condition.value, str) or not condition.value.strip():
            return False
        if condition.field == "kind" and condition.value not in KINDS:
            return False
    return True


def _holds(condition: Condition, facts: Facts) -> bool:
    value = condition.value
    text = value.casefold().strip() if isinstance(value, str) else ""
    match condition.field, condition.op:
        case "kind", _:
            result = facts.kind == value
        case "label", _:
            result = facts.label == value
        case ("rating" | "year") as name, op:
            own = getattr(facts, name)
            result = own >= value if op == "ge" else own <= value if op == "le" else own == value
        case ("camera" | "lens") as name, "is":
            result = getattr(facts, name).casefold() == text
        case ("camera" | "lens") as name, _:
            result = text in getattr(facts, name).casefold()
        case "iptc", op:
            own = dict(facts.texts).get(condition.key, "").strip()
            result = bool(own) if op == "present" else own.casefold() == text if op == "is" else \
                text in own.casefold()
        case "tag", _:
            result = any(tag.casefold() == text for tag in facts.tags)
        case "name", _:
            result = text in facts.name.casefold()
        case _:
            result = False
    return result != condition.negate


def matches(conditions: tuple[Condition, ...], facts: Facts) -> bool:
    """UND bindet stärker als ODER: „A UND B ODER C“ heißt „(A und B) oder C“. Keine Bedingung trifft immer zu."""
    groups: list[list[Condition]] = [[]]
    for index, condition in enumerate(conditions):
        if index and condition.join == "or":
            groups.append([])
        groups[-1].append(condition)
    return any(all(_holds(condition, facts) for condition in group) for group in groups)


def pattern_for(move: Move, facts: Facts) -> str:
    """Ordnermuster der ersten zutreffenden Regel, sonst das SONST-Muster (leer: nicht verschieben)."""
    for rule in move.rules:
        if matches(rule.conditions, facts):
            return rule.pattern
    return move.otherwise


def _condition(data) -> Condition:
    return Condition(str(data["field"]), str(data["op"]), data["value"], bool(data.get("not", False)),
                     str(data.get("join", "and")), str(data.get("key", "")))


def _condition_data(condition: Condition) -> dict:
    data = {"field": condition.field, "op": condition.op, "value": condition.value, "not": condition.negate,
            "join": condition.join}
    if condition.key:
        data["key"] = condition.key
    return data


def load_template(text: str) -> tuple[str, dict[str, str]] | None:
    """(Name, Werte) einer IPTC-Vorlage im Baustein. Die Werte sind beim Auswählen kopiert: Der Workflow
    bleibt so, auch wenn die Vorlage später geändert oder gelöscht wird."""
    try:
        data = json.loads(text or "{}")
        return str(data.get("name", "")), {str(k): str(v) for k, v in dict(data.get("values", {})).items()}
    except (ValueError, TypeError, AttributeError):
        return None


def dump_template(name: str, values: dict[str, str]) -> str:
    return json.dumps({"name": name, "values": {k: v for k, v in values.items() if k in TEMPLATE_FIELDS and v}},
                      ensure_ascii=False, sort_keys=True)


def load_conditions(text: str) -> tuple[Condition, ...] | None:
    try:
        return tuple(_condition(item) for item in json.loads(text or "[]"))
    except (ValueError, TypeError, KeyError):
        return None


def dump_conditions(conditions: tuple[Condition, ...]) -> str:
    return json.dumps([_condition_data(c) for c in conditions], ensure_ascii=False)


def load_move(text: str) -> Move | None:
    try:
        data = json.loads(text or "{}")
        return Move(str(data.get("root", "")),
                    tuple(Rule(tuple(_condition(c) for c in rule.get("if", ())), str(rule.get("then", "")))
                          for rule in data.get("rules", ())),
                    str(data.get("else", "")))
    except (ValueError, TypeError, KeyError, AttributeError):
        return None


def dump_move(move: Move) -> str:
    return json.dumps({"root": move.root, "else": move.otherwise,
                       "rules": [{"if": [_condition_data(c) for c in rule.conditions], "then": rule.pattern}
                                 for rule in move.rules]}, ensure_ascii=False)


@dataclass(frozen=True)
class Effect:
    step: Step
    paths: tuple[str, ...]
    existing: int = 0  # beim Verschieben: liegen schon im richtigen Ordner
    targets: tuple[str, ...] = ()  # beim Verschieben: neuer Ort je Datei in `paths`
    skipped: int = 0  # beim Verschieben: fehlende Angabe für das Muster, bleiben liegen
    unmatched: int = 0  # beim Verschieben: keine Regel trifft zu und kein SONST-Ordner
    changes: tuple = ()  # bei der IPTC-Vorlage: iptc_templates.Change je geändertem Feld


@dataclass(frozen=True)
class Preview:
    selected: int
    unavailable: int
    effects: tuple[Effect, ...]

    @property
    def paths(self) -> tuple[str, ...]:
        return tuple(dict.fromkeys(path for effect in self.effects
                                   if effect.step.kind not in FILTERS for path in effect.paths))

    @property
    def moves(self) -> tuple[tuple[str, str], ...]:
        return tuple(pair for effect in self.effects if effect.step.kind == "move"
                     for pair in zip(effect.paths, effect.targets))


FILTERS = ("rating", "filter")
DEFAULT_FILTER = dump_conditions((Condition(),))
DEFAULT_MOVE = dump_move(Move(otherwise="{jahr}/{jahr}-{monat}-{tag}"))
