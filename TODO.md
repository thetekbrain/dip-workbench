# To-do

**So wird abgehakt:** `[x]` erst, wenn der Schritt umgesetzt ist, die Tests durchlaufen und das Ergebnis angesehen wurde.
Dahinter die Version, zum Beispiel `- [x] Farben bestimmen (0.2.0)`. Halb Fertiges bleibt offen, mit einem kurzen Satz,
was fehlt. Ist ein ganzer Abschnitt fertig, kommt er ans Ende unter „Erledigt“.

## Erfassen beschleunigen (gemessen am 30.12.2026)

- [ ] Drei Dateien gleichzeitig auswerten, jedes Modell mit drei Threads: auf einem M4 rund 35 % schneller bei gleichen
      Ergebnissen (etwa 740 auf 470 ms je Datei). Schreiben in den Katalog, Anhalten und Speicherbedarf dabei prüfen
- [ ] Gesichter über CoreML auf der Grafik: doppelt so schnell bei gleichen Ergebnissen, zusammen mit dem Punkt oben
      ohne Gewinn. Schlagwörter über CoreML sind langsamer und weichen ab, weil das Modell auf 8 Bit verkleinert ist

- [ ] „Mit KI auswerten“ meldet am Ende nicht, wenn Dateien übersprungen wurden, etwa weil das Laufwerk fehlt oder die App
      sie währenddessen einsortiert hat. Beim Einsortieren den Auftrag mit den neuen Pfaden fortsetzen
- [ ] Nach „Anhalten“ startet Verschieben oder Einsortieren den Abgleich der ganzen Bibliothek wieder. „Fehlende Dateien
      bereinigen“ direkt nach „Anhalten“ wirkt erst beim zweiten Mal
- [ ] Test ergänzen: Eine gezielte Auswertung entfernt keine abgelaufenen Einträge

## Fotos auf nicht verbundenen Laufwerken (`docs/vorschlag-offline-fotos.md`)

- [x] Schritt 1: Angaben ohne Datei speichern, Kopie neben fehlendem Original (0.40.0)
- [ ] Schritt 2: Aktionen teilen die Auswahl auf. Dazu aus Schritt 1 (Reviewer, 0.40.0):
  - [ ] Automatisches XMP zeigt ohne Laufwerk nach jeder Angabe ein Fenster mit einem Fehler je Datei, statt es einmal gesammelt zu sagen
  - [x] Fast gleiche Bilder: vor dem Papierkorb prüfen, ob die behaltene Datei noch da ist (`_discard_similar`) (0.40.0)
  - [ ] Nach dem Umzug eines Eintrags bleibt der verschwundene Pfad bis zum Neuladen im Raster, eine zweite Angabe scheitert
- [ ] Schritt 3: im Raster sichtbar
- [ ] Schritt 4: Betrachter und Info-Bereich
- [ ] Schritt 5: An- und Abstecken, Netzlaufwerke
- [ ] Schritt 6: Miniaturen schützen
- [ ] Vor den getrennten Leseverbindungen: Workflows mit „Filter“ oder „Verschieben“ fragen Dateien unter der Katalogsperre ab
      (`_workflow_preview`). Der Kommentar in `execute_workflow` verspricht bis dahin zu viel
- [ ] Toter Symlink auf eine verschobene Datei: Ihre Angaben bleiben beim Link, die Datei bekommt einen leeren Eintrag (`_state`)
- [ ] Ordner nur in Groß- und Kleinschreibung umbenannt (`Fotos` in `fotos`): Jede Datei steht danach doppelt im Katalog, der neue
      Eintrag ohne Angaben, und der alte verschwindet nie. Der Eintrag muss mitwandern, echte Hardlinks und Verknüpfungen
      bleiben getrennt, schon entstandene Doppel ohne Verlust zusammenführen (`_state`, `cleanup._gone`; Projektprüfung 01.01.2027)
      Bis dahin: „Fast gleiche“ und „Bitgleiche“ zeigen von solchen Doppeln nur den alphabetisch ersten Weg. Trägt der andere die
      Sterne, gehen sie beim Weglegen nicht auf die behaltene Kopie über (`_originals`, Reviewer 01.01.2027)
      Im Raster trifft das Löschen des einen Eintrags auch den anderen, es gibt nur eine Datei
- [ ] Bitgleiche Dateien: direkt vor dem Papierkorb je Gruppe prüfen, dass eine andere, nicht ausgewählte Datei noch da ist. Heute
      geht auch die letzte Kopie weg, wenn die behaltene seit der Suche außerhalb der App verschwand (`_select_copies`, `trash`,
      `removable`; Projektprüfung 01.01.2027). Mit Test
- [ ] Dieselbe Freigabe zweimal eingehängt oder ein Ordner lokal und als Freigabe: Eine Datei gilt vermutlich als zwei (`_originals`,
      `_same_file`, `inbox.py`). Mit einer Testfreigabe klären, passt zu Schritt 5 (Projektprüfung 01.01.2027)
- [ ] Neue Sammlung: Scheitert das Hinzufügen der Dateien, bleibt eine leere Sammlung zurück (`_new_album`)

## Wünsche vom 27.12.2026

- [x] Begleitdateien bei doppelter Endung: `x.NEF.arp` bleibt beim RAW, auch wenn `x.NEF.jpg` daneben liegt (0.39.1)
- [x] Umbenennen neben verwaisten Begleitdateien: belegte Ziele vorher erkennen und melden (0.39.1)
- [ ] Dasselbe beim Verschieben, Einsortieren und Organisieren: Liegt im Zielordner eine übrig gebliebene Begleitdatei, bleibt die eigene
      am alten Ort und das Foto liegt neben einer fremden Entwicklung. Verloren geht nichts (`remediation.moves.run`)
- [ ] Bekommt ein Foto den Namen einer anderen Aufnahme, teilen sich danach beide die XMP-Datei oder Entwicklung, etwa `b.JPG` mit
      `b.xmp` neben `a.NEF`. Klären, ob die App vorher fragen soll (Reviewer, 0.39.1)
- [ ] Wiederanlauf nach einem Absturz: Zieht `x.NEF.jpg` ohne sein RAW in einen Ordner mit fremdem `x.NEF`, aus dem im selben Lauf etwas
      wegzieht, landet `x.NEF.arp` beim fremden RAW. `planner.state` müsste das RAW am Ziel mitspeichern (Reviewer, 0.39.1)
- [ ] exFAT und Umlaute: Ist ein Name mit „ü“ als einem Zeichen gespeichert, scheitert dort das Löschen unter dem Namen, den macOS
      nennt. Verschieben solcher Dateien auf ein anderes Laufwerk wird dann abgelehnt, das Original bleibt (Reviewer, 0.39.0)
- [ ] Absturz genau zwischen dem Eintrag „erledigt“ im Journal und dem Katalog: Der Katalog zeigt weiter auf den alten Pfad
      (`remediation.moves.run`, Reviewer, 0.39.0)
- [ ] Bekommt ein Laufwerk nach dem Anstecken eine andere Gerätenummer, hält die Rücknahme seine Dateien für verändert
      (`Identity`, Reviewer, 0.39.0)
- [x] Einzahl in weiteren Rückfragen und Meldungen, etwa „1 Datei ins Archiv einsortieren?“ (0.39.0)
- [x] Umschalter der Seitenleiste reagiert auf die Bedienungshilfen, die Eingabetaste öffnet Einträge der Seitenleiste (0.39.0)
- [ ] Einträge der Seitenleiste reagieren nicht auf das Drücken über die Bedienungshilfen. Qt 6.12.1 bietet macOS für Listeneinträge
      `AXPress` an, führt aber „Press“ aus, Listeneinträge kennen nur „Toggle“. Bei neuen Qt-Versionen in der gebauten App nachsehen
- [x] Reiter der Seite „Import“ in der gebauten App über die Bedienungshilfen ausprobieren (0.39.0)
- [ ] „RAW“ und „Schieberegler“ im Betrachter reagieren nicht auf das Drücken über die Bedienungshilfen, nur auf Klicks
      (`_raw` und `_slider` in `ui/viewer.py`, gleiche Ursache wie beim Umschalter der Seitenleiste)
- [ ] Reste beim Einlesen von Speicherkarten, alle ohne Verlust (Reviewer, 0.39.0):
  - [ ] Nach einem Absturz ohne Fortschritt und Abbruch: `ingest._backup_places` liest alle offenen Fotos und Sicherungen ganz, bevor
        die Schleife beginnt. Bei Tausenden RAWs viele Minuten. Am besten fertige Fotos laufend abschließen
  - [ ] Absturz genau zwischen Umbenennen und Katalogeintrag, danach einsortiert: Sprachnotiz fehlt im Archiv ohne Meldung, oder das
        Foto kommt noch einmal in die Inbox. Auch bei `copied=0` den Ort aus `imports_open` prüfen
  - [ ] Zwei Karten mit gleichem Namen und gleichen Nummern: Am Ziel wie in der Sicherung die ganze Aufnahme beim Namen beachten
  - [ ] Zurückspielen mit getauschten Ordnern: `imports_open` über einen Zwischenstand umstellen (`backup._move_files`)
  - [ ] Weicht nur eine Begleitdatei am Ziel ab, sagt die Meldung trotzdem „klicke noch einmal auf Einlesen“

## Wünsche vom 22.12.2026

- [ ] **Aufräumen über die Befunde:** Der Prüflauf meldet auch falsche Namen, Daten, die nicht zum Ordner passen, und
      Dubletten. Jeder Befund hat einen Vorschlag (verschieben, umbenennen, Papierkorb, „So lassen“), den du freigibst.
      Namen: `JJJJ-MM-TT-HHmmss`, der Originalname darf dahinter stehen bleiben. Vorschlag mit Schritten:
      `docs/vorschlag-befunde-beheben.md`. Die Schritte 1 (Erkennen) und 2 („So lassen“) sind umgesetzt. Offen: Dubletten
      im Archiv selbst in den Papierkorb (für die Inbox umgesetzt), Verschieben und Umbenennen

## Wünsche vom 21.12.2026

- [ ] Verknüpfte Ordner in der Bibliothek: Der Abgleich liest sie nicht ein, der Knopf unter dem Ordnerbaum und das
      Kontextmenü sagen trotzdem „In der Bibliothek“ (`Catalog.in_library`). Der Baum markiert sie schon richtig nicht
- [ ] **Archiv und Bibliothek zusammenlegen:** denselben Ordner nur einmal hinzufügen, „Archiv“ ist eine Eigenschaft des
      Bibliotheksordners. Vorschlag mit Schritten: `docs/vorschlag-archiv-in-bibliothek.md`. Die
      Schritte 1 bis 3 sind umgesetzt. Die Inbox ist ein
      eigener Abschnitt und fehlt in „Alle Medien“ und der Zeitleiste. „So lassen“ ist beim Aufräumen über die
      Befunde umgesetzt. Offen: ob die Oberfläche auf ein Archiv ausgelegt wird

## Wünsche vom 15.12.2026

- [ ] **Druckmodul für Fotografen:** Der eigene Ablauf mit Formaten und Papieren ist fertig (0.18.0). Einstellungen wie
      Papiersorte und Qualität kommen vom Druckertreiber; zu prüfen, ob sich Voreinstellungen des
      Treibers (macOS-Druckvorgaben) aus DCIM Toolbox heraus wählen und speichern lassen
- [x] Vergrößern mit KI (Real-ESRGAN) beim Export (0.13.0)
- [x] Hochladen über rclone beim Export, mit Link zum Teilen (0.14.0)
- [x] rclone-Ziele in DCIM Toolbox einrichten (Schritt 2): FTP, SFTP, WebDAV, pCloud, Google Drive, Dropbox,
      OneDrive, übrige Anbieter über `rclone config` im Terminal (0.15.0). Ging mit `rclone config create`, ohne
      Remote Control. Nicht als C-Bibliothek (librclone): macht die App 50–60 MB größer
- [ ] Uploads als Aufträge im Hintergrund, damit man während des Hochladens weiterarbeiten kann (dafür wäre
      `rclone rcd` sinnvoll)
- [ ] **Recherche Bildbearbeitung:** Was lässt sich mit heutigen Bibliotheken und lokalen Modellen sinnvoll
      einbauen, damit weniger andere Programme nötig sind? Zum Beispiel Belichtung und Weißabgleich für RAW,
      Rauschminderung, Objektivkorrektur, Zuschneiden und Ausrichten, KI-Freistellen. Ergebnis als Vorschlag mit
      Aufwand, Lizenzen und Reihenfolge, vor dem Umsetzen mit dem Benutzer abstimmen
- [ ] RAW im Betrachter erst beim Hineinzoomen entwickeln
- [x] Filmsimulation (Fujifilm) und Picture Control (Nikon) im Info-Bereich anzeigen und danach filtern. Die Profile
      selbst stehen nicht in der RAW-Datei, nur ihre Namen und Regler (0.12.0)
- [ ] **Objektivkorrektur mit Lensfun** (https://lensfun.github.io/, Bibliothek LGPL 3, Datenbank CC-BY-SA,
      Python-Anbindung `lensfunpy` mit Paketen für Python 3.13 auf dem Mac): Verzeichnung, Vignettierung und
      Farbsäume herausrechnen. Bei RAW vorgewählt, bei JPEG nur auf Wunsch, weil die Kamera dort meist schon
      korrigiert hat. Beim Export, Drucken und bei der RAW-Entwicklung im Betrachter; im Info-Bereich zeigen, ob es ein
      Profil gibt. Nicht für Videos. Zuerst prüfen, welche Objektive des Benutzers Lensfun kennt (Download nach Zustimmung)

### Ideen aus greycard (https://github.com/jessolmstead/greycard, GPL 3, Wunsch vom 15.12.2026)

greycard ist ein freier RAW-Editor in Rust. Gleiche Lizenz: Rechenwege dürfen mit Quellenangabe übernommen werden.

- [x] **Bewertungen und Schlagwörter neben der Datei (XMP):** siehe „Angaben für andere Programme (XMP)“ weiter unten (0.23.0)
- [ ] **Zwei Macs, eine Sammlung:** Fotos auf einem NAS oder einer externen Platte von zwei Rechnern aus ordnen, ohne
      dass Sterne, Schlagwörter oder Alben verloren gehen. Baut auf den XMP-Begleitdateien auf; Alben und Personen
      brauchen einen eigenen Weg
- [ ] **Histogramm im Betrachter:** zu dunkle und ausgefressene Stellen beim Aussortieren sofort sehen. Ein- und
      ausblendbar, auch für Standbilder aus Videos
- [ ] **Kamera-Look lernen:** aus Fotos, die es als RAW und JPEG gibt, den Look der Kamera nachbilden (etwa Provia oder
      Picture Control „Standard“), damit die RAW-Entwicklung mit R nicht flau aussieht. Aufwendig, nach Lensfun
- [ ] **Export im Terminal:** zum Beispiel `dcim-toolbox export Bild.RAF Ziel.jpg --vorlage "Instagram 4:5"`, ohne
      Fenster, für Skripte. Mehrere Dateien und ein Ordner, Vorlage oder lange Kante als Angabe. Videos wie im Export
      unverändert kopieren

### Ideen aus lightcraft (https://github.com/storytold/lightcraft, MIT oder Apache 2.0, Wunsch vom 15.12.2026)

lightcraft ist eine Fotobibliothek mit RAW-Entwicklung in Rust. Die Lizenz verträgt sich mit GPL 3, Code dürfte mit
Quellenangabe übernommen werden.

- [x] **Suche mit Feldern:** etwa `sterne:>3 kamera:x-t3 datum:2026-04 schlagwort:berge person:"Anna"`, dazu
      wie bisher freie Wörter. Deutsch und Englisch (0.19.0)
- [ ] Suche mit Feldern erweitern: ISO, Blende, Brennweite und bei Videos Dauer und Auflösung. Diese Werte stehen noch
      nicht im Katalog, sie müssten beim Abgleich mitgelesen werden
- [ ] **Markieren beim Aussortieren:** Auswahl, Abgelehnt, ohne Markierung mit P, X und U, zusätzlich zu Sternen und
      Farben. Ansicht „Abgelehnt“ zum gesammelten Löschen über den Papierkorb
- [ ] **Steuerung durch KI-Agenten (MCP):** Befehle wie Bewerten, Verschlagworten, Sammlung, Export als Schnittstelle,
      damit ein Agent eine Bibliothek ordnen kann. Nur lokal, nur auf Wunsch eingeschaltet. Baut auf dem Export im
      Terminal auf
- [ ] **Drucken, weitere Schritte:** Felder frei ziehen und in der Größe ändern („Custom Package“), mehrere Größen auf
      einer Seite automatisch verteilen, Rahmen um das Foto, Schärfen für den Druck, Drucker- und Papierprofile (ICC)
- [ ] **Vorher und nachher:** sobald es Bearbeitung gibt, mit einer Taste das Original zeigen, nebeneinander oder
      geteilt

### Ideen aus Chromaforge (https://github.com/emmertex/chromaforge, GPL 3, Wunsch vom 01.01.2027)

Chromaforge ist eine stark erweiterte Abspaltung von lightcraft. Bisher nur die Dokumentation gelesen, nichts ausprobiert.
Gleiche Lizenz: Rechenwege dürfen mit Quellenangabe übernommen werden. Neue Ideen aus dem aktuellen lightcraft sind hier mit dabei.

- [ ] **Verschobene Dateien wiederfinden:** einen Ordner wählen, die App sucht dort fehlende Fotos und Videos nach Name und
      Größe, umbenannte nach Größe und Inhalt. Zugeordnet wird erst nach Vergleich des Inhalts, denn gleicher Name und gleiche
      Größe reichen nicht (davor warnt das Handbuch von lightcraft). Mehrdeutige Treffer nur melden. Vorher klären, was der
      Abgleich schon von selbst erkennt und woran der Inhalt hängt, wenn das Original fehlt
- [ ] **Vorschläge beim Aussortieren:** Unschärfe (auch am Gesicht gemessen) und geschlossene Augen erkennt die App schon, zu
      sehen unter „Aufräumen“. Neu wären nur: versehentlich ausgelöst, zu dunkel und zu hell erkennen, und alles zu einem
      Vorschlag „Behalten“, „Prüfen“ oder „Ablehnen“ mit Begründung zusammenfassen. Eigene Entscheidungen gehen immer vor,
      abgelehnt wird nie von selbst. Erst nach „Fotos im Vollbild auswählen und aussortieren“. Für Videos höchstens am Standbild
- [ ] **RAW-Vorschau ohne die ganze Datei lesen:** nur die Bytes des eingebetteten JPEG holen. Chromaforge nennt für eine RAF
      über WLAN rund 1 statt 10 Sekunden. Erst messen, wie viel rawpy heute liest, auf SSD und Netzlaufwerk. Nicht für Videos

## Betrachter verbessern (Wunschliste vom 17.12.2026)

- [x] Höhe des Filmstreifens ändern und Miniaturen mit skalieren (0.32.0)

- [x] Filmstreifen im Betrachter für Fotos und Videos (0.31.0)

- [x] **Farben auf P3-Bildschirmen:** Bilder im Farbraum des Bildschirms zeigen statt auf sRGB zu beschneiden (0.30.0)
- [x] **Pixelraster:** ab starker Vergrößerung scharfe Pixel und feine Rasterlinien (0.30.0)
- [x] **Hintergrund wählbar:** Schwarz, Dunkelgrau, Schachbrett für Transparenz (0.30.0)
- [x] **Vergleich mit Schieberegler:** zwei Bilder übereinander, die Grenze mit der Maus verschieben (0.30.0)
- [x] **Drehen ohne Verlust:** Drehung und Spiegelung nur im Katalog, Original bleibt; Export und Druck drehen mit (0.30.0).
- [ ] Drehung aus dem Betrachter als XMP für andere Programme schreiben
- [x] **KI-Prompts aus PNG:** Textblock „parameters“ und ähnliche im Infobereich zeigen (0.30.0)
- [x] **Trackpad:** mit zwei Fingern verschieben, Spreizen zoomt, Doppeltippen wechselt auf 100 % (0.30.0)
- [x] **Knöpfe oben wie überall:** Betrachter und Vergleich haben Zurück und Werkzeuge oben wie Übersicht und Karte, unten nur die Videowiedergabe (Wunsch vom 17.12.2026) (0.30.0)
- [x] **JPEG XL:** öffnen mit `pillow-jxl-plugin` (GPL 3.0 oder neuer) (0.30.0). Ungeprüft: JXL mit P3-Profil, das Paket schreibt beim Speichern nur sRGB

Nicht geplant: HDR mit Gain Maps (Qt kann es kaum zeigen), Bilder in Archiven, Bild über allen Fenstern anheften, SVG.

## Fotos automatisch verschlagworten

**Ziel:** Ein lokales KI-Vision-Modell sieht sich die Fotos an und vergibt Schlagwörter nach dem, was zu sehen ist:
Gegenstände, Tiere, Orte und Szenen, Farben und so weiter.

### Was schon da ist

- Für die Inhaltssuche berechnet DCIM Toolbox je Foto einen CLIP-Vektor (`ml.ClipModel`, Spalte `files.clip`). Damit
  ließen sich feste Begriffe ohne neues Modell und ohne erneutes Lesen der Fotos bewerten.
- Schlagwörter: Tabelle `tags`, Kacheln unter „Schlagwörter“, Eingabe im Info-Bereich.
- Modelle werden nur auf Wunsch geladen (`assets.py`).

### Zu entscheiden

- [x] Modell: **RAM++**, nach dem Vergleich unten (0.4.0)
- [x] Vergibt DCIM Toolbox die Schlagwörter direkt, oder schlägt es sie nur vor? **Nur vorschlagen** (entschieden am 14.12.2026)
- [x] Welche Begriffe, und wie viele höchstens je Foto? Rund 350 deutsche Begriffe, höchstens acht je Datei (0.4.0)

### Umsetzen

- [x] Modelle an einer kleinen Auswahl echter Fotos vergleichen, erst danach einbauen (Dezember 2026, 30 Fotos, von Hand beurteilt)
  - **RAM++** (Apache 2.0, 873 MB, 4585 englische Begriffe): klar am besten, etwa 0,2 s je Foto. Liefert auch Tätigkeiten
    („stand“, „pose“) und Ausreißer („skate park“ bei einer Plane), braucht also eine ausgewählte, übersetzte Begriffsliste
  - SigLIP 2 base (690 MB): Reihenfolge der Begriffe besser als beim heutigen CLIP, aber keine brauchbare Schwelle, ab der ein Begriff stimmt
  - Apple Vision (nur Mac, ohne Download): zuverlässig, aber allgemein. CLIP von heute: zu oft daneben
- [ ] Vor dem Einbau: die getestete verkleinerte Fassung von RAM++ stammt von einem wenig bekannten Anbieter. Mit dem Original
      abgleichen oder selbst aus dem Original erzeugen
- [ ] Farben direkt aus den Bildpunkten bestimmen, dafür braucht es kein KI-Modell
- [x] Begriffe sprachneutral speichern, damit sie später auf Deutsch und Englisch erscheinen können (0.4.0)
- [x] Vorschläge und eigene Schlagwörter in der Datenbank trennen, vorhandene Kataloge verlustfrei erweitert (0.4.0)
- [x] Verworfene und wieder entfernte Vorschläge merken, damit sie nicht wiederkommen (0.4.0)
- [x] Im Hintergrund laufen lassen: mit Fortschritt, anhaltbar, neue Fotos und Videos beim Abgleich mitnehmen (0.4.0)
- [x] Oberfläche: Vorschläge erkennbar machen, einzeln oder für mehrere Fotos übernehmen und verwerfen (0.4.0)
- [x] Himmel (blau, mit Wolken, bewölkt) und ob eine oder mehrere Personen zu sehen sind (0.5.0)
- [ ] Schalter zum Ein- und Ausschalten. Heute gilt: Ohne das geladene Modell gibt es keine Vorschläge
- [x] Duplikatprüfung: Offene Vorschläge schützen eine Kopie nicht als „mit eigenen Angaben“, übernommene schon (0.4.0)
- [x] Tests, Datenbank mit 100.000 Dateien gemessen, beide Handbücher ergänzt (0.4.0)

**Fertig, wenn** neue Fotos ohne Zutun passende deutsche Vorschläge bekommen, die sich für viele Fotos auf einmal übernehmen lassen, eigene
Schlagwörter unberührt bleiben und kein Foto den Rechner verlässt.

## Alternativen zur Gesichtserkennung prüfen

Heute: `buffalo_l` von InsightFace (Finden: SCRFD-10GF, Wiedererkennen: ArcFace mit ResNet50), geladen aus der
Immich-Ablage auf Hugging Face. Anlass der Prüfung: Profile werden oft nicht zugeordnet, und die Lizenz erlaubt nur
nicht-kommerzielle Nutzung.

| Kandidat | Treffer im LFW-Test | Lizenz laut Anbieter (Stand Dezember 2026) |
|---|---|---|
| `buffalo_l` (heute) | 99,83 % | nur nicht-kommerziell |
| `antelopev2` (InsightFace, ResNet100) | nicht nachgesehen | nur nicht-kommerziell |
| AdaFace | nicht nachgesehen, für schlechte Bildqualität gedacht | nicht-kommerzielle Forschung, sonst Lizenz nötig |
| YuNet und SFace (OpenCV) | 99,40 % | MIT und Apache 2.0 |
| dlib | 99,38 %, laut Anbietern schwach bei Kindern | gemeinfrei |
| AuraFace v1 (ONNX, 261 MB, Hinweis aus Chromaforge) | nicht nachgesehen | Apache 2.0, Trainingsdaten nicht offengelegt |

- [ ] An den schon benannten Personen messen (Katalogkopie): richtige, falsche und fehlende Zuordnungen, getrennt
      nach Profil, Kindern und kleinen Gesichtern, dazu Tempo. LFW sagt darüber wenig aus.
- [ ] Schwelle `SAME_PERSON` je Modell neu bestimmen, die Werte sind nicht übertragbar
- [ ] Vor einem Wechsel klären: Alle Gesichter müssen neu berechnet werden, vergebene Namen, Ignorierte und
      Einträge von Hand müssen erhalten bleiben

## Oberfläche auf Deutsch und Englisch

**Ziel:** DCIM Toolbox richtet sich nach der Sprache des Mac. Unter **Ansicht → Sprache** lässt sich das umstellen: Wie das
System, Deutsch, Englisch.

- [x] Alle Texte der Oberfläche übersetzbar machen, auch Einzahl und Mehrzahl („1 Datei“, „3 Dateien“). Gelöst mit
      eigener Textdatei `english.py` (0.7.0)
- [x] Datum, Zahlen, Monatsnamen, Länder in der gewählten Sprache. Städte bleiben wie in den Ortsdaten (0.7.0)
- [x] Auswahl in der App, gültig nach einem Neustart. Auch die Spracheinstellung je App in den Systemeinstellungen
      des Mac unterstützen (`CFBundleLocalizations` um `en` ergänzen) (0.7.0)
- [x] Eigene Namen, Schlagwörter und Alben bleiben unverändert. Automatische Schlagwörter (siehe oben) je Sprache
      anzeigen, deshalb in der Datenbank sprachneutral speichern (0.7.0)
- [x] Platzhalter der Vorlagen (`{datum}`, `{zeit}`) in beiden Sprachen verstehen, gespeicherte Vorlagen müssen weiter gehen (0.7.0)
- [x] Auch im englischen Menü „Edit“ das unsichtbare Zeichen setzen, sonst hängt macOS eigene Einträge an (0.7.0)
- [x] Layout mit beiden Sprachen prüfen, nichts abgeschnitten. Test: jeder Text hat eine Übersetzung (0.7.0)
- [ ] Benutzerhandbuch auf Englisch, erst kurz vor der Veröffentlichung

## Katalog sichern und zurückspielen

**Ziel:** Nach einer Neuinstallation oder auf einem neuen Mac ist alles wieder da, ohne neu zu indexieren: Personen mit
Namen und Zuordnungen, Ignorierte, erkannte Gesichter, Sterne, Farben, Schlagwörter, Alben, Bibliotheksordner und
Einstellungen. Fotos sind nicht enthalten, das muss im Fenster deutlich stehen.

- [x] **Datei → Katalog sichern …** schreibt eine einzelne Datei an einen gewählten Ort, auch während DCIM Toolbox läuft
      (Sicherung über SQLite, nicht die Datei kopieren). Enthält Katalog, Einstellungen, Datum und Version (0.3.0)
- [x] **Datei → Katalog zurückspielen …** zeigt vorher, was in der Sicherung steckt (Datum, Anzahl Fotos und Personen), prüft
      sie auf Schäden und sichert den jetzigen Katalog, bevor er ersetzt wird (0.3.0)
- [x] Ordner neu zuordnen: Auf dem neuen Mac können Benutzername, Pfad oder Laufwerk anders sein. DCIM Toolbox fragt nach dem
      neuen Ort, stellt die Pfade um und erkennt die Dateien ohne neue Analyse wieder (0.3.0)
- [x] Beim Zurückspielen darf der Abgleich fehlende Dateien nicht löschen, solange die Fotos noch nicht da sind (0.3.0)
- [x] Ältere Sicherungen auf den neuen Stand bringen, neuere mit verständlicher Meldung ablehnen (0.3.0)
- [x] Vorschaubilder und KI-Modelle nicht mitsichern, sie lassen sich neu erzeugen oder laden. Größe vorher anzeigen (0.3.0)
- [ ] Entscheiden: zusätzlich automatisch sichern, zum Beispiel wöchentlich und vor jedem Update, mit den letzten fünf Ständen
- [x] Hinweis im Fenster: Die Sicherung enthält Namen und Gesichtsmerkmale und ist nicht verschlüsselt (0.3.0)
- [ ] Entscheiden, ob sie mit Passwort geschützt werden kann
- [x] Tests: sichern, in leerem Ordner zurückspielen, alles gleich; dasselbe mit geänderten Pfaden. Handbuch ergänzen (0.3.0)

**Fertig, wenn** ein frisches Benutzerkonto nach dem Zurückspielen dieselben Personen und Angaben zeigt, ohne dass
Gesichter neu berechnet werden.

- [ ] Einmal auf einem frischen Benutzerkonto oder einem anderen Mac zurückspielen. Geprüft ist es mit einer Kopie des
      echten Katalogs: alle Personen, Gesichter und Angaben gleich, kein Foto neu berechnet

## Fotos im Vollbild auswählen und aussortieren

**Ziel:** Nach einem Shooting gehst du Hunderte Fotos schnell durch, nur mit der Tastatur: ansehen, behalten oder
ablehnen, weiter. So wie die Markierungen in Lightroom.

- [ ] Jedes Foto hat einen von drei Zuständen: ausgewählt, abgelehnt, noch offen. Unabhängig von Sternen und Farben, im
      Katalog gespeichert, vorhandene Kataloge verlustfrei erweitert
- [ ] Start aus dem Raster: mit den angewählten Fotos, ohne Auswahl mit allen angezeigten. Auch für Alben und Ordner
- [ ] Tasten (Vorschlag, wie in Lightroom): **P** auswählen, **X** ablehnen, **U** zurücksetzen, Pfeiltasten weiter und
      zurück, **1** bis **5** Sterne, **Esc** beenden. Vorher prüfen, dass sich nichts mit vorhandenen Tasten beißt
- [ ] Nach der Entscheidung von selbst zum nächsten Foto, abschaltbar. Letzten Schritt mit Cmd + Z zurücknehmen
- [ ] Vollbild ohne Ablenkung: nur Foto, Zustand, Sterne und Stand („37 von 412, 20 ausgewählt“). Hilfe zu den Tasten einblendbar
- [ ] Schnell: bei RAW das eingebettete Kamerabild zeigen statt zu entwickeln, nächste Fotos im Voraus laden, damit beim Blättern keine Wartezeit entsteht
- [ ] Zoom auf 100 % zum Prüfen der Schärfe, Ausschnitt bleibt beim Weiterblättern gleich
- [ ] Serien vergleichen: zwei Aufnahmen neben- oder übereinander, die bisher beste bleibt als Referenz stehen, die nächste
      rückt nach
- [ ] Eine einzige Taste zum schnellen Markieren, wie **T** in Photo Mechanic
- [ ] Vielleicht später: Hinweise auf unscharfe Fotos und geschlossene Augen auch hier zeigen. Berechnet werden sie schon, zu
      sehen unter „Aufräumen“. Nur als Hinweis, DCIM Toolbox lehnt nie von selbst ab
- [ ] Im Raster Zustand anzeigen und danach filtern
- [ ] Am Ende Übersicht: Ausgewählte in ein Album legen oder exportieren, Abgelehnte ansehen und nach Rückfrage in den
      Papierkorb. Ablehnen allein löscht nie etwas
- [ ] Später fortsetzen: beim ersten offenen Foto weitermachen

## Übersichtlicher bedienen

**Ziel:** Weniger Einträge in der Seitenleiste und „Alle Medien“ als Zeitleiste wie in Immich (entschieden am
16.12.2026).

- [x] Personen, Orte, Schlagwörter, Kameras und Bildprofile unter „Erkunden“, Duplikate und Aussortieren unter
      „Aufräumen“ (0.21.0)
- [x] „Alle Medien“ nach Monaten gegliedert, rechts eine Jahresleiste statt des Scrollbalkens: Monat beim
      Darüberfahren, Springen mit Klicken und Ziehen (0.21.0)
- [ ] Zeitleiste auch für Favoriten, Sammlungen und Suchergebnisse, wenn nach Aufnahmedatum sortiert ist

## Sammlungen verschachteln

**Ziel:** „Album“ heißt jetzt „Sammlung“ (englisch „Collection“), und Sammlungen lassen sich ineinander legen, etwa
„Thailand“ mit „Bangkok“ und „Chiang Mai“ darin (entschieden am 16.12.2026, ersetzt die Projekte vom 14.12.2026).

- [x] Album überall in Sammlung umbenennen, auf Englisch Collection; `album:` in der Suche geht weiter (0.21.0)
- [x] Beliebig tief verschachteln, Fotos und Videos dürfen auch direkt in einer übergeordneten liegen (0.21.0)
- [x] Anlegen darin, umbenennen, verschieben, löschen samt Inhalt nach Rückfrage (0.21.0)
- [x] Klick auf eine übergeordnete zeigt und zählt alles darin, jede Datei einmal (0.21.0)
- [x] Gleiche Namen in verschiedenen Sammlungen erlauben; vorhandene Alben ohne Verlust weiterführen, auch aus alten
      Sicherungen (0.21.0)
- [ ] Bilder und Videos mit der Maus auf eine Sammlung ziehen, Sammlungen auf eine andere
- [ ] Beim Export ineinanderliegende Sammlungen als ineinanderliegende Ordner, bisher ein Ordner je Sammlung mit dem
      ganzen Namen („Thailand › Bangkok“)

## Arbeitsablauf für Fotografen (Vorbild Photo Mechanic)

Der [XMP-Austausch](#angaben-für-andere-programme-xmp) ist seit 0.23.0 fertig.

### 2. Speicherkarten einlesen

**Ziel:** Karte einstecken, ein Fenster, danach sind alle Fotos sicher und sortiert auf der Festplatte.

- [x] Karte erkennen und das Einlesen anbieten, auch mehrere Karten nacheinander (0.39.0)
- [x] Dabei Ordner nach Datum oder Muster anlegen und umbenennen, mit den vorhandenen Bausteinen (0.39.0)
- [x] Gleichzeitig auf ein zweites Laufwerk sichern (0.39.0)
- [x] Jede Kopie mit dem Original vergleichen (Prüfsumme). Vorhandenes nicht doppelt kopieren, nie überschreiben (0.39.0)
- [x] Auf der Karte nichts löschen. Nach Abbruch oder Kartenfehler fortsetzen, fehlende Dateien deutlich nennen (0.39.0)
- [ ] Vorlage für Bildtexte und Schlagwörter gleich mit anwenden. Offen: Das Einlesefenster hat dafür noch keine Auswahl.
- [ ] Schon während des Einlesens ansehen und aussortieren, auf Wunsch nur markierte Fotos kopieren. Offen: Das Einlesen kopiert immer alles Neue.

### 3. Bildtexte (IPTC)

- [x] Titel, Beschreibung, Fotograf, Copyright und Anlass im Info-Bereich anzeigen und ändern (0.20.0)
- [x] Kontakt und Ort (IPTC-Sublocation) als Bildtexte, Kontakt als verschachteltes XMP-Feld (0.22.0)
- [x] IPTC-Vorlagen für Ersteller, Copyright, Kontaktdaten und Nutzungsrechte speichern. Änderungen vor dem Anwenden auf Fotos und Videos anzeigen (0.25.0).
- [x] Durchsuchbar machen, im Katalog speichern, beim Export mitgeben (0.20.0)
- [x] Bildtexte auf Wunsch als XMP-Datei neben das Original schreiben (0.23.0)

### 4. RAW und JPG als ein Foto

- [ ] Paare gleichen Namens im selben Ordner im Raster als ein Foto zeigen, mit Kennzeichen. Abschaltbar
- [ ] Sterne, Farben, Schlagwörter und Aussortieren gelten für beide. Kopieren, Verschieben und Löschen ebenso, mit Hinweis
- [ ] Beim Öffnen und Exportieren wählen, welche der beiden Dateien gilt
- [ ] Zählung, Personen und Duplikate anpassen, damit Paare nicht doppelt erscheinen

### 5. Textkürzel

- [ ] Eigene Listen: Kürzel eintippen, voller Text erscheint, zum Beispiel Spielernummer zu Name. Als Textdatei einlesbar
- [ ] In Bildtexten, Schlagwörtern und beim Umbenennen nutzbar, dazu Bausteine wie Datum, Ort und Kamera

### 6. Uhrzeit korrigieren

- [ ] Aufnahmezeit vieler Fotos um einen Wert verschieben oder an einem Foto mit bekannter Zeit ausrichten, mit Vorschau. Falsche
      Zeitzonen findet und korrigiert die App (0.39.0). Es fehlt: um einen selbst gewählten Wert verschieben
- [ ] Zwei Kameras aufeinander abgleichen. Eine versetzte Uhr meldet die App (0.39.0), korrigiert dabei aber nur die Zeitzone
- [x] Entschieden: Die Korrektur gilt im Katalog, bei JPEG und TIFF auf Wunsch auch in der Datei, und lässt sich zurücknehmen (0.39.0)

### 7. Hochladen

- [ ] Auswahl oder Album per SFTP und FTP hochladen, mit Exportvorlage, Fortschritt und Wiederaufnahme.
      In einem Schritt umbenennen, verkleinern und Bildtexte mitgeben. Geht über rclone (0.15.0), es fehlt die Wiederaufnahme
- [ ] Zugangsdaten im Schlüsselbund des Mac speichern, nie im Katalog oder in der Sicherung. DCIM Toolbox
      speichert nichts davon, rclone legt Passwörter aber nur verschleiert ab
- [ ] Prüfen, welche Fotodienste sinnvoll sind. Hochgeladen wird nur auf ausdrücklichen Befehl

## Videos gleichwertig organisieren

**Ziel:** Videos lassen sich genauso ordnen und finden wie Fotos. Wo unten in der Liste „Fotos“ steht, sind Videos
mitgemeint, wenn nichts anderes dabeisteht.

### Personen in Videos

Heute sucht DCIM Toolbox Gesichter nur in Fotos und RAW-Dateien. Immich erkennt Personen auch in Videos, nach seiner
Dokumentation anhand des Vorschaubilds.

- [ ] Mehrere Bilder über das ganze Video verteilt auswerten, nicht nur eines. Abstand nach Treffern und Tempo messen
- [ ] Dasselbe Gesicht in mehreren Bildern zusammenfassen: eine Person zählt je Video einmal. `MIN_FACES` zählt Dateien,
      damit ein einzelnes Video mit einem Fremden keine Person erzeugt
- [ ] Zeitpunkte merken: Klick auf eine Person springt an die Stelle, an der sie zu sehen ist
- [ ] Personen im Info-Bereich und in der Personenansicht zeigen. Benennen, ignorieren und von Hand eintragen wie bei Fotos
- [ ] Rahmen um Gesichter bei angehaltenem Video
- [ ] Vorhandene Videos nachträglich auswerten, im Hintergrund und anhaltbar

### Ähnliche Videos

Vorher zählte nur ein einziges Bild. Seit 0.2.0 vergleicht DCIM Toolbox die ganze Länge. Probe mit acht echten Videos: alle 40
kleiner gerechneten oder gekürzten Fassungen erkannt, keins der 8 mit gleichem Anfang und anderem Ende gemeldet.

- [x] Mehrere über die Länge verteilte Bilder und die Dauer vergleichen, nicht nur ein Bild (0.2.0)
- [x] Kleiner gerechnete und umgewandelte Fassungen weiter erkennen (0.2.0)
- [x] Am Anfang oder Ende gekürzte Fassungen erkennen, als „kürzer“ kennzeichnen und die längere vorschlagen (0.2.0)
- [x] Gleicher Anfang, anderes Ende: nicht als fast gleich melden (0.2.0)
- [x] Videos nie mit Fotos in eine Gruppe legen (0.2.0)
- [x] In der Gegenüberstellung Länge, Auflösung und Bildrate zeigen (0.2.0)
- [x] Tests mit erzeugten Videos für alle Fälle, dazu bitgleiche Videos (0.2.0)
- [ ] Videos in der Gegenüberstellung abspielen. Heute zeigt sie ein Standbild
- [ ] Tempo bei sehr langen Videos mit echten Dateien messen. Über 10 Minuten wird gröber verglichen, gekürzte Fassungen
      können dann durchrutschen. Geprüft ist das nur mit kurzen, künstlichen Videos
- [ ] Zwei verschieden gekürzte Fassungen desselben Videos erkennen, wenn das Original fehlt

### Weiteres für Videos

- [ ] Ort setzen, siehe „Geotagging“
- [ ] Inhaltssuche und automatische Schlagwörter anhand mehrerer Bilder statt nur eines
- [ ] Vorschaubild wählen, Vorschau beim Zeigen mit der Maus, Länge im Raster anzeigen
- [ ] Im Vollbild auswählen und aussortieren: Videos abspielen, vor- und zurückspringen
- [ ] Export: Originale werden kopiert (0.8.0). Offen: auf Wunsch verkleinern oder in MP4 umwandeln. Kein Videoschnitt

## Fotos und Videos ohne Ortsangabe verorten (Geotagging)

**Ziel:** Fotos und Videos ohne GPS-Daten bekommen nachträglich einen Ort und erscheinen dann auf der Karte und unter „Orte“.

- [x] Fotos und Videos ohne GPS im Filmstreifen unter der Karte (Modus „Verorten“), nach Aufnahmezeit (0.21.0)
- [x] Ort setzen für ein oder mehrere Fotos: auf der Karte anklicken oder hinziehen, Ortsnamen suchen (GeoNames),
      ⌘Z nimmt es zurück (0.21.0)
- [ ] Ort von einem anderen Foto übernehmen
- [x] Vorschlag aus Fotos, die zur selben Zeit mit einem anderen Gerät entstanden sind, zum Beispiel Kamera und iPhone.
      Nur vorschlagen, nie von selbst setzen. „Bearbeiten → Zeit und Ort prüfen …“, „Ort übernehmen“ (0.39.0)
- [ ] Optional: GPX-Datei einer aufgezeichneten Strecke über die Uhrzeit zuordnen, mit Ausgleich für falsch gestellte Kameras
- [x] Entschieden am 16.12.2026: Ort erst einmal nur im Katalog (Tabelle `placed`), Originale bleiben unverändert
- [ ] Ort auf Wunsch zusätzlich als XMP-Begleitdatei neben dem Foto, damit andere Programme ihn sehen
- [x] Von Hand gesetzte Orte gekennzeichnet („von Hand gesetzt“ im Info-Bereich), änderbar und entfernbar. GPS-Daten der
      Kamera werden nie überschrieben (0.21.0)
- [x] Beim Export den gesetzten Ort mitgeben, wenn „GPS-Koordinaten übernehmen“ an ist; nicht bei Videos und
      „Original unverändert“, die werden nur kopiert (0.21.0)

## Sprachnotizen mit Abschrift

**Ziel:** Zu Fotos und Alben kannst du etwas aufsprechen. DCIM Toolbox schreibt es als Text mit, und danach lässt sich suchen.

- [ ] Aufnehmen, anhören, neu aufnehmen und löschen im Info-Bereich eines Fotos und in einem Album, mehrere Notizen möglich
- [ ] Mikrofonfreigabe des Mac einbauen (`NSMicrophoneUsageDescription`), verständliche Meldung, wenn sie fehlt
- [ ] Abschrift lokal auf dem Rechner. Modell wählen, zum Beispiel Whisper, nach Genauigkeit auf Deutsch, Tempo, Größe und
      Lizenz. Laden nur auf Wunsch wie die anderen Modelle
- [ ] Abschrift von Hand verbessern können, die Aufnahme bleibt erhalten. Neues Abschreiben überschreibt keine Korrekturen
- [ ] Suche findet Text aus den Notizen, Fotos mit Notiz sind im Raster erkennbar
- [ ] Aufnahmen neben dem Foto ablegen, mit demselben Namen wie das Foto (`DSC_1234.m4a` neben `DSC_1234.NEF`), so wie
      es Nikon-Kameras mit ihren Sprachnotizen machen (vom Benutzer am 16.12.2026 entschieden). Das Foto selbst bleibt
      unverändert, es kommt nur eine Datei dazu
- [ ] Sprachnotizen der Kamera erkennen (WAV mit gleichem Namen wie das Foto), im Info-Bereich abspielen und auf
      Wunsch abschreiben. Die Notiz-Dateien nicht als eigene Medien in der Bibliothek zeigen
- [x] Begleitdateien (WAV, M4A, XMP) mitnehmen, wenn ein Foto in DCIM Toolbox umbenannt, verschoben, kopiert oder in
      den Papierkorb gelegt wird (0.20.1)
- [ ] Verhalten beim Export klären: Sprachnotiz mitkopieren, wenn Originale exportiert werden?
- [ ] Diktieren in die Bildtexte: Mikrofonknopf am Feld „Beschreibung“ (seit 0.20.0 im Info-Bereich), die Abschrift
      landet dort als Text und lässt sich danach verbessern. Auch für mehrere Fotos auf einmal und für Videos

## Schärfe

- [x] **Bokeh:** Fotos mit kleinen Gesichtern im unscharfen Hintergrund galten als unscharf. Gesichter unter 1 % der
      Bildfläche zählen nicht mehr, ältere Kataloge messen Fotos mit Gesichtern einmal neu (Wunsch vom 16.12.2026) (0.21.0)
- [x] **Augen zu im Hintergrund:** Fremde im Hintergrund, die nach unten schauen, machten ein Foto zu „Augen zu“.
      Gesichter unter 1 % der Bildfläche zählen auch hier nicht mehr, im Katalog des Benutzers bleiben 7 von 37
      (Wunsch vom 17.12.2026) (0.30.1)
- [ ] **Fokus daneben:** Hintergrund scharf, Person vorn leicht weich (Beispiel des Benutzers vom 16.12.2026). Die
      Messung ohne KI trennt das nicht: Handys glätten Haut, ein leicht verfehltes Gesicht misst wie ein normales
      Handyfoto (geprüft an 812 Fotos, auch in voller Auflösung). Bräuchte ein Modell, das Schärfe am Gesicht
      bewertet; vorher Lizenz und Größe prüfen. Am 17.12.2026 zusätzlich geprüft, ohne Erfolg: nur das Innere des
      Gesichts messen (nahe Selfies liegen gleichauf), CLIP mit „scharf“/„unscharf“ und die Länge des
      Gesichtsmerkmals von InsightFace. eDifFIQA (OpenCV Zoo, ONNX, 7 MB, CC BY 4.0) am selben Tag an 410 Fotos geprüft: bewertet, wie gut ein Gesicht
      erkennbar ist, nicht die Schärfe. Ganz unten landen Profile, gesenkte Köpfe und eine Löwenfigur, das Beispielfoto
      erst auf Platz 91. Für Unschärfe ungeeignet

- [x] **Scharfe Kanten farbig hervorheben** (Wunsch vom 01.01.2027): im Betrachter und beim Vergleich, Taste K, nach dem Verfahren
      aus darktable (`focus_peaking.h`, GPL 3 oder neuer). Nicht für Videos, erkennt kein Verwackeln (0.40.0)
- [ ] **Scharfe Kanten, Reste der Projektprüfung vom 02.01.2027:** Unter „Fast gleiche Bilder“ wird beim Zurückblättern neu gerechnet,
      weil `ui/review.py` den Schlüssel des Bilds nicht mitgibt (`source=image.cacheKey()`), dazu ein Test. Entscheiden, ob K nur
      gelten soll, wo große Bilder zu sehen sind. `CLAUDE.md` nennt die Farbausnahme für scharfe Kanten noch nicht (nur mit Zustimmung)
- [ ] **Fokusfeld der Kamera zeigen** (Wunsch vom 01.01.2027, Vorbild RapidReady): als Rahmen im Betrachter, aus- und einschaltbar,
      wenn es in der Datei steht (je Hersteller anders, RapidReady liest sieben, laut README MIT; fehlt bei manuellem Fokus und oft
      nach Bearbeitung). Nicht für Videos
- [ ] Danach an echten Fotos prüfen, ob das Fokusfeld bei „Fokus daneben“ hilft: Ist es deutlich weicher als die schärfste Stelle
      im Bild, als Hinweis melden. Nur ein Versuch, denn geglättete Haut auf Handyfotos misst auch im Fokus weich

## Export-Modul

**Ziel:** Einzelne Fotos und ganze Alben so ausgeben, wie man sie braucht. Es gibt schon **Bearbeiten → Exportieren …** für
ausgewählte Dateien, mit Format, Qualität, Größe, Dateinamen und Wasserzeichen. Darauf baut das Modul auf.

### Wichtig

- [x] **Ganze Alben exportieren:** im Export-Fenster ein oder mehrere Alben wählen, dazu Rechtsklick auf ein Album →
      „Album exportieren …“. Jedes Album bekommt einen eigenen Unterordner. Fehlende Dateien, zum Beispiel auf einer
      getrennten Festplatte, vorher anzeigen und nicht still auslassen (0.8.0)
- [x] **Dateiformate prüfen und festlegen:** Es gibt JPEG, PNG, WebP, AVIF, HEIC und TIFF. Prüfen, ob alle bleiben und
      ob JPEG XL und PDF dazukommen, nach Qualität, Dateigröße, Verbreitung, Farbtiefe, Erhalt der Metadaten und Lizenz. Dazu
      „Original unverändert kopieren“, auch für RAW und Videos. Ergebnis: alle bleiben, dazu
      PDF und das Original. JPEG XL nicht, zu wenige Programme öffnen es (0.8.0)
- [x] **Einzelnes Foto:** Zuschnitt, Auflösung und Qualität einstellen, mit Vorschau und voraussichtlicher Dateigröße (0.8.0)
  - [x] Zuschnitt frei oder im festen Verhältnis (Original, 1:1, 3:2, 4:3, 16:9), Ausschnitt im Bild ziehen
  - [x] Auflösung nach langer Kante, Breite und Höhe, Prozent oder Megapixel, nie ungefragt vergrößern
  - [x] Qualität als Regler oder über eine Zielgröße, zum Beispiel „höchstens 2 MB“
  - [x] Der Zuschnitt gilt nur für die exportierte Datei, das Original bleibt unverändert

- [x] **Vorlagen für Instagram und Facebook** mit recherchierten Werten (Stand 15.12.2026, Quellen in `batch.TEMPLATES`):
      Wunsch des Benutzers statt direktem Hochladen in soziale Netzwerke (0.10.0)

### Weitere Vorschläge

- [ ] Videos für Instagram und Facebook umwandeln (Größe, Aufnahmeort entfernen). Bisher werden sie nur kopiert
- [ ] Eigene Vorlagen speichern, zum Beispiel „Web“, „WhatsApp“ und „Druckerei“
- [ ] Auch Personen und Suchergebnisse komplett exportieren
- [ ] Sterne, Schlagwörter, Personen und Ort in die exportierten Dateien schreiben, einzeln abwählbar. Schlagwörter,
      Bildtexte und Ort gehen schon mit. Es fehlen Sterne, Personen und die einzelne Auswahl
- [ ] Farbraum wählen (sRGB, Display P3, Original)
- [ ] Nach Apple Fotos exportieren, auf Wunsch in ein Album; ganze Sammlungen werden Alben in Fotos. Nur auf dem Mac,
      unter Windows und Linux erscheint das Ziel nicht (Wunsch vom 16.12.2026). Gebaut und getestet, es fehlt noch
      ein echter Durchlauf mit Fotos. Übernahme aus Apple Fotos
      (etwa mit osxphotos) vorerst nicht, vom Benutzer am 16.12.2026 entschieden
- [ ] Teilen über das Menü des Mac (AirDrop, Mail, Nachrichten, auch installierte Apps wie WhatsApp oder Messenger,
      sofern sie sich dort eintragen). Wunsch vom 16.12.2026. Braucht `NSSharingServicePicker` aus AppKit, also das
      Paket pyobjc (MIT); Qt bietet das auf dem Mac nicht. Nur auf dem Mac, anderswo ausblenden
- [ ] Album als PDF oder als einfache Webseite ausgeben

## Druckmodul

- [x] **Datei → Drucken …** (Cmd + P) für ein oder mehrere Fotos, über den Druckdialog des Mac (0.9.0)
- [x] Vorschau der Seite mit Papiergröße, Ausrichtung, Rand und randlosem Druck (0.9.0)
- [x] Aufteilung: ein Foto je Seite, mehrere je Seite, feste Größen wie 10 × 15 cm, Kontaktabzug mit Dateinamen (0.9.0)
- [x] Einpassen oder Füllen mit wählbarem Ausschnitt. Warnen, wenn die Auflösung für die Größe nicht reicht (0.9.0)
- [ ] Farben: Farbprofil des Fotos beachten, Profil für Drucker und Papier prüfen. Das Profil des Fotos wird beachtet,
      es fehlt der Vergleich auf echtem Papier
- [ ] Als PDF speichern. Testdruck auf echtem Papier. PDF geht (0.9.0), es fehlt der Testdruck (Testplan H16)
- [x] Eigene Druckansicht statt Fenster (Wunsch vom 15.12.2026): ausgewählte Fotos auf Fotopapier oder A4 anordnen,
      jedes Foto einzeln verschieben, drehen und zuschneiden, Vorlagen wie „2 × 10 × 15 auf A4“ speichern. Beim
      Randlosdruck zeigen, was der Drucker über den Rand hinaus druckt und damit wegfällt (0.18.0)
- [ ] Randlos: wie weit der Drucker über das Papier hinaus druckt, liefert macOS nicht. Die Ansicht nimmt 3 mm an;
      mit einem Testdruck nachmessen und, falls nötig, je Drucker einstellbar machen

## Erste öffentliche Version über GitHub

Verteilt wird nur über GitHub, kein App Store (vom Benutzer am 15.12.2026 entschieden). Hochladen nur nach Zustimmung.

**Ziel:** Andere können DCIM Toolbox von GitHub laden und benutzen. Die Versionsnummer steht in `pyproject.toml`, die
Änderungen in `CHANGELOG.md`.

### Vor dem Hochladen

- [x] Lizenz festlegen und als `LICENSE` ablegen: GPL 3.0 oder neuer, vom Benutzer am 14.12.2026 entschieden. Die App
      enthält x264 und x265 (über `av` und `pillow-heif`), die unter der GPL stehen
- [x] Lizenzen aller mitgelieferten Teile der App beilegen und unter „Über DCIM Toolbox“ zugänglich machen (0.11.0)
- [x] Quelltexte der GPL- und LGPL-Teile (x264, x265, FFmpeg, libheif, libde265, Qt) zur veröffentlichten Version
      zugänglich machen: `packaging/quelltexte.txt` nennt die genauen Fassungen, steht im Lizenzfenster und im DMG (0.11.0).
      Verweist auf die Server der Projekte; fällt einer weg, muss der Quelltext im Repo nachgereicht werden
- [ ] Handbuchbilder neu aufnehmen und danach den Ausschluss von `docs/bilder/` in `.gitignore` aufheben. Das Handbuch verweist auf
      sechs Bilder, die nie hochgeladen wurden, auf GitHub fehlen sie also. Ein Bild gehört auch oben in die README
- [x] Deutlich schreiben: Das Gesichtsmodell ist nur für nicht-kommerzielle Nutzung frei (README, Handbuch, Download-Fenster,
      Lizenzen)
- [x] Name: DIP Workbench, vom Benutzer am 15.12.2026 entschieden, vorher Bildwerk (0.11.0). Im App Store, auf GitHub,
      bei PyPI und Homebrew keine gleichnamige App gefunden
- [x] Markenregister (DPMA) nach „DIP Workbench“ durchsehen: keine Marke mit beiden Wörtern, vom Benutzer am 15.12.2026
      geprüft. Das Unionsmarkenregister (EUIPO) ist nicht durchsucht
- [ ] README für Fremde überarbeiten. Installation und Voraussetzungen stehen darin, es fehlen neutrale Bilder
- [x] Neuer Name: DCIM Toolbox mit „Import. Verify. Organize. Preserve.“, vom Benutzer am 30.12.2026 entschieden (0.40.0). Die
      App-Kennung heißt jetzt `io.github.thetekbrain.dcim-toolbox`, macOS fragt deshalb einmal neu nach den Ordnerrechten
- [x] Repository auf GitHub in `dcim-toolbox` umbenannt (30.12.2026)
- [ ] Auf GitLab ebenso umbenennen (nur auf der Webseite möglich, bis dahin führt der Link in der README ins Leere), nur nach
      Freigabe
- [x] App-Kennung `io.github.thetekbrain.dip-workbench`, mit 0.11.0 veröffentlicht. Nicht mehr ändern, sonst fragt macOS alle
      Benutzer neu nach den Ordnerrechten (0.11.0)
- [ ] Englische README (`README.en.md`), oben von der deutschen aus verlinkt

- [x] Beim Aufnehmen eines ganzen Laufwerks fragt DCIM Toolbox auch über „Datei → Bibliotheksordner …“ nach (0.39.0)

### Veröffentlichen

- [x] Apple Developer Program: nein, vom Benutzer am 15.12.2026 entschieden (nicht nötig, zu teuer). Die App bleibt
      unbeglaubigt, jeder gibt sie beim ersten Start in den Systemeinstellungen frei, wie die README beschreibt
- [x] App als DMG verpacken und auf einem fremden Mac testen: Der Benutzer hat 0.11.0 am 15.12.2026 auf einem zweiten
      Mac installiert, der Abgleich von gut 20.000 Dateien lief gut. Dabei fiel die abgeschnittene Statusleiste auf (0.11.1)
- [x] Auf GitHub hochladen, Tests dort automatisch laufen lassen, Version mit der App anlegen: github.com/thetekbrain/dip-workbench,
      Release v0.11.0 am 15.12.2026 (0.11.0)
- [x] Zweiten Spiegel einrichten: gitlab.com/thetekbrain/dip-workbench, `git push` lädt zu GitHub und GitLab (0.11.0).
      Codeberg scheidet aus: Seine Nutzungsbedingungen verbieten seit 2026 Projekte, die überwiegend mit KI-Werkzeugen
      wie Claude geschrieben sind (§ 2 Abs. 1 Nr. 7, geprüft am 15.12.2026). GitLab verbietet das nicht
- [ ] Projekt auf GitLab öffentlich schalten (Settings → General → Visibility), macht der Benutzer selbst

## Windows und Linux bauen und testen

**Ziel:** DCIM Toolbox läuft nachweislich auch unter Windows und Linux, als fertiges Programm ohne Python. Geprüft ist
bisher nur der Mac mit Apple-Chip.

### Womit testen

- PyInstaller baut nur für das System, auf dem es läuft. Vom Mac aus entsteht also kein Windows-Programm, es braucht
  eine Windows-Umgebung.
- **Virtuelle Maschine auf der NAS (x86):** der wichtigste Test, denn die meisten Windows- und Linux-Rechner haben x86.
- **Windows 11 für ARM auf dem Mac:** führt x86-Programme über eine eingebaute Übersetzung aus, langsamer und ohne
  Garantie für jedes Programm. Gut für einen schnellen Blick, ersetzt den Test auf echtem x86 nicht.
- **GitHub Actions:** kann später für Windows und Linux auf x86 automatisch bauen und testen.

### Schritte

- [ ] NAS prüfen: Arbeitsspeicher, Prozessor und Grafik reichen für Windows 11 und eine Linux-Oberfläche
- [ ] Windows: Tests laufen lassen, Programm bauen (`.exe`, später Installationsprogramm), auf einem System ohne Python starten
- [ ] Linux: dasselbe, Form festlegen (AppImage oder Flatpak) und welche Systeme unterstützt werden
- [ ] Von Hand prüfen: HEIC, RAW, Videos, Papierkorb, Laufwerke und Netzlaufwerke, Karte, KI-Modelle, hohe Bildschirmauflösung
- [ ] Was nur am Mac gilt, anpassen: Bauskript, Menüleiste, Tastenkürzel, „Im Finder“, Speicherorte im Handbuch
- [ ] Danach entscheiden, ob es eigene Fassungen für ARM braucht
- [x] README: nur die Systeme nennen, die geprüft sind. Heute nur der Mac mit Apple-Chip

## Webseite

- [ ] Schöne Seite für das Projekt: was DCIM Toolbox kann, Bilder der App, Download, Handbuch, Datenschutz (alles bleibt auf
      dem Rechner). Deutsch und Englisch. Braucht neutrale Bildschirmfotos und eine veröffentlichte Version
- [ ] Ort und Adresse festlegen, zum Beispiel GitHub Pages

## Optional

Erst nach den Hauptfunktionen (entschieden am 30.12.2026).

- [ ] **ART als RAW-Editor anbinden:** DCIM Toolbox bleibt die Bibliothek, ART entwickelt. Plan mit Schritten:
      `docs/art-anbindung.md`. Offen sind Schritt 0 und 2 bis 4. Schritt 1, `.arp`-Dateien mitnehmen, ist fertig (0.38.2)

## Ganz weit hinten

- [ ] Umschalter, Seitenleiste und Reiter der Seite „Import“ mit VoiceOver ausprobieren (keine Voraussetzung für ein Release)

## Erledigt

### Import

- [x] **Import als eigener Bereich.** Alles Neue kommt an einer Stelle an und wird dort abgearbeitet: Karte einlesen,
      ansehen, Dubletten wegräumen, einsortieren (`docs/vorschlag-import.md`).

### Workflows und Dateiorganisation für Fotos und Videos

- [x] **Manuell organisieren.** „Bearbeiten → Dateien organisieren …“ verschiebt die Auswahl nach einem
      Ordnermuster mit denselben Platzhaltern wie das Umbenennen, Vorlage `{jahr}/{jahr}-{monat}-{tag}`. Zielbaum
      als Vorschau, einzeln abwählbar; fehlende Werte abgewählt und rot, belegte Namen bekommen „(2)“. Katalog und
      Begleitdateien ziehen mit (0.34.0)
- [x] **Aus dem Ordner starten:** Rechtsklick auf einen Bibliotheksordner oder eine Sammlung bietet „Workflow für diesen Ordner …“ und „Dateien organisieren …“ (Wunsch vom 18.12.2026) (0.35.0)
- [x] **Workflows erweitern.** Baustein „In Ordner verschieben“ mit demselben Ordnermuster wie „Dateien
      organisieren“, Regeln WENN/DANN/SONST und Zielbaum. Neuer Baustein „Nach Bedingungen filtern“; Bedingungen
      (Art, Sterne, Farbe, Kamera, Jahr, Schlagwort, Dateiname) mit UND, ODER und NICHT (0.36.0)
- [x] **Metadaten in Workflows.** Auswählbare Filter für Schlagwörter, Kameradaten und IPTC-Felder ergänzen.
      IPTC-Vorlagen auf Fotos und Videos anwenden und geänderte Felder vorab zeigen (0.37.0)
- [x] **Ordnerbaum.** Fotos und Videos per Drag & Drop in Bibliotheksordner verschieben, nach Rückfrage (0.38.0)

- [x] Katalogordner wie bei Lightroom: Katalog, Miniaturen und Sicherungen zusammen in `~/Pictures/DIP Workbench`, Ort wählbar (0.29.0)
- [x] Sichtbare Miniaturen priorisieren, überholte Aufträge verwerfen und in Scrollrichtung vorausladen (0.28.0)
- [x] Eingebettete RAW-Vorschauen verkleinert dekodieren, Miniaturen beim Abgleich erzeugen und Cache an die Bibliotheksgröße anpassen (0.28.0)
- [x] Aufblitzen ungefilterter Linien beim Blättern verhindern (0.27.3)
- [x] Dünne Linien auch bei manuellen Zoomstufen unter 100 % durchgehend darstellen (0.27.2)
- [x] Treppenkanten und Flimmermuster beim Einpassen großer Fotos verringern (0.27.1)
- [x] Einzelne Fotos und Videos im Raster und in der Workflow-Vorschau per Mausklick an- und abwählen (0.27.0)
- [x] Workflows für Fotos und Videos aus Bausteinen mit Vorschau erstellen, speichern und ausführen (0.26.0)
- [x] Einzelne Dateien direkt unter der Vorschau umbenennen, mehrere weiter im Stapeldialog (0.24.0)
- [x] Bildtexte um IPTC Core und IPTC Extension erweitern, Fotograf in Ersteller umbenennen (0.22.0)


### Angaben für andere Programme (XMP)

- [x] XMP-Begleitdateien für Fotos und Videos manuell oder automatisch schreiben (0.23.0)
- [x] Auch bei JPEG ausschließlich Begleitdateien verwenden, Originale bleiben unverändert (0.23.0)
- [x] Vorhandene Sterne, Farben und Schlagwörter beim Aufnehmen einlesen (0.23.0)
- [x] Begleitdateien ergänzen, fremde Einträge bewahren und bei Widersprüchen nachfragen (0.23.0)
- [x] Begleitdateien beim Kopieren, Verschieben, Umbenennen und Löschen mitnehmen (0.20.1)
- [x] Austausch in beide Richtungen mit ExifTool geprüft (0.23.0)

### Wünsche vom 18.12.2026

- [x] Breiten der Seitenleisten über einen Neustart hinweg speichern (0.33.0)
