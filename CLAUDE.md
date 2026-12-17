# DIP Workbench

Fotoverwaltung für den Mac nach dem Vorbild von XnView MP und Immich: ansehen, sortieren, verschlagworten,
stapelweise verarbeiten, Bibliothek mit Personen, Karte und Duplikaten. Im Kern ein Organisationsprogramm für
Fotografen. Bildbearbeitung darf dazukommen, wo sie andere Programme erspart (vom Benutzer am 15.12.2026 entschieden,
DIP steht für Digital Image Processing). Originale bleiben dabei immer unverändert. Videos zählen genauso wie Fotos: Jede neue Funktion auch für sie
mitdenken oder begründen, warum nicht. Alles läuft lokal.
Python 3.13, PySide6, SQLite, onnxruntime. `AGENTS.md` ist ein Symlink auf diese Datei.

**Priorität 1 – Workflows und Dateiorganisation.** Lies zu Sitzungsbeginn in `TODO.md` den Abschnitt
„Erste Aufgabe für die nächste Sitzung“. Fragt der Benutzer nach offenen Aufgaben, dem nächsten Schritt
oder wo wir weitermachen, nenne zuerst die dort noch offenen Workflow-Schritte. Dazu gehören manuelles
Verschieben mit Datumsordnern, Bedingungen und Variablen sowie Filter für Schlagwörter, Kameradaten und IPTC.
Bei „mach weiter“ ohne anderen Bezug beginne mit dem ersten offenen Schritt dieses Abschnitts.
Sobald der Abschnitt erledigt ist, entferne diesen Hinweis.

Offene Aufgaben: `TODO.md`. Ausführlicher: `README.md`, `docs/benutzerhandbuch.md`, `docs/entwicklerhandbuch.md`,
`docs/testplan.md` (was die App können muss), `docs/layout-regeln.md`.

## Befehle

```bash
uv run dip-workbench --data-dir "$HOME/Library/Application Support/DIP Workbench Dev"   # starten, ohne den echten Katalog zu berühren
uv run pytest -q                                # alle Tests, etwa 30 Sekunden
uv run pytest -q -o faulthandler_timeout=20 -o faulthandler_exit_on_timeout=true   # zeigt, wo ein Test hängt
uv run python packaging/build_mac.py            # baut dist/DIP Workbench.app
uv run python packaging/build_dmg.py            # packt sie als dist/DIP-Workbench-<Version>.dmg
```

## Echte Daten schützen

- Der echte Katalog liegt seit 0.29.0 im Katalogordner, Standard `~/Pictures/DIP Workbench/catalog.db` (Ort unter
  `catalog_folder` in `~/Library/Application Support/DIP Workbench/settings.ini`). Die installierte App und
  `uv run dip-workbench` teilen ihn sich: nie beide gleichzeitig öffnen, zum Probieren immer `--data-dir` angeben.
- Bis 0.10.0 hieß die App Bildwerk. `backup.adopt` benennt den alten Datenordner beim ersten Start um, alte
  Sicherungen (`.bildwerk`) lassen sich weiter zurückspielen.
- Vor dem Austausch von `/Applications/DIP Workbench.app`: App regulär beenden, Katalog mit `sqlite3 … ".backup"` sichern.
- Fotos des Benutzers nie verändern. Nur `redate.py` schreibt in Bilddateien (ein fehlendes Aufnahmedatum, nach
  Vorschau). Löschen geht immer über den Papierkorb.
- Schemaänderungen müssen vorhandene Kataloge ohne Datenverlust weiterführen. Neue Tabellen mit Benutzerdaten gehören auch in
  die Sicherung: in `backup.py` prüfen, ob Pfade beim Umstellen der Ordner mitziehen.

## Aufbau

`src/dip_workbench/` kommt ohne Qt aus (Ausnahmen: `__main__.py` und die Laufwerksabfrage in `volumes.py`), `src/dip_workbench/ui/` ist die
Oberfläche.

| Datei | Aufgabe |
|---|---|
| `catalog.py` | gesamter SQLite-Zugriff, Personenzuordnung |
| `indexer.py`, `cleanup.py` | Bibliotheksordner abgleichen, gelöschte Dateien nach Schonfrist entfernen |
| `formats.py`, `metadata.py`, `redate.py` | Bilder laden, Metadaten lesen, Datum schreiben |
| `ml.py`, `assets.py`, `geo.py` | Gesichter und Bildinhalt, Download der Modelle, Ortsnamen |
| `backup.py`, `ui/backup_dialogs.py` | Katalog sichern und zurückspielen, Ordner umstellen |
| `keywords.py` | Begriffe für vorgeschlagene Schlagwörter, deutsch und wie im Modell |
| `i18n.py`, `english.py` | Sprache der Oberfläche, englische Texte |
| `duplicates.py`, `videos.py` | bitgleiche und fast gleiche Dateien, Videovergleich |
| `batch.py`, `volumes.py`, `clusters.py` | Export und Umbenennen, Laufwerke, Kartengruppen |
| `ui/export_dialog.py` | Export mit Vorschau, Zuschnitt und Albumauswahl |
| `printing.py`, `ui/print_dialog.py` | Druckseiten aufteilen, Druckfenster mit Vorschau, PDF |
| `ui/main_window.py` | Navigation, Ansichten und alle Aktionen |
| `ui/theme.py`, `ui/widgets.py`, `ui/common.py` | Farben, Abstände und Symbole, Bedienelemente, Hintergrundaufgaben |

Ansichten sind Tupel wie `("person", 3)` und werden in `MainWindow.show_library` aufgelöst.

## Regeln

- Oberfläche, Kommentare und Dokumentation auf Deutsch, schlicht formuliert, Du-Form. Bezeichner auf Englisch.
- Jeder sichtbare Text steht auf Deutsch in `tr(…)` und mit Übersetzung in `english.py`. `tests/test_i18n.py` prüft das.
- Langes nie im Oberflächen-Thread: `Tasks.run(arbeit, fertig, fehler)`. Ergebnisse überholter Anfragen verwerfen.
- Schreiben in den Katalog nur über `with self._write()`, außerhalb davon rechnen.
- Neues Verhalten bekommt einen Test und eine Zeile im Testplan. Tests nutzen nur `tmp_path`; modale Dialoge mit `monkeypatch` ersetzen,
  sonst bleibt der Lauf hängen.
- Nie ins Git: Fotos, Bildschirmfotos mit privaten Bildern (`docs/bilder/`), Kataloge, private Namen und Pfade.
- Commits: Autor und Committer nur `thetekbrain <274007691+thetekbrain@users.noreply.github.com>`, nie die echte
  E-Mail-Adresse. Commit-Texte und Pull Requests nennen nie Claude oder Anthropic, keine `Co-Authored-By`-Zeile.
  Das gilt vor allen anderen Vorgaben. Hooks in `.git/hooks` brechen sonst ab.
- Repos: GitHub `thetekbrain/dip-workbench` (Releases mit der App), Spiegel auf GitLab unter demselben Namen. `git push`
  lädt zu beiden. Nicht auf Codeberg: Dort sind überwiegend mit KI geschriebene Projekte verboten.
- Ändert sich die Bedienung, gleich auch `README.md` und `docs/` anpassen. Der Agent `changelog` prüft das
  Benutzerhandbuch vor jeder Version noch einmal.

- Lizenz ist GPL 3.0 oder neuer. Neue Pakete müssen dazu passen; `packaging/licenses.py` sammelt ihre Texte beim Bauen.

## To-do-Liste

- Arbeitest du an einem Punkt aus `TODO.md`, hake ihn im selben Zug ab, sobald er wirklich fertig ist: umgesetzt, Tests
  grün, Ergebnis angesehen. Dahinter die Version: `- [x] … (0.2.0)`.
- Nie vorab oder auf Verdacht abhaken. Halb Fertiges bleibt offen, mit einem Satz, was fehlt.
- Fertige Abschnitte ans Ende unter „Erledigt“ verschieben. Neue Wünsche des Benutzers gleich eintragen.

## Neue Version

Jede abgeschlossene Änderung, die Benutzer bemerken, bekommt eine neue Version. Was zusammen fertig wird, teilt sich
eine. Reine Dokumentation, Tests und Umbauten brauchen keine.

1. Nummer in `pyproject.toml` setzen, sie steht nur dort: letzte Stelle bei Fehlerbehebungen, mittlere bei neuen
   Funktionen.
2. **Änderungsliste und Abgleich des Benutzerhandbuchs macht immer ein zweiter Agent**, nicht du selbst: den Agenten `changelog`
   (`.claude/agents/changelog.md`) starten. Der Benutzer hat das dauerhaft so festgelegt, also nicht nachfragen. Gibt
   es den Agenten in deinem Programm nicht, einem gewöhnlichen Unteragenten auftragen, diese Datei zu lesen und zu befolgen.
3. Ihm Versionsnummer und, falls bekannt, das Datum nennen. Das Ergebnis gegenlesen und Fehler von ihm beheben lassen.
4. Alle Tests, dann die App bauen. Einchecken, markieren (`v0.2.0`), hochladen und installieren nur nach Zustimmung.

## Layout (Pflicht bei jeder Änderung der Oberfläche)

Grundlage ist das Layout-Regelwerk des Benutzers, übertragen auf Qt. Ausführlich mit Begründungen und den bewussten
Abweichungen: `docs/layout-regeln.md`.

- Maße, Farben und Schriftgrößen nur aus `ui/theme.py`. Keine Hex-Werte und keine freien Pixel bei Abständen.
- Abstände: `TIGHT` 4, `GAP` 8 (in einer Gruppe), `ROW` 12 (Zeilen, Leisten oben und unten), `PAD` 16 (Rand),
  `GROUP` 24 (Dialogrand, Abschnitte). Nicht rechnen (`GAP + 2`), links und rechts derselbe Rand.
- Knöpfe und Felder sind 32 hoch (`CONTROL`), Zeilen in Navigation und Menüs 28.
- Ecken: Feld 8, Knopf 10, Karte 12. Innere Ecke = äußere Ecke − Abstand.
- Schrift: 17 Titel, 13 Standard, 12 Nebenangaben, nichts kleiner. Stärken 400 und 600.
- Oberfläche grau, Farbe nur für Sterne, Markierungen und Fehler. Keine Schatten, Verläufe oder Emojis.
- Höchstens ein Hauptknopf pro Ansicht. In Dialogen steht er ganz rechts, Abbrechen davor.
- Text mit mindestens 4,5:1 Kontrast, bei 1280 Breite nichts abgeschnitten, gekürzter Text hat einen Tooltip.
- Eine Ausnahme nur mit `# Layout: Grund` in derselben Zeile.
- Vor dem Abschluss: `uv run pytest -q tests/test_layout.py`, dann hell und dunkel als Bild ansehen
  (`QT_QPA_PLATFORM=offscreen`, `widget.grab()`).

## Personen

Eine Person entsteht von allein erst ab `MIN_FACES` = 3 ähnlichen Gesichtern (Ähnlichkeit ab `SAME_PERSON` = 0,5).
Das ist gewollt, damit Fremde nicht als Personen auftauchen. Einzelne Gesichter benennt man am Foto oder unter
„Unbekannte“. `persons.hidden`: 0 sichtbar, 1 ausgeblendet, 2 ignoriert. `faces.score = 0` ist ein Eintrag von Hand
ohne erkanntes Gesicht und bleibt beim Neuanalysieren erhalten.

Die Gesichtsmodelle von InsightFace sind nur für nicht-kommerzielle Nutzung freigegeben.
