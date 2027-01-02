# Vorschlag: Fotos auf nicht verbundenen Laufwerken zeigen

Stand 01.01.2027. Am Code geprüft, Entscheidungen am Ende. Wie weit die Schritte sind, steht in `STATUS.md`.

## Ziel

Ziehst du eine Festplatte ab, bleiben ihre Fotos und Videos in der Bibliothek sichtbar: mit Miniatur, Datum, Sternen und
Schlagwörtern und einem Zeichen, dass die Datei gerade nicht da ist. Ordnen geht weiter. Was die Datei selbst braucht, sagt
die App vorher, statt mit einer Fehlermeldung abzubrechen.

## Heute

| Befund | Stelle |
|---|---|
| Das Raster fragt jede Datei ab und lässt nicht erreichbare weg. Die Zahlen links zählen sie mit, das Raster ist leer | `ui/grid.py`, `make_items` |
| Die Miniatur liegt noch auf der Platte, wird aber nicht gefunden: Ihr Name braucht Größe und Zeit der Originaldatei. Beides steht genau so im Katalog, der Name lässt sich daraus bilden (ausprobiert) | `ui/thumbs.py`, `_cache_path` |
| Sterne, Farbe, Schlagwörter, Bildtexte, Sammlung, Drehen und Person eintragen scheitern ohne Datei, obwohl sie nur den Katalog betreffen. Ort setzen und Schlagwort entfernen gehen (ausprobiert) | `catalog.py`, `ensure` |
| Kopierst du ein Foto in die Bibliothek, während das Laufwerk mit dem Original fehlt, wandert der Eintrag zur Kopie. Das Original steht nach dem Anstecken ohne Sterne da (ausprobiert) | `catalog.py`, `ensure` |
| `ensure` fragt die Datei teils ab, während der Katalog gesperrt ist. Antwortet ein Netzlaufwerk nicht, steht dann auch die Oberfläche | `catalog.py`, `set_rating` und andere |
| Einmal gescheiterte Miniaturen gelten bis zum Neustart oder Verdrängen als kaputt, auch nach dem Anstecken | `ui/thumbs.py`, `_memory` |
| Nach dem An- oder Abstecken werden nur Laufwerksliste und Baum erneuert, nicht das Raster | `ui/main_window.py`, `_volume_timer` |

Gut ist schon: `cleanup.py` löscht nur, wenn das Laufwerk verbunden und der Ordner lesbar und nicht leer ist. Der Export nennt fehlende
Dateien vorher. Workflows zählen sie als „nicht verfügbar“. **Dieses Schutzverhalten bleibt unverändert.**

## Drei Zustände

| Zustand | Woran erkannt | In der Bibliothek |
|---|---|---|
| da | Datei antwortet | wie heute |
| nicht verbunden | Laufwerk fehlt in der Liste der Laufwerke, oder der Bibliotheksordner ist nicht erreichbar | sichtbar, gekennzeichnet |
| gelöscht | Laufwerk und Ordner sind da, die Datei nicht, oder `missing_since` ist gesetzt | ausgeblendet wie heute, Schonfrist wie heute |

- Ein leerer Ordner auf einem verbundenen Laufwerk ist nicht eindeutig. Seine Dateien bleiben ausgeblendet wie heute, und die Einträge
  bleiben geschützt. Sonst stünden gelöschte Fotos als „nicht verbunden“ da.
- „Nicht verbunden“ kommt nicht in den Katalog, sondern wird beim Anzeigen bestimmt. Keine Schemaänderung, die Sicherung bleibt gleich.
- Bestimmt wird es je Ordner und Laufwerk, nicht je Datei. Auf ein fehlendes Laufwerk greift die App dabei nicht zu.
- Ist das Laufwerk da, aber der Bibliotheksordner umbenannt oder gesperrt, heißt es „Ordner „Reise“ ist nicht erreichbar“ statt
  „Laufwerk nicht verbunden“. Sonst behandelt die App beides gleich.
- Lässt sich die Liste der Laufwerke nicht lesen, liefert `volumes.mounted` eine leere Liste. Dann gilt der letzte bekannte Stand, sonst
  stünde kurz alles Externe als „nicht verbunden“ da.
- Sammlungen können Dateien außerhalb der Bibliotheksordner enthalten. Für sie zählt nur das Laufwerk.

## So sieht es aus

- **Raster:** kleines graues Abzeichen mit durchgestrichenem Laufwerk unten rechts auf dem Bild (oben links sitzt das Häkchen, oben rechts
  RAW und Video). Die Farben des Fotos bleiben. Tooltip: „Laufwerk „Reise“ ist nicht verbunden. Du siehst die gespeicherte Vorschau.“
- **Ohne Miniatur:** graue Fläche mit demselben Zeichen, nicht das Zeichen für kaputte Dateien. Name und Sterne stehen darunter.
- **Anzahl:** „12.480 Dateien, 3.100 davon nicht verbunden“.
- **Alle Ansichten aus dem Katalog** zeigen sie: Alle Medien, Ordner, Sammlungen, Personen, Orte, Karte, Schlagwörter, Suche, Unscharf, Augen zu.
  Ausnahme sind beide Duplikat-Ansichten: Ohne Datei lässt sich nichts sicher vergleichen oder löschen.
- **Ordnermodus** und **Import** zeigen weiter nur, was wirklich auf der Platte liegt.
- **Größe und Datum** kommen aus `files` (`size`, `mtime_ns`, `taken`), sortiert und gefiltert wird wie sonst.

## Betrachter und Info-Bereich

- **Foto:** die Miniatur mit 512 Pixeln, oben der Hinweis „Vorschau, Laufwerk nicht verbunden“. Gesichterrahmen, Blättern und Diashow
  gehen. „RAW“ und weitere Seiten sind aus. Die Prozentanzeige entfällt, weil sie nur die Vorschau messen würde.
- **Video:** Standbild mit demselben Hinweis statt der Fehlermeldung des Players, Abspielen ist aus.
- **Ohne Miniatur:** Hinweis mit dem Namen des Laufwerks.
- **Vergleichen** ist gesperrt: Schärfe lässt sich an der kleinen Vorschau nicht beurteilen.
- **Info-Bereich:** Datum, Größe, Kamera, Objektiv und Ort aus dem Katalog. Gesichter werden notfalls aus der Miniatur geschnitten.

## Was geht, was nicht

| Aktion | Nicht verbundene Dateien |
|---|---|
| Sterne, Farbe, Schlagwörter, Vorschläge, Bildtexte, Sammlungen, Personen, Ort, Drehen | gehen, stehen im Katalog |
| IPTC-Vorlage | geht, verglichen wird mit dem Katalog |
| Suchen, filtern, ähnliche Bilder finden, Karte | gehen |
| XMP schreiben, auch automatisch | übersprungen, eine gemeinsame Meldung statt einer je Bewertung |
| XMP einlesen, Datum aus Dateinamen schreiben | übersprungen |
| Zeit und Ort prüfen | übersprungen, Zahl steht im Fenster. Heute fehlen sie dort ohne Hinweis |
| Zeitkorrekturen zurücknehmen | geht, wenn sie nur im Katalog stehen. Was in die Datei geschrieben wurde, bleibt bis zum Anstecken |
| Export, Druck, Kopieren nach | übersprungen, Zahl steht vorher da (Export und Druck können das schon). Heute bricht „Kopieren nach“ bei der ersten fehlenden Datei ab |
| Umbenennen, Verschieben, Organisieren, auf Ordner ziehen | übersprungen. Ein nicht verbundener Ordner nimmt nichts an |
| In den Papierkorb | übersprungen, der Eintrag bleibt |
| In andere Programme ziehen, Im Finder zeigen | nicht verbundene fehlen beim Ziehen, sonst Meldung wie heute |
| Mit KI auswerten, Workflows, Duplikate, Archiv | übersprungen wie heute, mit Zahl |

Ist alles Ausgewählte nicht verbunden: „Dafür muss das Laufwerk „Reise“ verbunden sein.“ Bei gemischter Auswahl steht es in der Rückfrage oder
der Statuszeile: „12 Dateien sind nicht verbunden und werden übersprungen.“ Eine gemeinsame Prüfung im Hintergrund teilt die Auswahl auf,
damit nicht jede Aktion ihre eigene Regel hat. Sie gilt auch für Aktionen, die ohne Auswahl alle angezeigten Dateien nehmen
(Datum schreiben, Organisieren, Zeit und Ort prüfen).

## An- und Abstecken, Netzlaufwerke

- Wird ein Laufwerk abgezogen oder angesteckt, ändern sich nur die Kennzeichen. Auswahl, Stelle und Sortierung bleiben, Suchen starten nicht neu.
- Nach dem Anstecken versucht die App gescheiterte Miniaturen neu und prüft im Hintergrund, ob Dateien inzwischen fehlen.
  Neue Dateien findet wie bisher der Abgleich, er startet nicht von selbst.
- Ein schlafendes Netzlaufwerk gilt als verbunden, antwortet aber nicht. Die Prüfung läuft deshalb je Laufwerk in einem eigenen
  Hintergrund-Thread. Kommt nach rund 3 Sekunden nichts, zeigt das Raster den Stand aus dem Katalog und trägt das Ergebnis nach.
- Direkte Dateizugriffe im Oberflächen-Thread kommen in den Hintergrund: `ImageLoader.load` und `formats.page_count` im Betrachter,
  `organize.to_drop` beim Ziehen, `ingest.is_card`, der zuletzt geöffnete Ordner beim Start, Umbenennen im Stapel und der Papierkorb.

## Tempo

Gemessen mit 100.000 leeren Testdateien auf einer lokalen SSD. Echte Platten und Netzlaufwerke sind langsamer und nicht gemessen.

| Schritt | Zeit |
|---|---|
| jede Datei abfragen wie heute | 677 ms |
| Größe und Zeit aus dem Katalog, in Blöcken zu 500 | 182 ms |
| dasselbe in einer Abfrage | 24 ms |
| Laufwerk je Ordner bestimmen | 16 ms |
| Liste der Laufwerke holen | 9 ms |
| Angaben holen und sortieren, heute im Oberflächen-Thread | 533 ms |

Nicht verbundene Dateien machen das Laden also schneller. Das Holen der Angaben (465 der 533 ms) zieht mit in den Hintergrund um.
Für getrennte Leseverbindungen ist der Plan eine Vorarbeit: Neue Abfragen lesen nur, und unter der Katalogsperre wird keine Datei mehr abgefragt.

## Miniaturen behalten

Ist der Speicher voll (2 GiB oder 64 KiB je Datei), löscht die App die am längsten nicht benutzten. Verbundene Dateien bekommen beim nächsten
Abgleich eine neue Miniatur, nicht verbundene nicht. Nach und nach verschwänden so gerade die Vorschauen, die man braucht. Künftig gehen
deshalb nur Miniaturen, die sich neu erzeugen lassen. Die Namen der geschützten sind für 100.000 Dateien in 31 ms berechnet.

## Schritte

Jeder Schritt ist für sich nützlich und bekommt Tests, Testplan, Handbuch, englische Texte und eine Version.

1. **Ordnen ohne Datei.** Angaben zu schon erfassten Dateien fragen die Datei nicht mehr ab. Fehlt das Laufwerk des Originals, bekommt eine
   Kopie eigene Einträge mit übernommenen Angaben, und das Original behält seine. Die Liste der Laufwerke wird dafür vor der
   Katalogsperre geholt, nicht darin. (`catalog.py`)
   *Fertig, wenn* alle Angaben aus der Tabelle oben ohne Laufwerk gespeichert werden und Original wie Kopie ihre Sterne haben.
2. **Aktionen teilen die Auswahl auf.** Gemeinsame Prüfung, Meldungen, gezieltes Überspringen. Nützt schon heute, wenn ein Laufwerk im
   Betrieb verschwindet. (`cleanup.py` oder `volumes.py`, `ui/main_window.py`, `ui/xmp_sync.py`, Dialoge)
   *Fertig, wenn* jede Zeile der Tabelle mit gemischter Auswahl getestet ist und die verbundenen Dateien ganz bearbeitet werden.
3. **Im Raster sichtbar.** Einträge und Miniaturnamen aus dem Katalog, Abzeichen, Anzahl, Filmstreifen, Karte und Schlagwörter.
   (`ui/grid.py`, `ui/thumbs.py`, `ui/filmstrip.py`, `ui/map_view.py`, `ui/theme.py`)
   *Fertig, wenn* nach dem Abziehen und Neustarten dieselben Fotos mit Miniatur dastehen, gelöschte aber nicht.
4. **Betrachter und Info-Bereich.** (`ui/viewer.py`, `ui/panels.py`)
   *Fertig, wenn* Foto, RAW, Video und PDF offline eine Vorschau oder einen klaren Hinweis zeigen und kein Dateifehler erscheint.
5. **An- und Abstecken, Netzlaufwerke.** (`ui/main_window.py`, `ui/thumbs.py`, `ui/common.py`)
   *Fertig, wenn* Auswahl und Stelle erhalten bleiben und die Oberfläche bei einem künstlich hängenden Laufwerk bedienbar bleibt.
6. **Miniaturen schützen.** (`ui/thumbs.py`, `catalog.py`)
   *Fertig, wenn* ein voller Speicher keine Miniatur einer nicht verbundenen Datei löscht.

Schritt 2 kommt vor 3, damit sichtbare Fotos nicht erst Fehlermeldungen auslösen.

## Risiken

- **Gelöschtes sieht aus wie nicht verbunden oder umgekehrt.** Deshalb dieselbe Prüfung wie in `cleanup.py`, mit deren vorhandenen Tests.
  `cleanup.check` und `mark` werden nicht gelockert.
- **Original und Kopie (Schritt 1).** Wer eine Datei verschiebt und danach das alte Laufwerk abzieht, hat bis zum nächsten Abgleich mit
  Laufwerk zwei Einträge. Übernommen werden müssen auch Personen, Drehung, Zeitkorrektur und die Merker in
  `xmp_flags`, die bewusst geleerte Angaben schützen. `inherit_notes` kennt sie heute nicht.
- **Gleichnamige Laufwerke.** Zwei Platten namens „Ohne Titel“ kann die App im Raster nicht unterscheiden. Das ist heute schon so.
- **Veraltete Vorschau.** Wurde ein Foto anderswo geändert, zeigt die App bis zum Anstecken die alte.
- **Nach dem Zurückspielen auf einem neuen Mac** gibt es noch keine Miniaturen. Bis zum ersten Abgleich steht dort das Zeichen.

## Tests und Dokumentation

- `test_cleanup.py`, `test_volumes.py`: drei Zustände, leerer Ordner, Ordner außerhalb der Bibliothek; alle vorhandenen Tests bleiben unverändert grün.
- `test_core.py`: Angaben ohne Datei, Kopie neben fehlendem Original. `test_thumbs.py`: Name aus dem Katalog, neuer Versuch, geschützte Miniaturen.
- `test_ui.py`: Raster, Anzahl, jede Aktion gemischt und ganz ohne Laufwerk, An- und Abstecken, hängendes Laufwerk, 100.000 Einträge; Fotos und Videos.
- **Testplan**, neue Zeilen: „zeigt Dateien nicht verbundener Laufwerke mit Miniatur und Kennzeichen“, „speichert Angaben ohne Laufwerk“,
  „überspringt sie bei Aktionen mit Datei und sagt es vorher“ (Muss), „bleibt bei einem hängenden Netzlaufwerk bedienbar“ (Muss),
  „behält ihre Miniaturen“ (Soll). Von Hand: H4 erweitern, neu ein schlafendes Netzlaufwerk.
- **Benutzerhandbuch:** neuer Abschnitt „Fotos auf nicht verbundenen Laufwerken“, dazu Hinweise bei Ordnern, Export, XMP und „Fehlende
  Dateien bereinigen“. **Entwicklerhandbuch:** „Laufwerke“, „Fehlende Dateien“, Miniaturen und der Ablauf beim Laden.

## Entschieden am 01.01.2027

1. Nicht verbundene Fotos sind immer zu sehen, ohne Schalter. Ein Filter kann später dazukommen.
2. XMP-Dateien holt die App nicht von selbst nach. Sie meldet es, und du schreibst sie nach dem Anstecken über „XMP-Begleitdateien
   schreiben …“.
3. Es bleibt bei Vorschauen mit 512 Pixeln.
