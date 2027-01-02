# DCIM Toolbox

**Import. Verify. Organize. Preserve.**

DCIM Toolbox ist eine Fotoverwaltung für den Mac, mit der du Fotos und Videos ansiehst, sortierst, wiederfindest,
exportierst und druckst. Alles läuft auf deinem Rechner, ohne Konto und ohne Cloud; hochgeladen wird nur, wenn du es
beim Export ausdrücklich wählst. Deine Dateien bleiben in deinen Ordnern, verschoben werden sie nur auf deinen Befehl, und ihr Bild bleibt unverändert: Was die App am
Bild ändert, etwa beim Export, landet in neuen Dateien.

## Inhalt

- [Installieren](#installieren)
- [Funktionen](#funktionen)
- [Zusatzdaten](#zusatzdaten)
- [Wo deine Daten liegen](#wo-deine-daten-liegen)
- [Was aus dem Internet geladen wird](#was-aus-dem-internet-geladen-wird)
- [Aus dem Quelltext starten und bauen](#aus-dem-quelltext-starten-und-bauen)
- [Bausteine](#bausteine)
- [Dokumentation](#dokumentation)
- [Lizenz](#lizenz)

*DCIM Toolbox is a local photo and video organizer for the Mac. The app is available in German and English, the
documentation in German only.*

## Installieren

Voraussetzung ist ein Mac mit Apple-Chip und macOS 26 oder neuer.

1. Öffne auf der GitHub-Seite dieses Projekts den Bereich **Releases**. Lade von der neuesten Version die Datei
   `DCIM-Toolbox-….dmg` und die gleichnamige Datei mit der Endung `.sha256`. Andere Downloads gibt es nicht.
2. [Kontrolliere die Prüfsumme](#prüfsumme-kontrollieren).
3. Öffne die DMG-Datei und ziehe **DCIM Toolbox** in den Ordner **Programme**.
4. Öffne die App. Beim ersten Mal sagt macOS, dass es sie nicht prüfen konnte, denn sie ist nicht bei Apple beglaubigt.
   Öffne dann **Systemeinstellungen → Datenschutz & Sicherheit** und wähle weiter unten **Dennoch öffnen**.

Bis Version 0.39.1 hieß die App DIP Workbench, davor Bildwerk. Hast du sie schon benutzt, lies zuerst
[Von DIP Workbench umsteigen](docs/benutzerhandbuch.md#von-dip-workbench-umsteigen).

### Prüfsumme kontrollieren

Die Prüfsumme zeigt, ob die Datei vollständig und unverändert bei dir angekommen ist.

1. Lege beide Dateien in denselben Ordner, zum Beispiel „Downloads“.
2. Öffne das Programm **Terminal** und gib diese zwei Zeilen ein. Steht in deinem Dateinamen eine andere Version, passe
   ihn an:

   ```bash
   cd ~/Downloads
   shasum -a 256 -c DCIM-Toolbox-0.40.0.dmg.sha256
   ```

3. Steht hinter dem Dateinamen **OK**, stimmt die Datei. Steht dort **FAILED**, öffne sie nicht und lade sie neu.

## Funktionen

- **[Ansehen](docs/benutzerhandbuch.md#ein-bild-groß-ansehen):** Ordner und Laufwerke durchblättern,
  höhenverstellbarer Filmstreifen für Fotos und Videos, Vollbild, Zoom bis auf einzelne Pixel, Diashow und Vergleich
  von 2 bis 4 Bildern, auch übereinander mit Schieberegler. Auf Wunsch zeigen
  [farbige Kanten](docs/benutzerhandbuch.md#scharfe-kanten-zeigen), wo die Schärfe liegt. Farben in Display P3, Drehen
  und Spiegeln ohne Änderung an der Datei.
- **[Ordnen](docs/benutzerhandbuch.md#bewerten-markieren-und-sammlungen-anlegen):** Sterne, Farben, Schlagwörter und
  Sammlungen, auch ineinander verschachtelt, auf Wunsch mit [vorgeschlagenen Schlagwörtern](docs/benutzerhandbuch.md#schlagwörter-vorschlagen-lassen), dazu
  [Bildtexte](docs/benutzerhandbuch.md#bildtexte) nach IPTC Core und IPTC Extension, mit eigenen
  [Vorlagen](docs/benutzerhandbuch.md#iptc-vorlagen) für Ersteller, Copyright, Kontaktdaten und Nutzungsbedingungen
- **[Workflows](docs/benutzerhandbuch.md#workflows-erstellen):** ausgewählte Fotos und Videos nach Sternen oder
  Bedingungen mit UND, ODER und NICHT filtern, auch nach Objektiv und Bildtexten, Sammlungen und Schlagwörter
  zuweisen, IPTC-Vorlagen anwenden, nach Regeln mit WENN, DANN und SONST in Ordner verschieben, Dateien in der
  Vorschau per Häkchen abwählen und den Ablauf wiederverwenden
- **[Wiederfinden](docs/benutzerhandbuch.md#die-bibliothek-benutzen):** in einer
  [Zeitleiste](docs/benutzerhandbuch.md#alle-medien-als-zeitleiste) mit Jahresleiste, nach Ort, Kamera, Bildprofil und
  [Personen](docs/benutzerhandbuch.md#personen), auf der [Karte](docs/benutzerhandbuch.md#karte-und-orte), wo du
  [Fotos ohne GPS selbst verortest](docs/benutzerhandbuch.md#fotos-ohne-gps-verorten), oder mit einer
  [Suche](docs/benutzerhandbuch.md#nach-bildinhalten-suchen) wie „Hund am Strand“, auch kombiniert mit
  [Feldern](docs/benutzerhandbuch.md#mit-feldern-suchen) wie `sterne:>3` oder `kamera:x-t3`
- **[Aufräumen](docs/benutzerhandbuch.md#duplikate-und-fast-gleiche-bilder):** gleiche und fast gleiche Fotos und Videos
  finden, dazu [vermutlich unscharfe Aufnahmen und Fotos mit geschlossenen Augen](docs/benutzerhandbuch.md#aussortieren).
  Gelöscht wird nichts von selbst.
- **[Umbenennen](docs/benutzerhandbuch.md#dateien-umbenennen):** eine Datei direkt im Raster oder mehrere auf einmal nach Datum, Kamera oder Nummer
- **[Dateien organisieren](docs/benutzerhandbuch.md#dateien-organisieren):** Fotos und Videos nach Aufnahmedatum oder Kamera in Ordner verschieben, mit Zielbaum als Vorschau, oder mit der Maus auf einen Ordner ziehen. Das letzte Verschieben lässt sich [zurücknehmen](docs/benutzerhandbuch.md#sicher-verschieben-und-zurücknehmen)
- **[Archiv](docs/benutzerhandbuch.md#archiv-prüfen):** prüfen, ob in einem fest geordneten Archiv alles richtig liegt,
  Dubletten und still veränderte Dateien finden und [Neues einsortieren](docs/benutzerhandbuch.md#import)
- **[Speicherkarten einlesen](docs/benutzerhandbuch.md#speicherkarten-einlesen):** mit geprüfter Kopie und auf Wunsch
  gleich einer zweiten auf einem anderen Laufwerk
- **[Zeit und Ort prüfen](docs/benutzerhandbuch.md#zeit-und-ort-prüfen):** falsche Zeitzonen, verstellte Uhren und
  fehlende Orte finden und korrigieren
- **[Exportieren](docs/benutzerhandbuch.md#exportieren):** Format, Größe, Zuschnitt, Nachschärfen,
  Vergrößern mit KI und Wasserzeichen, mit Bildtexten und Schlagwörtern, auch ganze Sammlungen und mit Vorlagen für
  Instagram und Facebook. Auf Wunsch [hochladen](docs/benutzerhandbuch.md#hochladen-mit-rclone) mit einem selbst installierten rclone, etwa zu pCloud
  oder per FTP. Die Ziele dafür richtest du in der App ein. Oder gleich
  [an Apple Fotos geben](docs/benutzerhandbuch.md#nach-apple-fotos-exportieren)
- **[Drucken](docs/benutzerhandbuch.md#drucken):** einzelne Fotos, feste Größen oder Kontaktabzug, auch als PDF,
  mit Vorlagen wie „2 × 10 × 15 cm auf A4“. Jedes Foto lässt sich einzeln drehen und zuschneiden. Der Info-Bereich
  zeigt, bis zu welcher Größe die Auflösung eines Fotos reicht
- **[Formate](docs/benutzerhandbuch.md#welche-dateien-dcim-toolbox-kennt):** die üblichen Bild- und Videoformate, RAW
  vieler Kameras, PSD, TIFF und PDF

Die Breite der Navigation und des Info-Bereichs kannst du anpassen. DCIM Toolbox merkt sich beide Breiten.

Im Raster wählst du Fotos und Videos über ihre Häkchen aus. Mit der Leertaste öffnest du ein Bild. Mit Return
benennst du es um, mit 0 bis 5 bewertest du es. Alle Tasten stehen unter
[Tastenkürzel](docs/benutzerhandbuch.md#tastenkürzel).

## Zusatzdaten

Gesichtserkennung, Suche nach Bildinhalten, vorgeschlagene Schlagwörter, Vergrößern mit KI, das Erkennen geschlossener
Augen und Ortsnamen brauchen einen einmaligen Download von zusammen etwa 1,6 GB. Du wählst jedes Paket
[einzeln aus](docs/benutzerhandbuch.md#ki-modelle-und-ortsdaten-laden), anfangs ist keines angehakt. Alles andere geht
ohne, auch das Finden unscharfer Aufnahmen. Ausgewertet wird auf deinem Mac.

**Die Gesichtsmodelle von InsightFace sind nur für nicht-kommerzielle Nutzung freigegeben.** Setzt du DCIM Toolbox
beruflich ein, lass die Pakete „Gesichtserkennung“ und „Geschlossene Augen erkennen“ weg.

## Wo deine Daten liegen

Sterne, Farben, Schlagwörter, Bildtexte, Sammlungen, Workflows und Personen stehen in einem Katalog auf deinem Mac, nicht in den
Bilddateien. Sterne, Farben, Schlagwörter und Bildtexte kannst du mit anderen Programmen über
[XMP-Begleitdateien](docs/benutzerhandbuch.md#xmp-begleitdateien-abgleichen) austauschen. Automatisches Schreiben ist
anfangs ausgeschaltet.

Katalog und Miniaturen liegen zusammen im Katalogordner, anfangs `~/Pictures/DCIM Toolbox`. Über **Datei →
Katalog verschieben …** legst du ihn woanders hin, etwa auf ein externes Laufwerk. Einstellungen, KI-Modelle und
Ortsdaten bleiben in `~/Library/Application Support/DCIM Toolbox`. Einzelheiten stehen unter
[Wo der Katalog liegt](docs/benutzerhandbuch.md#wo-der-katalog-liegt).

Der Katalog ist nicht verschlüsselt und enthält Namen und Gesichtsmerkmale. Sichere ihn regelmäßig über **Datei → Katalog sichern …**,
denn von selbst geschieht das nicht. Mehr dazu unter [Datensicherung](docs/benutzerhandbuch.md#datensicherung).

## Was aus dem Internet geladen wird

| Wann | Was | Woher |
|---|---|---|
| Du klickst in der App auf **Herunterladen** | KI-Modelle, auch das für Vergrößern mit KI | huggingface.co |
| Du klickst in der App auf **Herunterladen** | Ortsdaten | download.geonames.org |
| Du hast Kartenbildern zugestimmt und siehst eine Karte | Kartenbilder | tile.openstreetmap.org |
| Du richtest ein Ziel zum Hochladen ein oder prüfst es | Anmeldung und Prüfung der Verbindung, bei Cloud-Diensten über deinen Browser | der Anbieter oder Server des Ziels |
| Du exportierst zu einem Ziel aus rclone | Hochladen der exportierten Dateien, auf Wunsch ein Link zum Ordner | der Anbieter, den du in rclone eingerichtet hast |
| Du startest oder baust aus dem Quelltext, vor allem beim ersten Mal | Python-Pakete | pypi.org, files.pythonhosted.org |
| Du startest oder baust aus dem Quelltext und Python fehlt | Python | lädt `uv` von seiner eigenen Quelle |

Sonst lädt die App nichts. Fotos und Videos verlassen deinen Mac nur, wenn du beim Export ausdrücklich ein Ziel aus
rclone wählst. Gibst du sie beim Export an Apple Fotos, lädt Fotos sie zu iCloud hoch, falls dort die
iCloud-Fotomediathek eingeschaltet ist. Was bei den Anbietern ankommt, steht unter [Datenschutz](docs/benutzerhandbuch.md#datenschutz).

## Aus dem Quelltext starten und bauen

Voraussetzung ist [uv](https://docs.astral.sh/uv/). Lade den Quelltext und öffne seinen Ordner im Terminal.

```bash
uv run dcim-toolbox
```

Du kannst einen Ordner mitgeben: `uv run dcim-toolbox ~/Pictures`. Geprüft ist nur der Mac, nicht Windows und Linux.

**Achtung:** Ohne weitere Angabe benutzt dieser Start denselben Katalog wie die installierte App. Öffne nie beide
gleichzeitig. Zum Ausprobieren gibst du mit `--data-dir` einen eigenen Ordner für Katalog und Zusatzdaten an:

```bash
uv run dcim-toolbox --data-dir "$HOME/Library/Application Support/DCIM Toolbox Dev"
```

Das [Archiv](docs/benutzerhandbuch.md#archiv-prüfen) prüfst du auch im Terminal. Beende die App vorher, denn der Befehl
benutzt ohne `--data-dir` denselben Katalog:

```bash
uv run dcim-toolbox-cli check
```

So baust du die Mac-App und danach das Abbild zum Weitergeben:

```bash
uv run python packaging/build_mac.py
uv run python packaging/build_dmg.py
```

Im Ordner `dist` liegen dann `DCIM Toolbox.app`, die DMG-Datei und daneben ihre Prüfsumme. Die Tests startest du so:

```bash
uv run python scripts/run-tests.py
```

## Bausteine

| Baustein | Wofür | Lizenz |
|---|---|---|
| Qt und Qt für Python (PySide6) | Oberfläche | LGPL 3.0 |
| Pillow | Bilder | MIT-CMU |
| pillow-heif mit libheif, libde265 und x265 | HEIC | BSD, LGPL 3.0, GPL 2.0 oder neuer |
| pillow-jxl-plugin mit libjxl | JPEG XL | GPL 3.0 oder neuer, BSD und MIT |
| rawpy mit LibRaw | RAW | MIT, LGPL 2.1 oder CDDL 1.0 |
| pypdfium2 mit PDFium | PDF | BSD und Apache 2.0 |
| PyAV mit FFmpeg und x264 | Videos | BSD, LGPL 2.1 oder neuer mit GPL-Teilen, GPL 2.0 oder neuer |
| ONNX Runtime | KI-Modelle ausführen | MIT |
| tokenizers | Suchtext für das Modell aufbereiten | Apache 2.0 |
| NumPy | Rechnen | BSD und weitere |
| [IPTC Photo Metadata 2025.1](https://iptc.org/std/photometadata/specification/iptc-pmd-techreference_2025.1.json) von IPTC | Feldzuordnungen für Bildtexte, gekürzt und übersetzt | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| [darktable](https://github.com/darktable-org/darktable) | Rechenweg für scharfe Kanten, angepasst übernommen | GPL 3.0 oder neuer |
| Babel, ExifRead | Ländernamen, Angaben zur Aufnahme | BSD |

Die direkt verwendeten Pakete stehen in [`pyproject.toml`](pyproject.toml), die genauen Versionen aller Pakete in
[`uv.lock`](uv.lock).

Nicht in der App enthalten sind die Zusatzdaten: Gesichtsmodelle von InsightFace, auch das für geschlossene Augen (nur
nicht-kommerziell), Modelle für die Bildsuche (MIT, Apache 2.0), RAM++ für Schlagwörter (Apache 2.0), Real-ESRGAN zum Vergrößern (BSD-3-Clause) und
Ortsdaten von GeoNames (CC BY 4.0). Die Kartenbilder stammen von OpenStreetMap-Mitwirkenden. Auch rclone (MIT) zum
Hochladen ist nicht enthalten, du installierst es bei Bedarf selbst.

Gebaut wird mit Python 3.13 und PyInstaller 6.22. Gebaut und geprüft ist die App auf einem Mac mit Apple-Chip und macOS
27.3.

## Dokumentation

- [Benutzerhandbuch](docs/benutzerhandbuch.md): Bedienung, Datensicherung und häufige Fragen
- [Änderungen](CHANGELOG.md): was in welcher Version neu ist
- [Entwicklerhandbuch](docs/entwicklerhandbuch.md): Aufbau des Programms
- [Testplan](docs/testplan.md): was die App können muss

Der Quelltext liegt auf [GitHub](https://github.com/thetekbrain/dcim-toolbox) und gleich lautend als Spiegel auf
[GitLab](https://gitlab.com/thetekbrain/dcim-toolbox). Die fertige App gibt es nur bei den Releases auf GitHub.

## Lizenz

DCIM Toolbox ist freie Software unter der GNU General Public License, Version 3 oder neuer, siehe [`LICENSE`](LICENSE). Es
kommt ohne jede Gewährleistung. Die Lizenzen der mitgelieferten Teile zeigt die App unter **Über DCIM Toolbox** mit dem
Knopf **Lizenzen …**.
