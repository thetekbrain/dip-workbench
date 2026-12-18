# DIP Workbench: Benutzerhandbuch

Dieses Handbuch gilt für Version 0.38.1. Bis Version 0.10.0 hieß die App Bildwerk, siehe [Von Bildwerk umsteigen](#von-bildwerk-umsteigen).

DIP Workbench zeigt deine Fotos und Videos, hilft beim Sortieren und Wiederfinden und verarbeitet auf Wunsch viele Dateien auf einmal. Die Dateien bleiben in ihren Ordnern. DIP Workbench kopiert sie nicht in einen eigenen Speicher.

Dieses Handbuch beschreibt die Bedienung auf dem Mac und nennt die deutschen Namen der Menüs und Knöpfe. Ein englisches Handbuch gibt es noch nicht. Wer am Programm selbst arbeiten möchte, liest das [Entwicklerhandbuch](entwicklerhandbuch.md).

## Inhalt

- [Installation und erster Start](#installation-und-erster-start)
- [Das Fenster im Überblick](#das-fenster-im-überblick)
- [Ordner und Laufwerke ansehen](#ordner-und-laufwerke-ansehen)
- [Ordner zur Bibliothek hinzufügen](#ordner-zur-bibliothek-hinzufügen)
- [Die Bibliothek benutzen](#die-bibliothek-benutzen)
- [Suchen, filtern und sortieren](#suchen-filtern-und-sortieren)
- [Bewerten, markieren und Sammlungen anlegen](#bewerten-markieren-und-sammlungen-anlegen)
- [Workflows erstellen](#workflows-erstellen)
- [Schlagwörter vorschlagen lassen](#schlagwörter-vorschlagen-lassen)
- [Personen](#personen)
- [Ein Bild groß ansehen](#ein-bild-groß-ansehen)
- [Bilder vergleichen](#bilder-vergleichen)
- [Duplikate und fast gleiche Bilder](#duplikate-und-fast-gleiche-bilder)
- [Aussortieren](#aussortieren)
- [Karte und Orte](#karte-und-orte)
- [Kameras und Objektive](#kameras-und-objektive)
- [Dateien umbenennen](#dateien-umbenennen)
- [Datum aus dem Dateinamen eintragen](#datum-aus-dem-dateinamen-eintragen)
- [Exportieren](#exportieren)
- [Drucken](#drucken)
- [Kopieren, verschieben und löschen](#kopieren-verschieben-und-löschen)
- [Gelöschte Dateien und Bereinigung](#gelöschte-dateien-und-bereinigung)
- [RAW-Dateien](#raw-dateien)
- [Videos](#videos)
- [Tastenkürzel](#tastenkürzel)
- [Datensicherung](#datensicherung)
- [Datenschutz](#datenschutz)
- [Häufige Fragen](#häufige-fragen)

## Installation und erster Start

### Voraussetzungen

Die fertige App braucht einen Mac mit Apple-Chip und macOS 26 oder neuer.

### Installieren

1. Ziehe `DIP Workbench.app` in den Ordner „Programme“.
2. Öffne die App mit einem Doppelklick.

Die App ist nicht bei Apple beglaubigt. Hast du sie aus dem Internet oder von einem anderen Mac bekommen, kann macOS das erste Öffnen verhindern. Öffne sie nur, wenn du weißt, woher sie stammt.

macOS fragt möglicherweise, ob DIP Workbench auf Ordner wie „Dokumente“ oder auf externe Laufwerke zugreifen darf. Ohne diese Erlaubnis kann DIP Workbench die Bilder dort nicht zeigen.

### Von Bildwerk umsteigen

Hast du die App schon unter ihrem früheren Namen Bildwerk benutzt, übernimmt DIP Workbench beim ersten Start deinen Katalog, die Einstellungen, die KI-Modelle und Ortsdaten und die Miniaturen. Deine Fotos und Videos bleiben, wo sie sind.

1. **Beende Bildwerk.** Es darf beim ersten Start von DIP Workbench nicht laufen.
2. Installiere DIP Workbench und öffne es. Du siehst gleich deine Bibliothek.
3. Fragt macOS erneut nach dem Zugriff auf Ordner oder Laufwerke, erlaube ihn. Für macOS ist DIP Workbench eine neue App.
4. Lege Bildwerk in den Papierkorb und benutze es nicht mehr. Es würde mit einem leeren Katalog starten.

Alte Sicherungen mit der Endung `.bildwerk` kannst du weiter [zurückspielen](#katalog-zurückspielen).

### Was beim ersten Start passiert

DIP Workbench fragt: „Welcher Ordner soll in die Bibliothek?“ Du hast zwei Möglichkeiten:

- **Ordner hinzufügen …**: Wähle den Ordner mit deinen Fotos und Videos. Alle Unterordner gehören dazu. Die Dateien bleiben, wo sie sind. Nach und nach erscheinen sie unter **Alle Medien**.
- **Nur Ordner ansehen**: Du blätterst ohne Bibliothek durch deine Ordner. Beim ersten Mal öffnet DIP Workbench den Ordner „Bilder“. Einen Ordner kannst du auch später [zur Bibliothek hinzufügen](#ordner-zur-bibliothek-hinzufügen).

Später startet DIP Workbench immer mit **Bibliothek** und **Alle Medien**. Solange kein Ordner in der Bibliothek ist, siehst du dort wieder die Begrüßung.

Im Hintergrund legt DIP Workbench einen **Katalog** an. Das ist eine Datenbank für deine Bewertungen, Schlagwörter, Sammlungen und Personen. Du musst dafür nichts einstellen. Wo er liegt, steht unter [Datensicherung](#datensicherung).

### KI-Modelle und Ortsdaten laden

DIP Workbench funktioniert ohne Zusatzdaten. Nur diese sechs Funktionen brauchen einen einmaligen Download:

| Auswahl im Fenster | Wofür | Größe |
|---|---|---|
| Gesichtserkennung | Personen finden | 191 MB |
| Suche nach Bildinhalten | Suchen mit Worten wie „Hund am Strand“, ähnliche Bilder finden | 491 MB |
| Schlagwörter vorschlagen | Passende Schlagwörter für Fotos und Videos vorschlagen | 873 MB |
| Vergrößern mit KI | Fotos beim [Export](#mit-ki-vergrößern) vergrößern | 34 MB |
| Geschlossene Augen erkennen | Fotos, auf denen jemand die Augen zu hat, [aussortieren](#aussortieren). Braucht die Gesichtserkennung | 5 MB |
| Ortsnamen zu GPS-Koordinaten | Länder und Orte in der Bibliothek | 13 MB |

1. Wähle im Menü **Datei → KI-Modelle und Ortsdaten …**.
2. Hake an, was du brauchst. Schon geladene Pakete sind angehakt und ausgegraut und mit „vorhanden“ markiert. Alle anderen sind anfangs leer.
3. Klicke auf **Herunterladen**. Der Knopf lässt sich erst klicken, wenn du mindestens ein noch nicht geladenes Paket angehakt hast. Lass das Fenster offen, bis neben den Einträgen „vorhanden“ steht.
4. Klicke auf **Schließen**.

Schließt du das Fenster vorher, bricht der Download ab. Fertig geladene Dateien bleiben erhalten.

Danach untersucht DIP Workbench die Ordner deiner Bibliothek. Hast du noch keine, lies [Ordner zur Bibliothek hinzufügen](#ordner-zur-bibliothek-hinzufügen).

Die Gesichtserkennung und das Erkennen geschlossener Augen verwenden Modelle von InsightFace. Sie sind nur für nicht-kommerzielle Nutzung freigegeben. Setzt du DIP Workbench beruflich ein, hake **Gesichtserkennung** und **Geschlossene Augen erkennen** nicht an.

## Das Fenster im Überblick

![Ordneransicht mit Laufwerken links, Miniaturen in der Mitte und Info-Bereich rechts](bilder/ordneransicht.png)

- **Links** steht die Navigation. Oben wechselst du zwischen **Ordner**, **Bibliothek** und **Workflows**.
- **In der Mitte** siehst du die Bilder. Darüber liegen Suche, Filter und Sortierung.
- **Rechts** zeigt der Info-Bereich Angaben zum ausgewählten Bild, bei Fotos auch, wie groß du sie drucken kannst (siehe [Reicht die Auflösung?](#reicht-die-auflösung)). Bei PNG-Dateien aus KI-Bildgeneratoren wie Stable Diffusion, ComfyUI oder NovelAI stehen dort auch **KI-Prompt**, **Negativer Prompt** und **KI-Einstellungen**.
- **Unten** stehen die Zahl der Dateien und ein Regler für die Größe der Miniaturen.

Auf dem Mac liegen die Menüs **Datei**, **Bearbeiten** und **Ansicht** in der Menüleiste am oberen Bildschirmrand. Die Bildschirmfotos in diesem Handbuch zeigen sie im Fenster.

Die beiden Seitenbereiche blendest du mit den Knöpfen links neben dem Titel und ganz rechts oben ein oder aus. Dasselbe tun **Ansicht → Navigation anzeigen** und **Ansicht → Infos anzeigen**.

Ziehe die Trennlinie zwischen einem Seitenbereich und der Mitte, um die Breite anzupassen. Beim Beenden speichert DIP Workbench die Breite beider Bereiche, auch wenn du einen davon ausgeblendet hast. Beim nächsten Start stellt die App zuerst die Fenstergröße und dann die Breiten wieder her.

Unter **Ansicht → Darstellung** wählst du **Wie das System**, **Hell** oder **Dunkel**.

### Sprache wählen

DIP Workbench gibt es auf Deutsch und Englisch.

1. Wähle **Ansicht → Sprache** und dann **Wie das System**, **Deutsch** oder **English**.
2. Beende DIP Workbench und öffne es wieder. Erst dann gilt die neue Sprache.

Neu installiert richtet sich DIP Workbench nach dem System. Ist dort weder Deutsch noch Englisch eingestellt, erscheint es auf Englisch. Hast du schon eine Version bis 0.6.0 benutzt, damals noch Bildwerk, bleibt es deutsch, bis du umstellst.

- Auch Datum, Monate, Länder, Kameraangaben und [vorgeschlagene Schlagwörter](#schlagwörter-vorschlagen-lassen) erscheinen in der gewählten Sprache.
- Deine eigenen Schlagwörter, Sammlungen und Namen bleiben, wie sie sind.
- Städte heißen so, wie sie in den Ortsdaten stehen.

### Dateien auswählen

- Klicke auf das Häkchen einer Kachel, um das Foto oder Video zur Auswahl hinzuzufügen oder daraus zu entfernen.
  Die übrige Auswahl bleibt bestehen.
- Ein Klick auf die Kachel neben dem Häkchen wählt die Datei einzeln aus.
- Mit gedrückter Cmd-Taste wählst du weitere Bilder dazu oder wieder ab.
- Mit gedrückter Umschalttaste wählst du alles bis zum angeklickten Bild.
- Ein Rechtsklick auf die Auswahl zeigt, was du damit tun kannst.

Ausgewählte Bilder kannst du mit der Maus in andere Programme ziehen.

### Den Speicherort finden

Rechts unter **Speicherort** steht der Ordner des ausgewählten Bildes. **Im Finder** zeigt die Datei im Finder, **In DIP Workbench** öffnet ihren Ordner in der Ordneransicht.

## Ordner und Laufwerke ansehen

Unter **Ordner** siehst du die Dateien so, wie sie auf der Festplatte liegen.

1. Klicke links oben auf **Ordner**. DIP Workbench zeigt den Ordner, den du zuletzt geöffnet hattest.
2. Klicke unter **Laufwerke** auf ein Laufwerk. Externe Festplatten und Netzlaufwerke erscheinen, solange sie verbunden sind. Beim Startlaufwerk öffnet DIP Workbench deinen Benutzerordner.
3. Klicke im Baum darunter auf einen Ordner.

Mit **Datei → Ordner öffnen …** wählst du einen Ordner über das gewohnte Fenster des Mac aus. Im Finder kannst du Bilder, Videos und Ordner auch mit einem Rechtsklick und **Öffnen mit** in DIP Workbench öffnen.

Das Häkchen **Unterordner einbeziehen** zeigt auch die Bilder aller Unterordner. Wechselst du das Laufwerk, wird es wieder entfernt, damit DIP Workbench nicht die ganze Platte durchsucht.

Versteckte Dateien und Dateien, die DIP Workbench nicht kennt, werden nicht angezeigt.

### Welche Dateien DIP Workbench kennt

- **Bilder:** unter anderem JPEG, PNG, HEIC, AVIF, JPEG XL, WebP, GIF und BMP
- **Dokumente:** PSD, TIFF und PDF
- **RAW:** die Formate vieler Kameras, siehe [RAW-Dateien](#raw-dateien)
- **Videos:** unter anderem MP4 und MOV, siehe [Videos](#videos)

## Ordner zur Bibliothek hinzufügen

In der Ordneransicht siehst du immer einen Ordner. Die **Bibliothek** fasst mehrere Ordner zusammen. Erst dort gibt es Zeitleiste, Personen, Orte, Karte, Duplikate, vorgeschlagene Schlagwörter und die Suche nach Bildinhalten.

Ist die Bibliothek noch leer, klicke links oben auf **Bibliothek** und dann auf **Ordner hinzufügen …**. Weitere Ordner nimmst du so auf:

1. Öffne den Ordner unter **Ordner**.
2. Klicke unten links auf **Zur Bibliothek hinzufügen**. Du findest den Befehl auch mit einem Rechtsklick auf den Ordner.

Alle Unterordner gehören automatisch dazu. Lag ein Unterordner schon in der Bibliothek, geht er im neuen Ordner auf. Nimmst du ein ganzes Laufwerk oder deinen Benutzerordner auf, fragt DIP Workbench vorher nach.

Danach erfasst DIP Workbench die Bilder im Hintergrund. Unten rechts steht zuerst kurz „Prüfe Bibliothek …“. Dabei sieht DIP Workbench nach, welche Dateien neu oder verändert sind oder noch ausgewertet werden müssen. Danach zählt die Anzeige nur diese, zum Beispiel „Einlesen: 312 von 1.250“. Bereits erfasste Dateien werden nicht neu eingelesen. Anschließend legt DIP Workbench noch fehlende Miniaturen an, die Anzeige zeigt dann zum Beispiel „Miniaturen: 4.800 von 12.000“. Beim ersten Abgleich nach dem Update auf 0.28.0 dauert das eine Weile, danach geht es schnell. Ist nichts zu tun, verschwindet die Anzeige. Mit **Anhalten** unterbrichst du. Beim nächsten Start geht es dort weiter, wo noch etwas fehlt.

Unter **Alle Medien** erscheinen neue Bilder schon nach der Prüfung. Hast du dort etwas ausgewählt oder nach unten gescrollt, wartet DIP Workbench damit bis zum Ende, damit sich nichts verschiebt.

### Ordner verwalten oder entfernen

1. Wähle **Datei → Bibliotheksordner …**.
2. Mit **Ordner hinzufügen …** nimmst du einen Ordner auf. Mit **Entfernen** nimmst du den markierten Ordner heraus.
3. Klicke auf **Fertig**.

Entfernst du einen Ordner, bleiben die Dateien und deine Angaben dazu erhalten. Sie erscheinen nur nicht mehr in den meisten Bereichen der Bibliothek.

### Neue Bilder erfassen

DIP Workbench gleicht die Bibliothek bei jedem Start ab. Hast du während der Arbeit Bilder in einen Bibliotheksordner kopiert, wähle **Datei → Bibliothek neu abgleichen**.

Neu gefundene Bilder erscheinen unter **Alle Medien** von allein. Deine Auswahl und die Sortierung bleiben dabei erhalten.

## Die Bibliothek benutzen

DIP Workbench startet mit der Bibliothek. Aus der Ordneransicht kommst du mit einem Klick links oben auf **Bibliothek** zurück. Du siehst dann die Ansicht, die links markiert ist, sonst **Alle Medien**.

![Bibliothek mit Navigation links und den Angaben zu einem ausgewählten Foto rechts](bilder/bibliothek.png)

| Eintrag | Inhalt |
|---|---|
| Alle Medien | Alle Bilder und Videos der Bibliothek als [Zeitleiste](#alle-medien-als-zeitleiste), neueste zuerst |
| Favoriten | Alles mit 4 oder 5 Sternen |
| An diesem Tag | Aufnahmen vom heutigen Datum aus früheren Jahren |
| Karte | Fotos mit GPS-Daten auf der Weltkarte |
| Sammlungen | Deine Sammlungen, auch ineinander verschachtelt |
| Erkunden | Zum Aufklappen: **Personen** mit **Unbekannte**, **Orte**, **Schlagwörter** mit **Vorschläge**, **Kameras** und **Bildprofile** |
| Aufräumen | Zum Aufklappen: **Bitgleiche Dateien**, **Fast gleiche Bilder**, **Unscharf** und **Augen zu** |
| Ordner | Deine Bibliotheksordner nach Laufwerk |
| Zeitleiste | Jahre und Monate zum Aufklappen |

Bis 0.20 standen Personen, Orte, Schlagwörter, Kameras und Bildprofile einzeln in der Liste, ebenso **Duplikate** und **Aussortieren**. Sie liegen jetzt unter **Erkunden** und **Aufräumen**.

Einträge mit einem kleinen Pfeil lassen sich aufklappen. Neben vielen Einträgen steht, wie viele Dateien dazugehören.

### Alle Medien als Zeitleiste

Unter **Alle Medien** stehen die Fotos und Videos nach Monaten gegliedert, über jedem Monat eine Überschrift wie „April 2026“. Rechts ersetzt eine Leiste mit den Jahren den Scrollbalken:

- Fährst du mit der Maus über die Leiste, zeigt sie den Monat an dieser Stelle.
- Ein Klick springt dorthin. Hältst du die Maustaste gedrückt und ziehst, läufst du schnell durch die Jahre.
- Der Strich in der Leiste zeigt, wo du gerade bist. Liegen Jahre zu dicht, steht dort nur ein Punkt.

Die Gliederung gilt, solange nach **Aufnahmedatum** sortiert ist. Der Pfeil daneben dreht die Richtung um, dann stehen die ältesten Monate oben. Wählst du eine andere Sortierung, zeigt **Alle Medien** ein Raster ohne Monate, wie die übrigen Ansichten.

Ein Laufwerk mit dem Zusatz „(nicht verbunden)“ oder ein Ordner mit „(nicht erreichbar)“ ist gerade nicht da. Schließe das Laufwerk an. Deine Angaben bleiben erhalten.

## Suchen, filtern und sortieren

Über den Bildern gibt es zwei Textfelder:

| Feld | Was es durchsucht |
|---|---|
| **Suche** (oben) | Die ganze Bibliothek nach dem, was auf den Bildern zu sehen ist, und nach [Feldern](#mit-feldern-suchen) wie Sterne, Datum oder Kamera |
| **Name, Ort, Schlagwort** (darunter) | Nur die gerade angezeigten Dateien nach Dateiname, Ort und Schlagwörtern |

### Nach Bildinhalten suchen

Diese Suche braucht das Paket „Suche nach Bildinhalten“ und eine erfasste Bibliothek.

1. Tippe oben in das Feld **Suche**, was auf dem Bild zu sehen ist, zum Beispiel „Hund am Strand“.
2. Drücke Enter.

DIP Workbench zeigt bis zu 200 Bilder, die besten Treffer zuerst. Weil es immer die ähnlichsten Bilder zeigt, passen die hinteren Treffer oft nicht mehr.

### Mit Feldern suchen

Im selben Feld **Suche** grenzt du die Bibliothek mit Feldern ein. Ein Feld ist ein Name, ein Doppelpunkt und ein Wert ohne Leerzeichen dazwischen, zum Beispiel `sterne:>3`. Drücke danach Enter. Mehrere Felder gelten zusammen: `sterne:>3 kamera:x-t3 datum:2026` findet nur Fotos und Videos, auf die alles passt. Die neuesten stehen vorn, und du bekommst alle Treffer, nicht nur 200.

Wörter ohne Feld suchen nach Bildinhalten wie oben, aber nur unter den Treffern der Felder. `sterne:5 Hund` findet also Hunde unter deinen Fotos mit 5 Sternen. Nur dafür brauchst du das Paket „Suche nach Bildinhalten“. Felder allein gehen ohne Download.

| Feld | Beispiel | Findet |
|---|---|---|
| `sterne:` | `sterne:>3` | Dateien mit 4 oder 5 Sternen. Auch `3`, `>=3`, `<=2` oder `2..4` |
| `farbe:` | `farbe:rot` | Dateien mit dieser Farbe: rot, gelb, grün, blau oder violett |
| `datum:` | `datum:2026-04` | Aufnahmen aus diesem Monat. Auch ein Jahr (`2026`), ein Tag (`2026-04-12`), `>2025` oder ein Zeitraum (`2026-01..2026-03`) |
| `kamera:` | `kamera:x-t3` | Kameras, deren Name den Text enthält |
| `objektiv:` | `objektiv:35` | Objektive, deren Name den Text enthält |
| `profil:` | `profil:chrome` | Bildprofile von Fujifilm oder Nikon, die den Text enthalten |
| `schlagwort:` | `schlagwort:hund` | Dateien mit genau diesem Schlagwort |
| `person:` | `person:anna` | Dateien mit einer benannten Person, deren Name den Text enthält |
| `ort:` | `ort:hamburg` | Ort, Region oder Land enthält den Text |
| `sammlung:` | `sammlung:thailand` | Dateien in einer Sammlung, deren Name den Text enthält, auch in den Sammlungen darin. `album:` geht weiter |
| `typ:` | `typ:video` | `foto`, `raw`, `video` oder `dokument` (PSD, TIFF und PDF) |
| `name:` | `name:dscf` | Dateinamen, die den Text enthalten |
| `titel:` | `titel:hochzeit` | Dateien, deren [Titel](#bildtexte) den Text enthält. Ebenso `überschrift:`, `beschreibung:`, `ersteller:`, `copyright:` und `anlass:` |
| `text:` | `text:hochzeit` | Dateien, bei denen irgendein Bildtext den Text enthält |
| `ordner:` | `ordner:urlaub` | Dateien in einem Ordner mit genau diesem Namen, auch in seinen Unterordnern. Es zählen nur Ordner innerhalb eines Bibliotheksordners, nicht der Bibliotheksordner selbst und nichts darüber |
| `ohne:` | `ohne:sammlung` | Dateien ohne `sammlung`, `ort`, `schlagwort`, `person`, `sterne`, `farbe` oder einen Bildtext wie `titel` oder `ersteller`. `ohne:text` findet Dateien ganz ohne Bildtexte |
| `ist:` | `ist:unscharf` | `unscharf`, `augen-zu` oder `favorit` (ab 4 Sternen), wie unter [Aussortieren](#aussortieren) und **Favoriten** |

Dazu gilt:

- Groß- und Kleinschreibung spielt keine Rolle, auch nicht bei Umlauten. Bei `schlagwort:` und `ordner:` schreibst du das Wort vollständig, bei den anderen Feldern genügt ein Teil.
- Ein Minus vor dem Feld schließt aus: `-typ:video` zeigt alles außer Videos, `-kamera:iphone` alles, was nicht mit einem iPhone aufgenommen ist, `-ordner:archiv` alles außerhalb von Ordnern namens „Archiv“.
- Anführungszeichen halten Wörter zusammen: `person:"Anna Muster"` oder `ort:„New York“`.
- Feldnamen und Werte gibt es auch auf Englisch, etwa `stars:>3`, `color:red`, `date:2026`, `camera:`, `keyword:`, `place:`, `type:video`, `title:`, `headline:`, `description:`, `creator:`, `event:`, `collection:`, `without:collection` oder `is:blurry`. Beide Sprachen gehen immer, egal welche Sprache die Oberfläche hat.
- Fährst du mit der Maus über das Suchfeld, zeigt ein Tooltip alle Felder mit Beispielen.

Kennt DIP Workbench ein Feld nicht, etwa `iso:800`, oder passt der Wert nicht, etwa `sterne:9`, sucht es nicht und zeigt dir einen Hinweis mit allen Feldern. Nach ISO, Blende, Brennweite, Dauer und Auflösung kannst du noch nicht suchen.

Alle Felder außer `profil:` gelten auch für Videos. Weil DIP Workbench in Videos keine Gesichter sucht, findet `ist:augen-zu` nur Fotos und `person:` ein Video nur, wenn du die Person dort [von Hand eingetragen](#jemanden-von-hand-eintragen) hast.

Um die Suche zu beenden, klicke oben auf **Zurück**, drücke Cmd + [ oder klicke auf das X im Suchfeld. Du siehst dann wieder den Ordner oder die Ansicht von vor der Suche, auch wenn du mehrmals hintereinander gesucht hast. Auch die Sortierung ist wie vorher. Solange die Suche noch läuft, bricht das X sie ab.

### Ähnliche Bilder finden

Wähle ein Bild aus und klicke auf **Ansicht → Ähnliche Bilder finden**. Du bekommst bis zu 60 Bilder aus der Bibliothek. **Zurück** führt auch hier zur vorherigen Ansicht.

### Die angezeigten Bilder filtern

Die Filter wirken auf das, was gerade im Raster steht:

- **Name, Ort, Schlagwort** ist ein Textfeld und filtert schon beim Tippen. Bei mehreren Wörtern müssen alle vorkommen.
- **Bewertung** zeigt Bilder ab einer bestimmten Zahl von Sternen.
- **Farbe** zeigt Bilder mit dieser Farbe.
- **Typ** unterscheidet **Bilder**, **RAW**, **Videos** und **PSD, TIFF, PDF**.
- **Nur ohne Sammlung** zeigt nur Dateien, die in keiner Sammlung liegen. Das Häkchen steht unten in der Seitenleiste, unter **Ordner** und unter **Bibliothek**.

Alle Filter wirken zusammen. In einer Sammlung ist **Nur ohne Sammlung** ausgegraut und gilt dort nicht.

Das Textfeld sucht ab dem Wortanfang. Groß- und Kleinschreibung spielt keine Rolle. In Dateinamen beginnt ein Wort auch nach einem Unterstrich oder Satzzeichen und dort, wo Buchstaben und Ziffern aneinanderstoßen:

| Eingabe | Findet | Findet nicht |
|---|---|---|
| `himmel` | Schlagwort „Blauer Himmel“ | |
| `immel` | | Schlagwort „Blauer Himmel“ |
| `1345` | `20240906_134529.jpg` | |
| `529` | | `20240906_134529.jpg` |
| `123` | `DSCF1234.RAF` | |
| `45` | `IMG0045.jpg`, Nullen am Anfang darfst du weglassen | |

Die Dateiendung zählt nur mit Punkt: „.jpg“ zeigt alle JPG-Dateien, „jpg“ nicht. Auch ein vollständiger Dateiname wie `DSCF1234.RAF` wird gefunden.

Die Filter bleiben eingestellt, wenn du den Ordner oder die Ansicht wechselst. Steht dort „Keine Datei passt zu den Filtern.“, leere das Textfeld, stelle die Auswahlfelder wieder auf den obersten Eintrag und entferne das Häkchen bei **Nur ohne Sammlung**.

### Sortieren

Rechts wählst du zwischen **Reihenfolge**, **Name**, **Aufnahmedatum**, **Änderungsdatum**, **Größe**, **Bewertung** und **Typ**. Der Pfeil daneben kehrt die Richtung um.

**Reihenfolge** ist die Vorgabe der jeweiligen Ansicht, bei der Suche also die besten Treffer zuerst. Suchst du nur mit Feldern, stehen die neuesten vorn.

### Welches Datum zählt

DIP Workbench nimmt das Aufnahmedatum aus der Datei. Fehlt es, nimmt es das Datum aus dem Dateinamen, zum Beispiel bei `IMG-20240820-WA0000.jpg`. Steht auch dort keines, zählt das Änderungsdatum der Datei.

## Bewerten, markieren und Sammlungen anlegen

Wähle ein oder mehrere Bilder aus. Alle Angaben gelten für die ganze Auswahl. Du kannst das auch mit Bildern tun, die nicht in der Bibliothek liegen.

DIP Workbench speichert diese Angaben im Katalog und nicht in den Bilddateien. Über [XMP-Begleitdateien](#xmp-begleitdateien-abgleichen) kannst du Sterne, Farben, Schlagwörter und [Bildtexte](#bildtexte) mit anderen Programmen austauschen.

### Sterne und Farben

- Drücke eine Taste von 1 bis 5 oder klicke rechts auf einen Stern. 0 entfernt die Bewertung.
- Drücke Cmd und eine Taste von 1 bis 5 oder klicke rechts auf einen Farbpunkt. Cmd und 0 entfernt die Farbe.

Die Farben sind **Rot**, **Gelb**, **Grün**, **Blau** und **Violett**. Was sie bedeuten, bestimmst du selbst. Ein zweiter Klick auf den gesetzten Stern oder Farbpunkt nimmt ihn zurück.

### Schlagwörter

1. Tippe rechts unter **Schlagwörter** in das Feld, zum Beispiel „Urlaub, Meer“. Das Komma trennt mehrere Schlagwörter.
2. Drücke Enter.

Das kleine Kreuz entfernt ein Schlagwort von allen ausgewählten Bildern. Enthält die Datei noch nicht übernommene Schlagwörter aus einem anderen Programm, auch in einer XMP-Datei daneben, bietet DIP Workbench einen Knopf wie „3 Schlagwörter aus der Datei übernehmen“ an.

Unter **Bibliothek → Schlagwörter** öffnet ein Klick auf eine Kachel alle zugehörigen Bilder. **Zurück** oben oder Cmd + [ führt wieder zur Übersicht.

DIP Workbench kann dir auch passende Schlagwörter [vorschlagen](#schlagwörter-vorschlagen-lassen).

### Bildtexte

Unter den Schlagwörtern steht rechts der Abschnitt **Bildtexte** mit den Feldern **Titel**, **Überschrift**, **Beschreibung**, **Ersteller**, **Copyright** und **Anlass**. Titel und Überschrift kannst du getrennt vergeben, zum Beispiel „Hafen 03“ als Titel und „Die erste Fähre legt ab“ als Überschrift.

1. Klicke in ein Feld und tippe den Text.
2. Drücke Enter oder klicke woanders hin. Der Text gilt dann für alle ausgewählten Bilder.

Klicke auf **IPTC Core** oder **IPTC Extension**, um weitere Felder aufzuklappen.

- Unter **IPTC Core** findest du etwa Alternativtext, Bildnachweis, Kontaktdaten und Nutzungsbedingungen.
- Unter **IPTC Extension** kannst du zum Beispiel den Aufnahmeort und die abgebildeten Orte getrennt beschreiben. Trägst du bei **IPTC-Bewertung** einen Wert von 0 bis 5 ein, setzt du damit auch die Sterne. Eine 0 entfernt die Sterne.
- Steht im Feld „Mit Semikolon trennen“, kannst du mehrere Werte eingeben, etwa zwei Namen unter **Ersteller**. Prüfe Codes und Formate selbst. DIP Workbench prüft die Angaben nicht auf Einhaltung des IPTC-Standards.
- Für zusammengehörende Angaben öffnest du mit **Hinzufügen …** oder **Bearbeiten** ein eigenes Fenster. Unter **Abgebildete Orte** kannst du etwa Stadt und Land eintragen und mit **Weiterer Eintrag** einen zweiten Ort ergänzen. **Eintrag entfernen** löscht die Angaben zu einem Ort. Bestätige mit **Übernehmen**.

Bei **Ersteller**, **Copyright** und **Anlass** schlägt DIP Workbench beim Tippen vor, was du schon einmal vergeben hast. Leerst du ein Feld, ist der Text gelöscht, auch wenn er in der Datei steht.

Hast du mehrere Bilder ausgewählt, steht im Feld nur ein Text, den alle gemeinsam haben. Sonst steht dort grau „Verschieden“. Tippst du dann etwas, fragt DIP Workbench zuerst, ob es den Text bei allen ersetzen soll, und nennt ein Beispiel für das, was bisher dasteht. Mit **Nein** bleibt alles, wie es war.

Nach dem Update auf 0.22.0 liest DIP Workbench die zusätzlichen Felder beim nächsten Abgleich ein. Eigene Einträge bleiben erhalten.

Texte, die schon in der Datei stehen, liest DIP Workbench beim Abgleich: aus den EXIF-, IPTC- und XMP-Angaben und aus einer XMP-Datei daneben, etwa `foto.xmp` oder `foto.jpg.xmp` von Lightroom. Die XMP-Datei geht vor, denn dort stehen meist die zuletzt bearbeiteten Angaben. Bei mehrsprachigen XMP-Texten übernimmt DIP Workbench die Standardfassung (`x-default`) oder, wenn sie fehlt, die erste Fassung. Nur diese eine Fassung gelangt als `x-default` in exportierte Bilder. Bei Videos liest DIP Workbench Titel, Beschreibung, Ersteller und Copyright aus dem Video und eine XMP-Datei daneben.

Deine Änderungen stehen im Katalog. Die Originale bleiben unverändert. Andere Programme sehen deine Bildtexte in [XMP-Begleitdateien](#xmp-begleitdateien-abgleichen) oder in [exportierten Kopien](#aufnahmeort-und-andere-angaben). Suchen kannst du sie mit [Feldern](#mit-feldern-suchen) wie `ersteller:` oder `text:`. Frühere Suchen mit `fotograf:` und `photographer:` funktionieren weiterhin.

Nach dem Update auf 0.20.0 liest der erste Abgleich die Angaben aller Dateien einmal neu. Bei großen Bibliotheken dauert das eine Weile.

### IPTC-Vorlagen

Wiederkehrende Angaben wie das Copyright für einen Auftrag kannst du für mehrere Fotos und Videos auf einmal eintragen.

1. Wähle die Dateien aus und öffne **Bearbeiten → IPTC-Vorlagen …**. Im Raster findest du den Befehl auch mit einem Rechtsklick auf die Auswahl.
2. Wähle unter **Vorlage** eine gespeicherte Vorlage oder **Neue Vorlage**. Fülle nach Bedarf **Ersteller**, **Copyright**, **Kontaktdaten** und **Nutzungsbedingungen** aus. Was du leer lässt, bleibt in der Auswahl unverändert.
3. Klicke auf **Vorschau**. Die **IPTC-Vorschau** zeigt die Zahl der betroffenen Dateien und wie viele vorhandene Angaben ersetzt werden. Unter jedem Dateipfad siehst du die geänderten Felder mit **Vorher** und **Nachher**.
4. Prüfe besonders die **Kontaktdaten**. Sie gelten zusammen als ein Feld. Steht in der Vorlage nur die E-Mail-Adresse, ersetzt sie den gesamten bisherigen Kontakt einschließlich der Telefonnummer. Mit **Abbrechen** bleibt alles beim Alten.
5. Klicke auf **Vorlage anwenden**. DIP Workbench speichert die Änderungen im Katalog. Hast du **XMP bei Änderungen automatisch schreiben** eingeschaltet, überträgt die App die geänderten Felder auch in die [XMP-Begleitdateien](#xmp-begleitdateien-abgleichen). Die Originale bleiben unverändert.

**Vorlagen verwalten.** Du kannst die Vorlage auch ohne Dateiauswahl speichern. Gib einen **Vorlagennamen** ein und klicke auf **Vorlage speichern**. Bei einem bereits vergebenen Namen fragt DIP Workbench vor dem Ersetzen nach. Zum Entfernen wählst du die Vorlage aus, klickst auf **Löschen** und bestätigst die Rückfrage. Bereits angewendete Bildtexte bleiben erhalten.

Die Vorlagen stehen in den Einstellungen und gehören zur [Katalogsicherung](#datensicherung). Für eine einmalige Änderung kannst du direkt zur **Vorschau** gehen, ohne die Vorlage zu speichern. In einem [Workflow](#bedingungen-und-verschieben) wendest du eine gespeicherte Vorlage mit dem Baustein **IPTC-Vorlage anwenden** an.

### XMP-Begleitdateien abgleichen

Eine XMP-Begleitdatei liegt im selben Ordner wie das Foto oder Video. So können Programme Angaben austauschen, ohne das Original zu verändern. Beim ersten Abgleich nach dem Update auf 0.23.0 und beim Aufnehmen neuer Dateien liest DIP Workbench auch Sterne, Farben und Schlagwörter ein. Vorhandene Sterne und Farben bleiben erhalten. Für spätere Änderungen aus anderen Programmen kannst du die Begleitdatei gezielt einlesen.

Wähle ein oder mehrere Fotos oder Videos aus und öffne **Bearbeiten**.

- **XMP-Begleitdateien schreiben …** überträgt Sterne, Farbe, Schlagwörter und Bildtexte aus dem Katalog. DIP Workbench legt bei Bedarf eine Begleitdatei an. Andere Angaben darin, etwa Entwicklungseinstellungen, bleiben erhalten.
- **XMP-Begleitdateien einlesen …** übernimmt die Angaben aus der Begleitdatei in den Katalog. Schlagwörter kommen zu den vorhandenen hinzu. Felder, die in der Begleitdatei fehlen, bleiben im Katalog erhalten. Bei Farben erkennt DIP Workbench die deutschen und englischen Namen seiner fünf Farben.
- **XMP bei Änderungen automatisch schreiben** ist anfangs aus. Schaltest du es ein, schreibt DIP Workbench bei einer Änderung jeweils das betroffene Feld. Änderst du zum Beispiel den Titel, bleiben die Schlagwörter in der Begleitdatei unverändert. Für bereits vorhandene Angaben nutze **XMP-Begleitdateien schreiben …**.

Bevor abweichende Werte ersetzt werden, fragt DIP Workbench nach. **Ja** übernimmt die Änderungen für diese Datei, **Nein** überspringt sie und **Abbrechen** überspringt auch den Rest der Auswahl. Bereits übernommene Änderungen bleiben bestehen. Die Statusleiste zeigt das Ergebnis. Warte vor dem Beenden, bis der Abgleich fertig ist.

**Welche Datei gehört wozu?** Bei einem einzelnen RAW wie `Hafen.NEF` entsteht `Hafen.xmp`, bei anderen Formaten etwa `Hafen.jpg.xmp` oder `Hafen.mov.xmp`. Eine vorhandene Begleitdatei mit vollständigem Dateinamen hat Vorrang. Liegen `Hafen.NEF` und `Hafen.jpg` im selben Ordner, kann DIP Workbench eine gemeinsame `Hafen.xmp` einlesen. Schreibst du zum ersten Mal eine Änderung für das RAW, übernimmt DIP Workbench den Inhalt der gemeinsamen Datei samt Entwicklungseinstellungen in `Hafen.NEF.xmp`. Nur die geänderten Felder werden angepasst. Bevor DIP Workbench abweichende Werte ersetzt, fragt es nach. Für das JPEG funktioniert das genauso mit `Hafen.jpg.xmp`. Die gemeinsame `Hafen.xmp` bleibt unverändert. Mehr dazu unter [Sprachnotizen und XMP-Dateien](#sprachnotizen-und-xmp-dateien).

Manche Programme lesen XMP-Begleitdateien nur bei RAW-Dateien. Prüfe bei JPEGs und Videos, ob das andere Programm die Angaben übernimmt.

Unlesbare Begleitdateien, symbolische Links und XMP-Dateien über 4 MB meldet DIP Workbench beim manuellen Abgleich als Fehler. Auch wenn beim Schreiben mehrere Begleitdateien gleich gut passen oder ein Feld unbekannte Zusatzangaben enthält, kann DIP Workbench die Änderung ablehnen.

### Sammlungen

1. Wähle Bilder aus und klicke mit der rechten Maustaste darauf.
2. Wähle **Zu Sammlung hinzufügen** und dann eine Sammlung oder **Neue Sammlung …**.

Eine leere Sammlung legst du mit einem Rechtsklick in der Bibliothek und **Neue Sammlung …** an. Ein Bild kann in mehreren Sammlungen liegen. Mit Videos geht alles genauso.

Möchtest du nach und nach alles einsortieren, setze unten in der Seitenleiste das Häkchen **Nur ohne Sammlung**. Du siehst dann nur, was noch in keiner Sammlung liegt. Was du in eine Sammlung aufnimmst, verschwindet gleich aus der Ansicht.

- Bild herausnehmen: Sammlung öffnen, Rechtsklick auf das Bild, **Aus Sammlung entfernen**. Liegen in der Sammlung weitere, verschwindet es auch aus diesen.
- Sammlung umbenennen: Rechtsklick auf die Sammlung, **Umbenennen …**.
- Sammlung exportieren: Rechtsklick auf die Sammlung, **Sammlung exportieren …**, siehe [Ganze Sammlungen exportieren](#ganze-sammlungen-exportieren).
- Sammlung drucken: Rechtsklick auf die Sammlung, **Sammlung drucken …**, siehe [Drucken](#drucken).
- Sammlung löschen: Rechtsklick auf die Sammlung, **Sammlung löschen (Bilder bleiben)**. Das geschieht ohne Rückfrage, außer es liegen weitere Sammlungen darin. Die werden mit gelöscht.

#### Sammlungen ineinander legen

Sammlungen lassen sich verschachteln, so tief du möchtest. Zum Beispiel „Thailand“ und darin „Bangkok“ und „Chiang Mai“.

- Rechtsklick auf eine Sammlung, **Neue Sammlung darin …** legt eine neue hinein.
- Rechtsklick auf eine Sammlung, **Verschieben nach** legt sie in eine andere oder mit **Oberste Ebene** wieder nach ganz oben. Was darin liegt, zieht mit.
- Ein Klick auf „Thailand“ zeigt alle Fotos und Videos aus „Thailand“ und aus allen Sammlungen darin, jede Datei nur einmal. Die Zahl daneben zählt genauso.
- Fotos können auch direkt in „Thailand“ liegen, nicht nur in „Bangkok“.
- Derselbe Name darf in verschiedenen Sammlungen vorkommen, etwa „2024“ in „Thailand“ und in „Vietnam“. In derselben Sammlung gibt es jeden Namen nur einmal.
- In Menüs und beim Export steht der ganze Name, etwa „Thailand › Bangkok“.

Bis 0.20 hießen Sammlungen „Alben“. Vorhandene Alben sind nach dem Update als Sammlungen auf der obersten Ebene da.

## Workflows erstellen

Mit einem Workflow kannst du zum Beispiel auf jedem Shooting die Fotos und Videos mit mindestens vier Sternen zur
Sammlung „Portfolio“ hinzufügen und ihnen das Schlagwort „Ausgewählt“ geben.

1. Wähle im Ordner oder in der Bibliothek die Fotos und Videos aus und öffne links **Workflows**. Die Seite beginnt
   leer, nur mit der Karte **Aktuelle Auswahl**, der Quelle des Ablaufs. Gespeicherte Workflows stehen links.
2. Füge über **Baustein hinzufügen** die Schritte ein, im Beispiel **Bewertung filtern**, **Zu Sammlung hinzufügen**
   und **Schlagwort setzen**. Stell die Mindestzahl der Sterne ein, wähle eine vorhandene Sammlung und trage dein
   Schlagwort ein.
3. Über das Plus zwischen den Karten fügst du an dieser Stelle einen weiteren Baustein ein. Im Menü **⋯** einer Karte
   kannst du sie verschieben oder entfernen. Die Bausteine laufen von oben nach unten. Ein Filter wirkt auf
   die Schritte unter ihm.
4. Rechts zeigt die **Vorschau**, wie viele Dateien nach dem Filter übrig sind und wie viele jede Aktion ändert.
   Bereits enthaltene oder verschlagwortete Dateien sind in den Zahlen separat aufgeführt. Unter den Miniaturen
   zeigt **Alle … anzeigen** bei Bedarf alle Dateien mit geplanten Änderungen.
5. Klicke auf eine Kachel in der Vorschau, um ihr Häkchen zu entfernen oder wieder zu setzen. Abgewählte Dateien
   bleiben in der Vorschau sichtbar. Wenn du **Workflows** erneut öffnest, gelten wieder die Häkchen aus dem
   Raster, aus dem du wechselst.
6. Klicke auf **Workflow ausführen**, um die angezeigten Änderungen für die angehakten Dateien zu übernehmen. Mit
   einem Namen und **Speichern** taucht der Ablauf unter **Gespeicherte Workflows** auf. Um ihn erneut zu verwenden,
   markiere andere Dateien und öffne den gespeicherten Ablauf. **Neuer Workflow** beginnt ebenfalls leer. Was du
   nicht speicherst, ist beim nächsten Öffnen von **Workflows** weg, ohne Rückfrage: Die Seite beginnt dann wieder
   leer.

### Bedingungen und Verschieben

Neben **Bewertung filtern**, **Zu Sammlung hinzufügen** und **Schlagwort setzen** gibt es drei weitere Bausteine:

- **Nach Bedingungen filtern** lässt nur Dateien weiter, auf die deine Bedingungen zutreffen. Eine Bedingung prüft
  **Art** (Foto, RAW, Video), **Sterne**, **Farbe**, **Kamera**, **Objektiv**, **Jahr**, **Schlagwort**,
  **Dateiname** oder einen **Bildtext** wie Titel, Ersteller, Copyright oder Stadt. Bei einem Bildtext wählst du,
  ob er etwas enthält, genau etwas ist oder überhaupt **ausgefüllt** ist. Bei Schlagwort, Kamera, Objektiv und
  Bildtext kannst du einen bisher vergebenen Wert aus der Liste wählen oder selbst etwas eintippen. Mit **NICHT**
  kehrst du eine Bedingung um, etwa „NICHT Bildtext Copyright ausgefüllt“ für alle ohne Copyright. Ab der zweiten
  Bedingung wählst du **UND** oder **ODER**. UND bindet stärker: „Kamera enthält iPhone UND Sterne mindestens 4 ODER
  Art ist Video“ heißt „(iPhone und 4 Sterne) oder Video“.
- **In Ordner verschieben** legt die Dateien wie unter [Dateien organisieren](#dateien-organisieren) in Ordner, die
  sich aus ihren Angaben ergeben. Wähle den **Zielordner** und schreib das Ordnermuster unter **Ordner**, etwa
  `{jahr}/{jahr}-{monat}-{tag}`. Mit **Regel hinzufügen** bekommen bestimmte Dateien einen eigenen Ordner:
  **WENN** Sterne mindestens 4, **DANN** `Beste/{jahr}`. Die erste zutreffende Regel gilt, alle übrigen kommen in den
  Ordner unter **SONST**. Bleibt SONST leer, bleiben sie liegen. Die Bedingungen hinter WENN kennen dieselben Angaben
  wie **Nach Bedingungen filtern**.
- **IPTC-Vorlage anwenden** setzt bei Fotos und Videos Ersteller, Copyright, Kontaktdaten und Nutzungsbedingungen aus
  einer [IPTC-Vorlage](#iptc-vorlagen), die du unter **Bearbeiten → IPTC-Vorlagen …** angelegt hast. Ein anderer
  vorhandener Wert wird dabei ersetzt, Felder mit dem Wert der Vorlage bleiben unberührt. Willst du vorhandene Angaben
  behalten, stell einen Filter davor, etwa „NICHT Bildtext Copyright ausgefüllt“. Der Baustein merkt sich die Werte
  beim Auswählen. Änderst oder löschst du die Vorlage später, bleibt der Workflow, wie er war, und hinter dem Namen
  steht „(wie gespeichert)“, bis du die Vorlage neu auswählst. Die Vorschau nennt, wie viele Dateien sich ändern und
  wie oft jedes Feld. **IPTC-Änderungen anzeigen …** zeigt je Datei den alten und den neuen Wert.

Die Vorschau nennt, wie viele Dateien verschoben werden, wie viele schon richtig liegen und wie viele liegen bleiben,
weil eine Angabe wie das Aufnahmedatum fehlt oder keine Regel passt. **Ziele anzeigen …** zeigt den Zielbaum.
Überschrieben wird nie etwas, ein belegter Name bekommt „(2)“. Sterne, Schlagwörter, Sammlungen, XMP-Dateien und
Sprachnotizen ziehen mit. Ein Workflow kann nur einmal verschieben. Für das Ordnermuster liest DIP Workbench beim
ersten Mal die Aufnahmedaten aus den Dateien, bei vielen Dateien dauert die Vorschau dann einige Sekunden.

Für einen ganzen Ordner oder eine Sammlung geht es schneller: Klicke links in der Bibliothek mit der rechten Maustaste
darauf und wähle **Workflow für diesen Ordner …** oder **Workflow für diese Sammlung …**. Dann sind alle Fotos und
Videos darin ausgewählt, bei einem Ordner samt Unterordnern. Läuft gerade ein Workflow, warte, bis er fertig ist.

Der Katalog speichert den Ablauf und seine Einstellungen. Die Auswahl der Dateien kommt beim Öffnen von **Workflows**
aus der Ansicht, aus der du wechselst. Die Aktionen schreiben in den Katalog. Sammlungen und Schlagwörter lassen die
Begleitdateien auch bei eingeschalteter XMP-Automatik unverändert. Eine IPTC-Vorlage schreibt wie unter
**Bearbeiten → IPTC-Vorlagen …** auch in die XMP-Dateien, wenn die XMP-Automatik eingeschaltet ist. Sonst ändert nur
**In Ordner verschieben** etwas auf der Festplatte: Es verschiebt die Dateien samt Begleitdateien, ihr Inhalt bleibt
gleich. Die Bilddateien selbst bleiben immer unverändert.

## Schlagwörter vorschlagen lassen

DIP Workbench kann erkennen, was auf deinen Fotos und in deinen Videos zu sehen ist, und dafür Schlagwörter vorschlagen, zum Beispiel „Hund“, „Strand“ oder „Geburtstag“. **Es vergibt nie eines von selbst.** Ein Schlagwort entsteht erst, wenn du einen Vorschlag übernimmst.

### Vorschläge einschalten

1. Wähle **Datei → KI-Modelle und Ortsdaten …**.
2. Hake **Schlagwörter vorschlagen** an und klicke auf **Herunterladen**. Das Paket ist 873 MB groß.
3. Klicke auf **Schließen**, sobald „vorhanden“ daneben steht.

Danach wertet DIP Workbench deine Bibliothek im Hintergrund aus. Bei großen Bibliotheken dauert das beim ersten Mal: Gemessen wurden gut 1,5 Minuten für 265 Dateien auf einem Mac mit M5 Pro. Unten rechts siehst du den Fortschritt. Du kannst weiterarbeiten oder mit **Anhalten** unterbrechen. Beim nächsten Start macht DIP Workbench dort weiter. Später wertet es nur noch neue und geänderte Dateien aus.

Bringt ein Update neue Begriffe mit, wie Version 0.5.0, wertet der nächste Abgleich alle Dateien einmal neu aus. Offene Vorschläge werden dabei ersetzt. Was du übernommen oder verworfen hast, bleibt.

Vorschläge gibt es nur für Dateien in der Bibliothek, und zwar für Fotos, RAW-Dateien und Videos. PDF, TIFF und PSD wertet DIP Workbench nicht aus. Bei Videos sieht es sich fünf Bilder an, die über die Länge verteilt sind.

### Vorschläge am einzelnen Bild

Wähle ein Bild aus. Rechts unter **Schlagwörter** stehen die **Vorschläge**, höchstens zehn je Datei.

- Das **Plus** übernimmt einen Vorschlag. Er ist dann ein gewöhnliches Schlagwort. Gespeichert wird er in der eingestellten [Sprache](#sprache-wählen).
- Das **Kreuz** verwirft ihn.

Sind mehrere Bilder ausgewählt, gilt der Klick für alle, bei denen dieser Vorschlag offen ist. Zeige mit der Maus auf das Wort, um zu sehen, wie viele das sind. Bei mehreren Bildern erscheinen nur die 12 häufigsten Vorschläge.

### Menschen und Himmel

Zu Menschen und zum Himmel gibt es je Datei höchstens einen dieser Vorschläge:

| Vorschlag | Bedeutung |
|---|---|
| Person | Ein Mensch ist zu sehen |
| Personen | Mehrere Menschen sind zu sehen, auch von hinten oder weit weg |
| Blauer Himmel | Der Himmel ist fast nur blau |
| Himmel mit Wolken | Der Himmel ist teils blau, teils bewölkt |
| Bewölkter Himmel | Vom Blau ist wenig oder nichts zu sehen |

**Person** und **Personen** sagen nicht, wer zu sehen ist. Namen kommen weiter von der [Personenerkennung](#personen). Hast du das Paket „Gesichtserkennung“ geladen, zählt DIP Workbench auf Fotos auch die gefundenen Gesichter mit. Bei Videos verlässt es sich allein auf das Modell. Eine und mehrere Personen kann es verwechseln.

Bei Sonnenuntergang, Sonnenaufgang und Nacht soll keine der drei Angaben zum Himmel erscheinen. Auch wenn nur wenig Himmel im Bild ist, fehlt sie.

### Viele Bilder auf einmal

1. Klicke auf **Bibliothek → Erkunden → Schlagwörter → Vorschläge**. Jede Kachel steht für einen Begriff, die häufigsten zuerst.
2. Klicke auf eine Kachel. Du siehst alle Bilder und Videos mit diesem Vorschlag. Vorne stehen die, bei denen sich das Modell am sichersten ist. **Zurück** oben oder Cmd + [ führt wieder zu den Vorschlägen.
3. Wähle aus, was nicht passt, und klicke oben zum Beispiel auf **3 verwerfen**.
4. Klicke danach ohne Auswahl auf **Alle übernehmen** und bestätige die Rückfrage.

Beide Knöpfe gelten für die ausgewählten Dateien. Ist nichts ausgewählt, heißen sie **Alle verwerfen** und **Alle übernehmen** und gelten für alle angezeigten. Ist ein Filter eingestellt, bleiben die ausgeblendeten Dateien unberührt.

### Gut zu wissen

- **Das Modell kann sich irren.** Sieh dir die Bilder an, bevor du einen Vorschlag für viele übernimmst.
- Verworfenes kommt für dieselbe Datei nicht wieder, auch nicht, wenn sich die Datei ändert. Dasselbe gilt für Schlagwörter, die du übernommen und später entfernt hast. Möchtest du ein verworfenes doch, tippe es von Hand ein.
- DIP Workbench schlägt nur aus einer festen Liste von rund 350 Begriffen vor. Eigene Schlagwörter lernt es nicht.
- Wechselst du die Sprache, werden übernommene Schlagwörter nicht übersetzt. Auf Deutsch übernommen heißt es weiter „Hund“, neue Vorschläge heißen auf Englisch „Dog“. Das sind zwei verschiedene Schlagwörter.
- Solange ein Vorschlag offen ist, findet ihn das Feld **Name, Ort, Schlagwort** nicht.
- Die Auswertung läuft auf deinem Mac. Deine Fotos und Videos werden nicht hochgeladen.
- Einen Schalter zum Abschalten gibt es zurzeit nicht. Ohne das Paket wertet DIP Workbench nichts aus.

## Personen

Die Personenerkennung braucht das Paket „Gesichtserkennung“ und mindestens einen Bibliotheksordner. Gesichter sucht DIP Workbench in Fotos und RAW-Dateien, nicht in Videos, TIFF, PSD und PDF.

### Wie eine Person entsteht

Findet DIP Workbench **mindestens drei ähnliche Gesichter**, legt es daraus von allein eine Person an. Sie heißt zunächst „Unbenannt“. Alle übrigen Gesichter stehen unter **Erkunden → Personen → Unbekannte**. Auch sie kannst du benennen, selbst wenn es nur ein Bild gibt.

### Personen benennen

1. Klicke in der Bibliothek unter **Erkunden** auf **Personen** oder **Unbekannte**.
2. Klicke auf den **Stift** am Gesicht.
3. Tippe den Namen ein oder wähle einen vorhandenen aus und bestätige.

Hast du ein unbekanntes Gesicht benannt, ordnet DIP Workbench ähnliche freie Gesichter gleich mit zu. Ein Doppelklick auf eine Person zeigt ihre Bilder. Dort kannst du sie mit **Person benennen …** ebenfalls benennen. **Zurück** oben oder Cmd + [ führt wieder zur Übersicht, aus der du gekommen bist, ebenso bei Unbekannten und Ignorierten.

### Dieselbe Person steht zweimal da

Gib beiden denselben Namen. **Derselbe Name legt sie zusammen.** Achte auf die genaue Schreibweise, auch bei Groß- und Kleinbuchstaben.

Du kannst auch mehrere Personen mit gedrückter Cmd-Taste auswählen und nach einem Rechtsklick zum Beispiel **2 Personen zusammenlegen** wählen. Das lässt sich nicht mit einem Klick rückgängig machen.

### Fremde ignorieren

![Unbekannte Gesichter, zwei davon sind zum Ignorieren ausgewählt](bilder/unbekannte.png)

1. Klicke auf **Personen → Unbekannte**.
2. Klicke nacheinander auf die Gesichter, die dich nicht interessieren. Du brauchst keine Zusatztaste. Ein zweiter Klick wählt ein Gesicht wieder ab.
3. Klicke oben auf den Knopf mit der Anzahl, zum Beispiel **2 ignorieren**.

**Alle ignorieren …** blendet nach einer Rückfrage alle übrigen Unbekannten aus. Benenne vorher, wen du kennst. DIP Workbench zeigt höchstens 200 unbekannte Gesichter auf einmal, der Befehl gilt aber für alle.

Ignorierte bleiben auch auf neuen Fotos ausgeblendet, wenn DIP Workbench sie dort wiedererkennt.

### Ignorierte zurückholen

1. Klicke unter **Unbekannte** oben rechts auf **Ignorierte** mit der Anzahl dahinter.
2. Wähle die Gesichter durch Anklicken aus.
3. Klicke auf den Knopf, der nun zum Beispiel **2 zurückholen** heißt.

Sie stehen danach wieder bei den Unbekannten. Kennst du jemanden doch, kannst du ihn auch gleich mit dem Stift benennen. **Zu den Unbekannten** führt zurück.

### Jemanden von Hand eintragen

Manche Gesichter erkennt DIP Workbench nicht, etwa von hinten oder sehr klein.

1. Wähle genau ein Bild aus.
2. Klicke rechts unter **Personen** auf **Person hinzufügen …**. Gibt es auf dem Bild schon Personen oder erkannte Gesichter, heißt der Knopf **Weitere Person hinzufügen …**.
3. Gib den Namen ein.

Für ein erkanntes, noch unbekanntes Gesicht steht dort außerdem der Knopf **Wer ist das?**.

### Eine falsche Zuordnung lösen

- In der Einzelansicht: Klicke auf den Rahmen und wähle zum Beispiel **Das ist nicht Mia**.
- In den Bildern einer Person: Wähle die falschen Bilder aus und wähle nach einem Rechtsklick **Das ist nicht diese Person**.

Das Gesicht steht danach bei den Unbekannten. DIP Workbench ordnet es nicht mehr von allein zu. Du kannst es selbst richtig benennen. Hattest du die Person von Hand eingetragen, entfernt der zweite Weg nur diesen Eintrag.

### Eine Person ausblenden

Klicke unter **Personen** mit der rechten Maustaste auf die Person und wähle **Ausblenden**. **Ausgeblendete wieder zeigen** im selben Menü holt alle ausgeblendeten Personen zurück.

Gibst du einem Gesicht den Namen einer ausgeblendeten Person, gehört es zu ihr, und die Person ist wieder zu sehen.

## Ein Bild groß ansehen

Öffne ein Bild mit einem Doppelklick oder mit der Leertaste. Mit Return oder Enter kannst du es im Raster [umbenennen](#dateien-umbenennen).

Die Knöpfe stehen oben wie in der Übersicht: links **Zurück** (Esc), Vorheriges und Nächstes, daneben der Dateiname, rechts Gesichter, Zoom, Filmstreifen, Diashow und Vollbild. Bei Dateien mit mehreren Seiten und bei RAW-Dateien kommen dort die Seitenpfeile und **RAW entwickeln** dazu. Bei [Videos](#videos) sitzt die Leiste zum Abspielen direkt unter dem Video, oberhalb des Filmstreifens.

Sind im Raster mehrere Dateien zu sehen, zeigt der **Filmstreifen** unten die Fotos und Videos in derselben Reihenfolge. Videos erkennst du wie im Raster am kleinen Wiedergabe-Zeichen oben rechts auf der Miniatur, auch im Filmstreifen unter der Karte. Klicke auf eine Miniatur, um die Aufnahme zu öffnen. Beim Blättern scrollt der Streifen mit und markiert die aktuelle Aufnahme. Mit **Filmstreifen ein- oder ausblenden** oben neben der Diashow schaltest du ihn aus und wieder ein. Im Vollbild bleibt er verborgen.

Ziehe den Griff am oberen Rand des Filmstreifens nach oben, um die Miniaturen zu vergrößern, oder nach unten, um sie zu verkleinern. Mit der Tabulatortaste kannst du den Griff auswählen. Dann vergrößerst du den Streifen mit ↑ oder + und verkleinerst ihn mit ↓ oder −. DIP Workbench merkt sich die Größe. In kleinen Fenstern begrenzt die App die Höhe automatisch. Der Filmstreifen unter der Karte behält seine feste Größe.

![Einzelansicht mit Rahmen um drei Gesichter](bilder/einzelansicht.png)

- Mit den Pfeiltasten blätterst du.
- Mit dem Mausrad, der Zoomgeste oder den Tasten + und − zoomst du. Z oder ein Doppelklick wechselt zwischen eingepasst und 100 %.
- Ein vergrößertes Bild verschiebst du mit gedrückter Maustaste oder auf dem Trackpad mit zwei Fingern. Zweimal mit zwei
  Fingern tippen wechselt wie der Doppelklick zwischen eingepasst und 100 %.
- In PDF- und TIFF-Dateien mit mehreren Seiten blätterst du mit Bild ↑ und Bild ↓ oder mit den Pfeilen neben der Seitenzahl.
- Esc oder Enter führt zurück zur Übersicht.

Bei Zoomstufen unter 100 % berechnet DIP Workbench im Hintergrund eine verkleinerte Fassung des sichtbaren
Fotoausschnitts. Das passiert beim Einpassen, beim manuellen Zoomen und beim Verschieben. Feine Linien flimmern dadurch
weniger. Das gilt auch beim Vergleich und bei der Duplikatprüfung. Bei 100 % siehst du das Foto in seiner
Originalauflösung.

Über 100 % zeigt DIP Workbench die Pixel scharf, ab etwa 800 % mit feinen Linien dazwischen. So erkennst du jedes
einzelne Pixel. Möchtest du lieber weich vergrößert sehen, schalte **Ansicht → Pixel beim Vergrößern scharf zeigen** aus.

Unter **Ansicht → Hintergrund im Betrachter** wählst du **Dunkel**, **Schwarz** oder **Dunkelgrau**. **Schachbrett
unter dem Bild** zeigt durchsichtige Stellen etwa in PNG-Dateien als Karomuster. Die Wahl gilt auch für den Vergleich.

Auf Bildschirmen mit großem Farbraum wie dem eines MacBook zeigt DIP Workbench Fotos in Display P3. Kräftige Farben,
etwa aus dem iPhone, bleiben so erhalten, und sRGB-Bilder wirken nicht zu bunt. Miniaturen, Export und Druck bleiben
bei sRGB.

Beim Blättern bereitet DIP Workbench die gefilterte Ansicht vor, bevor es das eingepasste Foto anzeigt. Die App hält
zuletzt verwendete Ansichten im Speicher und kann sie beim Zurückblättern wiederverwenden.

### Gesichtsrahmen

Jedes erkannte Gesicht bekommt einen Rahmen mit dem Namen oder der Frage „Wer ist das?“. Bei sehr kleinen Gesichtern erscheint der Name erst, wenn die Maus darauf zeigt. Die Taste **G** blendet die Rahmen ein und aus. DIP Workbench merkt sich die Einstellung.

Ein Klick auf den Rahmen öffnet ein Menü:

- Bei unbenannten Gesichtern: **Benennen …** und **Ignorieren**.
- Bei benannten Personen, zum Beispiel: **Fotos von Mia zeigen** und **Das ist nicht Mia**.

Hast du stark hineingezoomt, klicke auf das Namensschild statt in den Rahmen. Ignorierte und ausgeblendete Personen bekommen keinen Rahmen. Während der Diashow und bei einem selbst entwickelten RAW-Bild sind die Rahmen ebenfalls aus.

### Drehen und spiegeln

**Bearbeiten → Nach rechts drehen** (Cmd + R), **Nach links drehen** (Cmd + Wahl + R) und **Spiegeln** wirken auf die
ausgewählten Fotos oder das gerade gezeigte. DIP Workbench merkt sich das nur im Katalog, die Datei bleibt unverändert und
verliert keine Qualität. Raster, Betrachter, Gesichtsrahmen, Export und Druck zeigen das Foto gedreht. Wählst du beim
Export **Original unverändert**, kopiert DIP Workbench die Datei unverändert und damit ungedreht. Videos lassen sich nicht drehen.

### Vollbild und Diashow

- **F** schaltet das Vollbild ein und aus. Im Raster musst du vorher ein Bild auswählen.
- **Ansicht → Diashow** zeigt alle 4 Sekunden das nächste Bild. Hast du im Raster ein Bild ausgewählt, beginnt die Diashow dort. Sie läuft durch alle angezeigten Bilder und beginnt danach von vorn. Derselbe Befehl hält sie an.

## Bilder vergleichen

1. Wähle im Raster 2 bis 4 Bilder aus. Videos lassen sich nicht vergleichen.
2. Drücke **C** oder wähle **Ansicht → Vergleichen (2 bis 4 Bilder)**.

Zoomst oder verschiebst du ein Bild, machen die anderen mit. So siehst du überall dieselbe Stelle. **Zurück** oben links oder Esc führt zurück.

### Mit Schieberegler vergleichen

Für Schärfe oder vorher und nachher legst du zwei Bilder übereinander: Wähle genau 2 Bilder aus und drücke
**Umschalt + C** oder wähle **Ansicht → Mit Schieberegler vergleichen (2 Bilder)**. Links der weißen Linie siehst du das
erste Bild, rechts das zweite. Ziehe die Linie mit der Maus hin und her. **S** oder der Knopf **Schieberegler** oben
rechts wechselt zwischen übereinander und nebeneinander.

## Duplikate und fast gleiche Bilder

DIP Workbench sucht in den Bibliotheksordnern. Es löscht nichts von selbst.

### Bitgleiche Dateien

Das sind echte Kopien: Der Inhalt stimmt vollständig überein, auch wenn der Name anders ist. Die Suche umfasst Bilder und Videos.

1. Klicke auf **Aufräumen → Bitgleiche Dateien**. Beim ersten Mal kann der Vergleich dauern.
2. Klicke auf **Kopien markieren**. DIP Workbench wählt in jeder Gruppe alle Dateien außer der ersten aus.
3. Sieh dir die Auswahl an.
4. Wähle **Bearbeiten → In den Papierkorb**.

Hat eine Kopie eine Bewertung, Farbe, ein Schlagwort, eine Sammlung oder einen selbst eingetragenen [Bildtext](#bildtexte), das der ersten Datei fehlt, wird sie nicht markiert. Unten steht dann, wie viele das sind.

### Fast gleiche Bilder

Hier geht es um das Aussehen, zum Beispiel um ein Foto und seine verkleinerte Fassung aus einem Messenger. Auch Videos werden verglichen, aber nie mit Fotos in eine Gruppe gelegt.

![Zwei fast gleiche Bilder nebeneinander, das bessere ist als Vorschlag markiert](bilder/fast-gleiche-bilder.png)

1. Klicke auf **Aufräumen → Fast gleiche Bilder**.
2. Vergleiche die Bilder. Das linke trägt die Marke **Vorschlag**. Der Grund steht unten. Die besseren Werte sind fett gedruckt.
3. Setze bei allem, was bleiben soll, das Häkchen **Behalten**.
4. Klicke auf den Knopf unten rechts, zum Beispiel **1 Datei in den Papierkorb**. Hier fragt DIP Workbench nicht noch einmal nach.

Bewertung, Farbe, Schlagwörter, Sammlungen, Bildtexte und ein [von Hand gesetzter Ort](#fotos-ohne-gps-verorten) der gelöschten Dateien gehen auf die erste behaltene Datei über, ohne dort etwas zu ersetzen.

- **Alle behalten** löscht nichts. DIP Workbench schlägt diese Gruppe nicht mehr vor.
- Behältst du mehrere Dateien einer Gruppe, schlägt DIP Workbench auch diese nicht mehr gemeinsam vor.
- Mit den Pfeilen oben oder den Tasten ← und → wechselst du die Gruppe.
- **Alle als Raster** zeigt alle Gruppen auf einmal. **Gegenüberstellen** führt zurück.

Möchtest du behaltene Gruppen noch einmal prüfen, klicke mit der rechten Maustaste auf **Fast gleiche Bilder** und wähle **Behaltene Gruppen wieder vorschlagen**.

Liegt neben einer RAW-Datei dieselbe Aufnahme als JPG mit gleichem Namen, gilt das nicht als Duplikat.

#### Fast gleiche Videos

Videos vergleicht DIP Workbench über ihre ganze Länge. Es findet kleiner gerechnete und umgewandelte Fassungen und solche, bei denen am Anfang oder Ende etwas fehlt. Videos, die nur gleich anfangen, meldet es nicht.

Sind die Videos verschieden lang, schlägt DIP Workbench das längere vor. Bei den anderen steht neben der Dauer „kürzer“. Auch die Bildrate wird angezeigt.

Die erste Suche dauert mit Videos länger, bei 21 Videos, einige davon in 4K, etwa 50 Sekunden. Unten siehst du den Fortschritt. Danach sind die Ergebnisse gespeichert, und DIP Workbench liest nur noch neue oder geänderte Videos.

Die Gegenüberstellung zeigt von jedem Video nur ein Standbild und spielt es nicht ab. Sieh dir die Videos deshalb in der Einzelansicht an, bevor du eines löschst.

Nicht alles wird gefunden:

- Ausschnitte, die kürzer sind als die Hälfte des Originals, erkennt DIP Workbench nicht.
- Videos über 10 Minuten vergleicht es gröber. Eine gekürzte Fassung kann dabei durchrutschen.
- Zwei verschieden gekürzte Fassungen können fehlen, wenn das Original nicht in der Bibliothek ist.

## Aussortieren

Beim Abgleich prüft DIP Workbench, ob ein Foto vermutlich unscharf ist und ob jemand darauf die Augen geschlossen hat. Findet es etwas, stehen in der Seitenleiste unter **Aufräumen** zusätzlich:

- **Unscharf**: vermutlich unscharfe und verwackelte Fotos und Videos
- **Augen zu**: Fotos, auf denen jemand beide Augen geschlossen hat

Daneben steht jeweils die Anzahl. Wählst du ein solches Foto aus, steht im Info-Bereich unter **Hinweis** zum Beispiel „vermutlich unscharf“ oder „Augen geschlossen: Anna“. Bei Gesichtern ohne Namen steht dort „Unbenannt“.

DIP Workbench löscht und versteckt nichts von selbst. Sieh dir die Fotos an und lösche, was du nicht brauchst, zum Beispiel mit **Bearbeiten → In den Papierkorb**. Beides sind Hinweise zum Durchsehen, kein sicheres Urteil.

### Unscharfe Fotos

Dafür brauchst du keinen Download. Es zählt die schärfste Stelle im Bild, bei Personen das schärfste Gesicht. Ein Porträt mit weichem Hintergrund gilt deshalb nicht als unscharf. Kleine Gesichter, etwa Leute im unscharfen Hintergrund, zählen nicht mit. Auch Verwackeln in nur eine Richtung erkennt DIP Workbench, Bildrauschen und wenig Kontrast stören nicht.

- Himmel, Nebel und glatte Flächen ohne Struktur bewertet DIP Workbench nicht.
- Von einem Video prüft es einige Einzelbilder. Gemeldet wird es nur, wenn alle unscharf sind.
- Geprüft werden Fotos, RAW-Dateien und Videos, nicht TIFF, PSD und PDF.
- Liegt die Schärfe daneben, etwa auf dem Hintergrund statt auf dem Motiv, erkennt DIP Workbench das meist nicht. Nur ein großes Gesicht macht ein Foto trotz scharfem Hintergrund zu „vermutlich unscharf“.
- Nach dem Update auf 0.21.0 misst der erste Abgleich alle Fotos mit Gesichtern einmal neu. Seitdem zählen kleine Gesichter nicht mehr mit.

### Geschlossene Augen

Dafür brauchst du die Pakete **Gesichtserkennung** und **Geschlossene Augen erkennen**, siehe [KI-Modelle und Ortsdaten laden](#ki-modelle-und-ortsdaten-laden). DIP Workbench misst die Augen an den Gesichtern, die die Gesichtserkennung gefunden hat. Deshalb gilt das nur für Fotos, nicht für Videos.

- Zwinkern zählt nicht. Erst wenn beide Augen zu sind, meldet DIP Workbench das Foto.
- Kleine Gesichter und stark zur Seite gedrehte bewertet es nicht, ebenso Gesichter, die du [von Hand eingetragen](#jemanden-von-hand-eintragen) hast.
- Gesichter, die weniger als 1 % der Bildfläche einnehmen, zählen nicht. Das sind meist Fremde im Hintergrund, die gerade nach unten schauen. Wie bei der Schärfe zählt, wer im Vordergrund steht. Seit 0.30.1 gilt das ohne neues Messen, die Liste ändert sich gleich nach dem Update.
- Ignorierte Fremde und Gesichter, bei denen du „Das ist nicht …“ gewählt hast, zählen nicht.
- Die Erkennung ist erst an wenigen Gesichtern geprüft. Bei stark zusammengekniffenen Augen kann sie sich irren.

### Nach dem Update auf 0.16.0

Der erste Abgleich misst alle Fotos und Videos einmal nach. Bei großen Bibliotheken dauert das eine Weile. Danach misst DIP Workbench nur noch neue Dateien. Lädst du das Paket für die Augen später, holt der nächste Abgleich nur das nach.

## Karte und Orte

### Karte

Die Karte zeigt alle Fotos der Bibliothek, in denen GPS-Daten stehen oder deren Ort du [von Hand gesetzt](#fotos-ohne-gps-verorten) hast.

1. Klicke auf **Bibliothek → Karte** oder auf den Kartenknopf oben rechts.
2. Beim ersten Mal erklärt DIP Workbench, dass es Kartenbilder von openstreetmap.org lädt. Klicke auf **Kartenbilder laden**, wenn du einverstanden bist. Ohne Zustimmung siehst du deine Fotos auf leerem Hintergrund.

Nahe Fotos stehen als Gruppe mit einer Zahl zusammen. Ein Klick zieht die Gruppe auseinander. Liegen alle Fotos am selben Ort, öffnet der Klick sie als Raster. Mit **Zurück zur Karte** kommst du wieder zum selben Ausschnitt.

- Zoomen: Mausrad, Zoomgeste oder die Knöpfe rechts.
- Einen einzelnen Bibliotheksordner zeigen: Auswahlfeld oben, sonst steht dort **Alle Ordner**. Oder klicke in der Bibliothek mit der rechten Maustaste auf einen Ordner und wähle **Auf der Karte zeigen**.
- Alle Fotos im sichtbaren Ausschnitt öffnen: Knopf oben rechts, zum Beispiel **12 Fotos anzeigen**.
- Karte schließen: Esc.

Im Info-Bereich zeigt eine kleine Karte, wo das ausgewählte Bild entstand. Ein Klick darauf öffnet die große Karte.

### Fotos ohne GPS verorten

Fotos und Videos ohne GPS-Daten, etwa von einer Kamera ohne GPS, kannst du von Hand auf die Karte setzen. Welche das sind, siehst du links unter **Erkunden → Orte → Ohne Ort**, daneben steht ihre Anzahl. Ein Rechtsklick auf **Ohne Ort** bietet **Auf der Karte verorten …** an.

1. Öffne die Karte und klicke oben auf **Verorten**. Unter der Karte erscheint ein Filmstreifen mit allen Fotos und Videos ohne Ort, nach Aufnahmezeit sortiert. Das Auswahlfeld oben beschränkt ihn auf einen Bibliotheksordner.
2. Wähle im Streifen ein Foto aus, mit gedrückter Cmd- oder Umschalttaste auch mehrere.
3. Klicke auf die Stelle in der Karte, an der sie entstanden sind. Oder ziehe sie aus dem Streifen auf die Karte.

Die Fotos verschwinden aus dem Streifen und stehen auf der Karte. Kurz darauf erscheinen sie auch unter **Orte**. **Cmd + Z** nimmt das zuletzt Gesetzte zurück, Esc beendet das Verorten.

- **Ort suchen:** Tippe ins Feld **Ort suchen …** einen Ortsnamen und drücke Enter, zum Beispiel „München“ oder „Chiang Mai“. Wähle einen Treffer, dann fliegt die Karte dorthin. Dafür brauchst du das Paket „Ortsnamen zu GPS-Koordinaten“.
- **Aus der Übersicht:** Rechtsklick auf Fotos → **Auf der Karte verorten …** öffnet die Karte im Modus Verorten, die Fotos sind im Streifen schon ausgewählt.
- **Ändern:** Rechtsklick auf von Hand verortete Fotos → **Auf der Karte verorten …**. Sie stehen dann vorn im Streifen und lassen sich neu setzen.
- **Entfernen:** Rechtsklick → **Gesetzten Ort entfernen**.
- Der Info-Bereich rechts zeigt die im Streifen ausgewählten Fotos mit allen Angaben. Sterne, Schlagwörter und Bildtexte kannst du dort auch beim Verorten ändern.
- Im Info-Bereich steht bei solchen Fotos unter den Koordinaten „von Hand gesetzt“.

Gut zu wissen:

- Der Ort steht nur im Katalog von DIP Workbench. Deine Fotos bleiben unverändert.
- GPS-Daten aus der Kamera überschreibt DIP Workbench nie. Fotos, die schon einen Ort aus der Kamera haben, bleiben so, auch wenn du sie auf die Karte ziehst.
- Beim [Export](#exportieren) geht der gesetzte Ort mit, wenn **GPS-Koordinaten** angehakt ist, auch beim Export nach Apple Fotos. Videos und **Original unverändert** werden nur kopiert, dort fehlt er.
- In einer [Sicherung des Katalogs](#katalog-sichern) sind die gesetzten Orte enthalten.

### Orte

Unter **Erkunden → Orte** stehen Länder und darunter Städte und Dörfer. Dafür brauchst du das Paket „Ortsnamen zu GPS-Koordinaten“. DIP Workbench nimmt den nächstgelegenen Ort im Umkreis von 50 km. Weit draußen auf See bleibt der Ort leer.

## Kameras und Objektive

Unter **Erkunden → Kameras** findest du jede Kamera, mit der Bilder in der Bibliothek entstanden sind. Klappe sie auf, um die Objektive zu sehen. Ein Klick zeigt die Bilder.

Bilder ohne diese Angabe stehen unter **Ohne Kameraangabe** und **Ohne Objektivangabe**. Das betrifft oft Bildschirmfotos und Bilder aus Messengern.

### Bildprofile

Bei Fotos von Fujifilm liest DIP Workbench die Filmsimulation, zum Beispiel „Classic Chrome“ oder „Acros + R Filter“, bei Nikon den Namen der Picture Control. Er steht im Info-Bereich unter **Bildprofil**. In der Bibliothek findest du die Fotos unter **Erkunden → Bildprofile**, direkt nach **Kameras**. Die Gruppe erscheint nur, wenn mindestens ein Foto ein Bildprofil hat.

Gut zu wissen:

- In der Datei steht nur der Name des Profils, nicht sein Aussehen. Wie das Foto mit dem Profil aussieht, zeigt das Bild der Kamera in der Einzelansicht. Mit **R** entwickelt DIP Workbench die Rohdaten neutral, ohne das Profil, siehe [RAW-Dateien](#raw-dateien).
- Bei Videos liest DIP Workbench keine Bildprofile.
- Nach dem Update auf 0.12.0 liest DIP Workbench die Kameradaten von Fujifilm- und Nikon-Fotos einmal neu ein. Das geschieht beim nächsten Abgleich im Hintergrund.

## Dateien umbenennen

### Eine Datei im Raster

1. Wähle ein Foto oder Video aus. Drücke **Return**, **Enter** oder **F2**, klicke nach einer kurzen Pause auf den Namen oder wähle **Bearbeiten → Umbenennen …**.
2. Tippe den neuen Namen direkt unter der Miniatur ein. Lass die Dateiendung weg. Gibst du für `DSC_1234.JPG` den Namen `Hafen` ein, heißt die Datei danach `Hafen.JPG`.
3. Drücke **Enter** oder klicke woanders hin, um den Namen zu übernehmen. **Esc** verwirft die Eingabe.

Der Name darf weder einen Schrägstrich noch einen Doppelpunkt enthalten und nicht mit einem Punkt beginnen. Ist der neue Name schon vergeben, bleibt die Datei unverändert.

### Mehrere Dateien auf einmal

![Fenster zum Umbenennen mit Vorlage, Bausteinen und Vorschau](bilder/umbenennen.png)

1. Wähle mehrere Dateien im Raster aus und drücke **Return**, **Enter** oder **F2** oder wähle **Bearbeiten → Umbenennen …**.
2. Wähle eine **Vorlage**, zum Beispiel **Datum und Uhrzeit**, oder stelle den Namen selbst zusammen. Ein Klick auf einen Baustein fügt ihn im Feld **Neuer Name** ein. Eigenen Text kannst du dazuschreiben.
3. Prüfe die Vorschau.
4. Klicke auf **Umbenennen**.

Umbenennen lässt sich nicht rückgängig machen. Deine Angaben wie Sterne und Sammlungen wandern mit. Sprachnotizen und XMP-Dateien mit demselben Namen bekommen den neuen Namen auch, siehe [Sprachnotizen und XMP-Dateien](#sprachnotizen-und-xmp-dateien).

### Beispiele

| Muster | Ergebnis |
|---|---|
| `{datum}_{zeit}` | `2024-07-12_10-20-05.jpg` |
| `{datum:kurz}_{zeit:kurz}` | `20240712_102005.jpg` |
| `Ostsee_{n:3}` | `Ostsee_001.jpg` |
| `{datum}_{tagnr:3}` | `2024-07-12_001.jpg` |

### Gut zu wissen

- Ist die Uhrzeit unbekannt, steht statt ihr eine Nummer, die jeden Tag bei 001 beginnt.
- Wäre beim Umbenennen mehrerer Dateien ein Name doppelt, hängt DIP Workbench „-2“, „-3“ und so weiter an.
- Wähle RAW-Datei und JPG einer Aufnahme zusammen aus. Dann bekommen beide denselben neuen Namen.
- Bei mehreren Dateien bestimmst du unter **Nummerieren nach** die Reihenfolge und die erste Nummer.
- **Speichern …** sichert dein Muster als eigene Vorlage. **Löschen** entfernt eine eigene Vorlage.
- Platzhalter gelten auf Deutsch und Englisch, zum Beispiel `{datum}` und `{date}`. Eigene Vorlagen funktionieren deshalb auch, wenn du die [Sprache](#sprache-wählen) wechselst.

## Datum aus dem Dateinamen eintragen

Bilder aus Messengern enthalten oft kein Aufnahmedatum, tragen es aber im Namen. DIP Workbench berücksichtigt das in der Bibliothek auch so. Möchtest du, dass andere Programme das Datum ebenfalls sehen, schreibe es in die Dateien:

1. Wähle die Dateien aus. Ohne Auswahl gilt der Befehl für alle angezeigten Dateien.
2. Wähle **Bearbeiten → Datum aus Dateinamen schreiben …**.
3. Prüfe die Liste.
4. Klicke auf den Knopf, zum Beispiel **In 5 Dateien schreiben**.

Das funktioniert bei JPEG-, MP4-, M4V- und MOV-Dateien. **Dieser Befehl ist der einzige, der den Inhalt deiner Originaldateien ändert.** Bild und Ton bleiben gleich. Ein vorhandenes Aufnahmedatum ersetzt er nie.

Steht keine Uhrzeit im Namen, trägt DIP Workbench **12:00 Uhr als Platzhalter** ein. Im Info-Bereich steht dann „12 Uhr ist ein Platzhalter“.

Das Datum muss im Namen in der Reihenfolge Jahr, Monat, Tag stehen. Erkannt werden zum Beispiel `IMG-20240820-WA0000`, `20240920_142550` und `2024-08-20 Garten`. Nicht erkannt werden `Foto 20.08.2024` und Daten vor 1990.

## Exportieren

Beim Export entstehen neue Dateien. Die Originale bleiben unverändert und vorhandene Dateien werden nicht überschrieben. Gibt es einen Namen schon, hängt DIP Workbench „(2)“ an.

1. Wähle Bilder oder Videos aus und drücke **Cmd + E** oder wähle **Bearbeiten → Exportieren …**. Für ganze Sammlungen siehe [Ganze Sammlungen exportieren](#ganze-sammlungen-exportieren).
2. Wähle den **Zielordner**. Beim ersten Mal schlägt DIP Workbench einen Ordner „Export“ neben deinen Bildern vor. Statt in einen Ordner kannst du auch direkt ins Internet hochladen, siehe [Hochladen mit rclone](#hochladen-mit-rclone), oder die Dateien an [Apple Fotos](#nach-apple-fotos-exportieren) geben.
3. Stelle ein, was du brauchst:
   - **Vorlage**: fertige Einstellungen für Instagram und Facebook, siehe [Vorlagen für Instagram und Facebook](#vorlagen-für-instagram-und-facebook). Sonst bleibt es bei **Eigene Einstellungen**.
   - **Format**: JPEG, PNG, WebP, AVIF, HEIC, TIFF oder PDF. **Original unverändert** kopiert die Dateien, wie sie sind. Dann gelten nur noch Zielordner und Dateiname.
   - **Vergrößern mit KI**: Rechts neben dem Format wählst du **Nicht vergrößern**, **KI: 2× größer** oder **KI: 4× größer**, siehe [Mit KI vergrößern](#mit-ki-vergrößern).
   - **Qualität**: von 1 bis 100, nicht bei PNG und TIFF.
   - **Nachschärfen**: Rechts neben der Qualität wählst du **Nicht nachschärfen**, **Schwach nachschärfen**, **Normal nachschärfen** oder **Stark nachschärfen**. DIP Workbench schärft nach dem Verkleinern, denn kleinere Bilder wirken am Bildschirm sonst weich. Das gilt für alle Formate außer **Original unverändert**. Transparente Bereiche bleiben, wie sie sind. Deine Wahl merkt sich DIP Workbench wie die Qualität.
   - **Größe**: **Originalgröße** oder kleiner, nach **Lange Kante**, **Breite × Höhe**, **Prozent** oder **Megapixel**. Das Seitenverhältnis bleibt. Kleine Bilder werden nicht vergrößert, außer du wählst [Vergrößern mit KI](#mit-ki-vergrößern).
   - **Dateigröße**: Mit dem Häkchen **Höchstens** legst du fest, wie viele MB eine Datei haben darf. DIP Workbench senkt dafür die Qualität. Reicht das nicht, wird das Bild kleiner. Bei PNG und TIFF geht das nicht.
   - **Dateiname**: dieselben Platzhalter wie beim [Umbenennen](#dateien-umbenennen). Unter dem Feld stehen die wichtigsten. Alle siehst du, wenn du mit der Maus auf das Feld zeigst.
   - **Übernehmen**: **EXIF-Angaben** samt Bildtexten und Schlagwörtern und **GPS-Koordinaten**, siehe [Aufnahmeort und andere Angaben](#aufnahmeort-und-andere-angaben).
   - **Wasserzeichen**: Text, Position, Deckkraft und Schriftgröße.
4. Klicke auf **Exportieren**.

Von PDF- und TIFF-Dateien exportiert DIP Workbench die erste Seite. Mit **Alle Seiten von PDF und TIFF (sonst nur die erste)** bekommst du jede Seite als eigene Datei. Das Häkchen erscheint nur, wenn solche Dateien dabei sind.

Videos wandelt DIP Workbench nicht um. Es kopiert sie unverändert, egal welches Format du wählst.

[XMP-Begleitdateien](#xmp-begleitdateien-abgleichen) selbst werden nicht mitexportiert. Welche Bildtexte und Schlagwörter in die Kopien gelangen, bestimmst du unter [Übernehmen](#aufnahmeort-und-andere-angaben).

### Vorlagen für Instagram und Facebook

Eine Vorlage stellt alles passend ein: JPEG mit Qualität 85, **Normal nachschärfen**, Größe und Zuschnitt, ohne EXIF-Angaben und Aufnahmeort. Zu Instagram und Facebook lädt DIP Workbench nichts hoch. Die exportierten Dateien stellst du selbst dort ein.

| Vorlage | Größe in Pixeln, höchstens |
|---|---|
| **Instagram: möglichst ganzes Foto** | 1080 × 1440, zugeschnitten nur, wenn das Foto höher als 3:4 oder breiter als 1,91:1 ist |
| **Instagram: Hochformat 3:4** | 1080 × 1440 |
| **Instagram: Hochformat 4:5** | 1080 × 1350 |
| **Instagram: Quadrat** | 1080 × 1080 |
| **Instagram: Story 9:16** | 1080 × 1920 |
| **Facebook: ganzes Foto** | 2048 × 2048, ohne Zuschnitt |
| **Facebook: Hochformat 4:5** | 1080 × 1350 |
| **Facebook: Quadrat** | 1080 × 1080 |
| **Facebook: Story 9:16** | 1080 × 1920 |
| **Facebook: Titelbild einer Seite** | 851 × 315, Datei höchstens 0,1 MB |

1. Wähle im Exportfenster oben die **Vorlage**.
2. Bei einem einzelnen Foto liegt der Ausschnitt in der Vorschau, sobald sie geladen ist. Verschiebe ihn mit der Maus oder nach einem Klick darauf mit den Pfeiltasten. Passt das Foto schon, wird nichts abgeschnitten.
3. Ändere bei Bedarf weitere Einstellungen und klicke auf **Exportieren**.

Gut zu wissen:

- Bei mehreren Fotos und ganzen Sammlungen schneidet DIP Workbench aus der Mitte zu, wenn das Seitenverhältnis nicht passt. Möchtest du den Ausschnitt selbst bestimmen, exportiere die Fotos einzeln.
- Kleinere Fotos werden nicht vergrößert. Möchtest du sie größer haben, wähle zusätzlich [Vergrößern mit KI](#mit-ki-vergrößern). Die Vorlage stellt das nicht von selbst ein.
- **Videos werden auch mit einer Vorlage unverändert kopiert, samt Aufnahmeort.** Sind nur Videos ausgewählt, gibt es keine Vorlagen.
- Mit **Eigene Einstellungen** gelten wieder Format, Qualität und Nachschärfen deines letzten Exports ohne Vorlage, dazu Originalgröße ohne Zuschnitt. **EXIF-Angaben** und **GPS-Koordinaten** sind dann wieder angehakt.
- Die Maße sind vom Stand 15.12.2026, die Anbieter können sie ändern. Die Werte für Instagram und das Titelbild stammen von den Hilfeseiten der Anbieter. Für Facebook-Beiträge gibt es keine amtliche Angabe, dort sind es übliche Empfehlungen.

### Ein einzelnes Bild zuschneiden

Hast du genau ein Bild ausgewählt, zeigt das Fenster links eine Vorschau. Darunter steht, wie groß die Datei ungefähr wird und wie viele Pixel sie hat. Exportierst du alle Seiten einer PDF- oder TIFF-Datei, fehlt diese Angabe.

1. Wähle unter der Vorschau statt **Ohne Zuschnitt** ein Verhältnis: **Frei**, **Wie das Original**, **1:1**, **3:2**, **4:3** oder **16:9**.
2. Ziehe den Rahmen an den Ecken auf die gewünschte Größe, bei **Frei** auch an den Seiten.
3. Verschiebe den Ausschnitt mit der Maus. Nach einem Klick darauf geht das auch mit den Pfeiltasten.

**Hoch/Quer** wechselt zwischen Hochformat und Querformat. Mit einer [Vorlage](#vorlagen-für-instagram-und-facebook) steht hier **Wie die Vorlage**, wenn das Foto zugeschnitten werden muss. Der Zuschnitt gilt nur für die exportierte Datei. Bei **Original unverändert** ist er nicht möglich.

### Mit KI vergrößern

Kleine Ausschnitte und alte Handyfotos lassen sich mit KI vergrößern, zum Beispiel damit sie mit einer [Vorlage](#vorlagen-für-instagram-und-facebook) die vollen 1080 Pixel Breite erreichen. Dafür brauchst du einmalig das Paket „Vergrößern mit KI“, siehe [KI-Modelle und Ortsdaten laden](#ki-modelle-und-ortsdaten-laden). Fehlt es, ist die Auswahl ausgegraut. Zeigst du mit der Maus darauf, steht dort, wo du es lädst.

1. Wähle im Exportfenster rechts neben **Format** die Einstellung **KI: 2× größer** oder **KI: 4× größer**.
2. Stelle unter **Größe** ein, wie groß das Bild am Ende sein soll. Bei **Originalgröße** bleibt es bei der doppelten oder vierfachen Größe.
3. Klicke auf **Exportieren**.

DIP Workbench geht in dieser Reihenfolge vor: zuschneiden, mit KI vergrößern, auf die eingestellte **Größe** bringen, nachschärfen. Das Modell heißt Real-ESRGAN und rechnet auf deinem Mac.

Gut zu wissen:

- **Die KI ergänzt Details, die nicht im Foto waren.** Gesichter und Schrift können danach seltsam aussehen. Sieh dir das Ergebnis an, bevor du es weitergibst.
- Das braucht Zeit. Auf einem Mac mit Apple-Chip dauert ein Foto mit 0,75 Megapixeln bei **KI: 2× größer** etwa 9 Sekunden, eines mit 3 Megapixeln etwa eine halbe Minute. Größere Fotos und **KI: 4× größer** dauern entsprechend länger.
- Die ungefähre Dateigröße unter der Vorschau rechnet ohne KI, damit sie sofort erscheint. Mit KI vergrößert wird erst beim Export.
- Das Ergebnis hat höchstens 50 Megapixel. Größere Fotos vergrößert DIP Workbench nur so weit, wie es passt, oder gar nicht.
- Deine Wahl merkt sich DIP Workbench wie Qualität und Nachschärfen, wenn du ohne Vorlage exportierst. Bei **Original unverändert** und ohne das Paket ist die Auswahl ausgegraut.
- Videos vergrößert DIP Workbench nicht, sie werden weiter unverändert kopiert.

### Ganze Sammlungen exportieren

1. Klicke in der Bibliothek mit der rechten Maustaste auf eine Sammlung und wähle **Sammlung exportieren …**. Oder wähle **Bearbeiten → Sammlungen exportieren …**. In einer geöffneten Sammlung genügt **Cmd + E**, wenn nichts ausgewählt ist.
2. Setze links das Häkchen bei allen Sammlungen, die du exportieren möchtest.
3. Stelle Zielordner, Format und alles Weitere ein wie oben und klicke auf **Exportieren**. Hast du noch nie exportiert, schlägt DIP Workbench hier den Ordner „Export“ in deinem Bilder-Ordner vor.

Jede Sammlung bekommt im Zielordner einen eigenen Unterordner mit ihrem ganzen Namen, etwa „Thailand › Bangkok“. Eine Sammlung nimmt alles mit, was in den Sammlungen darin liegt. Die Nummern im Dateinamen beginnen in jeder Sammlung von vorn. Liegt ein Bild in mehreren angehakten Sammlungen, wird es in jeden dieser Ordner exportiert.

DIP Workbench exportiert immer die ganze Sammlung, auch wenn gerade ein Filter eingestellt ist. Möchtest du nur die gefilterten Bilder, wähle sie vorher aus.

Sind Dateien nicht zu finden, steht das unten im Fenster, bevor du exportierst. **Anzeigen …** nennt sie. Meist ist eine Festplatte nicht verbunden. DIP Workbench überspringt diese Dateien, die übrigen kannst du trotzdem exportieren.

### Nach Apple Fotos exportieren

Auf dem Mac kannst du exportierte Fotos und Videos gleich an die App Fotos geben, zum Beispiel um sie über die iCloud-Fotomediathek aufs iPhone zu bekommen.

1. Öffne das Exportfenster und stelle Format, Größe und die übrigen Werte ein wie bei jedem Export.
2. Klicke neben dem **Zielordner** auf **Wählen …** und wähle **Apple Fotos**. Vor dem Feld steht dann „Apple Fotos:“, die Zeile heißt jetzt **Album**.
3. Trage ins Feld den Namen eines Albums ein. Gibt es das Album in Fotos noch nicht, wird es angelegt. Bleibt das Feld leer, landen die Dateien nur in der Mediathek.
4. Klicke auf **Exportieren**.

DIP Workbench exportiert zuerst in einen Zwischenordner, gibt die Dateien dann an Fotos und löscht den Zwischenordner wieder. Fotos legt eigene Kopien in seiner Mediathek an. Deine Originale bleiben unverändert.

Gut zu wissen:

- Beim ersten Mal fragt macOS, ob DIP Workbench Fotos steuern darf. Hast du das abgelehnt, erlaubst du es später in den Systemeinstellungen unter **Datenschutz & Sicherheit › Automation**.
- Bei [ganzen Sammlungen](#ganze-sammlungen-exportieren) wird jede Sammlung ein Album in Fotos mit ihrem ganzen Namen.
- Ist **EXIF-Angaben** angehakt, stehen Titel, Beschreibung und Schlagwörter in den Dateien. Fotos übernimmt sie beim Import.
- PDF nimmt Fotos nicht an. Wähle dafür ein anderes Format.
- Fotos fragt nicht nach, wenn ein Foto schon in der Mediathek liegt. Exportierst du dasselbe zweimal, ist es dort zweimal.
- Beim nächsten Öffnen des Exportfensters ist Apple Fotos wieder als Ziel gewählt. Mit **Wählen … → Ordner auf dem Mac …** kommst du zurück zu einem Ordner.
- Das Ziel gibt es nur auf dem Mac.

### Hochladen mit rclone

DIP Workbench kann die exportierten Dateien gleich zu einem Speicher im Internet oder zu einem eigenen Server hochladen, etwa zu pCloud oder per FTP. Dafür nutzt es das freie Programm [rclone](https://rclone.org). Ausprobiert ist das Hochladen mit pCloud.

**Einmal vorbereiten:** Installiere rclone selbst, zum Beispiel mit Homebrew (`brew install rclone`). Richte dann mindestens ein Ziel ein, wie unter [Ziele zum Hochladen einrichten](#ziele-zum-hochladen-einrichten) beschrieben. Ohne rclone öffnet **Wählen …** wie bisher gleich die Auswahl eines Ordners auf dem Mac.

1. Öffne das Exportfenster wie oben und stelle Format, Größe und alles Weitere ein. Auch Vorlagen, Zuschnitt, Nachschärfen und Vergrößern mit KI gelten.
2. Klicke neben dem **Zielordner** auf **Wählen …** und wähle **Hochladen nach** mit dem Namen deines Ziels. Mit **Ordner auf dem Mac …** wählst du wie bisher einen Ordner. Ganz unten im Menü öffnet **Ziele zum Hochladen …** das Fenster zum Einrichten.
3. Vor dem Feld steht jetzt fest das Ziel, etwa `pcloud:`. Im Feld steht nur der Ordner beim Anbieter, etwa `DIP Workbench`. Er ist markiert, du kannst ihn gleich überschreiben, zum Beispiel mit `Fotos/Urlaub`. Unterordner trennst du mit /, fehlende Ordner legt DIP Workbench an. Lässt du das Feld leer, landen die Dateien in der obersten Ebene beim Anbieter. Ein anderes Ziel oder wieder einen Ordner auf dem Mac wählst du über **Wählen …**.
4. Klicke auf **Exportieren**.

DIP Workbench exportiert zuerst in einen Zwischenordner auf deinem Mac, lädt dann alles hoch und löscht den Zwischenordner danach wieder. Der Balken zählt erst die Dateien, dann zeigt er zum Beispiel „Hochladen: 12 MB von 30 MB“. **Abbrechen** beendet auch das Hochladen. Dann steht dort „Abgebrochen. Nichts wurde vollständig hochgeladen.“

Am Ende kannst du auf **Link kopieren** klicken. DIP Workbench holt dann über rclone einen öffentlichen Link zum Zielordner und legt ihn in die Zwischenablage. Das geht nur, wenn der Anbieter solche Links anbietet, sonst erscheint eine Meldung.

Gut zu wissen:

- **Wer den Link hat, sieht den ganzen Ordner**, auch Dateien, die schon vorher darin lagen. Nimm zum Teilen einen eigenen Ordner.
- Für jedes Ziel merkt sich DIP Workbench den zuletzt benutzten Ordner. Beim ersten Mal schlägt es „DIP Workbench“ vor. Beim nächsten Öffnen des Exportfensters steht das zuletzt benutzte Ziel wieder vor dem Feld.
- Tippst du bei einem Ordner auf dem Mac Ziel und Ordner zusammen ins Feld, etwa `pcloud:Fotos`, teilt DIP Workbench das selbst in Ziel und Ordner auf.
- Bei [ganzen Sammlungen](#ganze-sammlungen-exportieren) bekommt jede Sammlung im Zielordner einen Unterordner.
- Videos werden unverändert hochgeladen, samt Aufnahmeort, siehe [Aufnahmeort und andere Angaben](#aufnahmeort-und-andere-angaben).
- Am Ziel ersetzt DIP Workbench nichts. Liegt dort schon eine Datei mit demselben Namen, bekommt die neue „(2)“ angehängt, wie bei Ordnern auf dem Mac.
- Instagram und Facebook kann rclone nicht. Dafür gibt es die [Vorlagen](#vorlagen-für-instagram-und-facebook).

### Ziele zum Hochladen einrichten

Wähle im Menü **Datei → Ziele zum Hochladen …** oder im Exportfenster unter **Wählen …** den Eintrag **Ziele zum Hochladen …**. Das Fenster zeigt alle Ziele, die in rclone eingerichtet sind, mit ihrer Art, etwa „pcloud · pCloud“. Fehlt rclone, steht dort, wie du es installierst. **Anleitung öffnen** zeigt dann die Anleitung auf der Seite von rclone in deinem Browser.

1. Klicke auf **Hinzufügen** und wähle die Art: **FTP**, **SFTP (SSH)**, **WebDAV**, **pCloud**, **Google Drive**, **Dropbox** oder **Microsoft OneDrive**.
2. Unter **Name** steht ein Vorschlag, etwa „ftp“. Unter diesem Namen erscheint das Ziel im Export, zum Beispiel als `ftp:Fotos`. Erlaubt sind Buchstaben ohne Umlaute, Ziffern, Punkt, Bindestrich und Unterstrich.
3. Fülle die übrigen Felder aus, siehe unten, und klicke auf **Einrichten**.

Danach prüft DIP Workbench gleich die Verbindung. Klappt sie, steht das Ziel in der Liste und im Exportmenü. Klappt sie nicht, entfernt DIP Workbench das Ziel wieder und zeigt die Meldung von rclone. Dann kannst du die Angaben berichtigen und es noch einmal versuchen.

**FTP, SFTP und WebDAV:** Gib **Server** (Name oder Adresse, ohne `ftp://` davor), **Port**, **Benutzer** und **Passwort** ein.

- Bei FTP ist **Verschlüsselt (FTPS)** angehakt. Das können die meisten Anbieter. Meldet der Server einen Fehler, nimm den Haken heraus, aber nur, wenn du weißt, dass er keine Verschlüsselung kann. **Ohne Verschlüsselung gehen Passwort und Fotos lesbar durchs Netz.**
- Bei SFTP kannst du unter **SSH-Schlüssel** den Pfad zu deiner Schlüsseldatei angeben, etwa `~/.ssh/id_ed25519`. Lass das Feld leer, wenn du dich mit Passwort oder über den ssh-agent anmeldest.
- Bei WebDAV trägst du statt des Servers die **Adresse** ein und wählst unter **Server** Nextcloud, ownCloud oder **Anderer WebDAV-Server**. Bei Nextcloud steht die Adresse unten links unter „Dateien-Einstellungen“.

**pCloud, Google Drive, Dropbox und Microsoft OneDrive:** Nach dem Klick auf **Einrichten** öffnet sich dein Browser. Melde dich dort beim Anbieter an und erlaube rclone den Zugriff. Danach geht es im Fenster weiter. Klickst du vorher auf **Abbrechen**, bleibt nichts zurück.

**Andere Anbieter**, etwa S3 oder SMB: Wähle unter **Hinzufügen** den Eintrag **Anderer Anbieter im Terminal …**. Das Terminal öffnet die Einrichtung von rclone, dort beantwortest du die Fragen. Kommst du danach ins Fenster zurück, steht das neue Ziel in der Liste.

Ein Ziel in der Liste auswählen und dann:

- **Verbindung prüfen** zeigt, ob rclone das Ziel erreicht.
- **Entfernen …** löscht das Ziel nach einer Rückfrage aus rclone. Es fehlt dann auch in anderen Programmen, die rclone nutzen. Deine Dateien beim Anbieter bleiben erhalten.

Die Zugangsdaten speichert rclone in seinen eigenen Einstellungen, DIP Workbench speichert nichts davon. Passwörter legt rclone dort nur verschleiert ab, nicht echt verschlüsselt: Wer diese Datei hat, kann sie zurückrechnen. DIP Workbench gibt dein Passwort nie im Klartext an rclone weiter, wo andere Programme es sehen könnten.

### Aufnahmeort und andere Angaben

Entferne neben **Übernehmen** das Häkchen bei **GPS-Koordinaten**, um die Koordinaten auch aus den IPTC-Ortsangaben wegzulassen. Ortsnamen und Adressen bleiben in den Bildtexten stehen. Möchtest du sie ebenfalls weglassen, entferne auch das Häkchen bei **EXIF-Angaben**. Ohne **EXIF-Angaben** fallen auch Datum, Kameradaten, [Bildtexte](#bildtexte) und Schlagwörter weg. PDF-Dateien enthalten diese Angaben nie. Die [Vorlagen für Instagram und Facebook](#vorlagen-für-instagram-und-facebook) entfernen beide Häkchen von selbst.

Mit **EXIF-Angaben** schreibt DIP Workbench deine Schlagwörter und die Bildtexte in die neuen Dateien, als XMP in JPEG, PNG, TIFF, WebP, AVIF und HEIC, Beschreibung, Ersteller und Copyright zusätzlich als EXIF. So sehen auch andere Programme, was du in DIP Workbench eingetragen hast. Was du in DIP Workbench geändert hast, gilt vor dem, was in der Datei steht. Kennt der Katalog eine Datei noch nicht, etwa in der Ordneransicht oder vor dem ersten Abgleich, nimmt DIP Workbench die Bildtexte aus der Datei. Einen Bildtext, den du gelöscht hast, bekommt auch die Kopie nicht. Videos und mit **Original unverändert** kopierte Dateien bleiben, wie sie sind.

**Achtung:** Videos und mit **Original unverändert** kopierte Dateien behalten alle Angaben samt Aufnahmeort, auch wenn **GPS-Koordinaten** nicht angehakt ist. Das Fenster weist unten darauf hin. Wähle für Fotos ein anderes Format, wenn der Ort nicht mitgehen soll. Aus Videos kann DIP Workbench ihn nicht entfernen.

## Drucken

DIP Workbench verteilt deine Fotos auf Seiten und zeigt sie vor dem Drucken. Die Originale bleiben unverändert.

1. Wähle die Bilder aus und drücke **Cmd + P** oder wähle **Datei → Drucken …**. Du findest den Befehl auch mit einem Rechtsklick auf die Auswahl. Statt der Bilder siehst du jetzt die Seite **Drucken**: links die Vorschau, rechts unter **Seite** die Einstellungen.
2. Wähle eine [Vorlage](#vorlagen-zum-drucken) oder stelle selbst ein. Wähle **Drucker**, **Papier** und **Ausrichtung**. Zur Wahl stehen die Papiergrößen, die der Drucker anbietet. Ist ein Drucker in macOS nur unter seiner Netzadresse eingetragen, zeigt DIP Workbench stattdessen sein Modell, zum Beispiel „Canon G600 series“.
3. Stelle den **Rand** ein oder setze das Häkchen **Randlos**. Es ist ausgegraut, wenn der Drucker dieses Papier nicht randlos anbietet. Braucht er einen breiteren Rand als eingestellt, nimmt DIP Workbench den breiteren und weist darauf hin. Was beim [Randlosdruck](#randlos-drucken) wegfällt, zeigt die Vorschau.
4. Wähle die [Aufteilung](#fotos-auf-der-seite-aufteilen) und sieh dir die Seiten links an. Mit den Pfeilen darunter blätterst du. Einzelne Fotos kannst du [drehen und zuschneiden](#ein-foto-einzeln-drehen-und-zuschneiden).
5. Klicke auf **Drucken …**. Es öffnet sich das Druckfenster von macOS. Dort stellst du Papiersorte, Qualität und Farbprofil ein und startest den Druck.

Ist der Druck unterwegs, kehrt DIP Workbench zu der Ansicht zurück, aus der du gekommen bist, und nennt unten in der Statusleiste, wie viele Seiten es an den Drucker geschickt hat. Möchtest du nicht drucken, klicke auf **Schließen**, auf den Pfeil oben links oder drücke Esc.

Für eine ganze Sammlung klicke in der Bibliothek mit der rechten Maustaste darauf und wähle **Sammlung drucken …**. In einer geöffneten Sammlung genügt **Cmd + P**, wenn nichts ausgewählt ist. DIP Workbench druckt dann die ganze Sammlung, auch wenn gerade ein Filter eingestellt ist.

Wählst du im Druckfenster von macOS eine andere Papiergröße oder Ausrichtung, teilt DIP Workbench die Fotos dafür neu auf. Die Vorschau zeigt das nicht mehr. Stelle beides deshalb am besten schon in DIP Workbench ein.

### Fotos auf der Seite aufteilen

| Aufteilung | Ergebnis |
|---|---|
| **Ein Foto je Seite** | Jedes Foto so groß, wie es auf die Seite passt |
| **Mehrere je Seite** | Ein Raster, zum Beispiel 2 × 2. Du bestimmst, wie viele Fotos nebeneinander und untereinander stehen |
| **Feste Größe** | 9 × 13, 10 × 15, 13 × 18, 15 × 20 oder 20 × 30 cm oder **Eigene Größe**. DIP Workbench legt so viele auf eine Seite, wie passen |
| **Kontaktabzug mit Dateinamen** | Viele kleine Bilder mit ihrem Namen darunter, anfangs 4 × 5 je Seite |

Der **Abstand** gilt zwischen den Fotos. Passt die Aufteilung nicht auf das Papier, steht das in der Vorschau.

Unter **Darstellung** wählst du, was mit Fotos geschieht, die ein anderes Seitenverhältnis haben:

- **Ganzes Foto zeigen** lässt nichts weg. Neben dem Foto kann Papier frei bleiben.
- **Fläche füllen** schneidet ab, was übersteht. Bei **Feste Größe** ist das voreingestellt, damit 10 × 15 cm auch 10 × 15 cm werden. Verschiebe den Ausschnitt in der Vorschau mit der Maus. Nach einem Klick auf das Foto geht das auch mit den Pfeiltasten.

Mit dem Häkchen **Fotos drehen, wenn sie so größer werden** dreht DIP Workbench ein Querformat auf einer hohen Seite um 90 Grad. Es ist anfangs gesetzt. Beim Kontaktabzug dreht und beschneidet DIP Workbench nichts.

### Ein Foto einzeln drehen und zuschneiden

Klicke in der Vorschau auf ein Foto. Ein Rahmen zeigt, welches gewählt ist. Unter der Vorschau gelten die Knöpfe nur für dieses Foto:

- Der Knopf mit dem runden Pfeil dreht es in seinem Feld um 90 Grad. Das Feld bleibt gleich groß, also fällt danach meist etwas weg.
- Der Schieberegler schneidet es weiter zu, von 100 bis 400 %. Das geht auch bei **Ganzes Foto zeigen**.
- Fällt etwas weg, ziehst du den Ausschnitt mit der Maus an die richtige Stelle oder verschiebst ihn mit den Pfeiltasten.
- **Zurücksetzen** stellt Drehung, Zuschnitt und Ausschnitt dieses Fotos wieder automatisch ein.

Im Kontaktabzug sind die Knöpfe ausgegraut. Was du an einzelnen Fotos änderst, gilt, bis du die Seite **Drucken** schließt.

### Vorlagen zum Drucken

Unter **Vorlage** findest du fertige Einstellungen:

| Vorlage | Ergebnis |
|---|---|
| **10 × 15 cm randlos** | Ein Foto je Blatt Fotopapier 10 × 15 cm, ohne Rand |
| **A4 randlos** | Ein Foto je Blatt A4, ohne Rand |
| **2 × 10 × 15 cm auf A4** | Fotos in 10 × 15 cm, zwei auf einem Blatt A4 |
| **4 × 9 × 13 cm auf A4** | Fotos in 9 × 13 cm, vier auf einem Blatt A4 |
| **Kontaktabzug auf A4** | 4 × 5 kleine Bilder mit Dateinamen |

Eine Vorlage stellt Papier, Rand, Aufteilung und Darstellung ein. Den Drucker wählst du selbst. Kennt er das Papier der Vorlage nicht, bleibt das bisherige, und unten steht ein Hinweis. Bietet er das Papier nicht randlos an, druckt DIP Workbench mit Rand.

Eigene Vorlagen: Stelle alles ein, klicke auf **Als Vorlage sichern …** und gib einen Namen ein. Gibt es schon eine eigene Vorlage mit diesem Namen, wird sie ersetzt. Deine Vorlagen stehen in der Liste unter den mitgelieferten. Änderst du nach der Wahl einer Vorlage eine Einstellung, steht in der Liste wieder „Eigene Einstellungen“. Um eine eigene Vorlage zu entfernen, wähle sie, klicke auf **Löschen** und bestätige die Rückfrage. Mitgelieferte Vorlagen lassen sich nicht löschen.

### Randlos drucken

Randlos druckt der Drucker etwas über das Papier hinaus, damit kein weißer Streifen bleibt. Was dort liegt, fehlt auf dem Ausdruck. Die Vorschau zeigt diese Grenze als gestrichelte Linie, etwa 3 mm innerhalb des Papierrands. Achte darauf, dass nichts Wichtiges außerhalb liegt. Den genauen Wert verrät macOS nicht, er hängt vom Drucker ab.

### Reicht die Auflösung?

Unter der Vorschau steht rechts, mit wie vielen Punkten je Zoll gedruckt wird. Bei mehreren Fotos zählt das mit dem niedrigsten Wert. Unter 150 Punkten je Zoll warnt DIP Workbench, dass Fotos unscharf werden. Wähle dann eine kleinere Größe. Schneidest du ein Foto [von Hand](#ein-foto-einzeln-drehen-und-zuschneiden) weiter zu, rechnen Angabe und Warnung das mit ein. Für PDF-Dateien gibt es keine Angabe, weil DIP Workbench sie in der passenden Größe neu berechnet.

Schon vor dem Drucken siehst du im Info-Bereich, wie groß sich ein Foto drucken lässt. Wähle ein einzelnes Foto aus. In der Zeile **Druckgrößen** steht, welche gängigen Formate es **sehr gut** (ab 300 Punkten je Zoll) oder **gut** (ab 150) füllt und ab welcher Größe es **zu wenig Auflösung** hat. Geprüft werden 9 × 13, 10 × 15 und 13 × 18 cm, A4, 20 × 30 cm, A3 sowie 30 × 45, 40 × 60, 50 × 75 und 60 × 90 cm.

- Gerechnet wird randlos, das Foto füllt das Papier ganz. Hat es ein anderes Seitenverhältnis als das Papier, fällt etwas weg, und die Auflösung sinkt entsprechend.
- Zeigst du mit der Maus auf die Zeile, steht für jedes Format da, mit wie vielen Punkten je Zoll gedruckt wird und wie viel Prozent des Fotos wegfallen.
- Ist ein Standarddrucker eingerichtet, steht darunter, bis zu welchem dieser Formate er druckt, zum Beispiel „Canon G600 series druckt bis A4“. Dafür zählt das größte Papier, das sein Treiber anbietet. Gemeint ist der Standarddrucker von macOS, nicht der zuletzt beim Drucken gewählte.
- Die Zeile gibt es auch bei RAW-Dateien, mit ihrer vollen Auflösung, und bei TIFF. Bei Videos und PDF-Dateien fehlt sie.

### Als PDF speichern

Klicke auf **Als PDF speichern …** statt auf **Drucken …**. Die PDF-Datei enthält alle Seiten, wie die Vorschau sie zeigt. Das geht auch, wenn kein Drucker eingerichtet ist.

### Gut zu wissen

- **Auf echtem Papier ist das Drucken noch nicht geprüft**, nur als PDF und als Ausgabe des Druckertreibers in eine Datei. Drucke zuerst eine einzelne Seite zur Probe.
- Von Videos druckt DIP Workbench ein Standbild. Du kannst es nicht selbst aussuchen.
- Von PDF- und TIFF-Dateien druckt DIP Workbench die erste Seite. Mit **Alle Seiten von PDF und TIFF** druckst du jede. Das Häkchen erscheint nur, wenn solche Dateien dabei sind.
- Fehlt eine Datei oder lässt sie sich nicht lesen, steht das unten auf der Seite **Drucken**. Die übrigen kannst du trotzdem drucken. Nicht genannt werden Dateien einer Sammlung, die DIP Workbench schon beim letzten Abgleich nicht mehr gefunden hat.
- DIP Workbench merkt sich Drucker, Papier, Rand und Aufteilung, sobald du druckst oder ein PDF speicherst.
- **Schließen** oder Esc hält einen laufenden Druck oder das Speichern als PDF an. Ein halbes PDF bleibt nicht liegen.

## Kopieren, verschieben und löschen

- **Bearbeiten → Kopieren nach …** legt Kopien in einen anderen Ordner. Die Kopien beginnen ohne Sterne, Schlagwörter und Sammlungen.
- **Bearbeiten → Verschieben nach …** verschiebt die Dateien. Deine Angaben wandern mit.
- **Bearbeiten → In den Papierkorb** legt die Dateien in den Papierkorb des Mac. Bei mehreren Dateien fragt DIP Workbench nach, bei einer einzelnen nicht.

Gibt es am Ziel schon eine Datei mit diesem Namen, hängt DIP Workbench „(2)“ an.

### Dateien organisieren

Mit **Bearbeiten → Dateien organisieren …** verschiebst du Fotos und Videos in Ordner, die sich aus ihren Angaben ergeben, zum Beispiel nach Aufnahmedatum. Ohne Auswahl gilt es für alle angezeigten Dateien.

Einen ganzen Ordner räumst du mit einem Rechtsklick darauf in der Bibliothek auf: **Dateien organisieren …** nimmt alle Fotos und Videos darin samt Unterordnern und schlägt den Ordner selbst als Zielordner vor, ohne ihn für das nächste Mal zu merken. Aus `iphone` wird so etwa `iphone/2024/2024-05-17`. Dasselbe gibt es im Menü einer Sammlung, dann mit dem zuletzt benutzten Zielordner.

1. Wähle unter **Zielordner** mit **Wählen …**, wohin die Ordner kommen. Beim ersten Mal schlägt DIP Workbench den Bibliotheksordner der ersten Datei vor, danach den zuletzt benutzten Zielordner.
2. Wähle eine **Vorlage** oder schreib ein eigenes Muster unter **Ordner**. Ein Schrägstrich trennt Unterordner. Die Vorlage **Jahr / Jahr-Monat-Tag** (`{jahr}/{jahr}-{monat}-{tag}`) legt ein Foto vom 17. Mai 2024 unter `2024/2024-05-17` ab. Die Platzhalter sind dieselben wie beim [Umbenennen](#dateien-umbenennen), die Bausteine fügen sie ein. Mit **Speichern …** hältst du ein eigenes Muster als Vorlage fest, mit **Löschen** entfernst du eine eigene Vorlage wieder. Das zuletzt benutzte Muster steht beim nächsten Mal schon im Feld.
3. Der Baum zeigt, wo jede Datei landet. Nimm einzelne Dateien oder ganze Ordner mit dem Häkchen heraus.
4. Klicke auf **Verschieben**.

- Der Dateiname bleibt. Gibt es ihn am Ziel schon, hängt DIP Workbench „(2)“ an und schreibt das daneben. Überschrieben wird nie etwas.
- Fehlt einer Datei das Aufnahmedatum, nimmt das Muster das Änderungsdatum. Fehlt die Kamera, steht „Unbekannt“ im Ordnernamen. Solche Dateien haben einen roten Hinweis und sind zunächst abgewählt. Hake sie an, wenn sie trotzdem mitsollen.
- RAW und JPG mit demselben Namen landen immer im selben Ordner.
- Sterne, Schlagwörter, Sammlungen und Personen wandern mit, ebenso Sprachnotizen und XMP-Dateien.
- Dateien, die schon im richtigen Ordner liegen, bleiben, wo sie sind. Leere Ordner bleiben stehen.
- Liegt der Zielordner außerhalb deiner Bibliotheksordner, erscheinen die Dateien danach nicht mehr in der Bibliothek, bis du den Ordner hinzufügst.

### Auf einen Ordner ziehen

Einzelne Fotos und Videos verschiebst du am schnellsten mit der Maus: Wähle sie im Raster aus und zieh sie links auf einen Ordner, unter **Bibliothek** oder unter **Ordner**. Der Ordner unter dem Zeiger wird hervorgehoben. Nach einer Rückfrage wie „2 Dateien nach „Urlaub 2024“ verschieben?“ und **Verschieben** liegen sie dort.

- Das geht nur mit Ordnern in deinen Bibliotheksordnern. Dateien, die schon in diesem Ordner liegen, bleiben, wo sie sind.
- Wie oben ziehen Sterne, Schlagwörter, Sammlungen, Sprachnotizen und XMP-Dateien mit. Ist ein Name am Ziel schon vergeben, bekommt die Datei eine Nummer wie „(2)“. Überschrieben wird nichts.
- Dateien aus dem Finder nimmt der Baum nicht an. Neue Ordner nimmst du mit **Datei → Bibliotheksordner …** auf.
- Solange ein Workflow läuft, nimmt die Seitenleiste nichts an.

### Sprachnotizen und XMP-Dateien

Manche Kameras, etwa von Nikon, legen eine Sprachnotiz mit demselben Namen neben das Foto, zum Beispiel `DSC_1234.WAV` neben `DSC_1234.NEF`. Lightroom und andere Programme legen ähnlich eine XMP-Datei an, `DSC_1234.xmp` oder `DSC_1234.NEF.xmp`. Mit dem Foto verbunden sind diese Begleitdateien nur über den Namen. Deshalb nimmt DIP Workbench Sprachnotizen (WAV, M4A) und XMP-Dateien mit, wenn du eine Datei umbenennst, kopierst, verschiebst oder in den Papierkorb legst, auch unter [Duplikate](#duplikate-und-fast-gleiche-bilder). Bekommt die Datei einen neuen Namen, etwa „(2)“ am Ziel, bekommt ihn die Begleitdatei auch.

- Eine Begleitdatei ohne die Endung des Fotos im Namen, etwa `DSC_1234.WAV`, gehört zu allen Dateien dieser Aufnahme, also zu RAW und JPG. Beim Umbenennen, Verschieben und Löschen geht sie erst mit, wenn keine Datei der Aufnahme im alten Ordner bleibt. Wähle RAW und JPG deshalb zusammen aus. Bekommen beide verschiedene Namen, folgt sie dem RAW. Beim Kopieren wird sie immer mitkopiert.
- Eine Begleitdatei mit vollem Namen, etwa `DSC_1234.NEF.xmp`, gehört nur zu dieser einen Datei und geht immer mit ihr.
- Gibt es am Ziel schon eine Datei mit dem Namen der Begleitdatei, bleibt sie, wo sie war. DIP Workbench überschreibt nichts.
- Beim [Export](#exportieren) gehen Begleitdateien nicht mit. In der Bibliothek erscheinen sie nicht als eigene Dateien.

## Gelöschte Dateien und Bereinigung

Löschst du eine Datei, blendet DIP Workbench ihren Eintrag aus. Deine Angaben bleiben zunächst erhalten:

- Taucht die Datei wieder am selben Ort auf, etwa aus dem Papierkorb, sind nach dem nächsten Abgleich auch ihre Angaben wieder da.
- Fehlt sie länger als 30 Tage, löscht DIP Workbench den Eintrag beim nächsten vollständigen Abgleich.

Möchtest du nicht warten:

1. Wähle **Datei → Fehlende Dateien bereinigen …**. DIP Workbench gleicht zuerst die Bibliothek ab.
2. Lies, wie viele Dateien fehlen und ob Angaben verloren gehen.
3. Klicke auf **Einträge löschen** oder **Abbrechen**.

Das löscht nur Einträge im Katalog, keine Bilder. Gelöschte Einträge lassen sich nur aus einer [Datensicherung](#datensicherung) zurückholen. Das Zurückspielen ersetzt aber den ganzen Katalog, nicht nur einzelne Einträge.

Ist ein Laufwerk nicht verbunden oder ein Ordner leer oder nicht lesbar, lässt DIP Workbench die Einträge dort unangetastet. Du kannst eine externe Festplatte also länger als 30 Tage abgezogen lassen.

## RAW-Dateien

RAW-Dateien enthalten die Rohdaten der Kamera. DIP Workbench zeigt sie mit der Marke „RAW“. Es kennt unter anderem RAF, CR2, CR3, NEF, ARW, DNG, ORF und RW2.

In der Einzelansicht siehst du zuerst das Bild, das die Kamera in die Datei gelegt hat. Mit **R** oder dem Knopf **RAW entwickeln** berechnet DIP Workbench das Bild aus den Rohdaten. Das dauert etwas länger und kann andere Farben ergeben. Beim nächsten Bild beginnt DIP Workbench wieder mit dem Kamerabild.

Beim Export ist es umgekehrt: Ohne weitere Einstellung entwickelt DIP Workbench aus den Rohdaten. Möchtest du die Farben der Kamera, setze das Häkchen bei **RAW: Bild der Kamera nehmen statt zu entwickeln**. Je nach Kamera ist dieses Bild kleiner als die volle Auflösung. Mit dem Format **Original unverändert** kopierst du die RAW-Datei selbst.

Beim [Drucken](#drucken) nimmt DIP Workbench das Bild der Kamera. Nur wenn es für die gewählte Größe zu klein ist, entwickelt es aus den Rohdaten.

## Videos

Ein Video startet, sobald du es öffnest. In der Leiste darunter findest du Abspielen, Position und Lautstärke. Die Leertaste hält an und spielt weiter. **M** schaltet den Ton aus und ein. DIP Workbench merkt sich die Lautstärke.

DIP Workbench kennt unter anderem MP4, MOV, M4V, AVI, MKV und WebM. Bewerten, Schlagwörter, vorgeschlagene Schlagwörter, [Bildtexte](#bildtexte), Sammlungen, Umbenennen, Bitgleiche Dateien, Fast gleiche Bilder und **Unscharf** funktionieren auch mit Videos. Vergleichen, Gesichtserkennung und **Augen zu** nicht. Beim [Export](#exportieren) werden Videos unverändert kopiert, samt Aufnahmeort. Beim [Drucken](#drucken) kommt ein Standbild aufs Papier.

**Fast gleiche Bilder** vergleicht Videos über ihre ganze Länge, siehe [Fast gleiche Videos](#fast-gleiche-videos). Die Suche nach Bildinhalten beurteilt ein Video dagegen nur nach einem einzigen Bild daraus. Für [vorgeschlagene Schlagwörter](#schlagwörter-vorschlagen-lassen) zählen fünf Bilder.

## Tastenkürzel

Für F2 und andere F-Tasten musst du auf manchen Mac-Tastaturen zusätzlich fn drücken.

### Überall

| Taste | Wirkung |
|---|---|
| 0 bis 5 | Bewertung setzen oder entfernen |
| Cmd + 0 bis 5 | Farbe setzen oder entfernen |
| Cmd + O | Ordner öffnen |
| Cmd + E | Exportieren, in einer Sammlung ohne Auswahl die ganze Sammlung |
| Cmd + P | Drucken, in einer Sammlung ohne Auswahl die ganze Sammlung |
| F2 | Umbenennen, unter Personen: ausgewählte Person benennen |
| Cmd + Umschalt + C | Kopieren nach |
| Cmd + Umschalt + M | Verschieben nach |
| Entf oder Cmd + Rücktaste | In den Papierkorb |
| Cmd + Umschalt + F | Ähnliche Bilder finden |
| Cmd + Umschalt + R | Datei im Finder zeigen |
| Cmd + Umschalt + D | Diashow |
| Cmd + R | Nach rechts drehen |
| Cmd + Wahl + R | Nach links drehen |
| F oder F11 | Vollbild |
| F5 | Aktualisieren |
| Cmd + [ | Zurück zur Übersicht oder zur Ansicht vor einer Suche |
| Cmd + Q | DIP Workbench beenden |

### Im Raster

| Taste | Wirkung |
|---|---|
| Leertaste | Foto oder Video öffnen |
| Return, Enter oder F2 | Eine Datei direkt umbenennen, bei mehreren das Fenster zum Umbenennen öffnen |
| Enter oder Esc beim Umbenennen unter der Miniatur | Namen übernehmen oder Eingabe verwerfen |
| C | Auswahl vergleichen |
| Umschalt + C | 2 Bilder mit Schieberegler vergleichen |

### In der Einzelansicht

| Taste | Wirkung |
|---|---|
| ← → oder ↑ ↓ | Voriges oder nächstes Bild |
| ↑ oder +, ↓ oder − bei ausgewähltem Griff | Filmstreifen vergrößern oder verkleinern |
| Leertaste | Nächstes Bild, bei Videos abspielen oder anhalten |
| Bild ↑, Bild ↓ | Seite in PDF oder TIFF |
| + und − | Zoomen |
| Z | Einpassen oder 100 % |
| G | Gesichtsrahmen zeigen oder ausblenden |
| R | RAW: Kamerabild oder Entwicklung |
| M | Video: Ton aus oder ein |
| Esc oder Enter | Zurück zur Übersicht |

### Beim Vergleichen, in Duplikaten und auf der Karte

| Taste | Wirkung |
|---|---|
| + und − | Zoomen (Vergleich und Karte) |
| Z | Einpassen oder 100 % (Vergleich) |
| S | Bei 2 Bildern: übereinander mit Schieberegler oder nebeneinander |
| ← → | Vorige oder nächste Gruppe (Fast gleiche Bilder) |
| Esc | Zurück (Vergleich und Karte), beim Verorten: Verorten beenden |
| Cmd + Z | Beim Verorten: zuletzt gesetzten Ort zurücknehmen |

### Beim Drucken

| Taste | Wirkung |
|---|---|
| ← → ↑ ↓ | Ausschnitt des gewählten Fotos verschieben, wenn etwas wegfällt |
| Esc | Druckseite schließen, zurück zur vorigen Ansicht |

## Datensicherung

Sichere zwei Dinge: **deine Fotos** und **den Katalog**. Sichere die XMP-Begleitdateien zusammen mit den Fotos und Videos. Sie ersetzen keine Katalogsicherung, denn etwa Sammlungen und die Zuordnung erkannter Gesichter stehen nur im Katalog.

### Katalog sichern

1. Wähle **Datei → Katalog sichern …**. DIP Workbench zeigt, was gesichert wird und wie viel Platz die Datei höchstens braucht.
2. Klicke auf **Sichern …** und wähle einen Ort, am besten auf einem anderen Laufwerk.
3. Warte, bis **Gesichert und geprüft** erscheint, und klicke auf **Fertig**.

Es entsteht eine einzelne Datei mit der Endung `.dipcat`. Du musst DIP Workbench dafür nicht beenden.

| Enthalten | Nicht enthalten |
|---|---|
| Personen mit Namen, Gesichter und Ignorierte | Fotos und Videos |
| Sterne, Farben, Schlagwörter und Sammlungen, auch offene und verworfene Vorschläge | Miniaturen, DIP Workbench erzeugt sie neu |
| Bibliotheksordner, Workflows und Einstellungen | KI-Modelle und Ortsdaten, du kannst sie neu laden |

Die Datei ist nicht verschlüsselt und enthält Namen und Gesichtsmerkmale. Gib sie deshalb nicht weiter.

DIP Workbench sichert nicht regelmäßig von selbst. Sichere den Katalog deshalb immer wieder, vor allem nach viel Arbeit an Personen, Schlagwörtern oder Sammlungen.

### Katalog zurückspielen

Das Zurückspielen ersetzt den ganzen jetzigen Katalog und die Einstellungen. Nur die Sprache, die Fenstergröße und der Ort des Katalogordners dieses Mac bleiben. Deine Fotos und Videos bleiben unverändert.

1. Auf einem neuen Mac: Kopiere möglichst zuerst deine Fotos und verbinde externe Laufwerke.
2. Wähle **Datei → Katalog zurückspielen …** und öffne die Sicherung. Sie endet auf `.dipcat` oder, wenn sie noch aus Bildwerk stammt, auf `.bildwerk`.
3. Sieh nach, von wann sie ist und was darin steckt.
4. Prüfe unter **Wo liegen deine Fotos und Videos jetzt?** die Ordner. Steht bei einem **nicht gefunden**, wähle ihn aus, klicke auf **Anderen Ort wählen …** und zeige DIP Workbench den neuen Ort. Andere fehlende Ordner stellt DIP Workbench nach Möglichkeit genauso um. Liegt der Zielordner eines gespeicherten Workflows in einem umgestellten Ordner, zieht er mit.
5. Klicke auf **Zurückspielen**.

Fotos, die DIP Workbench am neuen Ort unverändert findet, muss es nicht neu analysieren. Fehlende Fotos kannst du später an denselben Ort kopieren. DIP Workbench blendet sie so lange aus und behält ihre Angaben mindestens 30 Tage, gerechnet ab dem nächsten Abgleich.

Auf einem neuen Mac brauchst du auch die [KI-Modelle und Ortsdaten](#ki-modelle-und-ortsdaten-laden) wieder.

Stammt die Sicherung aus einer neueren Version von DIP Workbench, wird sie abgelehnt. Aktualisiere dann zuerst die App.

### Das Zurückspielen rückgängig machen

Vor jedem Zurückspielen sichert DIP Workbench den jetzigen Katalog von selbst. Die letzten 5 Stände bleiben erhalten.

1. Wähle **Datei → Katalog zurückspielen …**.
2. Öffne im Auswahlfenster im Katalogordner den Ordner `backups`, also `~/Pictures/DIP Workbench/backups`, wenn du den Katalog nicht verschoben hast.
3. Öffne die Datei **Vor dem Zurückspielen** mit dem passenden Datum und spiele sie wie oben zurück.

### Wo der Katalog liegt

Wie bei Lightroom liegen Katalog, Miniaturen und die Sicherungen vor dem Zurückspielen zusammen in einem Ordner, dem Katalogordner. Er liegt anfangs in deinem Ordner „Bilder“ unter `~/Pictures/DIP Workbench`. Einstellungen, KI-Modelle und Ortsdaten gehören zu diesem Mac und bleiben in `~/Library/Application Support/DIP Workbench`, die Kartenbilder in `~/Library/Caches/DIP Workbench`.

Bis Version 0.28 lag der Katalog ebenfalls in `~/Library/Application Support/DIP Workbench`. Beim ersten Start von 0.29.0 kopiert DIP Workbench ihn einmal in den Katalogordner, prüft die Kopie und nimmt Sicherungen und Miniaturen mit. Miniaturen, die nicht mitkommen, legt es neu an. Die alte Datei bleibt dort als `catalog vor dem Umzug.db` liegen. Läuft alles, kannst du sie löschen. Hat noch eine andere App den Katalog offen, bleibt er für diesen Start am alten Ort, und DIP Workbench versucht den Umzug beim nächsten Start wieder.

So verschiebst du den Katalogordner, etwa auf ein externes Laufwerk:

1. Wähle **Datei → Katalog verschieben …**. Oben steht, wo der Katalog jetzt liegt.
2. Klicke auf **Verschieben …** und wähle den neuen Ort. Ist der gewählte Ordner leer, kommt der Katalog direkt hinein, sonst in einen neuen Ordner `DIP Workbench` darin. Liegt dort schon ein Katalog, bricht DIP Workbench ab.
3. Warte, bis **Fertig** erscheint. Die Miniaturen ziehen danach im Hintergrund nach.

Du musst DIP Workbench dafür nicht beenden. Läuft gerade ein Workflow oder ein XMP-Abgleich, warte, bis er fertig ist. Am alten Ort bleibt kein Katalog zurück.

Ist der Katalogordner beim Start nicht erreichbar, etwa weil das Laufwerk fehlt, fragt DIP Workbench nach. Schließ das Laufwerk an und klicke auf **Nochmal versuchen**. Mit **Anderen Ordner wählen …** öffnest du einen anderen Katalogordner. Liegt darin noch kein Katalog, beginnt dort ein neuer, leerer.

Du kannst den Katalogordner auch von Hand kopieren, aber nur, wenn DIP Workbench beendet ist. Eine solche Kopie lässt sich nicht über das Menü zurückspielen. Ein zurückgespielter Katalog landet immer im jetzigen Katalogordner.

## Datenschutz

### Was auf deinem Mac bleibt

Deine Fotos und Videos, alle Angaben im Katalog, die Gesichtserkennung, die Vorschläge für Schlagwörter, die Suche nach Bildinhalten, das Vergrößern mit KI und die Prüfung auf Unschärfe und geschlossene Augen. DIP Workbench hat kein Benutzerkonto. Fotos und Videos lädt es nur hoch, wenn du beim Export ausdrücklich ein Ziel aus rclone wählst, siehe [Hochladen mit rclone](#hochladen-mit-rclone). Beim [Export nach Apple Fotos](#nach-apple-fotos-exportieren) gibt DIP Workbench die Dateien nur an die App Fotos auf deinem Mac. Ist dort die iCloud-Fotomediathek eingeschaltet, lädt Fotos sie zu iCloud hoch.

Der Katalog enthält Namen und Merkmale der erkannten Gesichter. Er ist nicht verschlüsselt. Wer deinen Benutzerordner oder das Laufwerk mit dem [Katalogordner](#wo-der-katalog-liegt) lesen kann, kann auch den Katalog lesen. Dasselbe gilt für jede [Sicherung des Katalogs](#katalog-sichern): Wer die Datei hat, kann Namen und Gesichtsmerkmale lesen.

### Was ins Netz geht

| Wann | Wohin | Was dort ankommt |
|---|---|---|
| Du klickst auf **Herunterladen** | huggingface.co (KI-Modelle), download.geonames.org (Ortsdaten) | Deine IP-Adresse, welche Datei du lädst und die Version von DIP Workbench |
| Du hast **Kartenbilder laden** zugestimmt und eine Karte ist zu sehen | tile.openstreetmap.org | Deine IP-Adresse, der gezeigte Kartenausschnitt und die Version von DIP Workbench |
| Du richtest ein Ziel ein oder klickst auf **Verbindung prüfen** | der Anbieter oder Server des Ziels | Deine IP-Adresse und deine Anmeldung, also Benutzer und Passwort oder die Erlaubnis aus dem Browser. rclone fragt dabei die Ordner der obersten Ebene ab |
| Du richtest pCloud, Google Drive, Dropbox oder OneDrive ein | die Anmeldeseite des Anbieters in deinem Browser | Was du dort eingibst. Der Anbieter erfährt, dass du rclone den Zugriff erlaubst |
| Du exportierst zu einem Ziel aus rclone | der Anbieter, den du in rclone eingerichtet hast, etwa pCloud | Die exportierten Dateien mit allem, was sie enthalten, auch Aufnahmeort, EXIF-Angaben, Bildtexte und Schlagwörter, wenn du sie nicht abwählst. Dazu deine IP-Adresse und deine Anmeldung bei diesem Anbieter |
| Du klickst nach dem Hochladen auf **Link kopieren** | derselbe Anbieter | Die Bitte um einen öffentlichen Link zum Zielordner. Wer den Link hat, sieht den ganzen Ordner |

Die Zustimmung zu den Kartenbildern gilt dauerhaft, auch für die kleine Karte im Info-Bereich. Bei einem Bild mit GPS-Daten zeigt der Ausschnitt die Umgebung des Aufnahmeorts.

Die Ortsnamen ermittelt DIP Workbench nach dem Download ohne Internet.

Das Einrichten, Prüfen und Hochladen erledigt rclone, ein eigenes Programm, das du selbst installierst. Es gehört nicht zu DIP Workbench. Was der Anbieter mit deinen Dateien macht, regeln seine Bedingungen.

## Häufige Fragen

### Verändert DIP Workbench meine Fotos?

Den Inhalt ändert nur **Datum aus Dateinamen schreiben …**, und zwar nach einer Vorschau. Umbenennen, Verschieben und Löschen betreffen die Dateien selbst, aber nicht ihr Bild. Was du beim Export einstellst, etwa Zuschnitt oder Nachschärfen, gilt nur für die neuen Dateien.

### Warum finde ich keine Personen?

Prüfe der Reihe nach:

1. Ist unter **Datei → KI-Modelle und Ortsdaten …** die Gesichtserkennung vorhanden?
2. Liegt der Ordner in der Bibliothek?
3. Ist die Erfassung fertig? Unten rechts darf kein Fortschritt mehr stehen.
4. Gibt es weniger als drei ähnliche Gesichter? Dann sieh unter **Unbekannte** nach.

### Warum sehe ich keine vorgeschlagenen Schlagwörter?

Prüfe der Reihe nach:

1. Ist unter **Datei → KI-Modelle und Ortsdaten …** das Paket „Schlagwörter vorschlagen“ vorhanden?
2. Liegt der Ordner in der Bibliothek?
3. Ist die Auswertung fertig? Unten rechts darf kein Fortschritt mehr stehen.
4. Ist es ein Foto, eine RAW-Datei oder ein Video? Für PDF, TIFF und PSD gibt es keine Vorschläge.

Bei manchen Bildern ist sich das Modell bei keinem Begriff sicher genug. Dann bleibt die Liste leer.

### Warum ist ein Bild nicht in der Bibliothek zu sehen?

Vielleicht wurde es nach dem letzten Abgleich hinzugefügt. Wähle **Datei → Bibliothek neu abgleichen**. Prüfe auch, ob noch ein Filter oder das Häkchen **Nur ohne Sammlung** eingestellt ist.

### Ich habe Dateien im Finder verschoben. Sind meine Angaben weg?

Nein, solange Name und Inhalt gleich geblieben sind und der neue Ordner zur Bibliothek gehört. DIP Workbench ordnet sie beim nächsten Abgleich zu. Benenne Dateien lieber in DIP Workbench um. Ein im Finder umbenanntes Bild gilt als neue Datei ohne Angaben.

### Wie ziehe ich auf einen neuen Mac um?

Sichere auf dem alten Mac den Katalog mit **Datei → Katalog sichern …** und kopiere deine Fotos und Videos getrennt. Spiele die Sicherung auf dem neuen Mac zurück, siehe [Katalog zurückspielen](#katalog-zurückspielen). Liegen die Fotos dort an einem anderen Ort, gibst du ihn dabei an.

### Warum fehlt bei einem bearbeiteten Foto der Name der Person?

Hat ein anderes Programm die Datei geändert, untersucht DIP Workbench sie neu. Erkennbare Gesichter behalten dabei ihren Namen. Wurde ein Gesicht abgeschnitten oder stark verändert, musst du es noch einmal benennen. Sterne, Farben, Schlagwörter und Sammlungen bleiben.

### Kann ich die Kartenbilder wieder abschalten?

In der Oberfläche gibt es dafür zurzeit keinen Schalter.

### Darf ich DIP Workbench zweimal öffnen?

Nein. Zwei gleichzeitig laufende Programme würden in denselben Katalog schreiben.

### Unter welcher Lizenz steht DIP Workbench?

DIP Workbench ist freie Software unter der GNU GPL, Version 3 oder neuer, ohne jede Gewährleistung. Den Text und die Lizenzen aller mitgelieferten Teile zeigt **DIP Workbench → Über DIP Workbench** mit dem Knopf **Lizenzen …**. KI-Modelle, Ortsdaten und Karten haben eigene Lizenzen.

Einige mitgelieferte Teile stehen unter der GPL oder LGPL. Wo es ihren Quelltext gibt, steht oben im selben Fenster und in der Datei `Quelltexte.txt` im DMG.

### Wie viel Platz braucht DIP Workbench?

Alle Zusatzdaten zusammen belegen etwa 1,6 GB, mehr als die Hälfte davon das Paket „Schlagwörter vorschlagen“. Dazu kommt der [Katalogordner](#wo-der-katalog-liegt) mit dem Katalog, bis zu 5 Sicherungen aus der Zeit vor einem Zurückspielen und den Miniaturen. Beim Abgleich der Bibliothek legt DIP Workbench die Miniaturen gleich mit an, damit das Raster später sofort Bilder zeigt. Ist auf der Platte weniger als 1 GB frei, lässt es das aus. Der Zwischenspeicher darf 2 GB oder 64 KB je Datei der Bibliothek belegen, je nachdem, was größer ist. Wird er größer, löscht DIP Workbench beim Start und nach dem Abgleich die Miniaturen, die am längsten nicht gebraucht wurden.
