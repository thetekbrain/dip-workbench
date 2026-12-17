import ast
import json
import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import pytest

from dip_workbench import batch, i18n, iptc, keywords, metadata
from dip_workbench.catalog import LABELS
from dip_workbench.english import KEYWORDS, TEXTS
from dip_workbench.ui.grid import SORTS

SOURCE = Path(i18n.__file__).parent
# Diese Texte stehen in Variablen und werden erst beim Anzeigen übersetzt
_FIELDS = set(re.findall(r'(?:fields|out)\["(.+?)"\]', (SOURCE / "metadata.py").read_text())) | {
    *metadata.TEXTS.values(), *(spec.label for group in iptc.STRUCTURES.values() for spec in group.values())}
DYNAMIC = {*LABELS.values(), *SORTS, *batch.POSITIONS, *_FIELDS, *(t.name for t in batch.TEMPLATES)}


def _used() -> set[str]:
    found = set()
    for path in SOURCE.rglob("*.py"):
        for node in ast.walk(ast.parse(path.read_text())):
            if isinstance(node, ast.Call) and ast.unparse(node.func) == "tr" and isinstance(node.args[0], ast.Constant):
                found.add(node.args[0].value)
    return found


def test_every_text_is_translated():
    used = _used() | DYNAMIC
    assert not used - TEXTS.keys(), "ohne Übersetzung"
    assert not TEXTS.keys() - used, "nicht mehr gebraucht"
    assert not i18n._ONE.keys() - used, "deutsche Einzahl ohne Text"
    assert KEYWORDS.keys() <= keywords.LABELS.keys()


def test_placeholders_match():
    def names(text):
        return set(re.findall(r"\{(\w+)", text))
    for german, english in TEXTS.items():
        if german.startswith("Platzhalter:"):
            continue
        several = english[1] if isinstance(english, tuple) else english
        assert names(several) == names(german), german
        if isinstance(english, tuple):
            assert names(english[0]) <= names(german) and names(german) & set(i18n._COUNTS), german
            assert german in i18n._ONE, german  # auch deutsch die Einzahl


def test_no_text_bypasses_the_translation():
    """Deutsche Texte in der Oberfläche stehen immer in tr(…). Ausnahme: Protokoll und Schlüssel."""
    wrong = []
    for path in sorted((SOURCE / "ui").glob("*.py")):
        tree = ast.parse(path.read_text())
        fine = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant):
                fine.add(id(node.value))
            if isinstance(node, ast.Call) and (ast.unparse(node.func) == "tr"
                                               or ast.unparse(node.func).startswith("log.")):
                fine |= {id(n) for a in node.args for n in ast.walk(a)}
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in fine \
                    and node.value not in DYNAMIC and "<svg" not in node.value \
                    and re.search(r"[äöüßÄÖÜ„…]|[a-zäöü]{3,} [a-zäöü]{3,}", node.value):
                wrong.append(f"{path.name}:{node.lineno} {node.value!r}")
    assert not wrong, "\n".join(wrong)


def test_language_choice(tmp_path):
    from PySide6.QtCore import QSettings

    def settings(name):
        (tmp_path / name).mkdir(exist_ok=True)
        return QSettings(str(tmp_path / name / "settings.ini"), QSettings.Format.IniFormat), tmp_path / name
    assert i18n.system_language(["de-AT", "en-US"]) == "de" and i18n.system_language(["en-US", "de-DE"]) == "en"
    assert i18n.system_language(["fr-FR", "de-DE"]) == "de" and i18n.system_language(["fr-FR"]) == "en"
    new, folder = settings("neu")
    assert i18n.choose(new, folder, ["en-US"]) == "en" and new.value("language") == "system"
    (folder / "catalog.db").touch()  # beim nächsten Start gibt es den Katalog, die Wahl bleibt
    assert i18n.choose(new, folder, ["en-US"]) == "en" and i18n.choose(new, folder, ["de-DE"]) == "de"
    old, folder = settings("alt")
    (folder / "catalog.db").touch()  # von 0.6.0 oder früher: bleibt deutsch
    assert i18n.choose(old, folder, ["en-US"]) == "de"
    old.setValue("language", "en")
    assert i18n.choose(old, folder, ["de-DE"]) == "en"


def test_counts_dates_and_places(monkeypatch):
    moment = datetime(2026, 12, 4, 9, 5, 7)
    phone = "6,8 mm f/1,8 (hinten)"
    assert i18n.tr("{n} Dateien", n=1) == "1 Datei" and i18n.tr("{n} Dateien", n=3) == "3 Dateien"
    assert i18n.when(moment) == "04.12.2026, 09:05:07" and i18n.lens(phone) == phone
    monkeypatch.setattr(i18n, "language", "en")
    i18n.country.cache_clear()
    assert i18n.tr("{n} Dateien", n=1) == "1 file" and i18n.tr("{n} Dateien", n=0) == "0 files"
    assert i18n.when(moment) == "4 Dec 2026, 09:05:07" and i18n.when(moment, False) == "4 Dec 2026"
    assert i18n.country("Österreich") == "Austria" and i18n.country("Nirgendwo") == "Nirgendwo"
    assert i18n.lens(phone) == "6.8 mm f/1.8 (back)" and i18n.lens("XF35mmF2 R WR") == "XF35mmF2 R WR"
    i18n.country.cache_clear()


def test_name_patterns_in_both_languages(monkeypatch):
    source = batch.Source("/x/Bild.jpg", datetime(2024, 5, 17, 14, 30), True, "X-T5")
    german = "{datum}_{zeit:kurz}_{tagnr:3}_{kamera}_{name}_{n:2}"
    english = "{date}_{time:short}_{daynr:3}_{camera}_{name}_{n:2}"
    expected = "2024-05-17_143000_001_X-T5_Bild_01"
    assert batch.expand_pattern(german, source, batch.Numbers()) == expected
    assert batch.expand_pattern(english, source, batch.Numbers()) == expected
    assert batch.localize(english) == german
    monkeypatch.setattr(i18n, "language", "en")
    assert batch.localize(german) == english and batch.localize("{unbekannt}") == "{unbekannt}"


def test_keywords_are_known_in_both_languages():
    assert keywords.KEYS["hund"] == keywords.KEYS["dog"] == "dog"
    for labels in (keywords.LABELS, keywords.ENGLISH):
        assert len({label.casefold() for label in labels.values()}) == len(labels)


def test_english_window(tmp_path):
    result = subprocess.run([sys.executable, Path(__file__).parent / "english_window.py", tmp_path], text=True,
                            capture_output=True, timeout=120,
                            env={**os.environ, "DIP_WORKBENCH_LANG": "en", "QT_QPA_PLATFORM": "offscreen"})
    assert result.returncode == 0, result.stderr[-3000:]
    report = json.loads(result.stdout.splitlines()[-1])
    assert report["found"] == [] and report["missing"] == []
    assert report["checked"] > 250
    assert report["wide"] <= 1280 and report["hint"] and report["cut"] == []
    assert report["template"] == "Date and time" and report["places"] == ["Germany"]
