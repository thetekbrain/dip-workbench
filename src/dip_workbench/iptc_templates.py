"""Änderungen aus einer IPTC-Vorlage für die Vorschau vorbereiten."""

import json
from dataclasses import dataclass

from . import iptc, metadata

FIELDS = ("creator", "copyright", "creatorContactInfo", "usageTerms")


@dataclass(frozen=True)
class Change:
    path: str
    field: str
    before: str
    after: str
    catalog_value: str | None


def _same(field: str, before: str, after: str) -> bool:
    if field == "creatorContactInfo" and before and after:
        return json.loads(before) == json.loads(after)
    return before == after


def plan(catalog, paths: list[str], values: dict[str, str]) -> list[Change]:
    wanted = {field: values[field] for field in FIELDS if values.get(field)}
    known = catalog.texts(paths)
    changes = []
    for path in dict.fromkeys(paths):
        stored = known.get(path, {})
        from_file = metadata.read(path).texts if wanted.keys() - stored.keys() else {}
        for field, after in wanted.items():
            before = stored.get(field, from_file.get(field, ""))
            if not _same(field, before, after):
                changes.append(Change(path, field, before, after, stored.get(field)))
    return changes


def display(field: str, value: str, translate) -> str:
    if field != "creatorContactInfo":
        return value
    spec = iptc.FIELDS[field]
    return "\n\n".join("\n".join(f"{translate(part.label)} – {record[key]}"
                                  for key, part in iptc.STRUCTURES[spec.kind].items() if record.get(key))
                       for record in json.loads(value))
