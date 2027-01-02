# Änderungen

Versionen zählen als `Haupt.Neben.Fehler`: Die letzte Zahl steigt bei Fehlerbehebungen, die mittlere bei neuen
Funktionen. Solange vorne eine 0 steht, kann sich noch vieles ändern. Die Nummer steht nur in `pyproject.toml`.

## 0.40.0 (noch nicht veröffentlicht)

### Neuer Name

Die App heißt jetzt **DCIM Toolbox**, nach dem Ordner, in dem Kameras ihre Aufnahmen ablegen. Beim ersten Start übernimmt sie
Einstellungen, KI-Modelle und Ortsdaten von DIP Workbench, der Katalog bleibt, wo er ist. Beende die alte App vorher und lege sie danach in
den Papierkorb. macOS fragt einmal neu nach dem Zugriff auf Ordner und Laufwerke. Neue
Sicherungen enden auf `.dcimcat`, alte lassen sich weiter zurückspielen.

### Neu

- **Datei → KI beim Abgleich:** Gesichter, Schlagwörter und Bildinhalte lassen sich einzeln ausschalten. Ohne sie
  kommt eine große Bibliothek deutlich schneller in den Katalog.
- **Mit KI auswerten:** Rechtsklick auf einen Ordner, ein Archiv, ein Jahr oder einen Monat in der Bibliothek wertet nur
  diese Dateien aus, wahlweise alles oder einen einzelnen Schritt.
- Die Bibliothek zeigt links auch die Ordner über einem Bibliotheksordner. Ein Rechtsklick darauf nimmt sie auf.
- Die Zahlen neben den Ordnern laufen schon beim Einlesen mit.
- Im Ordnerbaum haben Ordner der Bibliothek ein Häkchen im Symbol. Liegen in einem geöffneten Ordner neue Dateien, nennt
  ein Knopf ihre Zahl und nimmt sie auf Klick in die Bibliothek auf.
- Orte zeigen die Stadt und darunter ihre Stadtteile, zum Beispiel Bangkok mit Watthana.
- **Ansicht → Scharfe Kanten zeigen** (Taste K) färbt scharfe Kanten pink. So siehst du in der Einzelansicht, beim Vergleichen
  und bei **Fast gleiche Bilder**, wo in einem Foto die Schärfe liegt. Anfangs ist das aus, und deine Dateien bleiben unverändert.

### Geändert

- In der Einzelansicht heißt der Knopf **RAW entwickeln** nur noch **RAW**, und statt „Seite 2 von 5“ steht dort „2 / 5“. So bleibt
  mehr Platz für den Dateinamen. Reicht er trotzdem nicht, verschwindet die Angabe „3 von 20“.
- Zeigst du in der Einzelansicht mit der Maus auf den Dateinamen, siehst du ihn ganz. Hinweise wie „RAW wird entwickelt …“ stehen
  jetzt unten auf dem Bild.

### Behoben

- Sterne, Farben, Schlagwörter, Bildtexte, Sammlungen, Personen und Drehungen werden auch gespeichert, wenn das Laufwerk
  mit den Dateien gerade nicht verbunden ist. Bisher kam eine Fehlermeldung. Das gilt für Fotos und Videos, die die App schon
  erfasst hat und die noch im Raster stehen. Lädst du die Ansicht neu, fehlen sie dort weiterhin, bis das Laufwerk wieder da ist.
- Nimmst du die Kopie eines Fotos oder Videos auf, während das Laufwerk mit dem Original fehlt, behält das Original seine
  Angaben und die Kopie bekommt dieselben. Bisher wanderten sie zur Kopie.
- Ziehst du ein Laufwerk beim Einlesen ab, liest der nächste Abgleich nach dem Anstecken auch die Datei neu, die gerade an der
  Reihe war. Bisher konnte sie ohne Kamera und Bildtexte im Katalog bleiben.
- IPTC-Vorlagen ersetzen bei verschobenen, noch nicht neu erfassten Dateien keinen Bildtext mehr, den die Vorschau nicht
  gezeigt hat. Die App bittet dich dann, die Vorschau erneut zu öffnen.
- **Fast gleiche Bilder** stellt kein Foto oder Video mehr sich selbst gegenüber. Das kam vor, wenn zwei Wege zur selben
  Datei führten, etwa über eine Verknüpfung oder nachdem nur die Groß- und Kleinschreibung eines Ordners geändert war. Legtest du
  eine davon in den Papierkorb, konnte auch die behaltene weg sein. Die Gegenüberstellung prüft jetzt direkt vor dem Papierkorb, dass
  eine andere Datei übrig bleibt, und legt sonst nichts weg.

**Gut zu wissen**

- XMP-Begleitdateien lassen sich ohne das Laufwerk nicht schreiben. Hol das nach dem Anstecken mit **Bearbeiten →
  XMP-Begleitdateien schreiben …** nach.
- **Scharfe Kanten zeigen** erkennt kein Verwackeln: Kanten längs zur Bewegung leuchten trotzdem. Glatte Haut, etwa auf
  Handyfotos, kann auch im Fokus fast ohne Farbe bleiben.
- In Videos färbt die App keine Kanten, nur im Standbild eines Videos unter **Fast gleiche Bilder**.

## 0.39.1 (30.12.2026)

### Neu

- **KI-Modelle und Ortsdaten …** zeigt, in welchem Ordner die geladenen Dateien liegen, und öffnet ihn auf Klick.

### Behoben

- Liegen `Foto.NEF` und `Foto.NEF.jpg` nebeneinander, bleiben Entwicklung und XMP-Datei des RAW jetzt beim RAW. Bisher
  gingen sie mit, wenn du nur das JPG gelöscht, umbenannt oder verschoben hast.
- Beim Umbenennen landet ein Foto nicht mehr neben einer übrig gebliebenen Entwicklung oder Sprachnotiz eines anderen
  Fotos. DIP Workbench nennt die Datei, die im Weg liegt, und ändert nichts.
- Während des Downloads von KI-Modellen wird der Text über dem Fortschrittsbalken nicht mehr abgeschnitten.

## 0.39.0 (29.12.2026)

### Neu

- **Archiv prüfen:** Unter **Bearbeiten** prüfst du, ob in einem fest geordneten Ordner alles richtig liegt. Der Bericht
  nennt falsche Ordner und unpassende Daten, mit Prüfsummen auch Dubletten und still veränderte Dateien.
- Nimmst du einen Ordner in die Bibliothek auf, fragt die App „Ist das dein Archiv?“ und schlägt seine Ordnung vor. Mit
  **Nur Bibliothek** bleibt es wie bisher.
- **Import und Einsortieren:** Was im Eingangsordner (Inbox) deines Archivs liegt, zeigt die Seite **Import** als **Neu**,
  **Schon im Archiv** oder **Zu klären**. Neues sortierst du dort ein, Dubletten legst du in den Papierkorb. Einsortieren
  geht auch als Baustein in Workflows.
- **Speicherkarte einlesen:** Unter **Datei** oder auf der Seite **Import** kopierst du Fotos, Videos und Begleitdateien,
  auf Wunsch gleich doppelt. Jede Kopie wird geprüft, nach einem Abbruch holt ein neuer Klick nach, was fehlt.
- **Zeit und Ort prüfen:** Unter **Bearbeiten** findest du falsche Zeitzonen, verstellte Uhren und fehlende Orte.
  Korrigiert wird im Katalog, die Zeit bei JPEG und TIFF auf Wunsch auch in der Datei.
- **Bearbeiten → Letztes Verschieben zurücknehmen …** bringt Dateien samt Angaben und Begleitdateien zurück.
- **Datei → Daten übernehmen …** holt Daten aus dem Programm Revisor und den Katalog aus DIP Revisor, einer
  Entwicklungsfassung dieser App.
- Mit **Datei → Bibliothek beim Start abgleichen** schaltest du das Einlesen beim Start aus.

### Geändert

- Verschieben ist sicherer: Auf ein anderes Laufwerk wird erst kopiert und geprüft, dann das Original gelöscht. Nach einem
  Absturz räumt die App beim nächsten Start auf. Fehlt dann ein Laufwerk, holt sie es bei einem späteren Start nach.
- Begleitdateien bleiben beim Verschieben auch nach Fehlern und Abstürzen beim richtigen Foto. Neu dabei sind AAE, DOP, PP3,
  ON1, SRT, LRF, LRV und THM.

### Behoben

- Bei großen Bibliotheken bremste **Alle Medien** das Einlesen, und das Sortieren hielt das Fenster lange an.
- Die Zeitleiste links wächst schon beim Einlesen mit. In der Jahresleiste fehlt das älteste Jahr nicht mehr.
- Mit **XMP bei Änderungen automatisch schreiben** ging bei schnellen Änderungen manchmal eine Angabe in der XMP-Datei verloren.
- Der Umschalter **Ordner**, **Bibliothek**, **Workflows** reagiert jetzt auch auf die Bedienungshilfen von macOS.
- In der Seitenleiste öffnet die Eingabetaste den ausgewählten Eintrag.
- Bei einer einzelnen Datei steht in weiteren Rückfragen und Meldungen richtig „1 Datei“, etwa beim Einsortieren und Verschieben.

**Gut zu wissen**

- Dein Katalog wird weiterbenutzt, aber vorher nicht von selbst gesichert. Wähle vor dem Aktualisieren **Datei → Katalog
  sichern …**.
- Lösche eine Speicherkarte erst, wenn das Einlesen ohne Meldung fertig ist und nichts mehr als neu oder „Nicht lesbar“
  dasteht.
- Zurücknehmen geht nicht für Umbenennen und nicht für Verschieben vor dieser Version.
- Ein Archiv braucht APFS oder HFS+. Auf exFAT kannst du nur verschieben und einlesen.
- Der Katalog aus DIP Revisor ersetzt deinen jetzigen, der vorher gesichert wird.

## 0.38.2 (29.12.2026)

### Neu

- Entwicklungen aus dem RAW-Editor ART (ARP-Dateien) ziehen jetzt mit ihrem Foto mit, wenn du es in DIP Workbench
  umbenennst, verschiebst, kopierst oder in den Papierkorb legst. Bisher blieben sie am alten Ort zurück.

### Behoben

- Tauschen Dateien beim Umbenennen im Stapel ihre Namen oder rücken sie um eine Nummer weiter, behält jede ihre
  Sprachnotizen und XMP-Dateien. Bisher konnten sie danach neben dem falschen Foto liegen.
- Beim **Dateien organisieren** und in Workflows bleiben Sprachnotizen und XMP-Dateien auch dann beim richtigen Foto,
  wenn ein gleichnamiges Foto in den Ordner kommt, den das andere gerade verlässt.
- Sprachnotizen und XMP-Dateien mit Umlauten im Namen gehen jetzt auch mit, wenn der Umlaut in ihrem Namen technisch
  anders gespeichert ist als in dem des Fotos.

**Gut zu wissen**

Schließe ein Foto in ART, bevor du es umbenennst oder verschiebst, denn ART speichert die Entwicklung erst dann.
Teilen sich RAW und JPG eine Begleitdatei wie `DSC_1234.arp`, wähle beide zusammen aus, sonst bleibt sie beim anderen
Foto. Begleitdateien, die schon früher zurückgeblieben oder vertauscht sind, ordnet DIP Workbench nicht nachträglich zu.

## 0.38.1 (18.12.2026)

### Behoben

- Im Filmstreifen erkennst du Videos jetzt auf einen Blick: Wie im Raster tragen sie oben rechts auf der Miniatur ein
  kleines dunkles Abzeichen mit Wiedergabe-Zeichen. Das gilt im Betrachter und unter der Karte, bei sehr kleinen
  Miniaturen ist das Abzeichen etwas kleiner.

## 0.38.0 (18.12.2026)

### Neu

- Fotos und Videos verschiebst du jetzt mit der Maus: Wähle sie im Raster aus und zieh sie links auf einen Ordner,
  unter **Bibliothek** oder unter **Ordner**. Der Ordner unter dem Zeiger wird hervorgehoben, nach der Rückfrage mit
  **Verschieben** liegen die Dateien dort.
- Wie bei **Dateien organisieren** ziehen Sterne, Schlagwörter, Sammlungen, XMP-Dateien und Sprachnotizen mit. Ist ein
  Name am Ziel schon vergeben, bekommt die Datei eine Nummer, überschrieben wird nichts.

**Gut zu wissen**

Ziehen geht nur auf Ordner in deinen Bibliotheksordnern. Dateien, die schon in dem Ordner liegen, bleiben, wo sie
sind. Dateien aus dem Finder nimmt die Seitenleiste nicht an, und solange ein Workflow läuft, auch keine aus der App.

## 0.37.1 (18.12.2026)

### Geändert

- **Workflows** beginnt bei jedem Öffnen leer, nur mit der Karte **Aktuelle Auswahl**. Die Schritte fügst du selbst
  über **Baustein hinzufügen** ein, auch **Neuer Workflow** ist nicht mehr mit Bausteinen vorbelegt.
- Ein Workflow, den du nicht gespeichert hast, ist weg, sobald du zum Beispiel in die Bibliothek oder einen Ordner
  wechselst und zurückkommst. Gespeicherte Workflows stehen links unter **Gespeicherte Workflows** und öffnen sich
  mit einem Klick.

**Gut zu wissen**

Beim Wechseln auf eine andere Seite fragt die App nicht nach. Speichere einen Workflow also vorher, wenn du ihn
behalten willst.

## 0.37.0 (18.12.2026)

### Neu

- **Nach Bedingungen filtern** prüft jetzt auch das **Objektiv** und **Bildtexte** wie Titel, Ersteller, Copyright,
  Stadt oder Land, jeweils mit **enthält**, **ist** oder **ausgefüllt**. Mit NICHT findest du etwa alle Dateien ohne
  Copyright. Das gilt auch für die WENN-Regeln beim Verschieben.
- Bei Schlagwort, Kamera, Objektiv und Bildtext bieten die Bedingungen die bisher vergebenen Werte zur Auswahl an. Du
  kannst aber auch selbst etwas eintippen.
- Der neue Baustein **IPTC-Vorlage anwenden** setzt Ersteller, Copyright, Kontaktdaten und Nutzungsbedingungen aus
  einer Vorlage aus **Bearbeiten → IPTC-Vorlagen …**, bei Fotos und Videos. Vorhandene andere Werte werden ersetzt.
- Die Vorschau nennt, wie viele Dateien sich ändern und wie oft jedes Feld. **IPTC-Änderungen anzeigen …** zeigt je
  Datei den alten und den neuen Wert.

**Gut zu wissen**

Der Baustein merkt sich die Werte der Vorlage beim Auswählen. Änderst oder löschst du die Vorlage später, bleibt der
Workflow gleich, und hinter dem Namen steht „(wie gespeichert)“. Bei eingeschalteter XMP-Automatik schreibt der
Baustein auch in die XMP-Dateien, Sammlungen und Schlagwörter aus Workflows weiterhin nicht.

## 0.36.0 (18.12.2026)

### Neu

- Der Workflow-Baustein **Nach Bedingungen filtern** lässt nur Dateien weiter, auf die deine Bedingungen zutreffen:
  Art (Foto, RAW, Video), Sterne, Farbe, Kamera, Jahr, Schlagwort oder Dateiname. Mit **NICHT** kehrst du eine
  Bedingung um, mehrere verknüpfst du mit **UND** oder **ODER**, wobei UND stärker bindet.
- Der Baustein **In Ordner verschieben** legt Dateien nach einem Ordnermuster wie bei **Dateien organisieren** in einen
  Zielordner. Mit **Regel hinzufügen** bekommen bestimmte Dateien einen eigenen Ordner (**WENN** … **DANN** …), alle
  übrigen landen unter **SONST** oder bleiben liegen, wenn SONST leer ist. Die erste zutreffende Regel gilt.
- Die Vorschau nennt, wie viele Dateien verschoben werden, schon richtig liegen oder mangels Angabe oder passender
  Regel liegen bleiben. **Ziele anzeigen …** zeigt den Zielbaum.
- Überschrieben wird beim Verschieben nie etwas, ein belegter Name bekommt „(2)“. Sterne, Schlagwörter, Sammlungen,
  XMP-Dateien und Sprachnotizen ziehen mit.
- Spielst du eine Sicherung zurück und stellst dabei Ordner um, zieht der Zielordner gespeicherter Workflows mit.

**Gut zu wissen**

Ein Workflow kann nur einmal verschieben. Beim ersten Mal liest DIP Workbench die Aufnahmedaten aus den Dateien, bei
vielen Dateien dauert die Vorschau dann einige Sekunden.

## 0.35.0 (18.12.2026)

### Neu

- Ein Rechtsklick auf einen Ordner in der Bibliothek bietet **Workflow für diesen Ordner …**. Du wechselst zu den
  Workflows, alle Fotos und Videos des Ordners samt Unterordnern sind schon ausgewählt.
- Im selben Menü öffnet **Dateien organisieren …** das Fenster zum Organisieren mit allen Dateien des Ordners samt
  Unterordnern. Als Zielordner ist der Ordner selbst vorgeschlagen, so räumst du ihn an Ort und Stelle auf.
- Auch eine Sammlung bietet nach einem Rechtsklick **Workflow für diese Sammlung …** und **Dateien organisieren …**,
  dort mit dem zuletzt benutzten Zielordner.

**Gut zu wissen**

Läuft gerade ein Workflow, erscheint nur ein Hinweis, bis er fertig ist. Den Ordner aus dem Rechtsklick merkt sich
DIP Workbench nicht als künftigen Zielordner. Für Laufwerke gibt es die beiden Einträge nicht.

## 0.34.0 (18.12.2026)

### Neu

- Mit **Bearbeiten → Dateien organisieren …** verschiebst du Fotos und Videos nach einem Ordnermuster in einen
  Zielordner, etwa mit der Vorlage **Jahr / Jahr-Monat-Tag** nach `2024/2024-05-17`. Ohne Auswahl gilt das für alle
  angezeigten Dateien.
- Weitere Vorlagen sind **Jahr / Monat**, **Jahr / Monat / Tag** und **Kamera / Jahr**. Eigene Muster setzt du aus
  denselben Platzhaltern wie beim Umbenennen zusammen und speicherst sie als Vorlage.
- Vor dem Verschieben zeigt ein Baum, wo jede Datei landet. Mit den Häkchen nimmst du einzelne Dateien oder ganze
  Ordner heraus.
- Fehlt einer Datei das Aufnahmedatum oder, bei Mustern mit Kamera, die Kamera, bekommt sie einen roten Hinweis und ist
  zunächst abgewählt. So landet nichts ungeprüft im falschen Ordner.
- Überschrieben wird nie etwas: Ist ein Name am Ziel schon vergeben, hängt DIP Workbench „(2)“ an. RAW und JPG mit
  demselben Namen bleiben zusammen, Sterne, Schlagwörter, Sammlungen, Personen, Sprachnotizen und XMP-Dateien ziehen mit.

**Gut zu wissen**

Leere Ordner bleiben nach dem Verschieben stehen. Liegt der Zielordner außerhalb deiner Bibliotheksordner, siehst du
die Dateien erst wieder in der Bibliothek, wenn du den Ordner hinzufügst.

## 0.33.0 (18.12.2026)

### Neu

- DIP Workbench merkt sich die Breite der Navigation und des Info-Bereichs. Beim nächsten Start haben beide wieder
  die gewählte Breite, auch wenn du einen Bereich vor dem Beenden ausgeblendet hast.

## 0.32.0 (18.12.2026)

### Neu

- In der Einzelansicht kannst du den Filmstreifen samt Miniaturen vergrößern oder verkleinern. Ziehe dazu den Griff
  am oberen Rand nach oben oder unten. DIP Workbench merkt sich die Größe.

## 0.31.0 (18.12.2026)

### Neu

- In der Einzelansicht kannst du unten im **Filmstreifen** direkt zu einem anderen Foto oder Video springen.
  Die Miniaturen stehen in derselben Reihenfolge wie im Raster und der Streifen folgt dir beim Blättern.
- Mit dem Knopf oben blendest du den Filmstreifen ein oder aus. Im Vollbild und bei nur einer Datei bleibt er verborgen.

## 0.30.1 (17.12.2026)

### Behoben

- Unter **Aufräumen → Augen zu** zählen Gesichter, die weniger als 1 % der Bildfläche einnehmen, nicht mehr. Bisher
  landete zum Beispiel ein Selfie dort, weil hinten jemand Fremdes gerade aufs Handy schaute. Bei der Schärfe gilt
  dieselbe Grenze schon länger.

**Gut zu wissen**

Du musst nichts neu analysieren. Die Liste, die Zahl in der Seitenleiste und der Hinweis **Augen geschlossen** im
Info-Bereich stimmen sofort nach dem Update.

## 0.30.0 (17.12.2026)

### Neu

- DIP Workbench öffnet jetzt JPEG-XL-Dateien (.jxl): im Betrachter, als Miniatur, beim Drucken und beim Export
  in andere Formate.
- Auf Bildschirmen mit großem Farbraum wie dem eines MacBook zeigt der Betrachter Fotos in Display P3. Kräftige Farben,
  etwa aus dem iPhone, bleiben erhalten, und sRGB-Bilder wirken nicht mehr zu bunt. Miniaturen, Export und Druck
  bleiben bei sRGB.
- Über 100 % siehst du die Pixel scharf, ab etwa 800 % mit feinen Linien dazwischen. Abschalten kannst du das unter
  **Ansicht → Pixel beim Vergrößern scharf zeigen**.
- Unter **Ansicht → Hintergrund im Betrachter** wählst du **Dunkel**, **Schwarz**, **Dunkelgrau** oder **Schachbrett
  unter dem Bild**, das durchsichtige Stellen sichtbar macht.
- Zwei Bilder legst du zum Vergleichen übereinander: genau 2 auswählen, dann **Umschalt + C** oder **Ansicht → Mit
  Schieberegler vergleichen (2 Bilder)**. Die Linie dazwischen ziehst du mit der Maus, **S** wechselt zu nebeneinander.
- Fotos drehst und spiegelst du mit **Bearbeiten → Nach rechts drehen** (Cmd + R), **Nach links drehen**
  (Cmd + Wahl + R) und **Spiegeln**. Das merkt sich nur der Katalog, die Datei bleibt unverändert. Raster, Betrachter,
  Gesichtsrahmen, Export und Druck zeigen das Foto gedreht. Videos lassen sich nicht drehen.
- Bei PNG-Dateien aus KI-Bildgeneratoren wie Stable Diffusion, ComfyUI oder NovelAI zeigt der Info-Bereich **KI-Prompt**,
  **Negativer Prompt** und **KI-Einstellungen**.

### Geändert

- Auf dem Trackpad verschiebt Wischen mit zwei Fingern jetzt das vergrößerte Bild, statt zu zoomen. Zoomen geht mit
  Spreizen der Finger oder weiter mit dem Mausrad. Doppeltippen mit zwei Fingern wechselt zwischen eingepasst und 100 %.
- Im Betrachter steht die Leiste mit **Zurück**, Blättern, Dateiname, Zoom, Diashow und Vollbild jetzt oben statt unten,
  wie in der Übersicht. Nur bei Videos bleibt unter dem Bild eine Leiste zum Abspielen mit Position und Lautstärke.
- Beim Vergleichen gibt es oben jetzt auch eine Leiste mit **Zurück** und, bei genau zwei Bildern, dem Knopf
  **Schieberegler**, der wie die Taste S zwischen nebeneinander und übereinander wechselt.

**Gut zu wissen**

Als JPEG XL exportieren kannst du noch nicht. Beim Export mit **Original unverändert** kopiert DIP Workbench die Datei,
wie sie ist, also ohne deine Drehung. Beim ersten Start ergänzt DIP Workbench den Katalog um die Angabe zur Drehung, ohne dass Daten verloren gehen.

## 0.29.0 (17.12.2026)

### Neu

- Katalog, Miniaturen und die Sicherungen vor dem Zurückspielen liegen jetzt zusammen in einem Katalogordner, anfangs
  im Ordner „Bilder“ unter „DIP Workbench“. Einstellungen, KI-Modelle und Ortsdaten bleiben auf dem Mac in der Library.
- Mit **Datei → Katalog verschieben …** legst du den Katalogordner woanders hin, etwa auf ein externes Laufwerk. Das
  geht, während DIP Workbench läuft, die Miniaturen ziehen im Hintergrund nach.
- Ist der Katalogordner beim Start nicht erreichbar, fragt DIP Workbench nach: **Nochmal versuchen**, **Anderen Ordner
  wählen …** oder **Beenden**. In einem Ordner ohne Katalog beginnt ein neuer, leerer Katalog.

### Geändert

- Beim Zurückspielen einer Sicherung bleibt der Ort des Katalogordners dieses Mac erhalten.

**Gut zu wissen**

Beim ersten Start zieht der Katalog einmal in den neuen Katalogordner um. DIP Workbench kopiert ihn und prüft die
Kopie. Die alte Datei bleibt als „catalog vor dem Umzug.db“ am alten Ort liegen, du kannst sie löschen, wenn alles
läuft. Hat noch eine andere App den Katalog offen, bleibt er für diesen Start am alten Ort.

## 0.28.0 (17.12.2026)

### Neu

- Der Abgleich der Bibliothek legt die Miniaturen gleich mit an, auch für Dateien, die schon erfasst waren. So zeigt
  das Raster später sofort Bilder.

### Geändert

- Das Raster lädt zuerst die Miniaturen, die du gerade siehst, und dazu etwa zwei Bildschirmseiten in Scrollrichtung
  voraus. Scrollst du schnell, lädt es nicht mehr Miniaturen für Stellen nach, an denen du schon vorbei bist.
- Miniaturen von RAW-Dateien entstehen schneller.
- Der Zwischenspeicher für Miniaturen ist nicht mehr fest auf 2 GB begrenzt, sondern wächst mit der Bibliothek: bis
  zu 64 KB je Datei, mindestens aber 2 GB. Miniaturen, die am längsten nicht gebraucht wurden, räumt DIP Workbench beim Start und nach dem Abgleich weg.

**Gut zu wissen**

Der erste Abgleich nach dem Update legt die Miniaturen für die ganze Bibliothek an, die Anzeige unten rechts zählt mit. Bei großen Bibliotheken dauert
das eine Weile und braucht entsprechend Platz. Sind auf der Platte weniger als 1 GB frei, legt DIP Workbench keine
weiteren an.

## 0.27.3 (17.12.2026)

### Behoben

- Beim Blättern zwischen großen Fotos ist die gefilterte Ansicht schon bei der ersten Darstellung des eingepassten
  Fotos fertig. Beim Zurückblättern kann DIP Workbench die vorbereitete Ansicht wiederverwenden.

## 0.27.2 (17.12.2026)

### Behoben

- Feine Linien bleiben auch in manuell gewählten Zoomstufen unter 100 % gleichmäßiger sichtbar. Beim Verschieben
  berechnet DIP Workbench den sichtbaren Fotoausschnitt im Hintergrund neu.

## 0.27.1 (17.12.2026)

### Behoben

- Beim Einpassen großer Fotos treten an feinen Linien weniger Treppenkanten und Flimmermuster auf. Das gilt beim
  Ansehen einzelner Fotos, beim Vergleich und bei der Duplikatprüfung.

## 0.27.0 (17.12.2026)

### Neu

- Im Raster von **Ordner** und **Bibliothek** kannst du jedes Foto und Video über sein Häkchen einzeln zur Auswahl
  hinzufügen oder daraus entfernen. In der **Workflow-Vorschau** entscheidest du per Klick auf die Kachel, welche
  Dateien der Ablauf bearbeitet.

## 0.26.0 (17.12.2026)

### Neu

- Unter **Workflows** baust du wiederverwendbare Abläufe für ausgewählte Fotos und Videos. Du kannst nach Sternen
  filtern, Dateien zu Sammlungen hinzufügen und Schlagwörter setzen. Die Vorschau zeigt vor dem Ausführen, welche
  Dateien sich ändern, und mit **Speichern** hältst du den Ablauf für die nächste Auswahl fest.

## 0.25.0 (17.12.2026)

### Neu

- Unter **Bearbeiten → IPTC-Vorlagen …** kannst du Ersteller, Copyright, Kontaktdaten und Nutzungsbedingungen
  als Vorlage speichern und auf mehrere Fotos und Videos anwenden. Die Vorschau zeigt für jede betroffene Datei,
  welche Angaben hinzukommen oder ersetzt werden.

**Gut zu wissen**

Leere Felder lassen vorhandene Angaben unverändert. Füllst du die Kontaktdaten aus, ersetzen sie den gesamten
bisherigen Kontakt. Bei eingeschalteter XMP-Automatik gelangen die geänderten Felder auch in die Begleitdateien.

## 0.24.0 (17.12.2026)

### Neu

- Ein einzelnes Foto oder Video kannst du direkt im Raster umbenennen. Klicke erneut auf den ausgewählten Namen
  oder drücke Return, Enter oder F2. Die Dateiendung bleibt erhalten.

### Geändert

- Im Raster öffnest du Fotos und Videos mit einem Doppelklick oder der Leertaste. Return und Enter starten jetzt
  das Umbenennen. Bei mehreren Dateien öffnet sich wie bisher das Fenster mit Vorlagen und Vorschau.

## 0.23.0 (17.12.2026)

### Neu

- Über **Bearbeiten** kannst du für ausgewählte Fotos und Videos **XMP-Begleitdateien schreiben …** oder
  **XMP-Begleitdateien einlesen …**. So tauschst du Sterne, Farben, Schlagwörter und Bildtexte mit anderen Programmen aus.
- Mit **XMP bei Änderungen automatisch schreiben** gibst du jeweils das geänderte Feld weiter. Die Funktion ist anfangs
  ausgeschaltet. Bevor DIP Workbench abweichende Angaben ersetzt, fragt es nach.

### Geändert

- Beim ersten Abgleich nach dem Update liest DIP Workbench Sterne, Farben und Schlagwörter ein. Vorhandene Sterne
  und Farben im Katalog bleiben erhalten. Die **IPTC-Bewertung** von 0 bis 5 entspricht den Sternen.

**Gut zu wissen**

Bei gleichnamigen RAW- und JPEG-Dateien schreibt DIP Workbench für jede eine eigene Begleitdatei.
Eine gemeinsame XMP-Datei bleibt unangetastet. Sichere Begleitdateien zusammen mit den Originalen.

## 0.22.0 (16.12.2026)

### Neu

- Rechts unter **Bildtexte** kannst du **IPTC Core** und **IPTC Extension** aufklappen. Dort findest du unter anderem
  Alternativtext, Kontaktdaten und Nutzungsbedingungen. Zu einem Bild kannst du mehrere abgebildete Orte erfassen.
- **Titel** und **Überschrift** lassen sich getrennt bearbeiten und mit `titel:` und `überschrift:` einzeln suchen.

### Geändert

- **Fotograf** heißt jetzt **Ersteller**, auf Englisch **Creator**. Du kannst mit `ersteller:` oder `creator:` suchen.
  Auch `fotograf:` und `photographer:` funktionieren weiterhin.

**Gut zu wissen**

Beim nächsten Abgleich liest DIP Workbench die zusätzlichen Angaben ein. Deine Änderungen bleiben im Katalog.
Beim Bildexport ohne **GPS-Koordinaten** entfallen auch die Koordinaten in den IPTC-Feldern. Ortsnamen und Adressen
bleiben erhalten, solange du **EXIF-Angaben** mitgibst. Videos werden unverändert kopiert.

## 0.21.0 (16.12.2026)

### Neu

- **Sammlungen ineinander legen:** Mit einem Rechtsklick auf eine Sammlung legst du über **Neue Sammlung darin …**
  eine weitere hinein, so tief du möchtest, etwa „Bangkok“ und „Chiang Mai“ in „Thailand“. **Verschieben nach** legt
  eine Sammlung in eine andere oder zurück auf die **Oberste Ebene**, **Umbenennen …** gibt ihr einen neuen Namen.
- **Was darin liegt, zählt mit:** Ein Klick auf „Thailand“ zeigt und zählt auch alles aus den Sammlungen darin. Die
  Suche mit `sammlung:` findet es ebenso. Derselbe Name darf in verschiedenen Sammlungen vorkommen.
- **Fotos ohne GPS verorten:** Klicke auf der Karte auf **Verorten**, wähle unten im Filmstreifen Fotos oder Videos ohne
  Ort aus und klicke auf die Karte oder ziehe sie dorthin. **Cmd + Z** nimmt es zurück, das Feld **Ort suchen …**
  bringt dich zu einem Ort. Welche noch fehlen, steht unter **Erkunden → Orte → Ohne Ort**.
- **Verorten aus der Übersicht:** Rechtsklick auf Fotos, dann **Auf der Karte verorten …** oder **Gesetzten Ort
  entfernen**. Im Info-Bereich steht bei solchen Fotos „von Hand gesetzt“.
- **Export nach Apple Fotos:** Im Exportfenster wählst du unter **Wählen …** das Ziel **Apple Fotos**, auf Wunsch mit
  einem Album. Ganze Sammlungen werden dort je ein Album.
- **„Alle Medien“ als Zeitleiste:** Die Fotos stehen nach Monaten mit Überschrift. Rechts zeigt eine Jahresleiste statt
  des Scrollbalkens, wo du bist. Klicken oder Ziehen springt zu einem Monat.

### Geändert

- **Alben heißen jetzt Sammlungen**, auf Englisch „Collections“. Deine Alben sind als Sammlungen auf der obersten Ebene
  da. Beim Export bekommt jede Sammlung einen Ordner mit ihrem ganzen Namen, etwa „Thailand › Bangkok“.
- **Kürzere Seitenleiste:** Personen, Orte, Schlagwörter, Kameras und Bildprofile liegen unter **Erkunden**. Die
  Einträge **Duplikate** und **Aussortieren** gibt es nicht mehr: Ihr Inhalt steht unter **Aufräumen**, dort heißen sie
  **Unscharf** und **Augen zu**. Die Zahlen rechts haben mehr Abstand zum Scrollbalken.
- **„Alle Medien“ sortiert nach Aufnahmedatum**, neueste zuerst. Wählst du eine andere Sortierung, siehst du wieder ein
  Raster ohne Monate.

### Behoben

- **Weniger Fehlalarm bei „Vermutlich unscharf“:** Kleine Gesichter im unscharfen Hintergrund zählen nicht mehr, nur
  Gesichter ab 1 % der Bildfläche. Porträts mit Bokeh gelten seltener zu Unrecht als unscharf.

**Gut zu wissen**

- Nach dem Update misst der erste Abgleich alle Fotos mit Gesichtern einmal neu. Liegt die Schärfe auf dem
  Hintergrund statt auf dem Motiv, erkennt DIP Workbench das weiterhin meist nicht.
- Ein gesetzter Ort steht nur im Katalog, deine Originale bleiben unverändert. Beim Export geht er mit, wenn
  **GPS-Koordinaten** angehakt ist, nicht aber bei Videos und **Original unverändert**. Die Ortssuche braucht das Paket
  „Ortsnamen zu GPS-Koordinaten“.
- Apple Fotos gibt es nur auf dem Mac. Beim ersten Mal fragt macOS, ob DIP Workbench Fotos steuern darf. Fotos legt
  eigene Kopien an, zweimal Exportiertes liegt dort zweimal. PDF nimmt Fotos nicht an.
- Die Suche mit `album:` geht weiter, auf Englisch heißt sie `collection:`.

## 0.20.1 (16.12.2026)

### Behoben

- **Sprachnotizen und XMP-Dateien gehen mit:** Benennst du eine Datei mit **Umbenennen …** um, verschiebst oder
  kopierst sie mit **Verschieben nach …** oder **Kopieren nach …** oder legst sie in den Papierkorb, nimmt DIP
  Workbench die gleichnamigen Begleitdateien mit. Das sind Sprachnotizen (WAV, M4A), wie sie etwa Nikon-Kameras neben
  das Foto legen, und XMP-Dateien. Bisher blieben sie unter dem alten Namen liegen.
- **RAW und JPG teilen sich eine Notiz:** Eine Begleitdatei wie `DSC_1234.WAV` gehört zu allen Dateien der Aufnahme.
  Sie geht beim Umbenennen, Verschieben und Löschen erst mit, wenn keine Datei der Aufnahme im alten Ordner bleibt.
  Beim Kopieren wird sie immer mitkopiert. Eine XMP-Datei mit vollem Namen wie `DSC_1234.NEF.xmp` gehört nur zu
  dieser einen Datei.
- Das gilt auch, wenn du Duplikate oder fast gleiche Bilder in den Papierkorb legst.

**Gut zu wissen**

- Überschrieben wird nichts: Gibt es am Ziel schon eine Datei mit dem Namen der Begleitdatei, bleibt sie, wo sie war.
- Beim Export gehen Begleitdateien nicht mit.
- Sprachnotizen und XMP-Dateien zeigt DIP Workbench weiterhin nicht als eigene Dateien in der Bibliothek.

## 0.20.0 (16.12.2026)

### Neu

- **Bildtexte bearbeiten:** Im Info-Bereich steht unter den Schlagwörtern der neue Abschnitt **Bildtexte** mit
  **Titel**, **Beschreibung**, **Fotograf**, **Copyright** und **Anlass**. Gespeichert wird mit Enter oder sobald du
  das Feld verlässt. Bei Fotograf, Copyright und Anlass schlägt DIP Workbench schon vergebene Werte vor.
- **Mehrere Dateien auf einmal:** Haben alle ausgewählten Dateien denselben Text, steht er im Feld, sonst
  „Verschieden“. Stand vorher Verschiedenes da, fragt DIP Workbench mit einem Beispiel nach, bevor es den Text für
  alle ersetzt. Leerst du ein Feld, ist der Text gelöscht, auch wenn er in der Datei steht.
- **Vorhandene Texte werden gelesen:** aus den EXIF-, IPTC- und XMP-Angaben der Datei und aus einer XMP-Datei daneben,
  wie sie etwa Lightroom anlegt. Die XMP-Datei geht vor. Bei Videos zählen die Angaben im Video und eine XMP-Datei
  daneben.
- **Nach Bildtexten suchen:** Im Feld **Suche** gibt es `titel:`, `beschreibung:`, `fotograf:`, `copyright:`,
  `anlass:` und `text:` für irgendeinen Bildtext, dazu `ohne:titel`, `ohne:fotograf` und so weiter oder `ohne:text`.
- **Bildtexte beim Export:** Mit dem Häkchen **EXIF-Angaben** bekommen exportierte Fotos jetzt auch ihre Bildtexte und
  Schlagwörter mit, in JPEG, PNG, TIFF, WebP, AVIF und HEIC. Was du gelöscht hast, fehlt auch in der Kopie.

### Geändert

- **Beschreibung, Fotograf und Copyright** stehen im Info-Bereich nicht mehr unter **Aufnahme**, sondern bei den
  Bildtexten, wo du sie ändern kannst.
- **Schlagwörter aus XMP-Dateien:** Schlagwörter aus einer XMP-Datei neben dem Foto bietet DIP Workbench jetzt auch zum
  Übernehmen an, auch bei RAW-Dateien und Videos.
- **Duplikate:** Löschst du fast gleiche Bilder, gehen auch ihre Bildtexte auf die behaltene Datei über, ohne
  vorhandene zu ersetzen. **Kopien markieren** lässt bitgleiche Kopien mit eigenen Bildtexten stehen.

**Gut zu wissen**

- Bildtexte stehen nur im Katalog. Deine Originale bleiben unverändert, auch eine XMP-Datei daneben schreibt DIP
  Workbench nicht. Andere Programme sehen deine Änderungen erst in exportierten Kopien.
- Nach dem Update liest der erste Abgleich die Angaben aller Dateien einmal neu. Bei großen Bibliotheken dauert das
  eine Weile.
- Exportierte Fotos tragen mit **EXIF-Angaben** jetzt auch Schlagwörter und Bildtexte. Sollen sie nicht mitgehen,
  entferne das Häkchen. Videos, PDF-Dateien und mit **Original unverändert** kopierte Dateien bekommen nichts dazu.
- Kontakt und Ort als Bildtexte und gespeicherte Vorlagen für Bildtexte gibt es noch nicht.

## 0.19.0 (15.12.2026)

### Neu

- **Suche mit Feldern:** Im Feld **Suche** oben grenzt du die ganze Bibliothek mit Angaben wie `sterne:>3`,
  `datum:2026-04`, `kamera:x-t3`, `person:Anna`, `ort:hamburg` oder `typ:video` ein. Mehrere Felder gelten zusammen.
  Welche es gibt, zeigt der Tooltip über dem Suchfeld.
- **Felder und Bildinhalte zusammen:** Wörter ohne Feld suchen wie bisher nach dem, was auf den Bildern zu sehen ist,
  dann aber nur unter den Treffern der Felder, etwa `sterne:5 Hund`. Felder allein brauchen keine KI-Modelle.
- **Ausschließen und Lücken finden:** Ein Minus davor schließt aus (`-typ:video`). Mit `ohne:album`, `ohne:ort` oder
  `ohne:schlagwort` findest du, was noch nicht eingeordnet ist, mit `ist:unscharf` und `ist:augen-zu` die Fotos zum
  Aussortieren.
- **Deutsch und Englisch:** Feldnamen und Werte verstehen beide Sprachen, also `sterne:` wie `stars:` und `farbe:rot`
  wie `color:red`, egal in welcher Sprache die Oberfläche läuft.

**Gut zu wissen**

- Versteht DIP Workbench ein Feld oder einen Wert nicht, etwa `iso:800` oder `sterne:9`, sucht es nicht, sondern zeigt
  einen Hinweis mit allen Feldern.
- Nach ISO, Blende, Brennweite, Dauer oder Auflösung kannst du noch nicht suchen. Das Bildprofil gibt es nur bei Fotos,
  alle anderen Felder gelten auch für Videos.

## 0.18.0 (15.12.2026)

### Neu

- **Vorlagen zum Drucken:** Unter **Vorlage** stehen fertige Einstellungen bereit: „10 × 15 cm randlos“, „A4 randlos“,
  „2 × 10 × 15 cm auf A4“, „4 × 9 × 13 cm auf A4“ und „Kontaktabzug auf A4“. Mit **Als Vorlage sichern …** legst du
  deine jetzigen Einstellungen als eigene Vorlage ab, mit **Löschen** entfernst du sie nach einer Rückfrage wieder.
- **Jedes Foto einzeln anpassen:** Klicke in der Vorschau auf ein Foto. Darunter drehst du es im Feld um 90 Grad,
  schneidest es mit dem Schieberegler weiter zu (bis 400 %) und verschiebst den Ausschnitt mit der Maus oder den
  Pfeiltasten. **Zurücksetzen** macht das wieder rückgängig.
- **Randlos sehen, was wegfällt:** Beim Randlosdruck zeigt eine gestrichelte Linie in der Vorschau, was der Drucker
  über das Papier hinaus druckt. Was außerhalb liegt, fehlt auf dem Ausdruck.

### Geändert

- **Drucken als eigene Seite:** **Datei → Drucken …** (Cmd + P) öffnet kein eigenes Fenster mehr, sondern die Seite
  **Drucken** im Hauptfenster. Der Pfeil oben links, Esc oder **Schließen** führen dorthin zurück, wo du warst.
- **Auflösung mit Zuschnitt:** Die Angabe der Punkte je Zoll und die Warnung bei zu wenig Auflösung rechnen deinen
  Zuschnitt mit ein.

**Gut zu wissen**

- Wie weit ein Drucker randlos über das Papier hinaus druckt, verrät macOS nicht. DIP Workbench nimmt etwa 3 mm an.
- Kennt der gewählte Drucker das Papier einer Vorlage nicht, steht unten ein Hinweis, und das bisherige Papier bleibt.
- Im Kontaktabzug lassen sich Fotos nicht einzeln drehen oder zuschneiden. Von Videos wird wie bisher ein Standbild
  gedruckt.
- Drehung und Zuschnitt einzelner Fotos merkt sich DIP Workbench nicht. Sie gelten, bis du die Druckseite schließt.

## 0.17.0 (15.12.2026)

### Neu

- **Druckgrößen im Info-Bereich:** Wählst du ein Foto aus, zeigt die neue Zeile „Druckgrößen“, welche gängigen
  Formate es sehr gut (ab 300 Punkten je Zoll) oder gut (ab 150) füllt und ab welcher Größe die Auflösung nicht mehr
  reicht. Zur Wahl stehen 9 × 13, 10 × 15 und 13 × 18 cm, A4, 20 × 30 cm, A3 sowie 30 × 45, 40 × 60, 50 × 75 und
  60 × 90 cm.
- **Genaue Werte im Tooltip:** Zeigst du auf die Zeile, steht für jedes Format da, mit wie vielen Punkten je Zoll
  gedruckt wird und wie viel Prozent des Fotos beim Zuschnitt wegfallen.
- **Was dein Drucker schafft:** Ist ein Standarddrucker eingerichtet, steht darunter, bis zu welchem dieser Formate er
  druckt, zum Beispiel „Canon G600 series druckt bis A4“.

### Behoben

- **Drucker mit Modellnamen:** Drucker, die in macOS nur unter einer Netzadresse wie „192.168.10.106“ eingetragen
  sind, erscheinen beim Drucken unter **Drucker** jetzt mit ihrem Modell, zum Beispiel „Canon G600 series“.

**Gut zu wissen**

- Gerechnet wird randlos, das Foto füllt das Papier ganz. Passt das Seitenverhältnis nicht, fällt etwas weg, und die
  Auflösung sinkt entsprechend. Unter 150 Punkten je Zoll warnt auch das Fenster zum Drucken.
- Die Zeile erscheint bei Fotos, auch bei RAW-Dateien mit voller Auflösung und bei TIFF. Bei Videos und PDF-Dateien
  fehlt sie.
- Für den Drucker zählt das größte Papier, das sein Treiber anbietet, ob randlos oder nicht. Gemeint ist immer der
  Standarddrucker von macOS, nicht der zuletzt beim Drucken gewählte.

## 0.16.0 (15.12.2026)

### Neu

- **Unscharfe Fotos finden:** Beim Abgleich misst DIP Workbench die Schärfe jedes Fotos und Videos, ohne Download.
  Was vermutlich unscharf oder verwackelt ist, findest du in der Seitenleiste unter Aussortieren → Vermutlich unscharf.
- **Weicher Hintergrund zählt nicht:** Es zählt die schärfste Stelle im Bild, bei Personen das schärfste Gesicht.
  Ein Porträt mit unscharfem Hintergrund gilt also nicht als unscharf. Himmel, Nebel und glatte Flächen bewertet die
  App gar nicht. Ein Video meldet sie nur, wenn alle geprüften Einzelbilder unscharf sind.
- **Geschlossene Augen erkennen:** Neues Paket „Geschlossene Augen erkennen“ (5 MB) unter Datei → KI-Modelle und
  Ortsdaten …. Fotos, auf denen jemand beide Augen zu hat, stehen dann unter Aussortieren → Augen geschlossen.
  Zwinkern zählt nicht.
- **Hinweis im Info-Bereich:** Bei einem solchen Foto steht in der Zeile „Hinweis“ zum Beispiel „vermutlich unscharf“
  oder „Augen geschlossen: Anna“.

### Behoben

- **Zurück zur Übersicht:** Öffnest du unter Schlagwörter, Vorschläge, Personen, Unbekannte oder Ignorierte eine
  Kachel, steht oben wieder der Knopf „Zurück“. Er führt zu der Übersicht, von der du gekommen bist. Bisher musstest du
  sie über die Seitenleiste neu öffnen.
- **Zurück mit Cmd+[:** Neu unter Ansicht → Zurück, wie im Finder. Das Kürzel beendet auch eine Suche oder die Suche
  nach ähnlichen Bildern.

**Gut zu wissen**

- **Nach dem Update misst der erste Abgleich alle Fotos und Videos einmal nach.** Bei großen Bibliotheken dauert das
  eine Weile. Dein Katalog wird ohne Verlust ergänzt, Sicherungen enthalten die neuen Werte.
- Beides sind Hinweise zum Durchsehen, kein sicheres Urteil. DIP Workbench löscht und versteckt nichts von selbst.
  „Aussortieren“ erscheint nur, wenn es etwas zu zeigen gibt.
- Die Augen prüft DIP Workbench nur auf Fotos und nur, wenn auch die Gesichtserkennung geladen ist. Kleine und stark
  zur Seite gedrehte Gesichter bewertet es nicht. Geprüft ist das erst an wenigen Gesichtern, bei stark
  zusammengekniffenen Augen kann es sich irren.
- Das Modell für die Augen stammt wie die Gesichtserkennung von InsightFace und ist nur für nicht-kommerzielle Nutzung
  freigegeben.
- Öffnest du etwas direkt über die Seitenleiste, gibt es kein Zurück. „Zurück zur Karte“ bleibt wie bisher.

## 0.15.1 (15.12.2026)

### Geändert

- **Ziel und Ordner beim Hochladen getrennt:** Wählst du im Exportfenster unter „Wählen …“ ein Ziel aus rclone, steht
  es jetzt fest vor dem Feld „Zielordner“, etwa „pcloud:“. Im Feld steht nur noch der Ordner beim Anbieter, so kannst
  du den Namen des Ziels nicht mehr versehentlich ändern.
- **Ordner beim Anbieter:** Vorgeschlagen wird „DIP Workbench“ oder der zuletzt benutzte Ordner. Lässt du das Feld
  leer, landen die Dateien in der obersten Ebene. Unterordner trennst du mit /, fehlende Ordner werden angelegt.
- **Ziel wechseln:** Ein anderes Ziel oder wieder einen Ordner auf dem Mac wählst du über „Wählen …“.
- **Eintippen geht weiter:** Tippst du wie bisher etwa „pcloud:Fotos“ ins Feld, teilt DIP Workbench das in Ziel und
  Ordner auf. Beim nächsten Öffnen steht das zuletzt benutzte Ziel wieder fest vor dem Feld. Hast du es inzwischen
  aus rclone entfernt, schlägt die App wieder einen Ordner auf dem Mac vor.

## 0.15.0 (15.12.2026)

### Neu

- **Ziele zum Hochladen in der App einrichten:** Unter Datei → Ziele zum Hochladen … siehst du alle Ziele aus rclone
  mit ihrer Art. Mit „Hinzufügen“ richtest du ein neues ein, mit „Verbindung prüfen“ testest du eines, mit
  „Entfernen …“ löschst du es nach einer Rückfrage. Das Terminal brauchst du dafür nicht mehr.
- **FTP, SFTP (SSH) und WebDAV:** Ein Formular fragt Name, Server oder Adresse, Port, Benutzer und Passwort ab. Bei FTP
  ist „Verschlüsselt (FTPS)“ angehakt, bei SFTP kannst du einen SSH-Schlüssel angeben, bei WebDAV wählst du Nextcloud,
  ownCloud oder „Anderer WebDAV-Server“.
- **pCloud, Google Drive, Dropbox und Microsoft OneDrive:** Nach „Einrichten“ öffnet sich dein Browser. Dort meldest du
  dich beim Anbieter an und erlaubst rclone den Zugriff. Brichst du ab, bleibt nichts zurück.
- **Verbindung wird gleich geprüft:** Nach dem Einrichten testet DIP Workbench das neue Ziel. Klappt die Verbindung
  nicht, entfernt es das Ziel wieder und zeigt die Meldung von rclone.
- **Andere Anbieter:** „Anderer Anbieter im Terminal …“ öffnet die Einrichtung von rclone im Terminal, etwa für S3
  oder SMB. Kommst du ins Fenster zurück, steht das neue Ziel in der Liste.
- **Im Exportfenster:** Ist rclone installiert, zeigt „Wählen …“ immer ein Menü, auch ohne eingerichtete Ziele. Unten
  steht „Ziele zum Hochladen …“.
- **Ohne rclone** erklärt das Fenster, wie du es installierst. „Anleitung öffnen“ zeigt die Anleitung auf der Seite
  von rclone.

**Gut zu wissen**

- Die Zugangsdaten speichert rclone in seinen eigenen Einstellungen, DIP Workbench speichert nichts davon. Passwörter
  sind dort nur verschleiert, nicht echt verschlüsselt: Wer die Datei hat, kann sie zurückrechnen.
- **FTP ohne den Haken bei „Verschlüsselt (FTPS)“ schickt Passwort und Fotos lesbar durchs Netz.** Nimm den Haken nur
  heraus, wenn dein Server keine Verschlüsselung kann.
- „Entfernen …“ löscht das Ziel aus rclone, also auch für andere Programme, die rclone nutzen. Deine Dateien beim
  Anbieter bleiben erhalten.
- Ausprobiert ist das Einrichten mit FTP, SFTP und WebDAV auf eigenen Testservern. Die Anmeldung im Browser bei
  Cloud-Diensten ist nur bis zum Öffnen des Browsers geprüft, noch nicht mit einem echten Konto.

## 0.14.0 (15.12.2026)

### Neu

- **Hochladen beim Export:** Ist [rclone](https://rclone.org) auf deinem Mac eingerichtet, öffnet „Wählen …“ neben dem
  Zielordner ein Menü mit „Ordner auf dem Mac …“ und „Hochladen nach …“ für jedes Ziel aus rclone. Du kannst auch
  direkt Ziel und Ordner eintippen, etwa `pcloud:Fotos/Urlaub`. DIP Workbench exportiert mit allen Einstellungen,
  lädt die Dateien hoch und löscht danach seine Zwischenkopie.
- **Fortschritt beim Hochladen:** Nach den Dateien zeigt der Balken „Hochladen: 12 MB von 30 MB“. „Abbrechen“ beendet
  auch das Hochladen.
- **Link kopieren:** Am Ende holt dieser Knopf einen öffentlichen Link zum Zielordner und legt ihn in die
  Zwischenablage, wenn der Anbieter das kann. **Wer den Link hat, sieht den ganzen Ordner**, auch was schon vorher darin lag.
- **Ordner je Ziel:** DIP Workbench merkt sich für jedes Ziel den zuletzt benutzten Ordner. Beim ersten Mal schlägt
  es „DIP Workbench“ vor.

**Gut zu wissen**

- **Damit verlassen zum ersten Mal Fotos deinen Mac**, aber nur, wenn du ausdrücklich ein Ziel aus rclone wählst.
  Ohne rclone sieht das Exportfenster aus wie bisher.
- rclone installierst du selbst, etwa mit Homebrew, und richtest dort deine Ziele mit `rclone config` ein.
  DIP Workbench richtet keine Ziele ein und speichert keine Zugangsdaten. Ausprobiert ist es mit pCloud.
- Alben landen als Unterordner, Videos werden unverändert hochgeladen.
- Am Ziel wird nie etwas ersetzt. Liegt dort schon eine Datei mit demselben Namen, bekommt die neue „(2)“ angehängt,
  wie beim Export auf den Mac.
- Zu Instagram und Facebook kann rclone nicht hochladen. Dafür bleiben die Vorlagen im Export.

## 0.13.2 (15.12.2026)

### Behoben

- **KI-Modelle und Ortsdaten:** Schon geladene Pakete sind im Fenster unter Datei → KI-Modelle und Ortsdaten … wieder
  angehakt und ausgegraut. In 0.13.1 fehlte dort der Haken, obwohl „vorhanden“ dabeistand, und es sah aus, als sei
  nichts installiert. Noch nicht geladene Pakete bleiben leer, bis du sie anhakst.

## 0.13.1 (15.12.2026)

### Geändert

- **KI-Modelle und Ortsdaten:** Im Fenster unter Datei → KI-Modelle und Ortsdaten … ist anfangs nichts mehr angehakt.
  Hake an, was du brauchst. „Herunterladen“ lässt sich erst klicken, wenn mindestens ein Paket angehakt ist. So lädst
  du keine Modelle, die du nicht willst.
- **Vergrößern mit KI wird gemerkt:** Exportierst du ohne Vorlage, steht beim nächsten Mal wieder die zuletzt gewählte
  Einstellung da, wie bei Qualität und Nachschärfen. Bisher stand jedes Mal „Nicht vergrößern“ da.

**Gut zu wissen**

- Ohne das Paket „Vergrößern mit KI“ bleibt die Auswahl im Exportfenster ausgegraut. Deine frühere Wahl geht dabei
  nicht verloren.

## 0.13.0 (15.12.2026)

### Neu

- **Vergrößern mit KI beim Export:** Rechts neben „Format“ wählst du „KI: 2× größer“ oder „KI: 4× größer“. Das hilft bei
  kleinen Ausschnitten und alten Handyfotos, etwa wenn sie mit einer Instagram-Vorlage auf 1080 Pixel sollen.
  DIP Workbench schneidet zuerst zu, vergrößert dann mit KI, bringt das Bild auf die gewählte Größe und schärft zuletzt
  nach.
- **Neues Paket „Vergrößern mit KI“:** Du lädst es unter Datei → KI-Modelle und Ortsdaten … (34 MB). Ohne das Paket ist
  die Auswahl im Exportfenster ausgegraut.

**Gut zu wissen**

- Die KI erfindet Details, die nicht im Foto waren. Gesichter und Schrift können danach seltsam aussehen, sieh dir das
  Ergebnis an.
- Das dauert: Auf einem Mac mit Apple-Chip braucht ein Foto mit 3 Megapixeln bei doppelter Größe etwa eine halbe
  Minute, größere entsprechend länger. Die geschätzte Dateigröße im Fenster rechnet ohne KI, vergrößert wird erst beim
  Export.
- Das Ergebnis hat höchstens 50 Megapixel. Große Fotos vergrößert die App nur so weit, wie es passt, oder gar nicht.
- Videos werden weiter unverändert kopiert. Deine Originale bleiben wie immer unberührt.

## 0.12.1 (15.12.2026)

### Behoben

- **Fortschritt beim Abgleich:** Unten rechts steht zuerst kurz „Prüfe Bibliothek …“, danach zählt die Anzeige nur
  Dateien, die neu oder verändert sind oder noch ausgewertet werden müssen, etwa „Einlesen: 312 von 1.250“. Bisher
  zählte sie jedes Mal alle Dateien durch, als würde alles neu eingelesen. Ist nichts zu tun, verschwindet die Anzeige
  nach der Prüfung.
- **Neue Dateien:** Sie erscheinen in „Alle Medien“ schon nach der Prüfung, nicht erst beim Einlesen.

## 0.12.0 (15.12.2026)

### Neu

- **Nachschärfen beim Export:** In der Zeile „Qualität“ wählst du zwischen „Nicht nachschärfen“, „Schwach
  nachschärfen“, „Normal nachschärfen“ und „Stark nachschärfen“. Geschärft wird nach dem Verkleinern, damit Fotos am
  Bildschirm nicht weich wirken. Deine Wahl merkt sich die App wie die Qualität.
- **Bildprofile von Fujifilm und Nikon:** Die App liest die Filmsimulation (zum Beispiel „Classic Chrome“ oder „Acros +
  R Filter“) und den Namen der Picture Control. Du siehst ihn im Info-Bereich unter „Bildprofil“ und findest die Fotos
  in der Bibliothek in der neuen Gruppe „Bildprofile“ nach „Kameras“.

### Geändert

- **Vorlagen für Instagram und Facebook:** Sie stellen jetzt Qualität 85 statt 90 und „Normal nachschärfen“ ein. Deine
  eigenen Einstellungen ändern sie nicht.

**Gut zu wissen**

- Nach dem Update liest die App die Kameradaten deiner Fujifilm- und Nikon-Fotos einmal neu ein. Das geschieht beim
  nächsten Abgleich im Hintergrund, du musst nichts tun. Bis dahin fehlt die Gruppe „Bildprofile“.
- In der Datei steht nur der Name des Bildprofils, nicht sein Aussehen. Wie es aussieht, zeigt das Bild der Kamera; mit
  **R** entwickelt DIP Workbench die Rohdaten neutral. Für Videos liest die App keine Bildprofile.

## 0.11.1 (15.12.2026)

### Behoben

- **Statusleiste:** Wenn du einen Ordner zur Bibliothek hinzufügst, siehst du unten den Fortschrittsbalken und den
  Knopf „Anhalten“ wieder ganz. Die Leiste ist jetzt immer gleich hoch und springt nicht mehr.

## 0.11.0 (15.12.2026)

Bildwerk heißt jetzt DIP Workbench. Deine Daten übernimmt die App beim ersten Start.

### Geändert

- **Neuer Name:** Aus Bildwerk wird DIP Workbench. An der Bedienung ändert sich nichts.
- **Deine Daten ziehen mit um:** Katalog, Einstellungen, KI-Modelle und Vorschaubilder sind nach dem ersten Start wieder
  da. Du musst nichts neu laden oder analysieren.
- **Neue Endung für Sicherungen:** Sie enden jetzt auf `.dipcat`. Ältere Sicherungen mit der Endung `.bildwerk`
  kannst du weiter zurückspielen.

**Gut zu wissen**

- **Beende Bildwerk, bevor du DIP Workbench zum ersten Mal öffnest.** Lege die alte App danach in den Papierkorb und
  benutze sie nicht mehr: Sie würde mit einem leeren Katalog starten.
- macOS fragt wahrscheinlich noch einmal, ob die App auf deine Ordner und Laufwerke zugreifen darf. Erlaube es, sonst
  siehst du die Bilder dort nicht.

## 0.10.0 (15.12.2026)

Du kannst Fotos jetzt mit einer Vorlage passend für Instagram und Facebook exportieren.

### Neu

- **Vorlagen für Instagram und Facebook:** Wähle im Exportfenster unter „Vorlage“ zum Beispiel „Instagram: Hochformat
  4:5“ oder „Facebook: Titelbild einer Seite“. Bildwerk stellt Format, Qualität, Größe und Zuschnitt ein, danach kannst
  du alles noch ändern.
- **Ausschnitt wählen:** Bei einem einzelnen Foto verschiebst du den Ausschnitt in der Vorschau. Bei mehreren Fotos und
  ganzen Alben schneidet Bildwerk aus der Mitte zu, wenn das Seitenverhältnis nicht passt.
- **Ohne Aufnahmeort:** Die Vorlagen lassen bei Fotos EXIF-Angaben und GPS-Koordinaten weg.
- **Lizenzen ansehen:** Unter „Über Bildwerk“ zeigt der Knopf „Lizenzen …“ die Lizenzen von Bildwerk und allen
  mitgelieferten Teilen.

### Geändert

- **Freie Software:** Bildwerk steht jetzt unter der GNU GPL, Version 3 oder neuer.
- **Kürzere Liste der Platzhalter:** Unter dem Dateinamen stehen im Exportfenster nur noch die wichtigsten. Alle siehst
  du, wenn du mit der Maus auf das Feld zeigst.

**Gut zu wissen**

- Bildwerk lädt nichts hoch. Die exportierten Dateien stellst du selbst bei Instagram oder Facebook ein.
- **Videos behalten ihren Aufnahmeort:** Sie werden auch mit einer Vorlage unverändert kopiert, samt allen Angaben.
- Fotos, die kleiner als die Vorlage sind, werden nicht vergrößert.
- Die Maße sind vom Stand 15.12.2026, die Anbieter können sie ändern. Für Facebook-Beiträge gibt es keine amtliche
  Angabe, dort sind es übliche Empfehlungen.

## 0.9.0 (14.12.2026)

Du kannst Fotos jetzt direkt aus Bildwerk drucken oder als PDF speichern.

### Neu

- **Drucken:** Wähle Bilder aus und dann „Datei → Drucken …“ (Cmd + P), auch nach einem Rechtsklick auf die Auswahl. Das
  Fenster zeigt vorher jede Seite mit Papier, Ausrichtung und Rand.
- **Ganze Alben drucken:** Klicke mit der rechten Maustaste auf ein Album und wähle „Album drucken …“. In einem geöffneten
  Album genügt Cmd + P, wenn nichts ausgewählt ist.
- **Vier Aufteilungen:** ein Foto je Seite, mehrere je Seite, feste Größen wie 10 × 15 cm oder ein Kontaktabzug mit
  Dateinamen.
- **Ausschnitt wählen:** „Ganzes Foto zeigen“ lässt nichts weg, „Fläche füllen“ schneidet ab, was übersteht. Den Ausschnitt
  verschiebst du in der Vorschau mit der Maus oder den Pfeiltasten.
- **Warnung bei zu wenig Auflösung:** Bildwerk sagt dir vor dem Drucken, wie viele Fotos in der gewählten Größe unscharf
  werden.
- **Als PDF speichern:** Die fertigen Seiten lassen sich auch als PDF-Datei sichern. Das geht ohne Drucker.

**Gut zu wissen**

- **Noch nicht auf Papier geprüft:** Getestet sind bisher die PDF-Datei und die Ausgabe des Druckertreibers in eine Datei.
  Drucke zuerst eine einzelne Seite zur Probe, bevor du viel Fotopapier verwendest.
- Papiersorte, Qualität und Farbprofil stellst du im Druckfenster von macOS ein. Es öffnet sich nach einem Klick auf
  „Drucken …“.
- „Randlos“ geht nur mit Papier, das dein Drucker randlos anbietet.
- Von Videos wird ein Standbild gedruckt.
- Ein ganzes Album wird immer vollständig gedruckt, auch wenn gerade ein Filter eingestellt ist.

## 0.8.0 (14.12.2026)

Du kannst jetzt ganze Alben exportieren und siehst bei einem einzelnen Bild vorher, was herauskommt.

### Neu

- **Ganze Alben exportieren:** Wähle „Bearbeiten → Alben exportieren …“ oder nach einem Rechtsklick auf ein Album „Album
  exportieren …“. Jedes Album bekommt einen eigenen Unterordner. Sind Dateien nicht zu finden, steht das schon vor dem
  Export im Fenster, und Bildwerk überspringt sie.
- **Vorschau und Zuschnitt:** Exportierst du ein einzelnes Bild, siehst du es im Fenster, dazu die voraussichtliche
  Dateigröße. Du kannst es frei oder in einem festen Verhältnis zuschneiden, das Original bleibt ganz.
- **Größe nach Wunsch:** Verkleinern geht jetzt nach langer Kante, Breite × Höhe, Prozent oder Megapixeln.
- **Höchstens so viele MB:** Unter „Dateigröße“ legst du fest, wie groß eine Datei werden darf. Bildwerk senkt dafür die
  Qualität und verkleinert das Bild, wenn das nicht reicht. Bei PNG und TIFF geht das nicht.
- **Neue Formate:** „PDF“ macht aus jedem Bild eine PDF-Datei. „Original unverändert“ kopiert die Dateien, wie sie sind.

### Geändert

- **Videos:** Sie werden beim Export jetzt unverändert kopiert. Bisher lehnte Bildwerk sie ab.
- **Cmd + E in einem Album:** Ist nichts ausgewählt, exportierst du damit das ganze Album.
- **Neue Beschriftungen:** Die Häkchen für EXIF und GPS heißen jetzt „EXIF-Angaben“ und „GPS-Koordinaten“ und stehen
  neben „Übernehmen“. Für RAW-Dateien heißt es „RAW: Bild der Kamera nehmen statt zu entwickeln“.

**Gut zu wissen**

- **Aufnahmeort:** Videos und mit „Original unverändert“ kopierte Dateien behalten alle Angaben samt Aufnahmeort, auch
  wenn „GPS-Koordinaten“ nicht angehakt ist. Das Fenster weist darauf hin.
- Ein ganzes Album wird immer vollständig exportiert, auch wenn gerade ein Filter eingestellt ist.

## 0.7.0 (14.12.2026)

Bildwerk gibt es jetzt auf Deutsch und auf Englisch.

### Neu

- **Sprache wählen:** Unter „Ansicht → Sprache“ stellst du „Wie das System“, „Deutsch“ oder „English“ ein. Die Änderung
  gilt, sobald du Bildwerk neu startest. Auch Datum, Monate, Länder, Kameraangaben und vorgeschlagene Schlagwörter
  erscheinen dann in dieser Sprache.
- **Platzhalter in beiden Sprachen:** In Namensmustern gelten `{datum}` und `{date}` gleichermaßen. Eigene Vorlagen
  funktionieren nach einem Wechsel weiter.

### Behoben

- **Abgeschnittene Texte:** Im Fenster „KI-Modelle und Ortsdaten“ und im Suchfeld ist der Text jetzt ganz zu lesen. Im
  Suchfeld steht nun kürzer „Suche, z. B. „Hund am Strand““.
- **Einzahl:** Überall steht jetzt richtig „1 Datei“ oder „1 Foto“ statt der Mehrzahl.

**Gut zu wissen**

- Benutzt du Bildwerk schon, bleibt es deutsch, bis du umstellst. Neu installiert richtet es sich nach dem System. Ist
  dort weder Deutsch noch Englisch eingestellt, erscheint es auf Englisch.
- Deine Schlagwörter, Alben und Namen werden nicht übersetzt, auch übernommene Vorschläge nicht. Städte heißen weiter so,
  wie sie in den Ortsdaten stehen.
- Spielst du eine Sicherung zurück, bleibt die Sprache dieses Mac eingestellt.
- Das Benutzerhandbuch gibt es vorerst nur auf Deutsch.

## 0.6.0 (14.12.2026)

Du siehst jetzt auf einen Blick, welche Bilder und Videos noch in keinem Album liegen.

### Neu

- **„Nur ohne Album“:** Das Häkchen unten in der Seitenleiste zeigt nur Dateien, die in keinem Album liegen, unter
  „Ordner“ und unter „Bibliothek“. Es wirkt zusammen mit den anderen Filtern. Nimmst du etwas in ein Album auf,
  verschwindet es gleich aus der Ansicht. In einem Album selbst ist das Häkchen ausgegraut.

### Geändert

- **Leeres Album:** Dort steht jetzt, wie Bilder und Videos hineinkommen: mit einem Rechtsklick und „Zu Album
  hinzufügen“.
- **Seitenleiste unter „Ordner“:** „Zur Bibliothek hinzufügen“ steht jetzt über „Unterordner einbeziehen“.

## 0.5.4 (14.12.2026)

Bildwerk startet jetzt mit deiner Bibliothek statt mit dem zuletzt geöffneten Ordner.

### Geändert

- **Start mit „Alle Medien“:** Nach dem Öffnen siehst du alle Fotos und Videos der Bibliothek. Deinen zuletzt
  geöffneten Ordner findest du mit einem Klick auf „Ordner“.
- **Begrüßung:** Ist noch kein Ordner in der Bibliothek, hilft dir eine Startseite weiter. Mit „Ordner hinzufügen …“
  legst du los, mit „Nur Ordner ansehen“ geht es ohne Bibliothek. Die bisherige Nachfrage entfällt.
- **Wechsel zwischen „Ordner“ und „Bibliothek“:** Er ändert jetzt auch die Bilder in der Mitte. „Ordner“ zeigt den
  zuletzt geöffneten Ordner, „Bibliothek“ die links markierte Ansicht, sonst „Alle Medien“.
- **„Alle Medien“ aktualisiert sich selbst:** Was Bildwerk beim Abgleich findet, erscheint von allein, auch schon während
  des ersten Erfassens. Auswahl und Sortierung bleiben dabei erhalten.

## 0.5.3 (14.12.2026)

### Behoben

- **Abgeschnittene Einträge in der Filterleiste:** „Aufnahmedatum“, „Änderungsdatum“, „ab ★★★★★“ und „PSD, TIFF, PDF“
  sind jetzt ganz zu lesen. Jedes Auswahlfeld wird so breit, wie der gewählte Eintrag es braucht.

## 0.5.2 (14.12.2026)

Aus der Suche nach Bildinhalten kommst du jetzt wieder zurück.

### Behoben

- **Suche beenden:** Über den Suchergebnissen und bei „Ähnliche Bilder finden“ steht jetzt der Knopf „Zurück“. Er führt
  zu dem Ordner oder der Ansicht von vor der Suche, auch nach mehreren Suchen hintereinander. Die
  Sortierung bleibt dabei erhalten.
- **X im Suchfeld:** Bei Suchergebnissen beendet es jetzt ebenfalls die Suche. Bisher löschte es nur den Text.
- **Text im Suchfeld:** Das Feld zeigt, wonach du gerade suchst. Wechselst du von den Suchergebnissen in eine andere
  Ansicht, leert es sich.
- **Ansicht wechseln während der Suche:** Öffnest du inzwischen ein Foto, einen Ordner oder eine andere Ansicht,
  erscheinen die Suchergebnisse nicht mehr dazwischen.

## 0.5.1 (14.12.2026)

Das Textfeld in der Filterleiste findet jetzt genauer, was du suchst.

### Geändert

- **Neuer Hinweis im Feld:** Statt „Filtern“ steht dort jetzt „Name, Ort, Schlagwort“. Genau darin sucht das Feld.
- **Suche ab dem Wortanfang:** „himmel“ findet „Blauer Himmel“, „immel“ nicht mehr. In Dateinamen beginnt ein Wort auch
  nach einem Unterstrich und zwischen Buchstaben und Ziffern: „1345“ findet `20240906_134529`, „123“ findet `DSCF1234`.
  Nullen am Anfang einer Zahl darfst du weglassen.
- **Dateiendung nur noch mit Punkt:** „.jpg“ zeigt alle JPG-Dateien. Ohne Punkt zählt die Endung nicht mehr mit, sonst
  würde schon „j“ fast jedes Foto finden.

### Behoben

- **Umlaute in Dateinamen:** Dateien wie „Bär im Wald“ werden jetzt immer gefunden. Bisher fehlten manche, weil macOS
  Umlaute auf zwei Arten speichert.

## 0.5.0 (14.12.2026)

Bildwerk schlägt jetzt auch vor, ob Menschen zu sehen sind und wie der Himmel aussieht.

### Neu

- **Menschen:** „Person“ steht für einen Menschen, „Personen“ für mehrere, auch von hinten oder weit weg. Das gilt für
  Fotos und Videos.
- **Himmel:** Die neuen Vorschläge heißen „Blauer Himmel“, „Himmel mit Wolken“ und „Bewölkter Himmel“. Bei
  Sonnenuntergang, Sonnenaufgang und Nacht soll keiner davon erscheinen.

### Geändert

- **Mehr Vorschläge:** Je Datei sind es jetzt höchstens zehn statt acht, davon höchstens einer zu Menschen und einer
  zum Himmel.
- **„Wolken“ entfällt:** Den Begriff schlägt Bildwerk nicht mehr vor. Hast du ihn schon als Schlagwort übernommen,
  bleibt er.

**Gut zu wissen**

- Nach dem Update wertet Bildwerk beim nächsten Abgleich alle Dateien einmal neu aus, wenn das Paket „Schlagwörter
  vorschlagen“ geladen ist. Das dauert bei großen Bibliotheken. Offene Vorschläge werden dabei ersetzt, Übernommenes
  und Verworfenes bleibt.
- „Person“ und „Personen“ sagen nicht, wer zu sehen ist. Namen kommen weiter von der Personenerkennung.
- Auch diese Vorschläge können falsch sein, vor allem die Unterscheidung zwischen einer und mehreren Personen.

## 0.4.0 (14.12.2026)

Bildwerk schlägt dir jetzt Schlagwörter für deine Fotos und Videos vor. Vergeben wird keines von selbst.

### Neu

- **Vorschläge im Info-Bereich:** Unter „Schlagwörter“ stehen bis zu acht Vorschläge je Datei, zum Beispiel „Hund“ oder
  „Strand“. Das Plus übernimmt einen Vorschlag, das Kreuz verwirft ihn.
- **Viele Dateien auf einmal:** „Schlagwörter → Vorschläge“ in der Bibliothek zeigt alle vorgeschlagenen Begriffe. Öffne
  einen und übernimm oder verwirf ihn für die ausgewählten oder für alle angezeigten Dateien.
- **Verworfenes bleibt weg:** Was du verwirfst oder als Schlagwort wieder entfernst, schlägt Bildwerk für diese Datei
  nicht noch einmal vor.

**Gut zu wissen**

- Dafür lädst du einmalig das Paket „Schlagwörter vorschlagen“ (873 MB) über „Datei → KI-Modelle und Ortsdaten …“. Ohne
  das Paket bleibt alles wie bisher.
- Vorschläge gibt es nur für Fotos, RAW-Dateien und Videos in der Bibliothek, nicht für PDF, TIFF und PSD.
- Das Modell kann sich irren. Sieh dir die Bilder an, bevor du einen Vorschlag für viele übernimmst.
- Die erste Auswertung dauert bei großen Bibliotheken. Gemessen: 265 Dateien in gut 1,5 Minuten auf einem Mac mit M5 Pro.
- Ausgewertet wird auf deinem Mac. Deine Fotos und Videos werden nicht hochgeladen.

## 0.3.0 (noch nicht veröffentlicht)

Du kannst deinen Katalog jetzt in eine einzelne Datei sichern und zurückspielen, auch auf einem neuen Mac.

### Neu

- **Katalog sichern:** „Datei → Katalog sichern …“ speichert Personen, Gesichter, Sterne, Farben, Schlagwörter, Alben,
  Bibliotheksordner und Einstellungen. Das geht, während Bildwerk läuft, und die Datei wird danach geprüft.
- **Katalog zurückspielen:** „Datei → Katalog zurückspielen …“ zeigt dir zuerst, was in der Sicherung steckt. Deinen
  jetzigen Katalog sichert Bildwerk vorher von selbst, du kannst also wieder zurück.
- **Fotos an einem neuen Ort:** Beim Zurückspielen wählst du, wo ein Ordner jetzt liegt. Andere fehlende Ordner stellt
  Bildwerk nach Möglichkeit genauso um. Unveränderte Fotos werden nicht neu analysiert.

**Gut zu wissen**

- Fotos und Videos sind nicht in der Sicherung. Sichere sie getrennt. Auch KI-Modelle und Ortsdaten fehlen, du lädst
  sie auf einem neuen Mac noch einmal.
- Die Sicherung enthält Namen und Gesichtsmerkmale und ist nicht verschlüsselt. Gib sie nicht weiter.
- Bildwerk sichert nicht regelmäßig von selbst. Denk also selbst daran.
- Fehlen nach dem Zurückspielen noch Fotos, kopiere sie innerhalb von 30 Tagen nach. So lange bleiben ihre Angaben
  mindestens erhalten.
- Sicherungen aus einer neueren Version von Bildwerk werden abgelehnt. Aktualisiere dann zuerst die App.

## 0.2.1 (noch nicht veröffentlicht)

### Behoben

- **Scrollen mit dem Trackpad:** Der Inhalt folgt jetzt genau deinem Finger. Bisher lief er viel zu schnell, je nach
  Größe der Kacheln um ein Vielfaches. Das gilt im Raster, bei Personen und Schlagwörtern, in der Seitenleiste und in
  den Listen der Dialoge.

## 0.2.0 (noch nicht veröffentlicht)

„Fast gleiche Bilder“ vergleicht Videos jetzt über ihre ganze Länge. Bisher zählte nur ein einziges Bild daraus.

### Neu

- **Gekürzte Videos:** Bildwerk erkennt auch Fassungen, bei denen am Anfang oder Ende etwas fehlt. Es schlägt vor, das
  längere Video zu behalten.
- **Mehr Angaben in der Gegenüberstellung:** Bei Videos siehst du die Bildrate, und bei gekürzten Fassungen steht neben
  der Dauer „kürzer“.

### Geändert

- **Weniger falsche Treffer:** Videos, die nur gleich anfangen, werden nicht mehr gemeldet. Fotos und Videos stehen nie
  zusammen in einer Gruppe.
- **Längere erste Suche:** Mit Videos dauert sie jetzt länger, bei 21 Videos, einige davon in 4K, etwa 50 Sekunden.
  Danach sind die Ergebnisse gespeichert, und nur neue oder geänderte Videos werden noch gelesen.

**Gut zu wissen**

- Nicht erkannt werden Ausschnitte, die kürzer sind als die Hälfte des Originals. Auch zwei verschieden gekürzte
  Fassungen können fehlen, wenn das Original nicht in der Bibliothek ist.
- Videos über 10 Minuten vergleicht Bildwerk gröber, dabei kann eine gekürzte Fassung durchrutschen.
- Die Gegenüberstellung zeigt von Videos nur ein Standbild. Spiel sie ab, bevor du eines löschst.

## 0.1.0 (noch nicht veröffentlicht)

Erste Version. Bildwerk zeigt und sortiert deine Fotos und Videos. Die Dateien bleiben in ihren Ordnern, und Bildwerk
lädt keine Bilder hoch.

- **Ordner und Laufwerke:** Du siehst Fotos, RAW-Dateien, Videos, PSD, TIFF und PDF und kannst sie filtern und
  sortieren. Das geht auch auf externen Festplatten und Netzlaufwerken.
- **Einzelansicht:** Du kannst zoomen, ins Vollbild wechseln, eine Diashow starten und Videos abspielen. Beim Vergleich
  von 2 bis 4 Bildern zoomen alle gemeinsam.
- **Sterne, Farben, Schlagwörter und Alben:** Sie stehen im Katalog von Bildwerk, nicht in den Bilddateien. Nimm
  den Katalog deshalb in deine Datensicherung auf.
- **Bibliothek:** Sie fasst mehrere Ordner zusammen und zeigt sie nach Zeitleiste, Orten, Kameras und Objektiven. Du
  nimmst einen Ordner mit „Zur Bibliothek hinzufügen“ auf. Die folgenden vier Punkte brauchen das.
- **Suche nach Bildinhalten:** Du findest Bilder mit Worten wie „Hund am Strand“ oder suchst ähnliche Bilder.
- **Personen:** Bildwerk erkennt Gesichter auf Fotos und fasst ähnliche zusammen. Du kannst sie benennen,
  zusammenlegen oder Fremde ignorieren.
- **Karte:** Fotos mit GPS-Daten erscheinen auf einer Weltkarte. Die Kartenbilder kommen von OpenStreetMap und werden
  erst geladen, wenn du zustimmst.
- **Duplikate:** Bildwerk findet bitgleiche Dateien und fast gleiche Bilder. Bei fast gleichen schlägt es vor, welches
  bleiben soll. Gelöscht wird nichts von selbst, und was du löschst, landet im Papierkorb.
- **Umbenennen:** Du benennst viele Dateien auf einmal um, zum Beispiel nach Datum und Uhrzeit. Prüfe die Vorschau,
  denn rückgängig machen lässt es sich nicht.
- **Exportieren:** Du wandelst viele Bilder auf einmal um, verkleinerst sie oder versiehst sie mit einem
  Wasserzeichen, auf Wunsch ohne GPS-Koordinaten. Die Originale bleiben unverändert.
- **Datum aus Dateinamen schreiben:** Fehlt in JPEG-, MP4- oder MOV-Dateien das Aufnahmedatum, kannst du es aus dem
  Namen eintragen. Nur dieser Befehl ändert den Inhalt deiner Originale, und erst nach einer Vorschau.
- **Darstellung:** Du wählst hell, dunkel oder wie das System.

**Gut zu wissen**

- Die App braucht einen Mac mit Apple-Chip und macOS 26 oder neuer. Die Oberfläche gibt es nur auf Deutsch.
- Für Personen, die Suche nach Bildinhalten und Ortsnamen lädst du einmalig Zusatzdaten über „Datei → KI-Modelle und
  Ortsdaten …“, zusammen etwa 700 MB. Danach arbeiten diese Funktionen ohne Internet.
- Die Modelle für die Gesichtserkennung sind nur für nicht-kommerzielle Nutzung freigegeben.
