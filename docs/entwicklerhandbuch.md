# DCIM Toolbox: Entwicklerhandbuch

Für alle, die am Quelltext arbeiten. Wie sich das Programm bedient, steht im [Benutzerhandbuch](benutzerhandbuch.md). Maßgeblich ist immer der Quelltext. Zahlenwerte sind hier mit dem Namen der Konstante genannt, damit du sie dort nachschlagen kannst.

## Inhalt

- [Einrichten und starten](#einrichten-und-starten)
- [Aufbau](#aufbau)
- [Datenfluss](#datenfluss)
- [Datenbank](#datenbank)
- [Nebenläufigkeit](#nebenläufigkeit)
- [Gesichtserkennung](#gesichtserkennung)
- [Suche nach Bildinhalten](#suche-nach-bildinhalten)
- [Duplikatsuche](#duplikatsuche)
- [Laufwerke](#laufwerke)
- [Fehlende Dateien](#fehlende-dateien)
- [Dateien ändern](#dateien-ändern)
- [Theme und Abstände](#theme-und-abstände)
- [Sprachen](#sprachen)
- [Zwischenspeicher](#zwischenspeicher)
- [Tests](#tests)
- [Bauen und signieren](#bauen-und-signieren)
- [Vorgeschlagene Schlagwörter](#vorgeschlagene-schlagwörter)
- [Lizenzen der Modelle und Daten](#lizenzen-der-modelle-und-daten)
- [Anleitungen](#anleitungen)
- [Ablauf mit Agenten](#ablauf-mit-agenten)
- [Bekannte Grenzen](#bekannte-grenzen)

## Einrichten und starten

Voraussetzung ist [uv](https://docs.astral.sh/uv/). `.python-version` legt Python 3.13 fest, `pyproject.toml` erlaubt 3.12 bis 3.14. `uv run` richtet die Umgebung in `.venv` ein. Die genauen Paketversionen stehen in `uv.lock`.

Zum Entwickeln immer einen eigenen Datenordner angeben:

```bash
uv run dcim-toolbox --data-dir "$HOME/Library/Application Support/DCIM Toolbox Dev"
uv run dcim-toolbox --data-dir "$HOME/Library/Application Support/DCIM Toolbox Dev" ~/Testbilder
uv run dcim-toolbox --help
```

Ohne `--data-dir` öffnet das Programm den echten Katalog des angemeldeten Benutzers. Die installierte App und der Start über `uv run` teilen ihn sich. Nie beide gleichzeitig öffnen.

| Inhalt | Ohne `--data-dir` (macOS) | Mit `--data-dir X` |
|---|---|---|
| `settings.ini`, `models/`, `Journale/` | `~/Library/Application Support/DCIM Toolbox` | `X` |
| `catalog.db`, `Miniaturen/`, `backups/` (Katalogordner) | `~/Pictures/DCIM Toolbox` oder `catalog_folder` in `settings.ini` | `X`, außer `catalog_folder` ist gesetzt |
| `tiles/` | `~/Library/Caches/DCIM Toolbox` | `X/cache` |

`__main__._catalog_dir` bestimmt den Katalogordner. Fehlt `catalog_folder`, zieht `catalog_folder.adopt` beim ersten Start `catalog.db` aus dem Datenordner um (geprüfte Kopie, das Original bleibt als `catalog vor dem Umzug.db`), dazu `backups/` und die Miniaturen aus `~/Library/Caches`, wenn ein Umbenennen reicht. Scheitert das, etwa weil die App noch läuft, bleibt der Katalog für diesen Start im Datenordner. Steht `catalog_folder` in den Einstellungen und fehlt der Ordner, fragt `ui/catalog_dialogs.ask_unreachable`. Zur Laufzeit verschiebt **Datei → Katalog verschieben …** über `catalog_folder.move` und `Catalog.move_to`. Die offene Verbindung wechselt dabei in einem Zug, die Miniaturen ziehen mit `Thumbnails.move_to` im Hintergrund nach. Beim Zurückspielen wird `catalog_folder` nicht übernommen.

Ohne Bibliotheksordner startet die App mit der Begrüßung (`ui/welcome.py`), sonst mit „Alle Medien“. Ein Ordner als Argument wird gleich danach geöffnet. Unter „Ordner“ ist bei einem neuen Katalog `~/Pictures` vorgemerkt, gelesen wird er erst beim Wechsel dorthin. Einen anderen Startordner legst du vorher in `settings.ini` fest:

```ini
[General]
folder=/tmp/testbilder
```

Umgebungsvariablen:

| Variable | Wirkung |
|---|---|
| `DCIM_TOOLBOX_LOG` | Protokollstufe, zum Beispiel `INFO` oder `DEBUG`. Vorgabe ist `WARNING`. |
| `QT_QPA_PLATFORM=offscreen` | Qt ohne sichtbares Fenster |
| `DCIM_TOOLBOX_SHOT` | Nur in Tests: Pfad oder Pfadanfang für Bildschirmfotos |

## Aufbau

`src/dcim_toolbox/` enthält die Logik, `src/dcim_toolbox/ui/` die Oberfläche. Die Logik kommt ohne Qt aus. Ausnahmen sind `__main__.py` und die Laufwerksabfrage für Windows in `volumes.py`.

### Logik

| Datei | Verantwortung |
|---|---|
| `__main__.py` | Argumente, `QApplication`, Pfade, Dateien vom Finder (`FileOpen`) |
| `catalog.py` | Gesamter SQLite-Zugriff, Schema, Migrationen, Personenzuordnung |
| `indexer.py` | Ordner durchsuchen (`scan`) und Bibliothek erfassen (`run`) |
| `cleanup.py` | Fehlende Dateien erkennen und nach einer Frist entfernen |
| `formats.py` | Dateiarten (`kind`), alle Formate als aufrechtes sRGB-Bild laden |
| `keywords.py` | Begriffe für vorgeschlagene Schlagwörter |
| `xmp.py`, `ui/xmp_sync.py` | Begleitdateien lesen, Änderungen planen, Konflikte bestätigen und einzelne XMP-Eigenschaften ersetzen |
| `iptc.py`, `ui/iptc_editor.py` | Feldnamen und XMP-Strukturen nach IPTC 2025.1, Eingabe wiederholbarer Angaben |
| `metadata.py` | EXIF, IPTC, XMP und Videoangaben lesen, Datum bestimmen, EXIF für Exporte bereinigen |
| `redate.py` | Fehlendes Aufnahmedatum in JPEG, MP4, M4V und MOV schreiben, auf ausdrücklichen Wunsch auch ein korrigiertes in JPEG und TIFF |
| `ml.py` | Gesichter, CLIP, Fingerabdruck für ähnliche Bilder |
| `assets.py` | Adressen, Größen, Prüfsummen und Download der Zusatzdaten |
| `geo.py` | Koordinaten offline in Orte übersetzen |
| `duplicates.py` | Bitgleiche und fast gleiche Dateien finden, eine Empfehlung begründen |
| `videos.py` | Fingerabdrücke von Videos berechnen und gegeneinander verschoben vergleichen |
| `peaking.py` | Scharfe Kanten finden, ohne Qt |
| `batch.py` | Export, Namensmuster, Umbenennen, Kopieren und Verschieben |
| `organize.py` | Dateien nach einem Ordnermuster verschieben, etwa nach Aufnahmedatum |
| `sidecars.py` | Begleitdateien (XMP, ARP, Sprachnotizen …) finden und in der richtigen Reihenfolge mitnehmen |
| `remediation/moves.py` | Sicheres Verschieben mit Journal, Wiederanlauf und Rücknahme. Darüber laufen Organisieren, „Verschieben nach …“ und Einsortieren |
| `remediation/sorting.py`, `inbox.py`, `ingest.py` | Ins Archiv einsortieren, Import-Seite aufteilen, Speicherkarten einlesen |
| `archive/` | Archive registrieren und prüfen, Befunde, „So lassen“, Baseline und Berichte. Schreibt nichts ins Archiv |
| `timing/` | Zeitzonen, Uhrenversatz und fehlende Orte prüfen, Korrekturen im Katalog |
| `migration/` | Daten aus DIP Revisor und Revisor übernehmen, nur lesend |
| `cli.py` | `dcim-toolbox-cli`: Archive prüfen und Berichte ausgeben |
| `identity.py` | Name der App, Paketname und Bundle-ID |
| `printing.py` | Druckseiten aufteilen, Ausschnitt, Auflösung, Bilder für den Druck laden |
| `volumes.py` | Laufwerk zu einem Pfad bestimmen, Laufwerke auflisten |
| `clusters.py` | Fotos auf der Karte je Zoomstufe gruppieren |
| `i18n.py` | Sprache bestimmen, `tr`, Datum, Länder und Linsen je Sprache |
| `english.py` | Englische Texte und Schlagwörter |

### Oberfläche

| Datei | Verantwortung |
|---|---|
| `main_window.py` | Navigation, Ansichten, Menüs und alle Aktionen |
| `grid.py` | `FileModel`, `FilterModel` (Filter, Sortierung), Darstellung der Miniaturen |
| `viewer.py` | Einzelansicht, Gesichtsrahmen, Video, Vergleich, `ImageLoader` |
| `peaking.py` | Scharfe Kanten im Hintergrund berechnen und als Masken bereithalten |
| `panels.py` | Info-Bereich und Personenübersicht |
| `review.py` | Fast gleiche Bilder gegenüberstellen |
| `map_view.py` | Weltkarte, kleine Karte, Kartenkacheln |
| `tags_page.py` | Schlagwörter als Kacheln |
| `export_dialog.py` | Export: Vorschau mit Zuschnitt, voraussichtliche Dateigröße, ganze Sammlungen |
| `print_dialog.py` | Drucken: Seitenvorschau, Papier des Druckers, Druck und PDF |
| `dialogs.py` | Umbenennen, Datum schreiben, Downloads, Bibliotheksordner |
| `thumbs.py` | Miniaturen erzeugen und zwischenspeichern |
| `common.py` | `Tasks` für Hintergrundarbeit, Umwandlung nach `QImage` |
| `theme.py` | Farben, Stylesheet, Symbole, Abstände |
| `widgets.py` | Kleine Bedienelemente wie `IconButton`, `Chip`, `FlowLayout` |

### Ansichten sind Tupel

`MainWindow._view` beschreibt die aktuelle Bibliotheksansicht, zum Beispiel `("all",)`, `("period", "2024-07")` oder `("person", 3)`. Das leere Tupel steht für den Ordnermodus. `show_library(view)` löst das Tupel in einem `match` auf. Dadurch kann `reload()` jede Ansicht neu aufbauen.

Die meisten Ansichten landen über `_show_paths` im gemeinsamen Raster. Personen, Schlagwörter, Karte und Gegenüberstellung haben eigene Seiten im `QStackedWidget` `self.pages`.

`targets()` liefert die Dateien, auf die eine Aktion wirkt: im Raster die Auswahl, in der Einzelansicht das gezeigte Bild, auf allen anderen Seiten nichts.

## Datenfluss

### Ordnermodus

`open_folder` liest einen Ordner direkt vom Datenträger. `indexer.scan` und `make_items` laufen im Hintergrund, danach füllt `FileModel.set_items` das Raster und ergänzt Angaben aus dem Katalog. Die Dateien werden dadurch nicht in den Katalog eingetragen. Das geschieht erst über die Bibliothek oder sobald jemand eine Angabe vergibt (siehe „Angaben ohne Datei“).

Ein `QFileSystemWatcher` beobachtet den geöffneten Ordner, aber nicht seine Unterordner.

### Bibliothek abgleichen

`start_index` läuft 1,5 Sekunden nach dem Start, nach Änderungen an den Bibliotheksordnern, nach einem Download und auf Befehl. Läuft schon ein Abgleich, wird er angehalten und neu begonnen (`_index_again`).

```text
Bibliotheksordner (roots)
   │  indexer.scan: ohne versteckte Dateien, nur bekannte Endungen
   ▼
cleanup.mark: fehlende Dateien ausblenden, wieder vorhandene einblenden
   │
   ▼  je Datei: indexer._index_file
Catalog.ensure ──► metadata.read ──► save_gear, save_metadata
   │                 formats.load (1440 px) ──► difference_hash
   │                                       ├──► FaceModel.analyze ──► save_faces
   │                                       └──► ClipModel.embed_image ──► save_clip
   ▼  nach allen Dateien
assign_persons ──► assign_places ──► cleanup.purge_expired
   │
   ▼  im Oberflächen-Thread
_index_finished: Baum, Raster, Info-Bereich und offene Seite auffrischen
```

Wichtige Regeln:

- `Catalog.ensure` vergleicht Größe und Änderungszeit. Haben sie sich geändert, setzt es die Analyse zurück.
- Kennt der Katalog den Pfad nicht, sucht `ensure` einen Eintrag mit gleichem Namen, gleicher Größe und gleicher Änderungszeit, dessen Datei nicht mehr da ist. Dieser Eintrag wandert mit. So überleben Angaben ein Verschieben im Finder. „Nicht da“ heißt: Das System meldet ausdrücklich, dass es sie nicht gibt, und ihr Laufwerk ist verbunden, oder der Eintrag ist schon als fehlend vermerkt.
- Fehlt das Laufwerk des Originals oder lässt es sich nicht prüfen, behält es seinen Eintrag. Die neue Datei bekommt einen eigenen mit einer Kopie aller Angaben: die ganze Zeile aus `files`, jede Tabelle mit `file_id` und `kept_pairs`. Neue Tabellen mit `file_id` sind damit von selbst dabei.
- `index_state` sagt, welche Schritte noch fehlen. Wird ein Modell später geladen, holt der nächste Abgleich nur dessen Teil nach.
- Gesichter sucht DCIM Toolbox bei `kind` `image` und `raw`. Fingerabdruck und CLIP-Vektor entstehen für alle Arten, bei Videos aus einem Einzelbild.
- Eine defekte Datei beendet den Lauf nicht. Der Fehler steht im Protokoll.
- Nur ein vollständiger Lauf löscht abgelaufene Einträge.

### Angaben ohne Datei

Sterne, Farbe, Drehung, Schlagwörter, Bildtexte, IPTC-Vorlage, XMP-Werte, Sammlungen, Personen und `keep_all` brauchen die Datei nur, wenn sie noch nicht erfasst ist oder als fehlend gilt. Ist eine als fehlend vermerkte Datei nicht erreichbar, wird die Angabe gespeichert und der Eintrag bleibt ausgeblendet.

`ensure` selbst verlangt die Datei immer und wirft sonst einen OSError, auch bei erfassten. Darauf verlassen sich der Abgleich und `inbox.discard`. Der Abgleich sieht außerdem nach jedem Lesen nach, ob die Datei noch da ist, bevor er das Gelesene speichert.

Alle diese Wege und `ensure` arbeiten in zwei Schritten (`_with_ids`):

1. `_look_up` fragt vor der Katalogsperre die Dateien ab und, nur bei einem fehlenden Kandidaten, ob sein Laufwerk eingehängt ist (`volumes.connected`).
2. `_file_id` bestimmt unter der Sperre die IDs aus dem aktuellen Stand, ohne auf Dateien oder Laufwerke zuzugreifen. Passt das Abgefragte nicht mehr dazu, folgt `_Stale`, und beide Schritte laufen noch einmal, höchstens `ATTEMPTS`-mal. Danach kommt ein OSError, und nichts ist geschrieben.

Stehen alter und neuer Pfad zusammen in der Liste, wandert der Eintrag zum neuen, und beide Pfade bekommen dieselbe ID. Jede Angabe trifft ihn einmal: `turn` dreht je ID, die IPTC-Vorlage vergleicht je Eintrag und Feld.

Wer die Sperre schon hält, wie `execute_workflow`, ruft `_look_up` vorher auf und gibt das Ergebnis als `found` weiter.

### Anzeige

1. Eine Katalogmethode liefert Pfade.
2. `_load` erhöht `_request`, verwirft offene Miniaturen und startet `make_items` im Hintergrund. Dateien, die es nicht gibt, fallen dabei weg.
3. `done` prüft, ob die Anfrage noch aktuell ist, und setzt das Modell.
4. Beim Zeichnen meldet das Raster mit `Thumbnails.request_grid` die sichtbaren Dateien und die der nächsten zwei Bildschirmseiten in Scrollrichtung. Im Pool liegen nur so viele Aufträge, wie Threads frei sind, Vorausladen belegt höchstens die Hälfte. Ein neuer Ausschnitt ersetzt alle noch nicht gestarteten Wünsche. Der Delegate liest nur mit `lookup`, fertige Miniaturen meldet `ready`. Karte und Betrachter fordern einzeln mit `get` an.

### Scharfe Kanten

`peaking.sharp_edges` folgt darktables Focus Peaking: Gradient zu den Nachbarn im Abstand 1 minus zwei Drittel des
Gradienten im Abstand 2. Die Schwelle `THRESHOLD` ist fest (bei verrauschten Bildern höher, `NOISE`), damit ein
unscharfes Bild nicht leuchtet. Wenige zusammenhängende Pixel fallen weg (`NEIGHBOURS`).

Verwackeln wird bewusst nicht eigens erkannt: Kanten längs zur Bewegung sind scharf abgebildet. Eine Prüfung über das
ganze Bild (scharfe Kanten nur in einer Richtung) leerte auch die Maske eines scharfen Motivs mit gleich gerichteten
Kanten vor weichem Hintergrund, etwa bei Halmen oder Zäunen. Die Unschärfeerkennung in `quality.py` ist davon
unabhängig.

Gerechnet wird ganzzahlig in Streifen über die volle Auflösung: rund 0,1 s bei 24, 0,2 s bei 45 und 0,45 s bei
100 Megapixeln, dabei höchstens rund 300 MB zusätzlich (gemessen auf einem Mac mit Apple-Chip).

Jede `ImageView` fordert ihre Maske erst beim Zeichnen bei `ImageLoader.peaking` an (`ui/peaking.py`). Dort läuft immer
nur eine Rechnung, je Ansicht wartet höchstens der letzte Wunsch, und die letzten sechs Masken bleiben gespeichert. Die
Maske hat 1 Bit je Pixel und liegt in halbierten Stufen vor (Maximum), die Ansicht nimmt beim Verkleinern die passende,
damit feine Linien bleiben. Gezeichnet wird sie in `drawForeground`, unter Vergleichslinie und Gesichtsrahmen.

### Farben

Ohne Angabe zeichnet macOS die Werte eines Qt-Fensters ungeprüft im Farbraum des Bildschirms, auf einem P3-Bildschirm
wirkt sRGB dann zu bunt. `common.use_wide_colors()` kennzeichnet deshalb vor der `QApplication` alle Fenster als
Display P3. Der Betrachter lädt mit `formats.load(…, wide=True)` gleich in P3, alles andere bleibt sRGB und geht vor der
Anzeige durch `common.for_screen`. Export, Druck und die Miniaturen auf der Platte sind sRGB. Die Farben der Oberfläche
sind sRGB-Werte, die als P3 gezeichnet werden; das sieht aus wie vorher. In Tests bleibt alles sRGB.

### Aufnahmedatum

`metadata.capture` prüft in dieser Reihenfolge: Datum in der Datei, Datum im Dateinamen, Änderungsdatum. Zurück kommt ein Paar aus Datum und der Angabe, ob die Uhrzeit bekannt ist.

Enthält der Name nur ein Datum, setzt `date_from_name` 12:00 Uhr ein. Steht in der Datei genau dieses Datum mit 12:00:00, gilt die Uhrzeit weiterhin als unbekannt. Datumsangaben vor 1990 oder mehr als einen Tag in der Zukunft zählen nicht.

## Datenbank

Eine SQLite-Datei `catalog.db` im WAL-Modus mit eingeschalteten Fremdschlüsseln. Alle Zugriffe gehören in die Klasse `Catalog`.

### files

Eine Zeile je Datei, auch für Dateien außerhalb der Bibliothek.

| Spalte | Bedeutung |
|---|---|
| `path`, `name` | Vollständiger Pfad (eindeutig) und Dateiname |
| `size`, `mtime_ns` | Dateistand, auf den sich alle Analysen beziehen |
| `rating` | 0 bis 5, 0 heißt keine Bewertung |
| `label` | 0 keine, 1 Rot, 2 Gelb, 3 Grün, 4 Blau, 5 Violett |
| `meta_done`, `faces_done` | 1, wenn Metadaten oder Gesichter erfasst sind |
| `taken` | Datum als Text `JJJJ-MM-TT HH:MM:SS` in Ortszeit, nach den Regeln von `metadata.capture` |
| `lat`, `lon` | Koordinaten oder `NULL` |
| `city`, `region`, `country` | `NULL`: noch nicht geprüft. Leer: geprüft, kein Ort in der Nähe |
| `dhash` | 32 Byte, Fingerabdruck des Aussehens |
| `clip` | Normierter CLIP-Vektor, `float16` |
| `probe` | SHA-256 einer Stichprobe aus der Datei |
| `digest` | SHA-256 der ganzen Datei |
| `missing_since` | Unix-Zeit, seit wann die Datei als fehlend gilt. `NULL`: vorhanden |
| `camera`, `lens` | `NULL`: noch nicht gelesen. Leer: keine Angabe |
| `turn` | Drehung nur im Katalog: Bits 0 und 1 Vierteldrehungen im Uhrzeigersinn, Bit 2 vorher gespiegelt. Rechnen mit `formats.turn_after`, `turn_image`, `turn_box`. Das Hauptfenster hält alle Werte ungleich 0 in `turns` und teilt das Verzeichnis mit Miniaturen und Betrachter; Export bekommt `Options.turn`, Druck `probe(…, turns)` |

### persons und faces

| Spalte | Bedeutung |
|---|---|
| `persons.name` | Leer bei unbenannten Personen |
| `persons.hidden` | 0 sichtbar, 1 ausgeblendet (`HIDDEN`), 2 ignoriert (`IGNORED`) |
| `faces.file_id` | Zugehörige Datei |
| `faces.x, y, w, h` | Lage relativ zum aufrechten Bild, 0 bis 1 |
| `faces.score` | Sicherheit der Erkennung. **0: von Hand eingetragene Person ohne erkanntes Gesicht** |
| `faces.embedding` | 512 `float32`-Werte, normiert. Bei `score=0` nur Nullen, damit nichts ähnlich ist |
| `faces.person_id` | `NULL`: unbekanntes Gesicht |
| `faces.rejected` | 1: von Hand von einer Person gelöst. Die automatische Zuordnung übergeht das Gesicht |

Einträge mit `score=0` haben keinen Rahmen in der Einzelansicht und überstehen eine neue Analyse (`save_faces` löscht nur `score>0`). Löst man sie von der Person, werden sie gelöscht.

Benennt jemand ein abgelehntes Gesicht, setzt `create_person` den Wert `rejected` zurück auf 0.

Personen ohne Gesichter entfernt `_drop_empty_persons` bei den meisten Änderungen. Alle Anzeigen verbinden `persons` mit `faces`, eine leere Person ist deshalb nie zu sehen.

### Weitere Tabellen

| Tabelle | Inhalt |
|---|---|
| `suggestions` | Vorgeschlagene Schlagwörter je Datei. `key` ist der erste englische Name aus `keywords.TERMS`, angezeigt wird `keywords.label(key)`. `decided=1`: übernommen, verworfen oder schon von Hand vergeben; solche Einträge bleiben, damit der Vorschlag nicht wiederkommt |
| `tags` | Schlagwörter je Datei. `COLLATE NOCASE`, also ohne Unterschied zwischen „Urlaub“ und „urlaub“ |
| `albums`, `album_files` | Sammlungen (im Code weiter „albums“) und ihre Dateien. `albums.parent` ist die übergeordnete Sammlung; der Name ist nur je Ebene eindeutig (`albums_name`). Kataloge bis 0.20 baut `Catalog._nest_albums` einmal um |
| `roots` | Bibliotheksordner |
| `kept_pairs` | Ähnliche Dateien, die beide bleiben sollen. Es gilt `a < b` |
| `retimed` | Korrigierte Aufnahmezeiten mit der ursprünglichen Zeit für die Rücknahme |
| `imports` | Von Speicherkarten eingelesene Dateien, damit nichts doppelt kopiert wird |
| `imports_open` | Beim Einlesen begonnene Dateien, bis Kopie, Sicherung und Begleitdateien stehen. `Catalog.moved` führt den Ort der Kopie nach |
| `archives`, `archive_sorting`, `archive_cameras`, `archive_names`, `archive_kept` | Archive, ihre Ordnung, Kameras, Namensprüfung und „So lassen“. Diese und die nächste Zeile legt `archive/store.py` beim ersten Zugriff an |
| `check_runs`, `check_files`, `baselines` | Prüfläufe mit Bestand und Befunden, bestätigter Vergleichsstand |

Wird eine Zeile in `files` gelöscht, verschwinden Schlagwörter, Zuordnungen zu Sammlungen, Gesichter und behaltene Paare über `ON DELETE CASCADE` mit.

Was zur Bibliothek gehört, steht nicht in einer Spalte. `Catalog._library()` bildet aus `roots` eine Bedingung auf `path` und schließt fehlende Dateien aus. Neue Abfragen für Bibliotheksansichten sollten `library_paths` oder `_library` verwenden.

### Migrationen

`Catalog._prepare` läuft beim Öffnen und nach dem Zurückspielen einer Sicherung und führt drei Schritte aus:

1. `_SCHEMA` mit `CREATE TABLE IF NOT EXISTS`. Neue Tabellen und Indizes entstehen so von allein.
2. Fehlende Spalten in `files` per `ALTER TABLE … ADD COLUMN`. Die Liste steht direkt in der Methode.
3. Einmalige Datenänderungen anhand von `PRAGMA user_version`. Version 1 setzte `meta_done` für das Datum im Dateinamen zurück, Version 2 die Schärfe bei Fotos mit Gesichtern. Version 3 setzt `camera` auf NULL. So liest der nächste Abgleich auch die neuen IPTC-Felder ein. `save_file_texts` behält eigene Änderungen einschließlich bewusst geleerter Felder.

Die Tabelle `texts` speichert einfache Bildtexte direkt, Listen einfacher Werte mit Semikolon getrennt und strukturierte Felder als JSON-Liste von Objekten. In `iptc.py` bestimmt `Field.kind` die Unterfelder, `Field.array` die Reihenfolge im XMP (`Seq` geordnet, `Bag` ungeordnet). `caption_text` stellt der Suche nur die Inhalte bereit. Schlagwörter bleiben in `tags`.

Seit 0.23.0 merkt sich `files.xmp_flags` Eingriffe bei Sternen (1), Farbe (2), entfernten Schlagwörtern (4) und den ersten Import (8). Beim Hinzufügen der Spalte wird `camera` zurückgesetzt. `import_marks` liest die Angaben einmalig ein. Externe Änderungen an der Begleitdatei allein lösen keine neue Analyse des Originals aus. Zum gezielten Einlesen dient `XmpSync`.

`XmpSync` verarbeitet Aufträge nacheinander über `Tasks.run`. `xmp.prepare` vergleicht den Katalog mit dem Inhalt der Begleitdatei. Nur bei Abweichungen vorhandener Werte fragt das Fenster nach. `Plan.apply` überprüft den Stand vor dem Schreiben erneut. `merge` ändert nur die betroffenen Eigenschaften im XML. Die temporäre Datei liegt im Zielordner. Neue Ziele werden ohne Überschreiben verlinkt, bestehende atomar ersetzt. Begleitdateien selbst gehören wie die Originale in die externe Datensicherung.

Eine neue Spalte muss also an **zwei** Stellen stehen: in `_SCHEMA` für neue Kataloge und in der Liste für vorhandene. Für andere Tabellen als `files` gibt es noch keine solche Liste. Vorhandene Kataloge dürfen keine Daten verlieren. Ein Muster für den Test ist `test_old_catalog_is_extended` in `tests/test_duplicates.py`.

Ein Beispiel mit neuer Version steht unter [Eine neue Spalte ergänzen](#eine-neue-spalte-ergänzen).

### Sichern und zurückspielen

`backup.py` schreibt eine Datei `*.dcimcat`. Das ist ein ZIP mit `catalog.db`, `settings.ini` und `sicherung.json` (Aufbau, Schema, Programmversion, Zeitpunkt, Anzahlen).

- **Sichern:** `Catalog.copy_to` kopiert über die Sicherungsfunktion von SQLite mit einer eigenen Verbindung. Die Datei entsteht als `*.teil`, wird zurückgelesen und ersetzt erst dann eine vorhandene.
- **Öffnen:** `open_backup` packt in einen Arbeitsordner neben dem Katalog aus, prüft und ergänzt ältere Stände dort. Der laufende Katalog bleibt unberührt.
- **Orte:** `Place` verbindet einen Ordner aus der Sicherung mit seinem jetzigen Ort. `relocate` überträgt denselben Umzug auf andere fehlende Ordner.
- **Früherer Name:** Bis 0.39.1 hieß die App DIP Workbench, bis 0.10.0 Bildwerk (`identity.FORMER_NAMES`). `adopt` benennt beim Start Datenordner und Cache von damals um, wenn der neue Ordner noch unbenutzt ist, also weder Katalog noch Einstellungen enthält. Ob die alte App noch läuft, prüft es am Katalog, auch an dem unter `catalog_folder`. Läuft sie noch oder scheitert das Umbenennen, arbeitet die App am alten Ort weiter. Mit `--data-dir` geschieht nichts davon. Sicherungen mit den Endungen `.dipcat` und `.bildwerk` lassen sich weiter öffnen.
- **Ersetzen:** `restore` stellt die Pfade in der Arbeitskopie um, sichert den jetzigen Katalog nach `backups/` im Katalogordner (die letzten 5) und übernimmt die Kopie mit `Catalog.replace_with` in einem Zug. Das Programm läuft dabei weiter.
- **Wiedererkennen:** Liegt eine Datei am neuen Ort und hat dieselbe Größe, übernimmt `restore` ihre Änderungszeit. Sonst würde der Abgleich alles neu berechnen. `missing_since` wird geleert, damit die Schonfrist neu beginnt.

Ersetzt wird in der Warteschlange des Abgleichs, also erst nach dessen Ende. `MainWindow._restoring` verhindert, dass dazwischen ein neuer beginnt. Versteht eine ältere Programmversion einen neuen Katalog nicht mehr, muss `SCHEMA_VERSION` steigen: Dann lehnt sie Sicherungen daraus ab.

## Nebenläufigkeit

### Tasks

`ui/common.py` enthält `Tasks`, einen dünnen Aufsatz auf `QThreadPool`:

```python
self.tasks.run(arbeit, fertig, fehler, priority=0)
```

`arbeit` läuft in einem Hintergrund-Thread. `fertig(ergebnis)` und `fehler(ausnahme)` laufen im Oberflächen-Thread. Ohne `fehler` landet eine Ausnahme nur mit Stufe `INFO` im Protokoll.

| Pool | Threads | Aufgabe |
|---|---|---|
| `MainWindow.tasks` | Vorgabe von Qt | Ordner lesen, Suchen, Dialoge, Export |
| `MainWindow._index_tasks` | 1 | Abgleich der Bibliothek |
| `Thumbnails._tasks` | Zahl der Kerne minus 2, mindestens 2 | Miniaturen |
| `ImageLoader._tasks` | 3 | Bilder in voller Größe |

### Wer darf was

| | Oberflächen-Thread | Hintergrund |
|---|---|---|
| Widgets, Modelle, `QPixmap`, `QIcon` | ja | **nein** |
| `QImage`, Pillow, numpy | ja | ja |
| `Catalog` | ja, aber nur kurze Abfragen | ja |
| Dateien lesen, Bilder laden | nur Kleines | ja |
| `QMessageBox` und andere Dialoge | ja | **nein** |
| Fortschritt melden | direkt | nur über ein Qt-Signal |

Hintergrundarbeit bekommt alles, was sie aus der Oberfläche braucht, vorher als Wert. Vergleiche `_load_folder`: Ordner und Häkchen werden vor dem Start gelesen.

### Schreibsperre

`Catalog` hat **eine** Verbindung für alle Threads (`check_same_thread=False`) und ein `RLock`. Auch Lesen nimmt die Sperre. Eine lange Transaktion hält also jede Abfrage der Oberfläche auf.

- Schreiben immer mit `with self._write() as db:`. Das beginnt eine Transaktion mit `BEGIN IMMEDIATE`. Verschachtelte Aufrufe laufen in der äußeren mit, ein Fehler nimmt alles zurück.
- Erst rechnen, dann schreiben. `assign_persons` zeigt das Muster: Vektoren lesen, ohne Sperre vergleichen, dann kurz schreiben. Beim Schreiben prüft es noch einmal, ob das Gesicht frei ist und die Person noch existiert.

### Überholte Ergebnisse und Abbruch

Klickt jemand schnell weiter, darf ein altes Ergebnis nicht mehr erscheinen. Dafür gibt es Zähler wie `_request`, `_persons_request` oder `_token`. Das Muster ist überall gleich: Zähler merken, im Rückruf vergleichen.

Lange Arbeiten prüfen regelmäßig ein `threading.Event`, zum Beispiel `_index_stop` oder `_compare_stop`.

Beim Schließen setzt `closeEvent` die Abbruchsignale, wartet auf alle Pools und schließt erst danach den Katalog. Ein neuer Pool muss dort ebenfalls beendet werden.

### Weitere Sperren

PDFium ist nicht threadsicher, deshalb `formats._pdf_lock`. `ClipModel` lädt seine Modelle unter einer eigenen Sperre erst bei Bedarf.

## Gesichtserkennung

Der Code steht in `ml.FaceModel` und in `catalog.py`.

1. Das Bild wird mit höchstens 1440 Pixeln Kantenlänge geladen (`indexer._ANALYSIS_SIZE`).
2. Die Erkennung arbeitet auf 640 × 640 Pixeln (`_DETECT_SIZE`).
3. Gesichter unter der Sicherheit 0,7 (`MIN_FACE_SCORE`) oder mit einer Seite unter 24 Pixeln (`MIN_FACE_PIXELS`, gemessen im geladenen Bild) fallen weg. Überlappungen über 0,4 werden zusammengefasst.
4. Aus Augen, Nase und Mundwinkeln wird das Gesicht auf 112 × 112 Pixel ausgerichtet und in einen Vektor verwandelt.

### Zuordnung

`assign_persons` läuft am Ende jedes Abgleichs und nach dem Benennen eines Gesichts:

- Ähnlichkeit ist der Kosinus. Ab 0,5 (`SAME_PERSON`) gelten zwei Gesichter als dieselbe Person.
- Ein freies Gesicht bekommt die Person des ähnlichsten schon zugeordneten Gesichts.
- Gibt es keines, entsteht erst bei mindestens 3 ähnlichen Gesichtern (`MIN_FACES`, das Gesicht selbst zählt mit) eine Person. Das ist gewollt, damit Fremde nicht als Personen auftauchen.
- Ignorierte und ausgeblendete Personen nehmen wie alle anderen teil. Deshalb bleiben Ignorierte auch auf neuen Fotos verborgen.

`loose_faces` fasst unbekannte Gesichter nur für die Anzeige zusammen. In der Datenbank ändert sich dadurch nichts. Solche Gruppen sind `Person`-Objekte mit `id=0` und den Nummern ihrer Gesichter in `faces`. Erst `create_person` macht daraus eine echte Person. `MainWindow._person_id` erledigt beide Fälle.

`rename_person` legt bei gleichem Namen zusammen. Es bleibt die Person, die den Namen schon hatte. Der Vergleich unterscheidet Groß- und Kleinschreibung.

Die Schwelle gilt für das jetzige Modell. Bei einem anderen muss sie neu bestimmt werden. Außerdem sind alte und neue Vektoren dann nicht vergleichbar.

## Suche nach Bildinhalten

`ClipModel` wandelt Bilder und mehrsprachige Texte in Vektoren desselben Raums um. `Catalog.search_vector` liest alle Vektoren der Bibliothek, vergleicht sie und liefert die besten Pfade: 200 bei der Textsuche, 60 bei ähnlichen Bildern. Es gibt keine Mindestähnlichkeit und keinen Suchindex.

## Duplikatsuche

### Bitgleiche Dateien

`duplicates.find_identical` grenzt schrittweise ein, damit es möglichst wenig liest:

1. Nur Dateien mit gleicher Größe kommen infrage.
2. `probe`: SHA-256 über je 64 KiB am Anfang, in der Mitte und am Ende.
3. `digest`: SHA-256 der ganzen Datei, nur bei gleicher Stichprobe.

Beide Werte stehen im Katalog und gelten, solange sich Größe und Änderungszeit nicht ändern. Symbolische Verknüpfungen und harte Links auf dieselbe Datei sind keine Kopien. Dateien, die sich seit dem letzten Abgleich geändert haben, werden übergangen.

In jeder Gruppe steht die Datei mit den meisten eigenen Angaben vorn, dann die mit dem kürzesten Namen. `removable` nimmt nur Kopien, deren Angaben alle auch an der ersten Datei stehen.

### Fast gleiche Bilder

`ml.difference_hash` verkleinert das Bild auf 17 × 16 Graustufen und vergleicht benachbarte Pixel. Das ergibt 256 Bit. `group_duplicates` verbindet Bilder, die sich in höchstens 10 Bit unterscheiden. Die Verbindung wirkt über mehrere Schritte: Ähnelt A dem Bild B und B dem Bild C, stehen alle drei in einer Gruppe.

Vorher fallen RAW-Dateien weg, neben denen dieselbe Aufnahme als Bilddatei liegt (`without_raw_pairs`). Paare aus `kept_pairs` verbinden nicht.

Bei Bildern und Videos zählt wie bei den bitgleichen jede Datei nur einmal (`_originals`): Symbolische Verknüpfungen fallen weg, von mehreren Wegen zur selben Datei (Hardlink, andere Schreibweise, verknüpfter Ordner) bleibt der erste. Vor dem Papierkorb prüft `keepers` noch einmal, dass eine behaltene Datei da ist und keine dieselbe ist wie eine wegzulegende.

**Videos** laufen getrennt von Bildern, in zwei Stufen (`_similar_videos`):

1. `videos.keyframes` liest nur die Schlüsselbilder aller Videos. Das geht schnell. `maybe_similar` wählt damit großzügig Paare aus, deren Längen sich höchstens um die Hälfte unterscheiden.
2. Nur für diese Paare berechnet `videos.fingerprint` alle 0,1 Sekunden einen Bildabdruck. `match` schiebt das kürzere Video über das längere und sucht die beste Stelle. Ab 75 % passender Bilder gelten sie als fast gleich.

Das feine Raster ist nötig: Bei 0,5 Sekunden fielen Videos durch, die um krumme Werte gekürzt waren. Einfarbige Bilder zählen nicht mit. Videos über 10 Minuten werden gröber abgetastet. Beide Abdrücke stehen in `video_keys` und `video_frames` und verfallen, wenn sich die Datei ändert. Gemessen an acht echten Videos lagen gleiche bei mindestens 0,85, solche mit gleichem Anfang bei höchstens 0,57.

`duplicates.recommend` schlägt vor, was bleiben soll. Die Kriterien zählen in dieser Reihenfolge: RAW-Datei, längeres Video (ab 0,3 Sekunden), höhere Auflösung (5 % Unterschied zählen nicht), genaueres Aufnahmedatum, Kameradaten, GPS-Koordinaten, größere Datei, mehr eigene Angaben. Spricht etwas gegen den Vorschlag, steht es in `doubts` und wird angezeigt.

## Laufwerke

`volumes.py` fragt nur die Liste der eingehängten Laufwerke ab, auf macOS über `/sbin/mount`. Es greift nicht auf das Laufwerk selbst zu. Ein schlafendes Netzlaufwerk kann die Oberfläche deshalb nicht blockieren.

- `locate(path, mounts, system)` ordnet einem Pfad ein `Volume` zu, auch wenn das Laufwerk fehlt. Externe Laufwerke erkennt es am Ort, zum Beispiel `/Volumes/Name`.
- `connected(path, system)` fragt nur den Einhängepunkt ab, für viele Aufrufe hintereinander.
- Grenze: Erkannt werden Laufwerke nur an den üblichen Orten wie `/Volumes`. Ein anderswo eingehängtes Netzlaufwerk, etwa im Benutzerordner, zählt zum Startlaufwerk, und nach dem Trennen gelten seine Dateien als weg.
- `drives(system)` liefert die Laufwerke für die Ordneransicht, ohne die vom Finder versteckten.
- Alles, was ein Laufwerk wirklich anspricht, läuft im Hintergrund: `_unreadable` beim Anklicken und `_check_roots` für die Bibliotheksordner.

Ein `QFileSystemWatcher` auf `/Volumes` aktualisiert beide Listen mit einer Sekunde Verzögerung.

`QFileSystemModel` findet unter `/Volumes` nichts, solange sein Wurzelpfad nicht auf dem Laufwerk steht. Deshalb setzt `_show_drive_of` ihn jedes Mal.

## Fehlende Dateien

`cleanup.check` unterscheidet drei Fälle: vorhanden, fehlend und nicht prüfbar. Als fehlend gilt eine Datei nur, wenn alle Bedingungen erfüllt sind:

- Das Betriebssystem meldet ausdrücklich, dass es sie nicht gibt.
- Ihr Laufwerk ist verbunden.
- Der Bibliotheksordner ist lesbar und **nicht leer**. Bei Dateien außerhalb der Bibliothek zählt der eigene Ordner.

Ein leerer Ordner kann ein Netzlaufwerk sein, das gerade fehlt. Dieses Verhalten schützt die Angaben des Benutzers. Bitte nicht lockern.

`mark` setzt oder löscht `missing_since`. `purge_expired` prüft nach 30 Tagen (`GRACE_DAYS`) noch einmal und löscht dann die Einträge. `Catalog.forget` löscht nur Zeilen, bei denen `missing_since` gesetzt ist.

## Dateien ändern

- **Inhalt**: Nur `redate.py` schreibt in Bilddateien. Bei JPEG legt es daneben eine Sicherung an, schreibt, liest das Datum zur Prüfung zurück und stellt bei Fehlern den alten Stand her. Bei Videos füllt es nur leere Datumsfelder. JPEG-Dateien mit Herstellerdaten im EXIF lehnt es ab. Eine Zeitkorrektur (`redate.correct`) ersetzt in JPEG und TIFF nur die Zeichen der Datumsfelder, Herstellerdaten bleiben.
- **Einzelne Datei im Raster**: `GridView.start_rename` öffnet das Eingabefeld von `ThumbDelegate` an derselben Stelle wie den Dateinamen. Das Feld enthält nur den Namensstamm. Ein zweiter Klick auf den Namen wartet das Doppelklickintervall ab. `MainWindow._rename_one` ruft über `Tasks.run` die Funktion `batch.rename_one` auf. Sie prüft den wörtlichen Namen und die Ziele der Begleitdateien. Bei mehreren Dateien öffnet sich weiterhin `RenameDialog`.
- **Umbenennen**: `batch.rename` arbeitet über Zwischennamen, damit auch Tauschen gelingt. Bei einem Fehler wird alles zurückgenommen. `plan_rename` behandelt Dateien mit gleichem Ordner und Namensstamm als eine Aufnahme, soweit sie ausgewählt sind.
- **Verschieben**: `remediation.moves.run` überschreibt nie. Das Umbenennen ist exklusiv (`RENAME_EXCL`). Kann das Dateisystem das nicht, etwa exFAT, hält eine leere Datei den Namen frei, bis die richtige sie ersetzt. Über Laufwerksgrenzen wird kopiert, per SHA-256 geprüft und erst dann das Original gelöscht. Jeder Schritt steht im Journal (`Journale/`, eine SQLite-Datei je Lauf). `recover` klärt beim Start unterbrochene Läufe und zieht Begleitdateien nach. Maßstab ist der Stand vor dem Lauf, der dafür im Journal steht. Eine Begleitdatei zieht nur nach, wenn sie unverändert ist und ihr Foto noch am neuen Ort liegt. Fehlt ein Laufwerk, bleibt der Schritt offen bis zu einem späteren Start. Ein kaputtes Journal bekommt die Endung `.defekt`. `undo` nimmt einen Lauf rückwärts zurück.
- **Katalog mitführen**: Nach jedem Umbenennen oder Verschieben muss `Catalog.moved(alt, neu)` laufen.
- **Export**: Schreibt in eine `.part`-Datei und benennt sie am Ende um. `unique_path` verhindert Überschreiben. `batch.export` nimmt Gruppen aus Unterordner und Dateien, jede zählt für sich. `batch.render` liefert die fertige Datei als Bytes, das Fenster misst damit die Dateigröße, bevor etwas geschrieben wird. Videos und „Original unverändert“ werden nur kopiert. `batch.TEMPLATES` enthält die Vorlagen für Instagram und Facebook samt Quellen der Werte. Ändern die Netzwerke ihre Maße, genügt dort eine Zeile. `Options.ratio` schneidet bei mehreren Dateien aus der Mitte, beim einzelnen Foto gilt der Ausschnitt der Vorschau. Ausgabe ist immer 8 Bit in sRGB. JPEG XL fehlt bewusst: Es bräuchte ein weiteres Paket, und viele Programme öffnen es nicht.
- **Drucken**: `printing.py` rechnet in Millimetern ab der Papierkante. `draw_page` malt Vorschau und Druck, damit beide übereinstimmen. Bilder lädt der Hintergrund, gezeichnet wird im Oberflächen-Thread, weil Qt den Drucker nur dort sicher bedient. Alles ist sRGB, das Profil für Papier und Tinte wählt man im Druckfenster des Systems. Ohne Papier prüfen: `setOutputFileName("x.pdf")` und danach `setOutputFormat(NativeFormat)`, dann schreibt der echte Treiber in eine Datei. Den Seitenbereich im Druckfenster blendet die App aus.
- **Löschen**: Immer über `_move_to_trash`, nie mit `os.remove`.

## Theme und Abstände

Farben, Stylesheet und Symbole stehen in `ui/theme.py`. Die Oberfläche ist absichtlich grau, damit sie die Farbwirkung der Fotos nicht verschiebt. Farbe tragen nur Bewertungen, Markierungen und Fehlermeldungen.

Maße und Regeln stehen in den [Layout-Regeln](layout-regeln.md), `tests/test_layout.py` prüft sie.

- Farben über ihren Namen holen: `theme["muted"]`. `LIGHT` und `DARK` müssen dieselben Schlüssel haben.
- Symbole über `theme.icon("folder", "muted")`. Neue Symbole sind SVG-Pfade im 24er-Raster in `_ICONS`. Ein `!` am Anfang bedeutet gefüllt. Die Symbole stammen aus keiner Bibliothek, Claude hat die Pfade für DCIM Toolbox geschrieben.
- Schriftrollen über `role(label, "title")`, vorhanden sind `title`, `section`, `muted`, `error`, `best` und `badge`.
- Das Stylesheet färbt von allein um. Selbst gezeichnete oder fest gesetzte Farben und Symbole brauchen `theme.changed`. `IconButton` erledigt das selbst, für das Hauptfenster gibt es `_retheme`.
- Der Bildhintergrund im Betrachter (`VIEWER`) ist in beiden Darstellungen dunkel.

Jede Änderung hell und dunkel ansehen. Ohne Fenster geht das mit `QT_QPA_PLATFORM=offscreen` und `widget.grab().save(pfad)`.

## Sprachen

Der deutsche Text steht im Programm und ist zugleich der Schlüssel: `tr("{n} Dateien", n=3)`. Die Übersetzung steht in `english.py`, bei Einzahl und Mehrzahl als Paar. Die deutsche Einzahl steht in `i18n._ONE`. Welche Form gilt, entscheidet der erste vorhandene Wert aus `n`, `number`, `count`, `total`.

- Die Sprache steht ab dem Start fest, weil manche Texte schon beim Laden der Module gebraucht werden. `__main__.py` bestimmt sie vor dem ersten Import aus `ui`.
- `i18n.choose` liest `language` aus `settings.ini`: `system`, `de` oder `en`. Gibt es schon einen Katalog, aber keine Einstellung, gilt Deutsch. So wechselt bei einem Update nichts von allein.
- `DCIM_TOOLBOX_LANG=en uv run dcim-toolbox --data-dir …` startet zum Ausprobieren auf Englisch, ohne die Einstellung zu ändern.
- Im Katalog steht alles wie bisher: Ländernamen deutsch, vorgeschlagene Schlagwörter als englischer Schlüssel. Übersetzt wird erst beim Anzeigen (`i18n.country`, `i18n.lens`, `keywords.label`).
- `i18n.tell_mac` stellt in der fertigen App auch die Dialoge um, die macOS selbst zeichnet.
- Protokoll und Hilfe im Terminal bleiben deutsch.

Neuer Text: in `tr(…)` setzen und in `english.py` eintragen. `tests/test_i18n.py` meldet, was fehlt, nicht mehr gebraucht wird oder andere Platzhalter hat. Es öffnet auch das englische Fenster in einem eigenen Prozess und sucht nach deutschen Resten und abgeschnittenem Text.

## Zwischenspeicher

| Was | Wo | Grenze |
|---|---|---|
| Miniaturen, 512 px, JPEG | `thumbs/` | 2 GiB oder 64 KiB je Datei der Bibliothek, das Größere. Beim Start und nach dem Abgleich werden die am längsten unbenutzten gelöscht (Dateidatum, beim Lesen höchstens täglich erneuert), bis 90 % erreicht sind. Der Abgleich legt fehlende Miniaturen an (`Thumbnails.prepare`), solange 1 GiB frei bleibt |
| Miniaturen im Speicher | `Thumbnails._memory` | 1000 Stück |
| Skalierte Miniaturen | `QPixmapCache` | 256 MiB |
| Volle Bilder | `ImageLoader._cache` | 4 Stück |
| Masken scharfer Kanten | `ImageLoader.peaking` | 6 Stück |
| Kartenkacheln | `tiles/` | 200 MiB, dazu 500 im Speicher |
| Gesichtsausschnitte | `PersonsPage._faces` | keine, bis zum Beenden |
| Prüfsummen | `files.probe`, `files.digest` | bis sich die Datei ändert |

Der Name einer Miniatur ist ein Hash aus Pfad, Größe, Änderungszeit und Kantenlänge. Eine geänderte Datei bekommt deshalb von allein eine neue Miniatur. Im Speicher ist der Schlüssel dagegen nur der Pfad.

Beide Ordner lassen sich bei beendetem Programm gefahrlos löschen.

## Tests

```bash
uv run python scripts/run-tests.py
uv run pytest -q tests/test_core.py -k persons
uv run pytest -q -o faulthandler_timeout=20 -o faulthandler_exit_on_timeout=true
```

Der letzte Befehl zeigt, an welcher Stelle ein Test hängt. Die Tests brauchen weder Modelle noch Netz. `run-tests.py` führt sie in Paketen mit je eigenem Prozess aus, das dauert rund eine Minute. In einem Stück (`uv run pytest -q`) werden die Fenstertests immer langsamer, und der Lauf braucht rund 15 Minuten.

| Datei | Inhalt |
|---|---|
| `test_core.py` | Metadaten, Formate, Export, Katalog, Personen, Orte |
| `test_offline.py` | Angaben ohne erreichbare Datei, Kopie neben fehlendem Original |
| `test_ui.py` | Ganzes Fenster im Modus `offscreen` |
| `test_printing.py` | Seitenaufteilung, Druckfenster, Ausgabe als PDF |
| `test_backup.py` | Katalog sichern, zurückspielen, Ordner umstellen |
| `test_cleanup.py`, `test_volumes.py` | Fehlende Dateien, Laufwerke |
| `test_duplicates.py`, `test_videos.py`, `test_redate.py` | Duplikate, Videovergleich, Datum schreiben, Namensvorlagen |
| `test_gear.py`, `test_clusters.py` | Kameras und Objektive, Kartengruppen |

### Muster

- Beispielbilder entstehen im Test, in der Regel unter `tmp_path`. `photo()` in `test_core.py` schreibt ein JPEG mit EXIF, `make_video()` in `test_ui.py` ein kurzes Video.
- Die Fixture `window` öffnet ein `MainWindow` mit eigenem Datenordner.
- `wait_for(bedingung)` verarbeitet Qt-Ereignisse, bis die Bedingung stimmt. Feste Wartezeiten möglichst vermeiden.
- Gesichter kommen ohne Modell in die Datenbank: `np.eye(1, 512, nummer)` liefert je Nummer einen Vektor, der keinem anderen ähnelt.
- Mit `DCIM_TOOLBOX_SHOT=/tmp/bild.png` speichern einige UI-Tests Bildschirmfotos. Manche verwenden den Wert als Pfad, andere hängen eine Endung wie `-paar.png` an. Deshalb immer nur einen Test auswählen.

### Typische Fallen

- **Modale Dialoge halten den Lauf an.** `QMessageBox.question`, `QMessageBox.exec`, `QInputDialog.getText`, `QInputDialog.getItem`, `QFileDialog` und `QMenu.exec` warten auf eine Antwort, die nie kommt. Vorher mit `monkeypatch` ersetzen:

  ```python
  monkeypatch.setattr(QMessageBox, "question", lambda *a: QMessageBox.StandardButton.Yes)
  monkeypatch.setattr(QInputDialog, "getItem", lambda *a: ("Mia", True))
  ```

- **Versteckte Nachfragen.** Die Ansicht „Personen“ fragt ohne Modelle nach dem Download.
- **Papierkorb.** `QFile.moveToTrash` ersetzen, sonst landen Testdateien im echten Papierkorb.
- **Datenbank fertig heißt nicht Oberfläche fertig.** Der Hintergrund schreibt, bevor der Rückruf läuft. Deshalb auf das warten, was du prüfst, nicht auf eine Vorstufe.
- **Ähnliche Testbilder.** Einfarbige Bilder haben denselben Fingerabdruck und landen alle in einer Gruppe.
- **Startordner.** Mit leeren Einstellungen zeigt `MainWindow` unter „Ordner“ `~/Pictures`, also echte Bilder. Die Fixture `window` schreibt deshalb vorher eine `settings.ini` mit `folder`. Wer selbst ein Fenster erzeugt, muss das auch tun.
- **Zugriff auf den Finder.** Im Modus `offscreen` startet `_reveal` trotzdem `open -R`. `subprocess.Popen` ersetzen.

## Bauen und signieren

```bash
uv run python packaging/build_mac.py
```

Das Skript macht Folgendes:

1. Es zeichnet das Programmsymbol aus `ui/icons/app.svg` in allen Größen und wandelt es mit `iconutil` um.
2. Es ruft PyInstaller mit `packaging/dcim_toolbox.spec` auf.
3. Es löscht den Zwischenstand `dist/DCIM Toolbox`. Übrig bleibt `dist/DCIM Toolbox.app`.

Eine vorhandene `dist/DCIM Toolbox.app` wird ohne Rückfrage ersetzt.

| Datei | Aufgabe |
|---|---|
| `start.py` | Einstiegspunkt der App |
| `dcim_toolbox.spec` | Inhalt der App, `Info.plist`, Texte für die Zugriffsfragen von macOS, Dateitypen |
| `build_mac.py` | Ablauf |

Die Version kommt aus `pyproject.toml`. Die Kennung ist `io.github.thetekbrain.dcim-toolbox`, die niedrigste macOS-Version 26.0. `build_dmg.py` legt neben das Abbild eine Datei `.sha256`, beide gehören zur Veröffentlichung.

### Signatur

Das Projekt richtet keine eigene Signatur ein. PyInstaller signiert dann **ad hoc**, also ohne Entwicklerzertifikat. Prüfen lässt sich das so:

```bash
codesign -dvv "dist/DCIM Toolbox.app"
```

Dort steht `Signature=adhoc`. Das genügt für den eigenen Mac. Für eine Weitergabe ohne Warnung von macOS bräuchte es ein Entwicklerzertifikat von Apple und eine Beglaubigung. Beides ist nicht vorbereitet.

### Nach dem Bauen prüfen

Starte die App mit eigenem Datenordner:

```bash
"dist/DCIM Toolbox.app/Contents/MacOS/DCIM Toolbox" --data-dir /tmp/dcim-toolbox-test
```

Bevor du eine installierte App ersetzt, beende sie und sichere den Katalog.

## Vorgeschlagene Schlagwörter

`ml.TagModel` (RAM++) bewertet 4585 englische Begriffe je Bild, jeder hat eine eigene Schwelle. `keywords.py` wählt daraus rund 350 aus, übersetzt sie und fasst Gleichbedeutendes zusammen. Tätigkeiten und alles, was Menschen einordnet, fehlen absichtlich, ausgenommen „Baby“ und „Kind“. `ml.choose` nimmt höchstens acht Begriffe, sehr allgemeine (`BROAD`) zuletzt.

Dazu kommt je höchstens ein Begriff zu Personen und Himmel (`keywords.DERIVED`), den DCIM Toolbox selbst ableitet:

- `ml.people`: „Person“ oder „Personen“ aus der Zahl der erkannten Gesichter und den Personenbegriffen des Modells. So zählen auch Menschen von hinten oder in der Ferne. Geschlecht und Alter werden dabei nur ausgewertet, nie gespeichert.
- `ml.sky`: „Blauer Himmel“, „Himmel mit Wolken“ oder „Bewölkter Himmel“ aus den Farben der Himmelsfläche (`ml.sky_area`), weil das Modell solche Begriffe fast nie über seine Schwelle hebt. Bei Sonnenuntergang und Nacht entfällt die Angabe.

Der Abgleich (`indexer._index_file`) wertet jede Datei einmal aus und merkt das in `files.tags_done`. Bei Videos zählen fünf über die Länge verteilte Bilder (`formats.video_samples`). Ändert sich eine Datei, wird sie neu ausgewertet, Entschiedenes bleibt. Von den Vorschlägen in `tags` schreibt nur `Catalog.accept_suggestion`, also immer erst nach einer Zustimmung. Ab dann ist es ein gewöhnliches Schlagwort.

Einen Begriff ergänzen: eine Zeile in `keywords._TERMS`. Der erste englische Name ist der gespeicherte Schlüssel und darf sich danach nicht mehr ändern. Danach `keywords.VERSION` erhöhen: `files.tags_done` merkt sich die Fassung, und der nächste Abgleich wertet alle Dateien neu aus. Entschiedenes bleibt. `tests/ram_tags.txt` enthält alle Begriffe des Modells.

## Lizenzen der Modelle und Daten

Modelle und Ortsdaten liegen nicht im Projekt und nicht in der App. Sie werden erst auf Wunsch geladen. Quellen und Lizenzen stehen in `assets.BUNDLES` und erscheinen im Download-Fenster.

| Paket | Quelle | Lizenz laut `assets.py` |
|---|---|---|
| `faces` | `immich-app/buffalo_l` auf Hugging Face | InsightFace, **nur nicht-kommerzielle Nutzung** |
| `eyes` | `public-data/insightface` auf Hugging Face, Datei `2d106det.onnx` aus `buffalo_l` | InsightFace, **nur nicht-kommerzielle Nutzung** |
| `upscale` | `julienkay/Real-ESRGAN-onnx` auf Hugging Face | BSD-3-Clause |
| `tags` | `anakhiu/ram-plus-onnx-int8` auf Hugging Face, eine verkleinerte Fassung von RAM++ | Apache 2.0 |
| `clip` | `Xenova/clip-vit-base-patch32` und `sentence-transformers/clip-ViT-B-32-multilingual-v1` auf Hugging Face | MIT und Apache 2.0 |
| `geo` | `download.geonames.org` | GeoNames, CC BY 4.0 |

Die Hugging-Face-Adressen zeigen auf feste Stände. Die Modelldateien haben eine Prüfsumme, `clip_tokenizer.json` und die GeoNames-Dateien nicht. Das Textmodell unterscheidet sich je nach Prozessor.

Kartenbilder stammen von OpenStreetMap. Der Hinweis „© OpenStreetMap-Mitwirkende“ auf der Karte und die Nennungen unter „Über DCIM Toolbox“ müssen bleiben.

### Lizenz von DCIM Toolbox und der mitgelieferten Teile

DCIM Toolbox steht unter der GPL 3.0 oder neuer (`LICENSE`). Der Grund: Die fertige App bringt x264 und x265 mit (über `av` und `pillow-heif`), beide stehen unter der GPL.

`packaging/licenses.py` stellt beim Bauen die Lizenzen aller Pakete und Bibliotheken zusammen und legt sie als `dcim_toolbox/licenses.txt` in die App. Kommt eine unbekannte Bibliothek dazu, bricht der Bau ab: in `_LIBRARIES` eintragen und den Text in `packaging/licenses/` ablegen, falls ihn kein Paket mitbringt. Fehlt nur der Text, nennt der Bau das am Ende.

GPL und LGPL verlangen, dass es zu den mitgelieferten Teilen den Quelltext gibt. `packaging/quelltexte.txt` nennt dafür die genauen Fassungen mit Adressen, abgelesen aus den Bauskripten von PyAV (`pyav-ffmpeg`), pillow-heif und rawpy. `licenses.sources` setzt die Versionen ein, die Angaben stehen vorne im Lizenzfenster und als `Quelltexte.txt` im DMG neben der App. Ändert sich die Version von PySide6, PyAV, pillow-heif oder rawpy, bricht der Bau ab: Adressen neu nachsehen und `SOURCE_VERSIONS` anpassen.

## Anleitungen

Die drei Beispiele sind an einer Kopie des Projekts erprobt, aber nicht Teil des Programms.

### Eine neue Ansicht ergänzen

Beispiel: alle Medien ohne GPS-Koordinaten.

1. In `main_window.py` ein Symbol in `_VIEW_ICONS` eintragen. Der Schlüssel ist das erste Element des Tupels:

   ```python
   "unlocated": "pin",
   ```

2. In `_load_library_tree` den Eintrag hinzufügen:

   ```python
   add(self._library, "Ohne Koordinaten", ("unlocated",))
   ```

3. In `show_library` den Fall auflösen:

   ```python
   case ("unlocated",):
       self._show_paths(self.catalog.library_paths("lat IS NULL"), "Ohne Koordinaten", view)
   ```

4. Einen Test nach dem Vorbild von `test_library` schreiben.

Mehr ist für eine Ansicht im Raster nicht nötig. Auffrischen, Filter und Aktionen funktionieren damit. Ein reiner Ordner im Baum, der nur aufklappt, gehört zusätzlich in die Liste am Anfang von `_library_clicked`.

Für eine eigene Seite kommt hinzu:

- Widget in `_build_pages` anlegen und in `self.pages` aufnehmen.
- In `show_library` `self._view` setzen, `_leave_viewer()` aufrufen und die Seite zeigen. Vorbild ist `_show_tags`.
- In `_index_finished` auffrischen, wenn ein Abgleich den Inhalt ändert.
- `targets()` erweitern, falls Aktionen auf der Seite wirken sollen.

### Eine neue Spalte ergänzen

Beispiel: Höhe über dem Meer. `metadata.read` liefert sie schon als `altitude`.

1. In `catalog.py` die Spalte am Ende von `files` in `_SCHEMA` ergänzen: `altitude REAL`.
2. Dieselbe Spalte in die Liste in `_prepare` aufnehmen: `("altitude", "REAL")`.
3. Sollen vorhandene Dateien neu gelesen werden, nach dem Block für Version 3 eine neue Version anlegen:

   ```python
   if self._db.execute("PRAGMA user_version").fetchone()[0] < 4:
       self._db.execute("UPDATE files SET meta_done=0")
       self._db.execute("PRAGMA user_version=4")
   ```

   Das setzt nur die Metadaten zurück. Gesichter und Namen bleiben erhalten. Das Neulesen kann bei großen Bibliotheken dauern.

4. `save_metadata` um den Wert erweitern und ihn in `indexer._index_file` übergeben.
5. Überlegen, ob `ensure` die Spalte bei geänderten Dateien leeren muss. Bei Werten aus `save_metadata` ist das nicht nötig, weil sie ohnehin überschrieben werden.
6. Festlegen, was `NULL` bedeutet. Bei `camera` und `country` heißt es „noch nicht geprüft“.
7. Testen, dass ein alter Katalog ohne die Spalte weiter funktioniert und seine Angaben behält.

### Eine neue Batch-Aktion ergänzen

Beispiel: das Aufnahmejahr als Schlagwort vergeben.

1. In `_build_actions` in die Liste `self._file_actions` aufnehmen. Damit steht der Befehl im Menü „Bearbeiten“ und im Kontextmenü des Rasters:

   ```python
   self._action(edit, "Jahr als Schlagwort", self.tag_year),
   ```

2. Die Aktion schreiben und `metadata` oben importieren:

   ```python
   def tag_year(self) -> None:
       paths = self.targets()
       if not paths:
           return

       def work() -> int:
           for path in paths:
               self.catalog.add_tags([path], [str(metadata.capture_date(path).year)])
           return len(paths)

       def done(number: int) -> None:
           self.statusBar().showMessage(f"{number} Dateien verschlagwortet", 5000)
           self._changed(paths)

       self.tasks.run(work, done, lambda error: QMessageBox.warning(self, "Schlagwörter", str(error)))
   ```

3. Prüfen, was danach aufzufrischen ist: `_changed(paths)` für Angaben, `reload()` für geänderte Dateien, `_load_library_tree()` für Zahlen und Einträge im Baum.

Dauert die Arbeit lange oder braucht sie Einstellungen, nimm einen Dialog nach dem Vorbild von `BatchDialog`: Fortschritt über ein Signal, Abbruch über ein `threading.Event`, Fehler je Datei sammeln und am Ende nennen. Die Logik selbst gehört ohne Qt nach `batch.py`.

Ändert sich die Bedienung, passe auch `README.md` und beide Handbücher an.

## Ablauf mit Agenten

Wer mit Claude Code oder Codex an DCIM Toolbox arbeitet, bekommt Unterstützung durch `.agents/hooks/workflow.py`. Die Rollen und Regeln stehen in `CLAUDE.md`. Das Skript braucht nur `python3` ab 3.9, ohne weitere Pakete, und läuft, wenn das Programm in diesem Ordner gestartet wird. Es stammt aus der Vorlage [projects-workspace-template](https://github.com/thetekbrain/projects-workspace-template). Damit sich neue Fassungen leicht übernehmen lassen, bleiben Code und Meldungen englisch.

Rollen und Hook in `.agents/` gelten für beide Programme. Modelle und Hook-Einrichtung stehen in `.claude/` und `.codex/`.

Codex lädt beides nur, wenn du dem Projekt vertraust, und führt Hooks erst aus, nachdem du sie geprüft hast. Bestätige das, wenn Codex fragt, oder öffne `/hooks` im Codex-Terminal. Nach einer Änderung an `.codex/hooks.json` ist das erneut nötig. Codex braucht in `.codex/agents/` genaue Modellnamen wie `gpt-6.2-sol`. Passe sie an, wenn ein neueres Modell erscheint.

| Zeitpunkt | Was der Hook tut |
|---|---|
| Beginn der Sitzung | gibt `STATUS.md` weiter und nennt ungeprüften Code |
| Ende einer Antwort | verlangt eine Prüfung, wenn sich Code geändert hat, einmal je Stand |
| Ende einer Antwort, drei Stunden nach der letzten Projektprüfung | verlangt den `guardian`, wenn sich seitdem Code geändert hat |
| Vor `git commit` | fragt nach (Claude Code) oder blockiert (Codex), wenn Code ungeprüft ist, die letzte Projektprüfung fehlschlug oder Punkte in `STATUS.md` offen oder noch nicht in `docs/HISTORY.md` sind |
| Ab 300.000 Tokens, in Codex ab 80 % eines kleineren Kontextfensters | verlangt die Übergabe und danach das Leeren der Sitzung |

- Markdown braucht keine Prüfung. Alles andere zählt als Code, auch `pyproject.toml` und `uv.lock`.
- Auch ein `git pull` oder Branchwechsel ändert den Code und kann eine Prüfung auslösen.
- Der Hook erinnert, er ist keine Sperre. Befehle im eigenen Terminal betrifft er nicht.
- Codex-Hooks können nicht nachfragen. Willst du trotzdem einchecken, mach es im eigenen Terminal.
- In Codex ist den Prüfern das Ändern nur per Anweisung untersagt, nicht technisch.
- Leeren kann der Hook die Sitzung nicht selbst. Das macht der Agent über die App, nach Rückfrage, oder du mit `/clear` (Claude Code) oder `/new` (Codex).
- `WORKFLOW_TOKEN_LIMIT` und `WORKFLOW_GUARDIAN_HOURS` ändern die Grenzen, in Claude Code zum Beispiel unter `env` in `.claude/settings.local.json`. Bei ungültigen Werten gilt der Standard, mit einer Warnung.
- Der Zustand liegt in `.git/agent-workflow.json`, also nur auf diesem Rechner. Ohne die Datei gilt der aktuelle Code als geprüft.
- Nach Änderungen am Hook `python3 scripts/test-workflow.py` ausführen.

## Bekannte Grenzen

### Verhalten, das überrascht

- **Stark veränderte Dateien verlieren Gesichtszuordnungen.** `save_faces` überträgt `person_id` und `rejected` beim Neuanalysieren auf das ähnlichste neue Gesicht derselben Datei (ab `SAME_PERSON`). Erreicht kein neues Gesicht die Schwelle, geht die Zuordnung verloren.
- **Bitgleich im Raster.** In einer Gruppe können Dateien außerhalb der aktuellen Filter liegen. `_select_copies` wählt nur sichtbare aus.
- **Defekte Dateien** versucht der Abgleich mit geladenen Modellen jedes Mal neu zu öffnen, weil für sie nie ein Ergebnis gespeichert wird.

### Was fehlt

- Rückgängig gibt es nur für das Verschieben und für Zeitkorrekturen.
- Bewertungen und Schlagwörter werden nicht in Dateien oder XMP geschrieben.
- Die Zustimmung zu Kartenbildern lässt sich nur in `settings.ini` zurücknehmen (`map_tiles`).
- Abgebrochene Downloads beginnen bei der angefangenen Datei von vorn.
- Nichts verhindert, dass zwei Programme denselben Katalog öffnen.

### Größe der Bibliothek

- `assign_persons` und `loose_faces` laden alle betroffenen Gesichtsvektoren in den Speicher und vergleichen jedes offene Gesicht mit allen anderen.
- `group_duplicates` vergleicht jedes Bild mit jedem. Der Aufwand wächst quadratisch.
- `search_vector` liest bei jeder Suche alle Vektoren.

### Plattformen

Der Code enthält Zweige für Windows und Linux. Ein Bauskript gibt es nur für macOS. Die Modelle rechnen auf allen Systemen mit der CPU (`CPUExecutionProvider`).
