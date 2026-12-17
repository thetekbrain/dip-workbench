"""XMP-Begleitdateien abgleichen, ohne fremde Eigenschaften neu aufzubauen."""

from __future__ import annotations

import os
import stat
import tempfile
from dataclasses import dataclass
from pathlib import Path
from xml.dom import Node, minidom

from . import formats, iptc, metadata, sidecars
from .catalog import LABELS, Catalog
from .i18n import tr

COLORS = ("", "Red", "Yellow", "Green", "Blue", "Purple")
_LIMIT = 4_000_000
_RDF = metadata._NS["rdf"]
_LANG = "http://www.w3.org/XML/1998/namespace"


def stars(value: str) -> int:
    return int(value) if value in ("1", "2", "3", "4", "5") else 0


def color(value: str) -> int:
    for number, name in LABELS.items():
        if value.casefold() in (name.casefold(), COLORS[number].casefold()):
            return number
    return 0


def _destination(path: Path, finder: sidecars.Finder) -> Path:
    own = [p for p in finder.own(path) if p.suffix.lower() == ".xmp"]
    shared = [p for p in finder.shared(path) if p.suffix.lower() == ".xmp"]
    if len(own) > 1 or (not own and len(shared) > 1):
        raise ValueError(tr("Mehrere XMP-Dateien passen zu dieser Datei."))
    if own:
        return own[0]
    # Bei gleichem Stamm bleibt die gemeinsame Datei unangetastet.
    if len(finder.media(path)) > 1 or (formats.kind(path) != "raw" and not shared):
        return Path(f"{path}.xmp")
    return shared[0] if shared else path.with_suffix(".xmp")


def _read(path: Path) -> bytes:
    if path.is_symlink() or not path.is_file():
        raise ValueError(tr("Keine reguläre XMP-Datei."))
    with path.open("rb") as stream:
        data = stream.read(_LIMIT + 1)
    if len(data) > _LIMIT or metadata._xmp_root(data) is None:
        raise ValueError(tr("XMP ist unlesbar oder größer als 4 MB."))
    return data


def _properties(data):
    values = metadata.xmp_texts(data)
    if label := metadata.xmp_label(data):
        values["label"] = label
    if tags := metadata._xmp_subjects(data):
        values["keywords"] = sorted(set(tags))
    return values


def _catalog_values(catalog, path):
    info = catalog.info([path]).get(path)
    if not info:
        return {}
    values = catalog.texts([path]).get(path, {})
    flags = catalog.xmp_flags(path)
    if info.rating or (flags & 1 and values.get("imageRating") != "-1"):
        values["imageRating"] = str(info.rating)
    if info.label or flags & 2:
        values["label"] = COLORS[info.label]
    if info.tags or flags & 4:
        values["keywords"] = sorted(info.tags)
    return values


def _packet(values):
    return metadata.xmp_packet(values, values.get("keywords", []), label=values.get("label", ""))


def _children(node):
    return [child for child in node.childNodes if child.nodeType == Node.ELEMENT_NODE]


def _name(tag):
    prefix, name = tag.split(":")
    return metadata._NS[prefix], name


def _remove_value(element, spec):
    """Fremdsprachige Alternativen und unbekannte Unterfelder nicht mit dem Standardtext löschen."""
    if spec and spec.kind == "AltLang":
        items = element.getElementsByTagNameNS(_RDF, "li")
        if items:
            for item in items:
                if item.getAttributeNS(_LANG, "lang") == "x-default":
                    item.parentNode.removeChild(item)
            if element.getElementsByTagNameNS(_RDF, "li"):
                return True
    # Bei unbekannten Erweiterungen im Feld lieber die ganze Datei unverändert lassen.
    allowed = {(_RDF, tag) for tag in ("li", "Alt", "Seq", "Bag", "Description")}

    def allow(field):
        if field and field.kind in iptc.STRUCTURES:
            for part in iptc.STRUCTURES[field.kind].values():
                allowed.add(_name(part.tag))
                allow(part)

    allow(spec)
    for node in [element, *element.getElementsByTagName("*")]:
        if node is not element and (node.namespaceURI, node.localName) not in allowed:
            raise ValueError(tr("Das Feld enthält zusätzliche XMP-Angaben."))
        for attr in node.attributes.values():
            if attr.namespaceURI == "http://www.w3.org/2000/xmlns/":
                continue
            if (attr.namespaceURI, attr.localName) not in allowed | {
                    (_LANG, "lang"), (_RDF, "parseType"), (_RDF, "resource")}:
                raise ValueError(tr("Das Feld enthält zusätzliche XMP-Angaben."))
    element.parentNode.removeChild(element)
    return False


def merge(data: bytes, changes: dict) -> bytes:
    """Nur ausdrücklich geänderte Felder ersetzen. Keine Umwandlung von RAW-Entwicklungseinstellungen."""
    if not data:
        return _packet(changes)
    if metadata._xmp_root(data) is None:
        raise ValueError(tr("XMP ist unlesbar oder größer als 4 MB."))
    doc = minidom.parseString(data)
    rdf = doc.getElementsByTagNameNS(_RDF, "RDF")[0]
    descriptions = [d for d in _children(rdf) if (d.namespaceURI, d.localName) == (_RDF, "Description")
                    and not d.getAttributeNS(_RDF, "about")]
    pending = dict(changes)
    for key, value in changes.items():
        spec = iptc.FIELDS.get(key)
        tag = spec.tag if spec else {"keywords": "dc:subject", "label": "xmp:Label"}[key]
        ns, local = _name(tag)
        for desc in descriptions:
            if desc.hasAttributeNS(ns, local):
                desc.removeAttributeNS(ns, local)
            for element in _children(desc):
                if (element.namespaceURI, element.localName) != (ns, local):
                    continue
                if _remove_value(element, spec):
                    if value:
                        alt = element.getElementsByTagNameNS(_RDF, "Alt")[0]
                        item = doc.createElementNS(_RDF, "rdf:li")
                        item.setAttribute("xmlns:rdf", _RDF)
                        item.setAttributeNS(_LANG, "xml:lang", "x-default")
                        item.appendChild(doc.createTextNode(value))
                        alt.insertBefore(item, alt.firstChild)
                    pending.pop(key, None)
    if packet := _packet(pending):
        fresh = minidom.parseString(packet).getElementsByTagNameNS(_RDF, "Description")[0]
        fresh.setAttribute("xmlns:rdf", _RDF)
        rdf.appendChild(doc.importNode(fresh, deep=True))
    for desc in descriptions:
        if not _children(desc) and all(a.name.startswith("xmlns") or a.name == "rdf:about"
                                       for a in desc.attributes.values()) and not desc.childNodes:
            rdf.removeChild(desc)
    return doc.toxml(encoding="utf-8")


@dataclass
class Plan:
    path: str
    target: Path
    original: bytes
    shared: Path | None
    before: dict
    changes: dict
    conflicts: list[str]
    reading: bool

    def apply(self, catalog: Catalog, *, confirmed=False):
        if self.conflicts and not confirmed:
            raise ValueError(tr("Abweichende Angaben wurden nicht bestätigt."))
        path = Path(self.path)
        if not path.is_file() or self.before != _catalog_values(catalog, self.path):
            raise ValueError(tr("Die Auswahl hat sich inzwischen geändert."))
        if self.reading:
            if _read(self.target) != self.original:
                raise ValueError(tr("Die XMP-Datei wurde inzwischen geändert."))
            catalog.apply_xmp(self.path, self.changes)
            return
        if self.shared and _read(self.shared) != self.original:
            raise ValueError(tr("Die XMP-Datei wurde inzwischen geändert."))
        output = merge(self.original, self.changes)
        if not output:
            return
        if len(output) > _LIMIT or metadata._xmp_root(output) is None:
            raise ValueError(tr("XMP ist unlesbar oder größer als 4 MB."))
        with tempfile.NamedTemporaryFile(dir=self.target.parent, prefix=".dip-", delete=False) as tmp:
            name = Path(tmp.name)
            try:
                tmp.write(output)
                tmp.flush()
                os.fsync(tmp.fileno())
                if self.original and not self.shared:
                    if _read(self.target) != self.original:
                        raise ValueError(tr("Die XMP-Datei wurde inzwischen geändert."))
                    name.chmod(stat.S_IMODE(self.target.stat().st_mode))
                    os.replace(name, self.target)
                else:
                    os.link(name, self.target)  # nie eine inzwischen neu angelegte Datei ersetzen
            finally:
                name.unlink(missing_ok=True)


def prepare(catalog: Catalog, path: str, *, reading=False, field=None, finder=None) -> Plan:
    source = Path(path)
    if not source.is_file() or not formats.kind(path):
        raise ValueError(tr("Die Originaldatei fehlt."))
    target = metadata.sidecar(path) if reading else _destination(source, finder or sidecars.Finder())
    if not target:
        raise ValueError(tr("Keine XMP-Datei gefunden."))
    # Beim Aufteilen einer gemeinsamen Begleitdatei würden sonst alle nicht bearbeiteten Angaben verschwinden.
    shared = None
    if target.exists() or target.is_symlink():
        data = _read(target)
    else:
        shared = metadata.sidecar(path)
        data = _read(shared) if shared else b""
    stored = _properties(data)
    local = _catalog_values(catalog, path)
    if reading:
        proposed, current = dict(stored), local
        if "keywords" in proposed:
            proposed["keywords"] = sorted(set(proposed["keywords"]) | set(local.get("keywords", [])))
        if not color(proposed.get("label", "")):
            proposed.pop("label", None)
    else:
        proposed, current = dict(local), stored
        if field:
            fields = (field,) if isinstance(field, str) else field
            proposed = {key: proposed[key] for key in fields if key in proposed}
    changes = {key: value for key, value in proposed.items()
               if value != current.get(key) and (value or key in current)}
    conflicts = [key for key in changes if key in current and not (
        key == "keywords" and set(current[key]) <= set(changes[key]))]
    return Plan(path, target, data, shared, local, changes, conflicts, reading)
