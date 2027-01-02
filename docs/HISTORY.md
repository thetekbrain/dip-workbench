# Verlauf der erledigten Aufgaben

Abgehakte Listen aus `STATUS.md`, neueste oben. Ein Eintrag gehört zu einem Commit und wird direkt davor angelegt. Er hält
fest, wie geprüft und was abgesprochen wurde. Was Benutzer merken, steht in `CHANGELOG.md`, offene Wünsche in `TODO.md`.

So sieht ein Eintrag aus:

```md
## TT.MM.JJJJ: Kurzer Titel (Version, falls es eine neue gibt)

- [x] Erledigter Punkt

**Geprüft:** Befehle mit Ergebnis und das Urteil des Reviewers.
**Entschieden:** Absprachen mit dem Benutzer, die später wichtig sind. Weglassen, wenn es keine gibt.
**Verschoben:** Was nicht fertig wurde, warum und wo es jetzt steht. Weglassen, wenn es nichts gibt.
```

Absprachen in eigenen Worten zusammenfassen. Nie Gesprächsverläufe, Zugangsdaten, private Namen, Pfade oder Angaben zu Fotos
eintragen, das Repository ist öffentlich. Alte Einträge nicht umschreiben.

## Einträge

## 02.01.2027: Scharfe Kanten farbig im Betrachter (0.40.0)

- [x] Verfahren nach darktable (GPL 3 oder neuer, mit Quellenangabe) ohne Qt und ohne neues Paket, fest statt je Foto angepasst: Ein
      ganz unscharfes Foto bekommt fast keine Farbe
- [x] Anzeige im Betrachter und beim Vergleichen, ein- und ausschaltbar, Rechnung im Hintergrund, passt beim Zoomen und Drehen
- [x] Für Fotos, RAW und Seiten; bei Videos aus, nur das Standbild bei fast gleichen Videos wird gefärbt. Originale bleiben unverändert
- [x] Tests, Testplan, Handbücher, englische Texte, hell und dunkel angesehen
- [x] Unabhängig geprüft

**Geprüft:** `uv run python scripts/run-tests.py`, 836 gelaufen, 0 fehlerhaft, 0 übersprungen. Reviewer im dritten Anlauf PASS,
Projektprüfung PASS. Nicht geprüft: gebaute App, echter Bildschirm, RAW-Dateien einer Kamera (nur erzeugte DNG) und die Schwelle an Porträts, Handyfotos und hoher ISO.
**Entschieden:** Der Knopf „RAW entwickeln“ heißt nur noch „RAW“, damit Kameranamen bei 1280 Breite lesbar bleiben (vom Benutzer
freigegeben). Verwackeln erkennt die Anzeige nicht: Eine Prüfung dafür nahm auch scharfen Bildern die Farbe und ist entfernt. Das hat
der Hauptagent festgelegt und dem Benutzer gesagt.
**Verschoben:** Das Fokusfeld der Kamera und drei kleine Funde der Projektprüfung stehen in `TODO.md`.

## 01.01.2027: Fast gleiche Bilder stellen keine Datei sich selbst gegenüber (0.40.0)

- [x] Verknüpfungen und zweite Wege zur selben Datei gelten bei Fotos und Videos nicht als fast gleich
- [x] Direkt vor dem Papierkorb prüfen: Eine behaltene Datei ist da und eine andere als jede wegzulegende
- [x] Tests für beides mit Foto und Video, Testplan, Handbücher, Änderungsliste

**Geprüft:** `uv run python scripts/run-tests.py`, 769 gelaufen, 0 fehlerhaft, 0 übersprungen. Die 12 neuen Fälle scheitern ohne die
Korrektur. Reviewer PASS, die Projektprüfung hob danach ihr FAIL auf. Nicht geprüft: echter Papierkorb, Netzlaufwerke, gebaute App.
**Entschieden:** Der Benutzer will danach zuerst scharfe Kanten im Betrachter farbig sehen, das Fokusfeld der Kamera später.
Ideen aus Chromaforge, lightcraft und RapidReady stehen in `TODO.md`.
**Verschoben:** Doppelte Einträge nach geänderter Schreibweise, erneute Prüfung bei bitgleichen Dateien und doppelt eingehängte
Freigaben stehen in `TODO.md`.

## 01.01.2027: Offline-Fotos, Schritt 1: Ordnen ohne Datei (0.40.0)

- [x] Angaben zu erfassten Dateien lassen sich ohne Laufwerk speichern, ohne die Datei abzufragen
- [x] Unter der Katalogsperre fragt keine dieser Angaben mehr eine Datei oder die Laufwerke ab
- [x] Fehlt das Laufwerk des Originals, bekommt die Kopie einen eigenen Eintrag mit allen Angaben, das Original behält seinen
- [x] Verschobene Dateien auf verbundenen Laufwerken nehmen ihren Eintrag weiter mit, in jeder Reihenfolge der Auswahl
- [x] Verschwindet das Laufwerk mitten im Abgleich, gehen keine Angaben verloren
- [x] Der Abgleich verschobener Dateien bleibt schnell
- [x] Tests, Testplan, Entwicklerhandbuch, Änderungsliste, Benutzerhandbuch

**Geprüft:** Alle 757 Tests grün. Drei unabhängige Prüfungen: Die erste fand Datenverlust beim Abziehen während des Abgleichs, die zweite eine
Endlosschleife bei gemischter Auswahl, beides ist behoben, die dritte endete mit PASS. Nicht geprüft: echte Laufwerke zum Abziehen,
Netzlaufwerke, Windows, Linux und die gebaute App.
**Entschieden:** Nicht verbundene Fotos sind später immer zu sehen, ohne Schalter. XMP-Dateien holt die App nicht von selbst nach. Es bleibt bei
Vorschauen mit 512 Pixeln.
**Verschoben:** Kleine Funde der letzten Prüfung und die Schritte 2 bis 6, siehe `TODO.md`.

## 01.01.2027: Häkchen im Ordnerbaum, Hinweis auf neue Dateien (0.40.0)

- [x] Ordner der Bibliothek haben im Ordnerbaum ein Häkchen im Symbol, verknüpfte Ordner nicht
- [x] Ein Knopf nennt neue Dateien im geöffneten Ordner samt Unterordnern und nimmt sie auf Klick auf
- [x] Das Zählen läuft für sich und bricht beim Ordnerwechsel und beim Beenden sofort ab
- [x] Handbuch, Änderungsliste, Testplan

**Geprüft:** Alle 634 Tests grün. Die erste unabhängige Prüfung endete mit FAIL, die Funde sind behoben, die zweite mit PASS. Die
letzten kleinen Korrekturen danach sind nur durch Tests geprüft. Nicht geprüft: die gebaute App und Netzlaufwerke.
**Entschieden:** Veränderte Dateien meldet der Knopf nicht, die findet der Abgleich.
**Verschoben:** Der Text „In der Bibliothek“ bei verknüpften Ordnern, siehe `TODO.md`.

## 30.12.2026: Ordner über der Bibliothek, mitlaufende Zahlen, Orte mit Stadtteilen (0.40.0)

- [x] Ordnerbaum zeigt bis zu drei Ebenen über einem Bibliotheksordner, Rechtsklick nimmt sie auf
- [x] Zahlen neben den Ordnern laufen beim Prüfen und Einlesen mit, Auswahl, Bildlauf und Zugeklapptes bleiben
- [x] Orte als Land, Stadt, Stadtteil. Vorhandene Kataloge bestimmen Stadtteile beim nächsten Abgleich, ohne neu einzulesen
- [x] Handbuch, Änderungsliste, Testplan

**Geprüft:** Alle 627 Tests grün. Vier unabhängige Prüfungen, der Ordnerbaum am Ende ohne Fund. Die letzten Funde an der Regel für
Stadtteile sind behoben, aber nur durch Tests geprüft. Nicht geprüft: die gebaute App.
**Entschieden:** Stadtteile stehen unter ihrer Stadt, Orte ohne Stadtteile bleiben ein einfacher Eintrag.

## 30.12.2026: Neuer Name DCIM Toolbox (0.40.0)

- [x] App, Paket `dcim_toolbox`, Befehle, App-Kennung und Umgebungsvariablen umbenannt, vom Benutzer entschieden
- [x] Einstellungen, KI-Modelle und Cache ziehen beim ersten Start um, auch wenn der Katalog woanders liegt. Läuft die alte App
      noch, bleibt alles am alten Ort
- [x] Sicherungen enden auf `.dcimcat`, Zwischenname `.dcim-toolbox-`. Alte Endungen und Zwischennamen werden weiter erkannt
- [x] Unabhängig geprüft (PASS). Die gemeldeten kleinen Mängel an CLI, Pfaden mit Anführungszeichen und Texten sind behoben

Historische Texte behalten den alten Namen. Die Adressen in der README gelten erst, wenn die Repositorys umbenannt sind.

## 30.12.2026: KI beim Abgleich wählen (0.40.0)

- [x] Gesichter, Schlagwörter und Bildinhalte beim Abgleich einzeln ausschalten
- [x] Ordner, Archiv, Jahr oder Monat gezielt mit der KI auswerten
- [x] Handbuch, Änderungsliste, Testplan
- [x] Tempo beim Erfassen gemessen, Ergebnis in `TODO.md`
- [x] ART auf „Optional“ verschoben, erst nach den Hauptfunktionen

**Geprüft:** Alle 612 Tests grün. Die erste unabhängige Prüfung fand drei Fehler bei „Anhalten“, beim Verschieben des Katalogs und beim
Zurückspielen, die zweite endete mit PASS. Nicht geprüft: die gebaute App und echte KI-Modelle.

## 30.12.2026: Release von 0.39.1 vorbereiten, Aufgabenliste abgeglichen

- [x] `TODO.md` am Code geprüft: sechs Punkte waren erledigt, bei halb Fertigem steht jetzt, was fehlt
- [x] Gebaute App mit Testfotos ausprobiert: Löschen neben einem RAW, Umbenennen mit fremder Begleitdatei, Fenster für KI-Modelle
- [x] Änderungsliste mit Datum, Version in README und Handbuch

**Geprüft:** Alles wie erwartet. Am Programm ist nichts geändert. Nicht ausprobiert: ein echter Download in der gebauten App.

## 29.12.2026: Begleitdateien absichern, Speicherort der KI-Modelle (0.39.1)

- [x] `x.NEF.arp` und `x.NEF.xmp` bleiben beim RAW, auch wenn daneben `x.NEF.jpg` liegt, beim Löschen, Verschieben, Umbenennen, Kopieren
      und beim Abgleich von XMP
- [x] Umbenennen hält vor dem ersten Schritt an, wenn eine fremde Begleitdatei im Weg liegt oder zwei denselben Namen bekämen
- [x] Fenster „KI-Modelle und Ortsdaten“ nennt den Speicherort, öffnet ihn und zeigt die Dateinamen aus dem Ordner
- [x] Text über dem Fortschrittsbalken wird nicht mehr abgeschnitten
- [x] Letzte Punkte der Zusammenführung abgehakt

**Geprüft:** Alle Tests grün, dazu Zufallstests für Umbenennen und Verschieben ohne verlorene Begleitdatei. `reviewer` zu den Begleitdateien:
FAIL (zwei Begleitdateien mit demselben neuen Namen), nach der Korrektur PASS. Das Fenster nur als gezeichnetes Bild.
**Verschoben:** Reste beim Verschieben neben fremden Begleitdateien, beim Hinzukommen zu einer anderen Aufnahme und nach Abstürzen, stehen in
`TODO.md`.

## 29.12.2026: Release von 0.39.0 vorbereiten

- [x] Reiter der Seite „Import“ in der gebauten App über die Bedienungshilfen ausprobiert, mit Testfotos und eigenem Datenordner
- [x] Änderungsliste mit Datum der Veröffentlichung, auch für 0.38.2, das kein eigenes Release bekommt

**Geprüft:** Alle drei Reiter zeigen ihre Dateien und den passenden Knopf. Am Programm ist nichts geändert.
**Entschieden:** VoiceOver ist keine Voraussetzung für ein Release und steht in `TODO.md` ganz hinten.

## 29.12.2026: Eingabetaste statt Bedienungshilfen in der Seitenleiste (0.39.0)

- [x] Lösung für Einträge der Seitenleiste aus dem vorigen Eintrag entfernt: In der gebauten App wirkte sie nicht
- [x] Eingabetaste öffnet Einträge der Seitenleiste
- [x] Aussage in der Änderungsliste korrigiert

**Ursache:** Qt führt für Listeneinträge auf macOS nicht die Aktion aus, die unsere Tests direkt ausgelöst hatten. Steht in `TODO.md`.
**Geprüft:** Alle 592 Tests grün. In der gebauten App: Umschalter über die Bedienungshilfen, Eingabetaste in der Bibliothek. `reviewer`: PASS.
**Offen:** Reiter der Seite „Import“ in der gebauten App und VoiceOver, steht in `TODO.md`.

## 29.12.2026: Einzahl und Bedienungshilfen (0.39.0)

- [x] Einzahl in 19 Rückfragen und Meldungen ergänzt, deutsch und englisch
- [x] Umschalter, Seitenleiste und Reiter der Seite „Import“ reagieren auf die Bedienungshilfen

**Geprüft:** Alle 591 Tests grün. `reviewer`: zweimal FAIL (schon gewählte und nur aktuelle Einträge, Pfeil rechts), nach der Korrektur PASS.
**Verschoben:** Ausprobieren in der gebauten App mit VoiceOver, steht in `TODO.md`. Dafür braucht es einen neuen Bau.

## 29.12.2026: Tests in Paketen

- [x] `scripts/run-tests.py`: Pakete zu acht Tests mit eigenem Prozess, Abgleich mit der Zahl der gesammelten Tests
- [x] Ablauf auf GitHub und Anleitungen umgestellt
- [x] Zwei Funde aus dem Ausprobieren der gebauten App in `TODO.md`

**Geprüft:** Alle 588 Tests grün in 72 Sekunden. Fehler, hängender Test, Absturz und fehlerhafte Testdatei lassen den Lauf scheitern.
Der erste Lauf auf GitHub fand einen Test, der nicht auf die Begleitdatei wartete. Er ist korrigiert.

## 29.12.2026: Zusammenführung mit DIP Revisor (0.39.0)

- [x] Stand von DIP Revisor als ein Commit hineingeführt, Paket, Programme und Name zurückbenannt, Kennung und Datenordner wie in 0.38.x
- [x] Begleitdateien im Lauf mit Journal: Stand vor dem Verschieben, Fehler im Katalog, Tauschen im Kreis, Rücknahme, Absturz
- [x] Verschieben auf exFAT, Kopie bleibt, wenn das Original schon weg ist, Rücknahme bei anderer Schreibweise des Namens
- [x] Wiederanlauf: fehlendes Laufwerk, inzwischen ersetztes Foto, andere Gerätenummer, ein Fehler hält die übrigen Läufe nicht auf
- [x] Einlesen von Speicherkarten: fertig erst mit Kopie, Sicherung und Begleitdateien, auch nach Absturz und nach dem Einsortieren
- [x] Sicherung beim Einlesen: Platz nur für das, was fehlt, belegte Namen, bearbeitete Begleitdateien
- [x] „Daten übernehmen“ liest den Katalog von DIP Revisor statt des eigenen
- [x] Seite „Import“ nennt nicht lesbare Dateien der Karte, Menüweg in der Workflow-Vorschau berichtigt
- [x] Änderungsliste, Benutzerhandbuch und README

**Geprüft:** Alle 588 Tests grün, in Paketen mit eigenem Prozess. `reviewer` viermal FAIL, Funde behoben, in der fünften Prüfung PASS (nur
noch das Einlesen). Dazu Zufallsläufe mit Abstürzen auf APFS, HFS+ und exFAT (Testabbilder) ohne Verlust. Kataloge aus 0.38.x und DIP
Revisor an Kopien erprobt. Die beiden kleinen Texte auf der Seite „Import“ und in der Workflow-Vorschau kamen nach der letzten Prüfung dazu.
**Entschieden:** Der Katalog aus DIP Revisor wird weitergeführt, der bisherige vorher gesichert. DIP Revisor wird danach archiviert.
**Verschoben:** Seltene Reste beim Einlesen und Verschieben, siehe `TODO.md`. Echte Speicherkarten, USB- und Netzlaufwerke sind nicht getestet.

## 29.12.2026: Entwicklungen aus ART mitnehmen (0.38.2)

- [x] `.arp` geht beim Umbenennen, Verschieben, Kopieren, Organisieren und Löschen mit, als `DSC_1.NEF.arp` und als `DSC_1.arp`
- [x] Tests für beide Namensformen, auch RAW und JPG mit gemeinsamer Datei
- [x] Beim Tauschen und Nachrücken im Stapel behält jedes Foto seine Begleitdateien (Fund des Reviewers, galt auch für XMP und Sprachnotizen)
- [x] Hinweistext beim Verschieben, Benutzerhandbuch und Testplan angepasst
- [x] Version, Änderungsliste und Prüfung durch den Reviewer
- [x] Umlaute: Begleitdateien werden gefunden, egal ob der Name zerlegt (NFD) oder zusammengesetzt (NFC) gespeichert ist
- [x] Organisieren: Zuordnung nach dem Stand vor dem Verschieben, auch bei gleichnamigen Aufnahmen und nach einem Abbruch
- [x] Scheitert der Katalog nach dem Verschieben oder Umbenennen, ziehen die Begleitdateien trotzdem mit

**Geprüft:** `uv run --locked python -m pytest -q` mit 395 Tests grün, `python3 scripts/test-workflow.py` mit 65 Tests grün, `reviewer` in
der fünften Prüfung mit PASS. Dazu 6000 Zufallsläufe des Reviewers zu Umbenennen und Organisieren ohne Verlust.
**Entschieden:** DIP Revisor und DIP Workbench werden wieder eine App, mit dem Code von DIP Revisor und dem Namen DIP Workbench.
**Verschoben:** Doppelte Endungen und Nachrücken neben verwaisten Begleitdateien, beide in `TODO.md`. Mit laufendem ART ist nichts getestet.
