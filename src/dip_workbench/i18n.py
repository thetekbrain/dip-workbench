"""Sprache der Oberfläche: Deutsch und Englisch.

Der deutsche Text steht im Programm und ist zugleich der Schlüssel für die Übersetzung in `english.py`. Die Sprache
steht ab dem Start fest, sie muss vor dem ersten Import aus `ui` gesetzt sein. Protokollmeldungen bleiben deutsch.
"""

from __future__ import annotations

import os
import re
import sys
from datetime import datetime
from functools import lru_cache

LANGUAGES = {"de": "Deutsch", "en": "English"}
language = os.environ.get("DIP_WORKBENCH_LANG", "de")  # zum Ausprobieren und für Tests
missing: set[str] = set()  # Texte ohne Übersetzung, für die Tests
_COUNTS = ("n", "number", "count", "total")  # welcher Wert über Einzahl und Mehrzahl entscheidet

# Deutsche Einzahl, wo der Text im Programm in der Mehrzahl steht
_ONE = {
    "{n} Dateien nach „{folder}“ verschieben?": "1 Datei nach „{folder}“ verschieben?",
    "{n} Dateien exportieren": "1 Datei exportieren",
    "{n} Dateien an Apple Fotos übergeben.": "1 Datei an Apple Fotos übergeben.",
    "Ort gesetzt für {n} Dateien.": "Ort gesetzt für 1 Datei.",
    "Ort entfernt für {n} Dateien.": "Ort entfernt für 1 Datei.",
    "{n} Dateien umbenennen": "1 Datei umbenennen",
    "{n} Fotos haben für diese Größe zu wenig Auflösung und werden unscharf (unter {dpi} Punkte je Zoll).":
        "1 Foto hat für diese Größe zu wenig Auflösung und wird unscharf (unter {dpi} Punkte je Zoll).",
    "{n} Dateien fehlen oder lassen sich nicht lesen: {names}": "1 Datei fehlt oder lässt sich nicht lesen: {names}",
    "{n} Fotos konnten nicht geladen werden, ihre Felder bleiben leer.":
        "1 Foto konnte nicht geladen werden, sein Feld bleibt leer.",
    "{n} Seiten an den Drucker geschickt": "1 Seite an den Drucker geschickt",
    "{n} Dateien exportiert.": "1 Datei exportiert.",
    "Abgebrochen. {n} Dateien waren schon exportiert.": "Abgebrochen. 1 Datei war schon exportiert.",
    "{n} Dateien konnten nicht exportiert werden.": "1 Datei konnte nicht exportiert werden.",
    "{n} Dateien sind nicht zu finden und fehlen im Export, zum Beispiel weil eine Festplatte nicht verbunden ist.":
        "1 Datei ist nicht zu finden und fehlt im Export, zum Beispiel weil eine Festplatte nicht verbunden ist.",
    "{n} Videos werden unverändert kopiert, mit allen Angaben und dem Aufnahmeort.":
        "1 Video wird unverändert kopiert, mit allen Angaben und dem Aufnahmeort.",
    "{n} Dateien konnten nicht gelesen werden": "1 Datei konnte nicht gelesen werden",
    "{n} Dateien ausgewählt": "1 Datei ausgewählt",
    "{n} Schlagwörter aus der Datei übernehmen": "1 Schlagwort aus der Datei übernehmen",
    "{n} Dateien verschoben": "1 Datei verschoben",
    "{n} Dateien kopiert": "1 Datei kopiert",
    "{count} Kopien markiert": "1 Kopie markiert",
    "Bei {total} geprüften Dateien gibt es nichts zu ergänzen.": "Bei der geprüften Datei gibt es nichts zu ergänzen.",
    "In {n} Dateien schreiben": "In 1 Datei schreiben",
    "{n} Dateien": "1 Datei",
    "{n:n} Dateien": "1 Datei",
    "{shown} von {total} Dateien": "{shown} von 1 Datei",
    "{n} Fotos von der Karte": "1 Foto von der Karte",
    "{n:n} Fotos mit Ort": "1 Foto mit Ort",
    "{n:n} Fotos anzeigen": "1 Foto anzeigen",
    "Bitgleiche Dateien: {n} Gruppen": "Bitgleiche Dateien: 1 Gruppe",
    "Fast gleiche Bilder: {n} Gruppen": "Fast gleiche Bilder: 1 Gruppe",
    "{n} Gruppen fast gleicher Bilder": "1 Gruppe fast gleicher Bilder",
    "{moved} in den Papierkorb gelegt, noch {n} Gruppen": "{moved} in den Papierkorb gelegt, noch 1 Gruppe",
    "„{name}“ bei {n:n} Dateien übernommen": "„{name}“ bei 1 Datei übernommen",
    "„{name}“ bei {n:n} Dateien verworfen": "„{name}“ bei 1 Datei verworfen",
    "{n:n} Fotos und Videos": "1 Foto oder Video",
    "{n:n} benannte Personen": "1 benannte Person",
    "{n:n} Gesichter": "1 Gesicht",
    "{n:n} Dateien mit Sternen oder Farbe": "1 Datei mit Sternen oder Farbe",
    "{n:n} Sammlungen": "1 Sammlung",
    "„{name}“ enthält {n:n} weitere Sammlungen. Sie werden mit gelöscht, die Bilder bleiben.":
        "„{name}“ enthält 1 weitere Sammlung. Sie wird mit gelöscht, die Bilder bleiben.",
    "{n:n} Vorschläge": "1 Vorschlag",
    "{n:n} Schlagwörter": "1 Schlagwort",
    "{n:n} Personen": "1 Person",
    "{n:n} Personen werden ignoriert": "1 Person wird ignoriert",
    "{n} weitere Gesichter zugeordnet": "1 weiteres Gesicht zugeordnet",
    "{n:n} Dateien gibt es nicht mehr.": "1 Datei gibt es nicht mehr.",
    "{n:n} Einträge gelöscht": "1 Eintrag gelöscht",
    "{n} Sterne (Taste {n})": "1 Stern (Taste 1)",
    "{n} Bilder": "1 Bild",
    "{n} Dateien in den Papierkorb": "1 Datei in den Papierkorb",
    "{n} Dateien in den Papierkorb legen?": "1 Datei in den Papierkorb legen?",
    "{changed} von {n} Dateien bekommen einen neuen Namen.": "{changed} von 1 Datei bekommt einen neuen Namen.",
    "{n} von {total} Dateien haben kein Aufnahmedatum, aber eins im Namen.":
        "1 von {total} Dateien hat kein Aufnahmedatum, aber eins im Namen.",
    "„{name}“ bei allen {n:n} angezeigten Dateien übernehmen?": "„{name}“ bei der angezeigten Datei übernehmen?",
    "„{name}“ bei allen {n:n} angezeigten Dateien verwerfen?": "„{name}“ bei der angezeigten Datei verwerfen?",
    "Alle {n:n} Unbekannten ignorieren? Sie tauchen dann nicht mehr auf, auch nicht auf neuen Fotos. Unter "
    "„Ignorierte“ kannst du sie zurückholen.\n\nBenenne vorher, wen du kennst.":
        "Diese unbekannte Person ignorieren? Sie taucht dann nicht mehr auf, auch nicht auf neuen Fotos. Unter "
        "„Ignorierte“ kannst du sie zurückholen.",
}


def system_language(preferred: list[str]) -> str:
    """Erste unterstützte Sprache aus der Liste des Systems, sonst Englisch."""
    for name in preferred:
        if (short := re.split("[-_]", name)[0].lower()) in LANGUAGES:
            return short
    return "en"


def choose(settings, data_dir, preferred: list[str]) -> str:
    """Sprache für diesen Start: die eingestellte, sonst die des Systems.

    Bis 0.6.0 gab es nur Deutsch. Wer DIP Workbench von damals kennt, behält das, bis es jemand umstellt."""
    choice = settings.value("language", "")
    if choice not in (*LANGUAGES, "system"):
        choice = "de" if (data_dir / "catalog.db").exists() else "system"
        data_dir.mkdir(parents=True, exist_ok=True)
        settings.setValue("language", choice)
    if choice != "system":
        tell_mac(choice)
        return choice
    return system_language(preferred)


def tr(text: str, /, **values) -> str:
    """Text in der gewählten Sprache. Platzhalter wie `{n}` werden nur mit Angaben ersetzt."""
    entry: str | tuple[str, str] = text
    if language == "en":
        from .english import TEXTS
        if text in TEXTS:
            entry = TEXTS[text]
        else:
            missing.add(text)
    elif text in _ONE:
        entry = _ONE[text], text
    if isinstance(entry, tuple):
        entry = entry[0 if next(values[c] for c in _COUNTS if c in values) == 1 else 1]
    return entry.format(**values) if values else entry


def when(moment: datetime, time: bool = True, seconds: bool = True) -> str:
    """Datum zum Lesen, mit Uhrzeit."""
    clock = (", %H:%M:%S" if seconds else ", %H:%M") if time else ""
    if language == "en":
        return f"{moment.day} {moment.strftime('%b %Y' + clock)}"  # „14 Dec 2026“ ist überall eindeutig
    return moment.strftime("%d.%m.%Y" + clock)


def decimal(text: str) -> str:
    """Dezimalpunkt durch das Zeichen der Sprache ersetzen."""
    return text if language == "en" else text.replace(".", ",")


@lru_cache(maxsize=512)
def country(name: str) -> str:
    """Land in der gewählten Sprache. Im Katalog stehen die deutschen Namen."""
    if language == "de" or not name:
        return name
    from babel import Locale
    code = next((c for c, german in Locale("de").territories.items() if german == name), "")
    return Locale(language).territories.get(code, name)


def lens(name: str) -> str:
    """Die Bezeichnung, die DIP Workbench für Handylinsen bildet, steht deutsch im Katalog."""
    if language == "de" or not re.fullmatch(r"[\d,]+ mm f/[\d,]+ \((hinten|vorne)\)", name):
        return name
    return name.replace(",", ".").replace("(hinten)", "(back)").replace("(vorne)", "(front)")


def tell_mac(name: str | None) -> None:
    """Sprache der Dialoge, die macOS selbst zeichnet, z. B. beim Öffnen. Nur in der fertigen App.

    Entspricht der Einstellung je App in den Systemeinstellungen. Ohne Angabe gilt wieder die des Systems."""
    if sys.platform != "darwin" or not getattr(sys, "frozen", False):
        return
    import ctypes
    cf = ctypes.CDLL("/System/Library/Frameworks/CoreFoundation.framework/CoreFoundation")
    cf.CFStringCreateWithCString.restype = cf.CFArrayCreate.restype = ctypes.c_void_p
    cf.CFStringCreateWithCString.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_uint32]
    cf.CFArrayCreate.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_long, ctypes.c_void_p]
    cf.CFPreferencesSetAppValue.argtypes = [ctypes.c_void_p] * 3
    cf.CFPreferencesSetAppValue.restype = None

    def string(text: str):
        return cf.CFStringCreateWithCString(None, text.encode(), 0x08000100)  # UTF-8

    value = None
    if name:
        items = (ctypes.c_void_p * 1)(string(name))
        value = cf.CFArrayCreate(None, items, 1, ctypes.addressof(ctypes.c_char.in_dll(cf, "kCFTypeArrayCallBacks")))
    application = ctypes.c_void_p.in_dll(cf, "kCFPreferencesCurrentApplication")
    cf.CFPreferencesSetAppValue(string("AppleLanguages"), value, application)
