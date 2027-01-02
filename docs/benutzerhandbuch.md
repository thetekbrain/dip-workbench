# DCIM Toolbox: Benutzerhandbuch

Dieses Handbuch gilt für Version 0.40.0. Bis Version 0.39.1 hieß die App DIP Workbench, davor Bildwerk, siehe [Von DIP Workbench umsteigen](#von-dip-workbench-umsteigen).

DCIM Toolbox zeigt deine Fotos und Videos, hilft beim Sortieren und Wiederfinden und verarbeitet auf Wunsch viele Dateien auf einmal. Die Dateien bleiben in ihren Ordnern. DCIM Toolbox kopiert sie nicht in einen eigenen Speicher.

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
- [Daten aus DIP Revisor und Revisor übernehmen](#daten-aus-dip-revisor-und-revisor-übernehmen)
- [Speicherkarten einlesen](#speicherkarten-einlesen)
- [Zeit und Ort prüfen](#zeit-und-ort-prüfen)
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

1. Ziehe `DCIM Toolbox.app` in den Ordner „Programme“.
2. Öffne die App mit einem Doppelklick.

Die App ist nicht bei Apple beglaubigt. Hast du sie aus dem Internet oder von einem anderen Mac bekommen, kann macOS das erste Öffnen verhindern. Öffne sie nur, wenn du weißt, woher sie stammt.

macOS fragt möglicherweise, ob DCIM Toolbox auf Ordner wie „Dokumente“ oder auf externe Laufwerke zugreifen darf. Ohne diese Erlaubnis kann DCIM Toolbox die Bilder dort nicht zeigen.

### Von DIP Workbench umsteigen

Bis Version 0.39.1 hieß die App DIP Workbench, bis Version 0.10.0 Bildwerk. DCIM Toolbox übernimmt beim ersten Start die Einstellungen, die KI-Modelle und Ortsdaten und findet deinen Katalog dort, wo er liegt. Deine Fotos und Videos bleiben, wo sie sind.

1. **Beende DIP Workbench.** Die alte App darf beim ersten Start von DCIM Toolbox nicht laufen.
2. Liegt dein Katalog auf einem externen Laufwerk, schließ es an.
3. Installiere DCIM Toolbox und öffne die App. Du siehst gleich deine Bibliothek.
4. Fragt macOS erneut nach dem Zugriff auf Ordner oder Laufwerke, erlaube ihn. Für macOS ist DCIM Toolbox eine neue App.
5. Lege DIP Workbench in den Papierkorb und benutze die alte App nicht mehr. Ihr fehlen die Einstellungen, sie legt sonst einen neuen, leeren Katalog an oder arbeitet neben der neuen App im selben.

Der Katalogordner behält seinen Namen, etwa „DIP Workbench“ unter „Bilder“. Möchtest du ihn ändern, wähle [**Datei → Katalog verschieben …**](#wo-der-katalog-liegt).

Alte Sicherungen mit den Endungen `.dipcat` und `.bildwerk` kannst du weiter [zurückspielen](#katalog-zurückspielen).

### Was beim ersten Start passiert

DCIM Toolbox fragt: „Welcher Ordner soll in die Bibliothek?“ Du hast diese Möglichkeiten:

- **Ordner hinzufügen …**: Wähle den Ordner mit deinen Fotos und Videos. Alle Unterordner gehören dazu. Danach fragt die App, ob er dein [Archiv](#ist-das-dein-archiv) ist. Die Dateien bleiben, wo sie sind. Nach und nach erscheinen sie unter **Alle Medien**.
- **Nur Ordner ansehen**: Du blätterst ohne Bibliothek durch deine Ordner. Beim ersten Mal öffnet DCIM Toolbox den Ordner „Bilder“. Einen Ordner kannst du auch später [zur Bibliothek hinzufügen](#ordner-zur-bibliothek-hinzufügen).
- **Archiv „…“ hinzufügen** erscheint nur, wenn schon ein Archiv registriert ist, etwa nach [**Daten übernehmen …**](#daten-aus-dip-revisor-und-revisor-übernehmen). Ein Klick nimmt es ohne weitere Frage in die Bibliothek auf. Hast du mehrere, steht hier nur eines, die anderen findest du in der [Seitenleiste](#archive-in-der-seitenleiste).

Später startet DCIM Toolbox immer mit **Bibliothek** und **Alle Medien**. Solange kein Ordner in der Bibliothek ist, siehst du dort wieder die Begrüßung.

Im Hintergrund legt DCIM Toolbox einen **Katalog** an. Das ist eine Datenbank für deine Bewertungen, Schlagwörter, Sammlungen und Personen. Du musst dafür nichts einstellen. Wo er liegt, steht unter [Datensicherung](#datensicherung).

### KI-Modelle und Ortsdaten laden

DCIM Toolbox funktioniert ohne Zusatzdaten. Nur diese sechs Funktionen brauchen einen einmaligen Download:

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

Oben im Fenster steht, in welchem Ordner die Dateien liegen, normalerweise `~/Library/Application Support/DCIM Toolbox/models`. **Ordner öffnen** zeigt ihn im Finder. Löschst du dort Dateien, während DCIM Toolbox beendet ist, fehlt die Funktion, bis du sie neu lädst.

Danach untersucht DCIM Toolbox die Ordner deiner Bibliothek. Hast du noch keine, lies [Ordner zur Bibliothek hinzufügen](#ordner-zur-bibliothek-hinzufügen).

Die Gesichtserkennung und das Erkennen geschlossener Augen verwenden Modelle von InsightFace. Sie sind nur für nicht-kommerzielle Nutzung freigegeben. Setzt du DCIM Toolbox beruflich ein, hake **Gesichtserkennung** und **Geschlossene Augen erkennen** nicht an.

## Das Fenster im Überblick

![Ordneransicht mit Laufwerken links, Miniaturen in der Mitte und Info-Bereich rechts](bilder/ordneransicht.png)

- **Links** steht die Navigation. Oben wechselst du zwischen **Ordner**, **Bibliothek** und **Workflows**.
- **In der Mitte** siehst du die Bilder. Darüber liegen Suche, Filter und Sortierung.
- **Rechts** zeigt der Info-Bereich Angaben zum ausgewählten Bild, bei Fotos auch, wie groß du sie drucken kannst (siehe [Reicht die Auflösung?](#reicht-die-auflösung)). Bei PNG-Dateien aus KI-Bildgeneratoren wie Stable Diffusion, ComfyUI oder NovelAI stehen dort auch **KI-Prompt**, **Negativer Prompt** und **KI-Einstellungen**.
- **Unten** stehen die Zahl der Dateien und ein Regler für die Größe der Miniaturen.

Auf dem Mac liegen die Menüs **Datei**, **Bearbeiten** und **Ansicht** in der Menüleiste am oberen Bildschirmrand. Die Bildschirmfotos in diesem Handbuch zeigen sie im Fenster.

Die beiden Seitenbereiche blendest du mit den Knöpfen links neben dem Titel und ganz rechts oben ein oder aus. Dasselbe tun **Ansicht → Navigation anzeigen** und **Ansicht → Infos anzeigen**.

Ziehe die Trennlinie zwischen einem Seitenbereich und der Mitte, um die Breite anzupassen. Beim Beenden speichert DCIM Toolbox die Breite beider Bereiche, auch wenn du einen davon ausgeblendet hast. Beim nächsten Start stellt die App zuerst die Fenstergröße und dann die Breiten wieder her.

Unter **Ansicht → Darstellung** wählst du **Wie das System**, **Hell** oder **Dunkel**.

### Sprache wählen

DCIM Toolbox gibt es auf Deutsch und Englisch.

1. Wähle **Ansicht → Sprache** und dann **Wie das System**, **Deutsch** oder **English**.
2. Beende DCIM Toolbox und öffne die App wieder. Erst dann gilt die neue Sprache.

Neu installiert richtet sich DCIM Toolbox nach dem System. Ist dort weder Deutsch noch Englisch eingestellt, erscheint die App auf Englisch. Hast du schon eine Version bis 0.6.0 benutzt, damals noch Bildwerk, bleibt sie deutsch, bis du umstellst.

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

Rechts unter **Speicherort** steht der Ordner des ausgewählten Bildes. **Im Finder** zeigt die Datei im Finder, **In DCIM Toolbox** öffnet ihren Ordner in der Ordneransicht.

## Ordner und Laufwerke ansehen

Unter **Ordner** siehst du die Dateien so, wie sie auf der Festplatte liegen.

1. Klicke links oben auf **Ordner**. DCIM Toolbox zeigt den Ordner, den du zuletzt geöffnet hattest.
2. Klicke unter **Laufwerke** auf ein Laufwerk. Externe Festplatten und Netzlaufwerke erscheinen, solange sie verbunden sind. Beim Startlaufwerk öffnet DCIM Toolbox deinen Benutzerordner.
3. Klicke im Baum darunter auf einen Ordner.

Mit **Datei → Ordner öffnen …** wählst du einen Ordner über das gewohnte Fenster des Mac aus. Im Finder kannst du Bilder, Videos und Ordner auch mit einem Rechtsklick und **Öffnen mit** in DCIM Toolbox öffnen.

Das Häkchen **Unterordner einbeziehen** zeigt auch die Bilder aller Unterordner. Wechselst du das Laufwerk, wird es wieder entfernt, damit DCIM Toolbox nicht die ganze Platte durchsucht.

Versteckte Dateien und Dateien, die DCIM Toolbox nicht kennt, werden nicht angezeigt.

### Welche Dateien DCIM Toolbox kennt

- **Bilder:** unter anderem JPEG, PNG, HEIC, AVIF, JPEG XL, WebP, GIF und BMP
- **Dokumente:** PSD, TIFF und PDF
- **RAW:** die Formate vieler Kameras, siehe [RAW-Dateien](#raw-dateien)
- **Videos:** unter anderem MP4 und MOV, siehe [Videos](#videos)

## Ordner zur Bibliothek hinzufügen

In der Ordneransicht siehst du immer einen Ordner. Die **Bibliothek** fasst mehrere Ordner zusammen. Erst dort gibt es Zeitleiste, Personen, Orte, Karte, Duplikate, vorgeschlagene Schlagwörter und die Suche nach Bildinhalten.

Ist die Bibliothek noch leer, klicke links oben auf **Bibliothek** und dann auf **Ordner hinzufügen …**. Weitere Ordner nimmst du so auf:

1. Öffne den Ordner unter **Ordner**.
2. Klicke unten links auf **Zur Bibliothek hinzufügen**. Du findest den Befehl auch mit einem Rechtsklick auf den Ordner.
3. Beantworte die Frage [„Ist das dein Archiv?“](#ist-das-dein-archiv).

Im Ordnerbaum haben Ordner der Bibliothek ein Häkchen im Symbol. Alle Unterordner gehören automatisch dazu. Lag ein Unterordner schon in der Bibliothek, geht er im neuen Ordner auf. Nimmst du ein ganzes Laufwerk oder deinen Benutzerordner auf, fragt DCIM Toolbox vorher nach.

Danach erfasst DCIM Toolbox die Bilder im Hintergrund. Unten rechts steht zuerst kurz „Prüfe Bibliothek …“. Dabei sieht DCIM Toolbox nach, welche Dateien neu oder verändert sind oder noch ausgewertet werden müssen. Danach zählt die Anzeige nur diese, zum Beispiel „Einlesen: 312 von 1.250“. Bereits erfasste Dateien werden nicht neu eingelesen. Anschließend legt DCIM Toolbox noch fehlende Miniaturen an, die Anzeige zeigt dann zum Beispiel „Miniaturen: 4.800 von 12.000“. Beim ersten Abgleich nach dem Update auf 0.28.0 dauert das eine Weile, danach geht es schnell. Ist nichts zu tun, verschwindet die Anzeige. Mit **Anhalten** unterbrichst du. Beim nächsten Start geht es dort weiter, wo noch etwas fehlt.

Unter **Alle Medien** erscheinen neue Bilder schon nach der Prüfung. Hast du dort etwas ausgewählt oder nach unten gescrollt, wartet DCIM Toolbox damit bis zum Ende, damit sich nichts verschiebt.

### Ist das dein Archiv?

Ein Archiv ist ein Ordner mit fester Ordnung, zum Beispiel nach Jahr und Monat. Die App prüft dort, ob alles richtig liegt, und sortiert Neues ein. Deshalb fragt sie beim Hinzufügen, egal auf welchem Weg:

- **Nur Bibliothek** nimmt den Ordner auf, mehr nicht. Die übrigen Felder spielen dann keine Rolle. Zum Archiv machst du ihn bei Bedarf später, siehe [Archive in der Seitenleiste](#archive-in-der-seitenleiste).
- **Als Archiv hinzufügen** nimmt ihn auf und registriert ihn als Archiv mit der Ordnung, die im Fenster steht. Geht das nicht, etwa weil das Laufwerk mit exFAT formatiert ist, nennt die App den Grund. In der Bibliothek ist der Ordner dann trotzdem.
- **Abbrechen** ändert nichts.

Solange „Ordnung wird erkannt …“ dasteht, sieht sich die App Ordner und Dateinamen an, ohne die Dateien zu öffnen. Bei großen Beständen genügt ihr eine Stichprobe. Danach trägt sie die Ordnung ein und nennt den Anteil der Dateien, die dazu passen. Passen weniger als 60 %, erkennt sie keine Ordnung. Im Feld **Ordnermuster** steht dann das zuletzt unter **Dateien organisieren** benutzte Muster; prüfe es und ändere es, wenn nötig. Als Inbox schlägt sie einen Ordner vor, der direkt im gewählten liegt und `Inbox`, `Import` oder `Eingang` heißt, auch mit Unterstrich davor, sonst `Inbox`. Was du bis dahin selbst geändert hast, Ordnung oder Inbox, überschreibt sie nicht. Auch das Kästchen **Dateinamen prüfen** setzt sie nie von selbst. Was die Felder bedeuten, steht unter [Archiv prüfen](#archiv-prüfen).

Die Frage entfällt, wenn der Ordner schon ein Archiv ist, in einem liegt oder eines enthält.

### Ordner verwalten oder entfernen

1. Wähle **Datei → Bibliotheksordner …**.
2. Mit **Ordner hinzufügen …** nimmst du einen Ordner auf, auch hier fragt die App nach dem [Archiv](#ist-das-dein-archiv). Mit **Entfernen** nimmst du den markierten Ordner heraus.
3. Klicke auf **Fertig**.

Entfernst du einen Ordner, bleiben die Dateien und deine Angaben dazu erhalten. Sie erscheinen nur nicht mehr in den meisten Bereichen der Bibliothek. Ist der Ordner ein [Archiv](#archive-in-der-seitenleiste), bleibt er das und steht weiter in der Seitenleiste.

### Neue Bilder erfassen

DCIM Toolbox gleicht die Bibliothek bei jedem Start ab, solange du das nicht ausschaltest. Hast du während der Arbeit Bilder in einen Bibliotheksordner kopiert, wähle **Datei → Bibliothek neu abgleichen**.

Ob etwas fehlt, siehst du in der Ordneransicht: Öffnest du einen Ordner der Bibliothek und liegen darin oder in seinen Unterordnern neue Dateien, steht oben zum Beispiel **12 neue Dateien aufnehmen**. Ein Klick gleicht die Bibliothek neu ab. Veränderte Dateien meldet der Knopf nicht, die findet erst der Abgleich.

Soll der Start die Festplatte nicht belasten, etwa weil gerade eine Synchronisation oder eine Sicherung läuft, entferne das Häkchen bei **Datei → Bibliothek beim Start abgleichen**. Die App zeigt dann, was sie schon kennt. Neue und geänderte Dateien liest sie erst, wenn du **Bibliothek neu abgleichen** wählst; ein angehaltenes Einlesen macht dort weiter, wo es war. Einen laufenden Abgleich hältst du unten rechts mit **Anhalten** an.

Wird ein Laufwerk beim Einlesen getrennt, schließe es wieder an und wähle **Bibliothek neu abgleichen**. DCIM Toolbox liest dann, was noch fehlt, auch die Datei, bei der es passiert ist.

Neu gefundene Bilder erscheinen unter **Alle Medien** von allein. Deine Auswahl und die Sortierung bleiben dabei erhalten.

### Erst einlesen, später mit KI auswerten

Hast du [KI-Modelle](#ki-modelle-und-ortsdaten-laden) geladen, wertet der Abgleich damit jede Datei gleich mit aus. Das kostet den größten Teil der Zeit. Bei einer großen Bibliothek kannst du die Fotos zuerst nur aufnehmen und die KI später Ordner für Ordner laufen lassen.

1. Öffne **Datei → KI beim Abgleich** und entferne die Häkchen bei **Gesichter erkennen**, **Schlagwörter vorschlagen** und **Bildinhalte für die Suche**. Jedes gilt für sich. Läuft gerade ein Abgleich, setzt er mit der neuen Auswahl neu an. Fertige Dateien liest er nicht noch einmal.
2. Lass den Abgleich durchlaufen. Aufnahmedaten, Miniaturen, Schärfe und Ortsnamen entstehen weiterhin.
3. Klicke in der Bibliothek rechts auf einen Ordner, ein Archiv oder in der **Zeitleiste** auf ein Jahr oder einen Monat. Unter **Mit KI auswerten** wählst du **Alles** oder einen einzelnen Schritt.

Unten rechts steht dann „Auswerten: … von …“. Das geht auch, wenn die Häkchen gesetzt sind, etwa um einen Ordner vorzuziehen: Ein laufender Abgleich macht dafür Platz und danach weiter. Wählst du mehrere Ordner, kommen sie nacheinander dran. **Anhalten** beendet alles, auch was noch wartet.

- Schon Ausgewertetes überspringt DCIM Toolbox. Ein Ordner lässt sich deshalb gefahrlos mehrmals wählen.
- Erkenne Gesichter vor den Schlagwörtern, wenn du beides einzeln machst. Vorschläge wie „Person“ stützen sich darauf.
- Geschlossene Augen gehören zu **Gesichter erkennen**.
- In der Zeitleiste stehen nur Dateien, deren Aufnahmedaten schon eingelesen sind, und keine aus der Inbox. Ein Ordner enthält alle Dateien, die der Katalog schon kennt.
- Setzt du ein Häkchen wieder, holt der nächste Abgleich alles Fehlende nach.

## Die Bibliothek benutzen

DCIM Toolbox startet mit der Bibliothek. Aus der Ordneransicht kommst du mit einem Klick links oben auf **Bibliothek** zurück. Du siehst dann die Ansicht, die links markiert ist, sonst **Alle Medien**.

![Bibliothek mit Navigation links und den Angaben zu einem ausgewählten Foto rechts](bilder/bibliothek.png)

| Eintrag | Inhalt |
|---|---|
| Alle Medien | Alle Bilder und Videos der Bibliothek als [Zeitleiste](#alle-medien-als-zeitleiste), neueste zuerst. Ohne die [Inbox](#archive-in-der-seitenleiste) eines Archivs |
| Import | Nur mit einem Archiv: die [Inbox](#import), also was noch auf das Einsortieren wartet |
| Favoriten | Alles mit 4 oder 5 Sternen |
| An diesem Tag | Aufnahmen vom heutigen Datum aus früheren Jahren |
| Karte | Fotos mit GPS-Daten auf der Weltkarte |
| Sammlungen | Deine Sammlungen, auch ineinander verschachtelt |
| Erkunden | Zum Aufklappen: **Personen** mit **Unbekannte**, **Orte**, **Schlagwörter** mit **Vorschläge**, **Kameras** und **Bildprofile** |
| Aufräumen | Zum Aufklappen: **Bitgleiche Dateien**, **Fast gleiche Bilder**, **Unscharf** und **Augen zu** |
| Ordner | Deine Bibliotheksordner nach Laufwerk, wächst beim Einlesen laufend mit, dazu deine [Archive](#archive-in-der-seitenleiste) |
| Zeitleiste | Jahre und Monate zum Aufklappen, wächst beim Einlesen laufend mit |

Bis 0.20 standen Personen, Orte, Schlagwörter, Kameras und Bildprofile einzeln in der Liste, ebenso **Duplikate** und **Aussortieren**. Sie liegen jetzt unter **Erkunden** und **Aufräumen**.

Einträge mit einem kleinen Pfeil lassen sich aufklappen. Neben vielen Einträgen steht, wie viele Dateien dazugehören.

### Alle Medien als Zeitleiste

Unter **Alle Medien** stehen die Fotos und Videos nach Monaten gegliedert, über jedem Monat eine Überschrift wie „April 2026“. Rechts ersetzt eine Leiste mit den Jahren den Scrollbalken:

- Fährst du mit der Maus über die Leiste, zeigt sie den Monat an dieser Stelle.
- Ein Klick springt dorthin. Hältst du die Maustaste gedrückt und ziehst, läufst du schnell durch die Jahre.
- Der Strich in der Leiste zeigt, wo du gerade bist. Liegen Jahre zu dicht, steht dort nur ein Punkt. Das Jahr ganz unten steht immer da.

Die Gliederung gilt, solange nach **Aufnahmedatum** sortiert ist. Der Pfeil daneben dreht die Richtung um, dann stehen die ältesten Monate oben. Wählst du eine andere Sortierung, zeigt **Alle Medien** ein Raster ohne Monate, wie die übrigen Ansichten.

Liegt ein Bibliotheksordner tiefer, stehen die Ordner darüber grau im Baum, zum Beispiel „Aufnahmen“ und „2026“ über „09“. Sie gehören nicht zur Bibliothek und haben deshalb keine Zahl. Ein Klick klappt sie auf, mit einem Rechtsklick und **Zur Bibliothek hinzufügen** nimmst du sie auf. Es sind höchstens drei Ebenen. „…/“ vor einem Namen heißt, dass darüber Ordner ausgelassen sind; den ganzen Pfad zeigt der Hinweis unter dem Mauszeiger. In deinem Benutzerordner beginnt der Baum erst mit dem, was darin liegt.

Ein Laufwerk mit dem Zusatz „(nicht verbunden)“ oder ein Ordner mit „(nicht erreichbar)“ ist gerade nicht da. Seine Fotos und Videos fehlen so lange im Raster. Schließe das Laufwerk an. Deine Angaben bleiben erhalten.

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

DCIM Toolbox zeigt bis zu 200 Bilder, die besten Treffer zuerst. Weil sie immer die ähnlichsten Bilder zeigt, passen die hinteren Treffer oft nicht mehr.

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
| `ort:` | `ort:hamburg` | Ort, Stadtteil, Region oder Land enthält den Text |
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

Kennt DCIM Toolbox ein Feld nicht, etwa `iso:800`, oder passt der Wert nicht, etwa `sterne:9`, sucht die App nicht und zeigt dir einen Hinweis mit allen Feldern. Nach ISO, Blende, Brennweite, Dauer und Auflösung kannst du noch nicht suchen.

Alle Felder außer `profil:` gelten auch für Videos. Weil DCIM Toolbox in Videos keine Gesichter sucht, findet `ist:augen-zu` nur Fotos und `person:` ein Video nur, wenn du die Person dort [von Hand eingetragen](#jemanden-von-hand-eintragen) hast.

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

DCIM Toolbox nimmt das Aufnahmedatum aus der Datei. Fehlt es, nimmt sie das Datum aus dem Dateinamen, zum Beispiel bei `IMG-20240820-WA0000.jpg`. Steht auch dort keines, zählt das Änderungsdatum der Datei.

## Bewerten, markieren und Sammlungen anlegen

Wähle ein oder mehrere Bilder aus. Alle Angaben gelten für die ganze Auswahl. Du kannst das auch mit Bildern tun, die nicht in der Bibliothek liegen.

DCIM Toolbox speichert diese Angaben im Katalog und nicht in den Bilddateien. Über [XMP-Begleitdateien](#xmp-begleitdateien-abgleichen) kannst du Sterne, Farben, Schlagwörter und [Bildtexte](#bildtexte) mit anderen Programmen austauschen.

Wird ein Laufwerk getrennt, während seine Fotos und Videos noch im Raster stehen, kannst du ihnen weiter Angaben geben, sofern DCIM Toolbox sie schon erfasst hat. Lädst du die Ansicht neu, fehlen sie dort, bis das Laufwerk wieder verbunden ist. Was du eingetragen hast, bleibt gespeichert. Nur die [XMP-Begleitdateien](#xmp-begleitdateien-abgleichen) musst du danach selbst nachholen.

### Sterne und Farben

- Drücke eine Taste von 1 bis 5 oder klicke rechts auf einen Stern. 0 entfernt die Bewertung.
- Drücke Cmd und eine Taste von 1 bis 5 oder klicke rechts auf einen Farbpunkt. Cmd und 0 entfernt die Farbe.

Die Farben sind **Rot**, **Gelb**, **Grün**, **Blau** und **Violett**. Was sie bedeuten, bestimmst du selbst. Ein zweiter Klick auf den gesetzten Stern oder Farbpunkt nimmt ihn zurück.

### Schlagwörter

1. Tippe rechts unter **Schlagwörter** in das Feld, zum Beispiel „Urlaub, Meer“. Das Komma trennt mehrere Schlagwörter.
2. Drücke Enter.

Das kleine Kreuz entfernt ein Schlagwort von allen ausgewählten Bildern. Enthält die Datei noch nicht übernommene Schlagwörter aus einem anderen Programm, auch in einer XMP-Datei daneben, bietet DCIM Toolbox einen Knopf wie „3 Schlagwörter aus der Datei übernehmen“ an.

Unter **Bibliothek → Schlagwörter** öffnet ein Klick auf eine Kachel alle zugehörigen Bilder. **Zurück** oben oder Cmd + [ führt wieder zur Übersicht.

DCIM Toolbox kann dir auch passende Schlagwörter [vorschlagen](#schlagwörter-vorschlagen-lassen).

### Bildtexte

Unter den Schlagwörtern steht rechts der Abschnitt **Bildtexte** mit den Feldern **Titel**, **Überschrift**, **Beschreibung**, **Ersteller**, **Copyright** und **Anlass**. Titel und Überschrift kannst du getrennt vergeben, zum Beispiel „Hafen 03“ als Titel und „Die erste Fähre legt ab“ als Überschrift.

1. Klicke in ein Feld und tippe den Text.
2. Drücke Enter oder klicke woanders hin. Der Text gilt dann für alle ausgewählten Bilder.

Klicke auf **IPTC Core** oder **IPTC Extension**, um weitere Felder aufzuklappen.

- Unter **IPTC Core** findest du etwa Alternativtext, Bildnachweis, Kontaktdaten und Nutzungsbedingungen.
- Unter **IPTC Extension** kannst du zum Beispiel den Aufnahmeort und die abgebildeten Orte getrennt beschreiben. Trägst du bei **IPTC-Bewertung** einen Wert von 0 bis 5 ein, setzt du damit auch die Sterne. Eine 0 entfernt die Sterne.
- Steht im Feld „Mit Semikolon trennen“, kannst du mehrere Werte eingeben, etwa zwei Namen unter **Ersteller**. Prüfe Codes und Formate selbst. DCIM Toolbox prüft die Angaben nicht auf Einhaltung des IPTC-Standards.
- Für zusammengehörende Angaben öffnest du mit **Hinzufügen …** oder **Bearbeiten** ein eigenes Fenster. Unter **Abgebildete Orte** kannst du etwa Stadt und Land eintragen und mit **Weiterer Eintrag** einen zweiten Ort ergänzen. **Eintrag entfernen** löscht die Angaben zu einem Ort. Bestätige mit **Übernehmen**.

Bei **Ersteller**, **Copyright** und **Anlass** schlägt DCIM Toolbox beim Tippen vor, was du schon einmal vergeben hast. Leerst du ein Feld, ist der Text gelöscht, auch wenn er in der Datei steht.

Hast du mehrere Bilder ausgewählt, steht im Feld nur ein Text, den alle gemeinsam haben. Sonst steht dort grau „Verschieden“. Tippst du dann etwas, fragt DCIM Toolbox zuerst, ob sie den Text bei allen ersetzen soll, und nennt ein Beispiel für das, was bisher dasteht. Mit **Nein** bleibt alles, wie es war.

Nach dem Update auf 0.22.0 liest DCIM Toolbox die zusätzlichen Felder beim nächsten Abgleich ein. Eigene Einträge bleiben erhalten.

Texte, die schon in der Datei stehen, liest DCIM Toolbox beim Abgleich: aus den EXIF-, IPTC- und XMP-Angaben und aus einer XMP-Datei daneben, etwa `foto.xmp` oder `foto.jpg.xmp` von Lightroom. Die XMP-Datei geht vor, denn dort stehen meist die zuletzt bearbeiteten Angaben. Bei mehrsprachigen XMP-Texten übernimmt DCIM Toolbox die Standardfassung (`x-default`) oder, wenn sie fehlt, die erste Fassung. Nur diese eine Fassung gelangt als `x-default` in exportierte Bilder. Bei Videos liest DCIM Toolbox Titel, Beschreibung, Ersteller und Copyright aus dem Video und eine XMP-Datei daneben.

Deine Änderungen stehen im Katalog. Die Originale bleiben unverändert. Andere Programme sehen deine Bildtexte in [XMP-Begleitdateien](#xmp-begleitdateien-abgleichen) oder in [exportierten Kopien](#aufnahmeort-und-andere-angaben). Suchen kannst du sie mit [Feldern](#mit-feldern-suchen) wie `ersteller:` oder `text:`. Frühere Suchen mit `fotograf:` und `photographer:` funktionieren weiterhin.

Nach dem Update auf 0.20.0 liest der erste Abgleich die Angaben aller Dateien einmal neu. Bei großen Bibliotheken dauert das eine Weile.

### IPTC-Vorlagen

Wiederkehrende Angaben wie das Copyright für einen Auftrag kannst du für mehrere Fotos und Videos auf einmal eintragen.

1. Wähle die Dateien aus und öffne **Bearbeiten → IPTC-Vorlagen …**. Im Raster findest du den Befehl auch mit einem Rechtsklick auf die Auswahl.
2. Wähle unter **Vorlage** eine gespeicherte Vorlage oder **Neue Vorlage**. Fülle nach Bedarf **Ersteller**, **Copyright**, **Kontaktdaten** und **Nutzungsbedingungen** aus. Was du leer lässt, bleibt in der Auswahl unverändert.
3. Klicke auf **Vorschau**. Die **IPTC-Vorschau** zeigt die Zahl der betroffenen Dateien und wie viele vorhandene Angaben ersetzt werden. Unter jedem Dateipfad siehst du die geänderten Felder mit **Vorher** und **Nachher**.
4. Prüfe besonders die **Kontaktdaten**. Sie gelten zusammen als ein Feld. Steht in der Vorlage nur die E-Mail-Adresse, ersetzt sie den gesamten bisherigen Kontakt einschließlich der Telefonnummer. Mit **Abbrechen** bleibt alles beim Alten.
5. Klicke auf **Vorlage anwenden**. DCIM Toolbox speichert die Änderungen im Katalog. Hast du **XMP bei Änderungen automatisch schreiben** eingeschaltet, überträgt die App die geänderten Felder auch in die [XMP-Begleitdateien](#xmp-begleitdateien-abgleichen). Die Originale bleiben unverändert.

Steht danach „Die Bildtexte haben sich geändert. Öffne die Vorschau erneut.“, hat DCIM Toolbox nichts ersetzt. Das passiert zum Beispiel, wenn du eine Datei im Finder verschoben hast und ihre früheren Bildtexte erst jetzt wiedergefunden wurden. Die neue Vorschau zeigt sie.

**Vorlagen verwalten.** Du kannst die Vorlage auch ohne Dateiauswahl speichern. Gib einen **Vorlagennamen** ein und klicke auf **Vorlage speichern**. Bei einem bereits vergebenen Namen fragt DCIM Toolbox vor dem Ersetzen nach. Zum Entfernen wählst du die Vorlage aus, klickst auf **Löschen** und bestätigst die Rückfrage. Bereits angewendete Bildtexte bleiben erhalten.

Die Vorlagen stehen in den Einstellungen und gehören zur [Katalogsicherung](#datensicherung). Für eine einmalige Änderung kannst du direkt zur **Vorschau** gehen, ohne die Vorlage zu speichern. In einem [Workflow](#bedingungen-und-verschieben) wendest du eine gespeicherte Vorlage mit dem Baustein **IPTC-Vorlage anwenden** an.

### XMP-Begleitdateien abgleichen

Eine XMP-Begleitdatei liegt im selben Ordner wie das Foto oder Video. So können Programme Angaben austauschen, ohne das Original zu verändern. Beim ersten Abgleich nach dem Update auf 0.23.0 und beim Aufnehmen neuer Dateien liest DCIM Toolbox auch Sterne, Farben und Schlagwörter ein. Vorhandene Sterne und Farben bleiben erhalten. Für spätere Änderungen aus anderen Programmen kannst du die Begleitdatei gezielt einlesen.

Wähle ein oder mehrere Fotos oder Videos aus und öffne **Bearbeiten**.

- **XMP-Begleitdateien schreiben …** überträgt Sterne, Farbe, Schlagwörter und Bildtexte aus dem Katalog. DCIM Toolbox legt bei Bedarf eine Begleitdatei an. Andere Angaben darin, etwa Entwicklungseinstellungen, bleiben erhalten.
- **XMP-Begleitdateien einlesen …** übernimmt die Angaben aus der Begleitdatei in den Katalog. Schlagwörter kommen zu den vorhandenen hinzu. Felder, die in der Begleitdatei fehlen, bleiben im Katalog erhalten. Bei Farben erkennt DCIM Toolbox die deutschen und englischen Namen ihrer fünf Farben.
- **XMP bei Änderungen automatisch schreiben** ist anfangs aus. Schaltest du es ein, schreibt DCIM Toolbox bei einer Änderung jeweils das betroffene Feld. Änderst du zum Beispiel den Titel, bleiben die Schlagwörter in der Begleitdatei unverändert. Für bereits vorhandene Angaben nutze **XMP-Begleitdateien schreiben …**.

Ist das Laufwerk nicht verbunden, kann DCIM Toolbox keine Begleitdatei schreiben. Beim automatischen Schreiben erscheint dann eine Fehlermeldung, deine Angabe steht trotzdem im Katalog. Die App holt das nicht von selbst nach: Schließe das Laufwerk an, wähle die Dateien aus und nimm **XMP-Begleitdateien schreiben …**.

Bevor abweichende Werte ersetzt werden, fragt DCIM Toolbox nach. **Ja** übernimmt die Änderungen für diese Datei, **Nein** überspringt sie und **Abbrechen** überspringt auch den Rest der Auswahl. Bereits übernommene Änderungen bleiben bestehen. Die Statusleiste zeigt das Ergebnis. Warte vor dem Beenden, bis der Abgleich fertig ist.

**Welche Datei gehört wozu?** Bei einem einzelnen RAW wie `Hafen.NEF` entsteht `Hafen.xmp`, bei anderen Formaten etwa `Hafen.jpg.xmp` oder `Hafen.mov.xmp`. Eine vorhandene Begleitdatei mit vollständigem Dateinamen hat Vorrang. Liegen `Hafen.NEF` und `Hafen.jpg` im selben Ordner, kann DCIM Toolbox eine gemeinsame `Hafen.xmp` einlesen. Schreibst du zum ersten Mal eine Änderung für das RAW, übernimmt DCIM Toolbox den Inhalt der gemeinsamen Datei samt Entwicklungseinstellungen in `Hafen.NEF.xmp`. Nur die geänderten Felder werden angepasst. Bevor DCIM Toolbox abweichende Werte ersetzt, fragt sie nach. Für das JPEG funktioniert das genauso mit `Hafen.jpg.xmp`. Die gemeinsame `Hafen.xmp` bleibt unverändert. Mehr dazu unter [Sprachnotizen und XMP-Dateien](#sprachnotizen-und-xmp-dateien).

Manche Programme lesen XMP-Begleitdateien nur bei RAW-Dateien. Prüfe bei JPEGs und Videos, ob das andere Programm die Angaben übernimmt.

Unlesbare Begleitdateien, symbolische Links und XMP-Dateien über 4 MB meldet DCIM Toolbox beim manuellen Abgleich als Fehler. Auch wenn beim Schreiben mehrere Begleitdateien gleich gut passen oder ein Feld unbekannte Zusatzangaben enthält, kann DCIM Toolbox die Änderung ablehnen.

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

Neben **Bewertung filtern**, **Zu Sammlung hinzufügen** und **Schlagwort setzen** gibt es vier weitere Bausteine:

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
- **Ins Archiv einsortieren** legt die Dateien nach der Ordnung deines Archivs ab, siehe
  [Ins Archiv einsortieren](#ins-archiv-einsortieren).
- **IPTC-Vorlage anwenden** setzt bei Fotos und Videos Ersteller, Copyright, Kontaktdaten und Nutzungsbedingungen aus
  einer [IPTC-Vorlage](#iptc-vorlagen), die du unter **Bearbeiten → IPTC-Vorlagen …** angelegt hast. Ein anderer
  vorhandener Wert wird dabei ersetzt, Felder mit dem Wert der Vorlage bleiben unberührt. Willst du vorhandene Angaben
  behalten, stell einen Filter davor, etwa „NICHT Bildtext Copyright ausgefüllt“. Der Baustein merkt sich die Werte
  beim Auswählen. Änderst oder löschst du die Vorlage später, bleibt der Workflow, wie er war, und hinter dem Namen
  steht „(wie gespeichert)“, bis du die Vorlage neu auswählst. Die Vorschau nennt, wie viele Dateien sich ändern und
  wie oft jedes Feld. **IPTC-Änderungen anzeigen …** zeigt je Datei den alten und den neuen Wert.

Die Vorschau nennt, wie viele Dateien verschoben werden, wie viele schon richtig liegen und wie viele liegen bleiben,
weil eine Angabe wie das Aufnahmedatum fehlt oder keine Regel passt. **Ziele anzeigen …** zeigt den Zielbaum.
Überschrieben wird nie etwas, ein belegter Name bekommt „(2)“. Sterne, Schlagwörter, Sammlungen, XMP-Dateien,
Sprachnotizen und Entwicklungen aus ART ziehen mit. Ein Workflow kann nur einmal verschieben. Für das Ordnermuster
liest DCIM Toolbox beim ersten Mal die Aufnahmedaten aus den Dateien, bei vielen Dateien dauert die Vorschau dann
einige Sekunden.

Für einen ganzen Ordner oder eine Sammlung geht es schneller: Klicke links in der Bibliothek mit der rechten Maustaste
darauf und wähle **Workflow für diesen Ordner …** oder **Workflow für diese Sammlung …**. Dann sind alle Fotos und
Videos darin ausgewählt, bei einem Ordner samt Unterordnern. Läuft gerade ein Workflow, warte, bis er fertig ist.

Der Katalog speichert den Ablauf und seine Einstellungen. Die Auswahl der Dateien kommt beim Öffnen von **Workflows**
aus der Ansicht, aus der du wechselst. Die Aktionen schreiben in den Katalog. Sammlungen und Schlagwörter lassen die
Begleitdateien auch bei eingeschalteter XMP-Automatik unverändert. Eine IPTC-Vorlage schreibt wie unter
**Bearbeiten → IPTC-Vorlagen …** auch in die XMP-Dateien, wenn die XMP-Automatik eingeschaltet ist. Sonst ändern nur
**In Ordner verschieben** und **Ins Archiv einsortieren** etwas auf der Festplatte: Sie verschieben die Dateien samt
Begleitdateien, ihr Inhalt bleibt gleich. Die Bilddateien selbst bleiben immer unverändert.

## Schlagwörter vorschlagen lassen

DCIM Toolbox kann erkennen, was auf deinen Fotos und in deinen Videos zu sehen ist, und dafür Schlagwörter vorschlagen, zum Beispiel „Hund“, „Strand“ oder „Geburtstag“. **Die App vergibt nie eines von selbst.** Ein Schlagwort entsteht erst, wenn du einen Vorschlag übernimmst.

### Vorschläge einschalten

1. Wähle **Datei → KI-Modelle und Ortsdaten …**.
2. Hake **Schlagwörter vorschlagen** an und klicke auf **Herunterladen**. Das Paket ist 873 MB groß.
3. Klicke auf **Schließen**, sobald „vorhanden“ daneben steht.

Danach wertet DCIM Toolbox deine Bibliothek im Hintergrund aus. Bei großen Bibliotheken dauert das beim ersten Mal: Gemessen wurden gut 1,5 Minuten für 265 Dateien auf einem Mac mit M5 Pro. Unten rechts siehst du den Fortschritt. Du kannst weiterarbeiten oder mit **Anhalten** unterbrechen. Beim nächsten Start macht DCIM Toolbox dort weiter. Später wertet es nur noch neue und geänderte Dateien aus.

Bringt ein Update neue Begriffe mit, wie Version 0.5.0, wertet der nächste Abgleich alle Dateien einmal neu aus. Offene Vorschläge werden dabei ersetzt. Was du übernommen oder verworfen hast, bleibt.

Vorschläge gibt es nur für Dateien in der Bibliothek, und zwar für Fotos, RAW-Dateien und Videos. PDF, TIFF und PSD wertet DCIM Toolbox nicht aus. Bei Videos sieht es sich fünf Bilder an, die über die Länge verteilt sind.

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

**Person** und **Personen** sagen nicht, wer zu sehen ist. Namen kommen weiter von der [Personenerkennung](#personen). Hast du das Paket „Gesichtserkennung“ geladen, zählt DCIM Toolbox auf Fotos auch die gefundenen Gesichter mit. Bei Videos verlässt sie sich allein auf das Modell. Eine und mehrere Personen kann sie verwechseln.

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
- DCIM Toolbox schlägt nur aus einer festen Liste von rund 350 Begriffen vor. Eigene Schlagwörter lernt sie nicht.
- Wechselst du die Sprache, werden übernommene Schlagwörter nicht übersetzt. Auf Deutsch übernommen heißt es weiter „Hund“, neue Vorschläge heißen auf Englisch „Dog“. Das sind zwei verschiedene Schlagwörter.
- Solange ein Vorschlag offen ist, findet ihn das Feld **Name, Ort, Schlagwort** nicht.
- Die Auswertung läuft auf deinem Mac. Deine Fotos und Videos werden nicht hochgeladen.
- Einen Schalter zum Abschalten gibt es zurzeit nicht. Ohne das Paket wertet DCIM Toolbox nichts aus.

## Personen

Die Personenerkennung braucht das Paket „Gesichtserkennung“ und mindestens einen Bibliotheksordner. Gesichter sucht DCIM Toolbox in Fotos und RAW-Dateien, nicht in Videos, TIFF, PSD und PDF.

### Wie eine Person entsteht

Findet DCIM Toolbox **mindestens drei ähnliche Gesichter**, legt die App daraus von allein eine Person an. Sie heißt zunächst „Unbenannt“. Alle übrigen Gesichter stehen unter **Erkunden → Personen → Unbekannte**. Auch sie kannst du benennen, selbst wenn es nur ein Bild gibt.

### Personen benennen

1. Klicke in der Bibliothek unter **Erkunden** auf **Personen** oder **Unbekannte**.
2. Klicke auf den **Stift** am Gesicht.
3. Tippe den Namen ein oder wähle einen vorhandenen aus und bestätige.

Hast du ein unbekanntes Gesicht benannt, ordnet DCIM Toolbox ähnliche freie Gesichter gleich mit zu. Ein Doppelklick auf eine Person zeigt ihre Bilder. Dort kannst du sie mit **Person benennen …** ebenfalls benennen. **Zurück** oben oder Cmd + [ führt wieder zur Übersicht, aus der du gekommen bist, ebenso bei Unbekannten und Ignorierten.

### Dieselbe Person steht zweimal da

Gib beiden denselben Namen. **Derselbe Name legt sie zusammen.** Achte auf die genaue Schreibweise, auch bei Groß- und Kleinbuchstaben.

Du kannst auch mehrere Personen mit gedrückter Cmd-Taste auswählen und nach einem Rechtsklick zum Beispiel **2 Personen zusammenlegen** wählen. Das lässt sich nicht mit einem Klick rückgängig machen.

### Fremde ignorieren

![Unbekannte Gesichter, zwei davon sind zum Ignorieren ausgewählt](bilder/unbekannte.png)

1. Klicke auf **Personen → Unbekannte**.
2. Klicke nacheinander auf die Gesichter, die dich nicht interessieren. Du brauchst keine Zusatztaste. Ein zweiter Klick wählt ein Gesicht wieder ab.
3. Klicke oben auf den Knopf mit der Anzahl, zum Beispiel **2 ignorieren**.

**Alle ignorieren …** blendet nach einer Rückfrage alle übrigen Unbekannten aus. Benenne vorher, wen du kennst. DCIM Toolbox zeigt höchstens 200 unbekannte Gesichter auf einmal, der Befehl gilt aber für alle.

Ignorierte bleiben auch auf neuen Fotos ausgeblendet, wenn DCIM Toolbox sie dort wiedererkennt.

### Ignorierte zurückholen

1. Klicke unter **Unbekannte** oben rechts auf **Ignorierte** mit der Anzahl dahinter.
2. Wähle die Gesichter durch Anklicken aus.
3. Klicke auf den Knopf, der nun zum Beispiel **2 zurückholen** heißt.

Sie stehen danach wieder bei den Unbekannten. Kennst du jemanden doch, kannst du ihn auch gleich mit dem Stift benennen. **Zu den Unbekannten** führt zurück.

### Jemanden von Hand eintragen

Manche Gesichter erkennt DCIM Toolbox nicht, etwa von hinten oder sehr klein.

1. Wähle genau ein Bild aus.
2. Klicke rechts unter **Personen** auf **Person hinzufügen …**. Gibt es auf dem Bild schon Personen oder erkannte Gesichter, heißt der Knopf **Weitere Person hinzufügen …**.
3. Gib den Namen ein.

Für ein erkanntes, noch unbekanntes Gesicht steht dort außerdem der Knopf **Wer ist das?**.

### Eine falsche Zuordnung lösen

- In der Einzelansicht: Klicke auf den Rahmen und wähle zum Beispiel **Das ist nicht Mia**.
- In den Bildern einer Person: Wähle die falschen Bilder aus und wähle nach einem Rechtsklick **Das ist nicht diese Person**.

Das Gesicht steht danach bei den Unbekannten. DCIM Toolbox ordnet es nicht mehr von allein zu. Du kannst es selbst richtig benennen. Hattest du die Person von Hand eingetragen, entfernt der zweite Weg nur diesen Eintrag.

### Eine Person ausblenden

Klicke unter **Personen** mit der rechten Maustaste auf die Person und wähle **Ausblenden**. **Ausgeblendete wieder zeigen** im selben Menü holt alle ausgeblendeten Personen zurück.

Gibst du einem Gesicht den Namen einer ausgeblendeten Person, gehört es zu ihr, und die Person ist wieder zu sehen.

## Ein Bild groß ansehen

Öffne ein Bild mit einem Doppelklick oder mit der Leertaste. Mit Return oder Enter kannst du es im Raster [umbenennen](#dateien-umbenennen).

Die Knöpfe stehen oben wie in der Übersicht: links **Zurück** (Esc), Vorheriges und Nächstes, daneben der Dateiname, rechts Gesichter, scharfe Kanten, Zoom, Filmstreifen, Diashow und Vollbild. Bei Dateien mit mehreren Seiten und bei RAW-Dateien kommen dort die Seitenpfeile und der Knopf **RAW** dazu. Reicht der Platz nicht für den ganzen Dateinamen, verschwindet die Angabe, die wievielte Datei du siehst (etwa „3 von 20“). Ist der Name trotzdem gekürzt, zeige mit der Maus darauf, dann siehst du ihn ganz. Bei [Videos](#videos) sitzt die Leiste zum Abspielen direkt unter dem Video, oberhalb des Filmstreifens.

Sind im Raster mehrere Dateien zu sehen, zeigt der **Filmstreifen** unten die Fotos und Videos in derselben Reihenfolge. Videos erkennst du wie im Raster am kleinen Wiedergabe-Zeichen oben rechts auf der Miniatur, auch im Filmstreifen unter der Karte. Klicke auf eine Miniatur, um die Aufnahme zu öffnen. Beim Blättern scrollt der Streifen mit und markiert die aktuelle Aufnahme. Mit **Filmstreifen ein- oder ausblenden** oben neben der Diashow schaltest du ihn aus und wieder ein. Im Vollbild bleibt er verborgen.

Ziehe den Griff am oberen Rand des Filmstreifens nach oben, um die Miniaturen zu vergrößern, oder nach unten, um sie zu verkleinern. Mit der Tabulatortaste kannst du den Griff auswählen. Dann vergrößerst du den Streifen mit ↑ oder + und verkleinerst ihn mit ↓ oder −. DCIM Toolbox merkt sich die Größe. In kleinen Fenstern begrenzt die App die Höhe automatisch. Der Filmstreifen unter der Karte behält seine feste Größe.

![Einzelansicht mit Rahmen um drei Gesichter](bilder/einzelansicht.png)

- Mit den Pfeiltasten blätterst du.
- Mit dem Mausrad, der Zoomgeste oder den Tasten + und − zoomst du. Z oder ein Doppelklick wechselt zwischen eingepasst und 100 %.
- Ein vergrößertes Bild verschiebst du mit gedrückter Maustaste oder auf dem Trackpad mit zwei Fingern. Zweimal mit zwei
  Fingern tippen wechselt wie der Doppelklick zwischen eingepasst und 100 %.
- In PDF- und TIFF-Dateien mit mehreren Seiten blätterst du mit Bild ↑ und Bild ↓ oder mit den Pfeilen neben der Seitenzahl.
- Esc oder Enter führt zurück zur Übersicht.

Bei Zoomstufen unter 100 % berechnet DCIM Toolbox im Hintergrund eine verkleinerte Fassung des sichtbaren
Fotoausschnitts. Das passiert beim Einpassen, beim manuellen Zoomen und beim Verschieben. Feine Linien flimmern dadurch
weniger. Das gilt auch beim Vergleich und bei der Duplikatprüfung. Bei 100 % siehst du das Foto in seiner
Originalauflösung.

Über 100 % zeigt DCIM Toolbox die Pixel scharf, ab etwa 800 % mit feinen Linien dazwischen. So erkennst du jedes
einzelne Pixel. Möchtest du lieber weich vergrößert sehen, schalte **Ansicht → Pixel beim Vergrößern scharf zeigen** aus.

Unter **Ansicht → Hintergrund im Betrachter** wählst du **Dunkel**, **Schwarz** oder **Dunkelgrau**. **Schachbrett
unter dem Bild** zeigt durchsichtige Stellen etwa in PNG-Dateien als Karomuster. Die Wahl gilt auch für den Vergleich.

Auf Bildschirmen mit großem Farbraum wie dem eines MacBook zeigt DCIM Toolbox Fotos in Display P3. Kräftige Farben,
etwa aus dem iPhone, bleiben so erhalten, und sRGB-Bilder wirken nicht zu bunt. Miniaturen, Export und Druck bleiben
bei sRGB.

Beim Blättern bereitet DCIM Toolbox die gefilterte Ansicht vor, bevor sie das eingepasste Foto anzeigt. Die App hält
zuletzt verwendete Ansichten im Speicher und kann sie beim Zurückblättern wiederverwenden.

### Gesichtsrahmen

Jedes erkannte Gesicht bekommt einen Rahmen mit dem Namen oder der Frage „Wer ist das?“. Bei sehr kleinen Gesichtern erscheint der Name erst, wenn die Maus darauf zeigt. Die Taste **G** blendet die Rahmen ein und aus. DCIM Toolbox merkt sich die Einstellung.

Ein Klick auf den Rahmen öffnet ein Menü:

- Bei unbenannten Gesichtern: **Benennen …** und **Ignorieren**.
- Bei benannten Personen, zum Beispiel: **Fotos von Mia zeigen** und **Das ist nicht Mia**.

Hast du stark hineingezoomt, klicke auf das Namensschild statt in den Rahmen. Ignorierte und ausgeblendete Personen bekommen keinen Rahmen. Während der Diashow und bei einem selbst entwickelten RAW-Bild sind die Rahmen ebenfalls aus.

### Scharfe Kanten zeigen

So siehst du auf einen Blick, wo in einem Foto die Schärfe liegt, etwa auf dem Hintergrund statt auf der Person, und ob
es überhaupt irgendwo scharf ist. Drücke **K** oder wähle **Ansicht → Scharfe Kanten zeigen**, in der Einzelansicht
geht auch der Knopf mit den Bergen oben. Scharfe Kanten leuchten dann pink. Das gilt auch beim
[Vergleich](#bilder-vergleichen), mit und ohne Schieberegler, und unter [Fast gleiche Bilder](#fast-gleiche-bilder).
DCIM Toolbox merkt sich die Einstellung, anfangs ist sie aus. Das Foto selbst, Export, Druck und Miniaturen bleiben
unverändert.

Bei Videos gibt es in der Einzelansicht keine Färbung, der Knopf ist dort gesperrt. Nur das Standbild, das **Fast
gleiche Bilder** von einem Video zeigt, wird gefärbt. Über die Schärfe des ganzen Videos sagt das nichts.

Gerechnet wird einmal je Bild in voller Auflösung, die Farbe kommt deshalb kurz nach dem Bild. Die Schwelle ist für
alle Bilder gleich: Ein rundum unscharfes Foto bleibt fast ohne Farbe. In der Einzelansicht steht dann unten im Bild
**Kaum scharfe Kanten gefunden**, beim Vergleich und unter **Fast gleiche Bilder** fehlt nur die Farbe.

**Die Anzeige erkennt kein Verwackeln.** Beim Verwackeln verlieren die Kanten quer zur Bewegung ihre Farbe, Kanten
längs dazu sind weiter scharf abgebildet und leuchten. Leuchten also nur Kanten in einer Richtung, kann das Foto
verwackelt sein. Hinweise auf verwackelte Fotos gibt dir stattdessen [Unscharf](#unscharfe-fotos), unabhängig von dieser
Anzeige.

Beachte die Grenzen:

- Gezeigt wird die Schärfe im Bild, nicht wohin die Kamera scharfgestellt hat.
- Handys glätten Haut und schärfen Kanten nach. Ein scharfes Gesicht kann deshalb fast ohne Farbe sein. Achte
  dann auf Augen, Wimpern und Haare.
- Auch leichte Weichheit ab etwa einem Pixel bleibt ohne Farbe, ebenso Kanten mit sehr wenig Kontrast. Bei stark
  verrauschten Fotos zählen nur kräftigere Kanten.
- Ein selbst entwickeltes RAW kann anders gefärbt sein als das Kamerabild, denn die Farbe wird dafür neu berechnet.

### Drehen und spiegeln

**Bearbeiten → Nach rechts drehen** (Cmd + R), **Nach links drehen** (Cmd + Wahl + R) und **Spiegeln** wirken auf die
ausgewählten Fotos oder das gerade gezeigte. DCIM Toolbox merkt sich das nur im Katalog, die Datei bleibt unverändert und
verliert keine Qualität. Raster, Betrachter, Gesichtsrahmen, Export und Druck zeigen das Foto gedreht. Wählst du beim
Export **Original unverändert**, kopiert DCIM Toolbox die Datei unverändert und damit ungedreht. Videos lassen sich nicht drehen.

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

DCIM Toolbox sucht in den Bibliotheksordnern. Die App löscht nichts von selbst.

### Bitgleiche Dateien

Das sind echte Kopien: Der Inhalt stimmt vollständig überein, auch wenn der Name anders ist. Die Suche umfasst Bilder und Videos.

1. Klicke auf **Aufräumen → Bitgleiche Dateien**. Beim ersten Mal kann der Vergleich dauern.
2. Klicke auf **Kopien markieren**. DCIM Toolbox wählt in jeder Gruppe alle Dateien außer der ersten aus.
3. Sieh dir die Auswahl an.
4. Wähle **Bearbeiten → In den Papierkorb**.

Hat eine Kopie eine Bewertung, Farbe, ein Schlagwort, eine Sammlung oder einen selbst eingetragenen [Bildtext](#bildtexte), das der ersten Datei fehlt, wird sie nicht markiert. Unten steht dann, wie viele das sind.

### Fast gleiche Bilder

Hier geht es um das Aussehen, zum Beispiel um ein Foto und seine verkleinerte Fassung aus einem Messenger. Auch Videos werden verglichen, aber nie mit Fotos in eine Gruppe gelegt.

![Zwei fast gleiche Bilder nebeneinander, das bessere ist als Vorschlag markiert](bilder/fast-gleiche-bilder.png)

1. Klicke auf **Aufräumen → Fast gleiche Bilder**.
2. Vergleiche die Bilder. Das linke trägt die Marke **Vorschlag**. Der Grund steht unten. Die besseren Werte sind fett gedruckt.
3. Setze bei allem, was bleiben soll, das Häkchen **Behalten**.
4. Klicke auf den Knopf unten rechts, zum Beispiel **1 Datei in den Papierkorb**. Hier fragt DCIM Toolbox nicht noch einmal nach.

Bewertung, Farbe, Schlagwörter, Sammlungen, Bildtexte und ein [von Hand gesetzter Ort](#fotos-ohne-gps-verorten) der gelöschten Dateien gehen auf die erste behaltene Datei über, ohne dort etwas zu ersetzen.

- **Alle behalten** löscht nichts. DCIM Toolbox schlägt diese Gruppe nicht mehr vor.
- Behältst du mehrere Dateien einer Gruppe, schlägt DCIM Toolbox auch diese nicht mehr gemeinsam vor.
- Mit den Pfeilen oben oder den Tasten ← und → wechselst du die Gruppe.
- **Alle als Raster** zeigt alle Gruppen auf einmal. **Gegenüberstellen** führt zurück.

Möchtest du behaltene Gruppen noch einmal prüfen, klicke mit der rechten Maustaste auf **Fast gleiche Bilder** und wähle **Behaltene Gruppen wieder vorschlagen**.

Liegt neben einer RAW-Datei dieselbe Aufnahme als JPG mit gleichem Namen, gilt das nicht als Duplikat.

Führen mehrere Wege zu derselben Datei, zum Beispiel über eine Verknüpfung, gilt das nicht als Duplikat. In der Gegenüberstellung prüft DCIM Toolbox direkt vor dem Papierkorb noch einmal, ob eine andere Datei übrig bleibt. Ist keine der behaltenen Dateien mehr da oder eine davon inzwischen dieselbe wie eine, die weg soll, legt die App nichts weg, sagt Bescheid und vergleicht neu.

#### Fast gleiche Videos

Videos vergleicht DCIM Toolbox über ihre ganze Länge. Die App findet kleiner gerechnete und umgewandelte Fassungen und solche, bei denen am Anfang oder Ende etwas fehlt. Videos, die nur gleich anfangen, meldet sie nicht.

Sind die Videos verschieden lang, schlägt DCIM Toolbox das längere vor. Bei den anderen steht neben der Dauer „kürzer“. Auch die Bildrate wird angezeigt.

Die erste Suche dauert mit Videos länger, bei 21 Videos, einige davon in 4K, etwa 50 Sekunden. Unten siehst du den Fortschritt. Danach sind die Ergebnisse gespeichert, und DCIM Toolbox liest nur noch neue oder geänderte Videos.

Die Gegenüberstellung zeigt von jedem Video nur ein Standbild und spielt es nicht ab. Sieh dir die Videos deshalb in der Einzelansicht an, bevor du eines löschst.

Nicht alles wird gefunden:

- Ausschnitte, die kürzer sind als die Hälfte des Originals, erkennt DCIM Toolbox nicht.
- Videos über 10 Minuten vergleicht es gröber. Eine gekürzte Fassung kann dabei durchrutschen.
- Zwei verschieden gekürzte Fassungen können fehlen, wenn das Original nicht in der Bibliothek ist.

## Aussortieren

Beim Abgleich prüft DCIM Toolbox, ob ein Foto vermutlich unscharf ist und ob jemand darauf die Augen geschlossen hat. Findet sie etwas, stehen in der Seitenleiste unter **Aufräumen** zusätzlich:

- **Unscharf**: vermutlich unscharfe und verwackelte Fotos und Videos
- **Augen zu**: Fotos, auf denen jemand beide Augen geschlossen hat

Daneben steht jeweils die Anzahl. Wählst du ein solches Foto aus, steht im Info-Bereich unter **Hinweis** zum Beispiel „vermutlich unscharf“ oder „Augen geschlossen: Anna“. Bei Gesichtern ohne Namen steht dort „Unbenannt“.

DCIM Toolbox löscht und versteckt nichts von selbst. Sieh dir die Fotos an und lösche, was du nicht brauchst, zum Beispiel mit **Bearbeiten → In den Papierkorb**. Beides sind Hinweise zum Durchsehen, kein sicheres Urteil.

### Unscharfe Fotos

Dafür brauchst du keinen Download. Es zählt die schärfste Stelle im Bild, bei Personen das schärfste Gesicht. Ein Porträt mit weichem Hintergrund gilt deshalb nicht als unscharf. Kleine Gesichter, etwa Leute im unscharfen Hintergrund, zählen nicht mit. Auch Verwackeln in nur eine Richtung erkennt DCIM Toolbox, Bildrauschen und wenig Kontrast stören nicht.

- Himmel, Nebel und glatte Flächen ohne Struktur bewertet DCIM Toolbox nicht.
- Von einem Video prüft die App einige Einzelbilder. Gemeldet wird es nur, wenn alle unscharf sind.
- Geprüft werden Fotos, RAW-Dateien und Videos, nicht TIFF, PSD und PDF.
- Liegt die Schärfe daneben, etwa auf dem Hintergrund statt auf dem Motiv, erkennt DCIM Toolbox das meist nicht. Nur ein großes Gesicht macht ein Foto trotz scharfem Hintergrund zu „vermutlich unscharf“.
- Nach dem Update auf 0.21.0 misst der erste Abgleich alle Fotos mit Gesichtern einmal neu. Seitdem zählen kleine Gesichter nicht mehr mit.

### Geschlossene Augen

Dafür brauchst du die Pakete **Gesichtserkennung** und **Geschlossene Augen erkennen**, siehe [KI-Modelle und Ortsdaten laden](#ki-modelle-und-ortsdaten-laden). DCIM Toolbox misst die Augen an den Gesichtern, die die Gesichtserkennung gefunden hat. Deshalb gilt das nur für Fotos, nicht für Videos.

- Zwinkern zählt nicht. Erst wenn beide Augen zu sind, meldet DCIM Toolbox das Foto.
- Kleine Gesichter und stark zur Seite gedrehte bewertet es nicht, ebenso Gesichter, die du [von Hand eingetragen](#jemanden-von-hand-eintragen) hast.
- Gesichter, die weniger als 1 % der Bildfläche einnehmen, zählen nicht. Das sind meist Fremde im Hintergrund, die gerade nach unten schauen. Wie bei der Schärfe zählt, wer im Vordergrund steht. Seit 0.30.1 gilt das ohne neues Messen, die Liste ändert sich gleich nach dem Update.
- Ignorierte Fremde und Gesichter, bei denen du „Das ist nicht …“ gewählt hast, zählen nicht.
- Die Erkennung ist erst an wenigen Gesichtern geprüft. Bei stark zusammengekniffenen Augen kann sie sich irren.

### Nach dem Update auf 0.16.0

Der erste Abgleich misst alle Fotos und Videos einmal nach. Bei großen Bibliotheken dauert das eine Weile. Danach misst DCIM Toolbox nur noch neue Dateien. Lädst du das Paket für die Augen später, holt der nächste Abgleich nur das nach.

## Karte und Orte

### Karte

Die Karte zeigt alle Fotos der Bibliothek, in denen GPS-Daten stehen oder deren Ort du [von Hand gesetzt](#fotos-ohne-gps-verorten) hast.

1. Klicke auf **Bibliothek → Karte** oder auf den Kartenknopf oben rechts.
2. Beim ersten Mal erklärt DCIM Toolbox, dass sie Kartenbilder von openstreetmap.org lädt. Klicke auf **Kartenbilder laden**, wenn du einverstanden bist. Ohne Zustimmung siehst du deine Fotos auf leerem Hintergrund.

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

- Der Ort steht nur im Katalog von DCIM Toolbox. Deine Fotos bleiben unverändert.
- GPS-Daten aus der Kamera überschreibt DCIM Toolbox nie. Fotos, die schon einen Ort aus der Kamera haben, bleiben so, auch wenn du sie auf die Karte ziehst.
- Beim [Export](#exportieren) geht der gesetzte Ort mit, wenn **GPS-Koordinaten** angehakt ist, auch beim Export nach Apple Fotos. Videos und **Original unverändert** werden nur kopiert, dort fehlt er.
- In einer [Sicherung des Katalogs](#katalog-sichern) sind die gesetzten Orte enthalten.

### Orte

Unter **Erkunden → Orte** stehen Länder und darunter Städte und Dörfer. Kennt die App Stadtteile, klappst du die Stadt auf, zum Beispiel „Bangkok“ mit „Watthana“. Ein Klick auf die Stadt zeigt alle Fotos von dort, auch die aus den Stadtteilen. Dafür brauchst du das Paket „Ortsnamen zu GPS-Koordinaten“. DCIM Toolbox nimmt den nächstgelegenen Ort im Umkreis von 50 km. Weit draußen auf See bleibt der Ort leer. Ob ein Ort zu einer Großstadt gehört, liest sie aus Entfernung und Verwaltungsgrenzen der Ortsdaten, vereinzelt sind diese ungenau. Orte aus älteren Versionen ordnet der nächste Abgleich neu, ohne die Fotos noch einmal einzulesen.

## Kameras und Objektive

Unter **Erkunden → Kameras** findest du jede Kamera, mit der Bilder in der Bibliothek entstanden sind. Klappe sie auf, um die Objektive zu sehen. Ein Klick zeigt die Bilder.

Bilder ohne diese Angabe stehen unter **Ohne Kameraangabe** und **Ohne Objektivangabe**. Das betrifft oft Bildschirmfotos und Bilder aus Messengern.

### Bildprofile

Bei Fotos von Fujifilm liest DCIM Toolbox die Filmsimulation, zum Beispiel „Classic Chrome“ oder „Acros + R Filter“, bei Nikon den Namen der Picture Control. Er steht im Info-Bereich unter **Bildprofil**. In der Bibliothek findest du die Fotos unter **Erkunden → Bildprofile**, direkt nach **Kameras**. Die Gruppe erscheint nur, wenn mindestens ein Foto ein Bildprofil hat.

Gut zu wissen:

- In der Datei steht nur der Name des Profils, nicht sein Aussehen. Wie das Foto mit dem Profil aussieht, zeigt das Bild der Kamera in der Einzelansicht. Mit **R** entwickelt DCIM Toolbox die Rohdaten neutral, ohne das Profil, siehe [RAW-Dateien](#raw-dateien).
- Bei Videos liest DCIM Toolbox keine Bildprofile.
- Nach dem Update auf 0.12.0 liest DCIM Toolbox die Kameradaten von Fujifilm- und Nikon-Fotos einmal neu ein. Das geschieht beim nächsten Abgleich im Hintergrund.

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

Umbenennen lässt sich nicht rückgängig machen. Deine Angaben wie Sterne und Sammlungen wandern mit. Sprachnotizen, XMP-Dateien und Entwicklungen aus ART mit demselben Namen bekommen den neuen Namen auch, siehe [Sprachnotizen und XMP-Dateien](#sprachnotizen-und-xmp-dateien).

### Beispiele

| Muster | Ergebnis |
|---|---|
| `{datum}_{zeit}` | `2024-07-12_10-20-05.jpg` |
| `{datum:kurz}_{zeit:kurz}` | `20240712_102005.jpg` |
| `Ostsee_{n:3}` | `Ostsee_001.jpg` |
| `{datum}_{tagnr:3}` | `2024-07-12_001.jpg` |

### Gut zu wissen

- Ist die Uhrzeit unbekannt, steht statt ihr eine Nummer, die jeden Tag bei 001 beginnt.
- Wäre beim Umbenennen mehrerer Dateien ein Name doppelt, hängt DCIM Toolbox „-2“, „-3“ und so weiter an.
- Wähle RAW-Datei und JPG einer Aufnahme zusammen aus. Dann bekommen beide denselben neuen Namen.
- Bei mehreren Dateien bestimmst du unter **Nummerieren nach** die Reihenfolge und die erste Nummer.
- **Speichern …** sichert dein Muster als eigene Vorlage. **Löschen** entfernt eine eigene Vorlage.
- Platzhalter gelten auf Deutsch und Englisch, zum Beispiel `{datum}` und `{date}`. Eigene Vorlagen funktionieren deshalb auch, wenn du die [Sprache](#sprache-wählen) wechselst.

## Datum aus dem Dateinamen eintragen

Bilder aus Messengern enthalten oft kein Aufnahmedatum, tragen es aber im Namen. DCIM Toolbox berücksichtigt das in der Bibliothek auch so. Möchtest du, dass andere Programme das Datum ebenfalls sehen, schreibe es in die Dateien:

1. Wähle die Dateien aus. Ohne Auswahl gilt der Befehl für alle angezeigten Dateien.
2. Wähle **Bearbeiten → Datum aus Dateinamen schreiben …**.
3. Prüfe die Liste.
4. Klicke auf den Knopf, zum Beispiel **In 5 Dateien schreiben**.

Das funktioniert bei JPEG-, MP4-, M4V- und MOV-Dateien. **Nur dieser Befehl und, wenn du es ausdrücklich ankreuzt, [Zeit und Ort prüfen](#zeit-und-ort-prüfen) ändern den Inhalt deiner Originaldateien.** Bild und Ton bleiben gleich. Ein vorhandenes Aufnahmedatum ersetzt er nie.

Steht keine Uhrzeit im Namen, trägt DCIM Toolbox **12:00 Uhr als Platzhalter** ein. Im Info-Bereich steht dann „12 Uhr ist ein Platzhalter“.

Das Datum muss im Namen in der Reihenfolge Jahr, Monat, Tag stehen. Erkannt werden zum Beispiel `IMG-20240820-WA0000`, `20240920_142550` und `2024-08-20 Garten`. Nicht erkannt werden `Foto 20.08.2024` und Daten vor 1990.

## Daten aus DIP Revisor und Revisor übernehmen

Mit **Datei → Daten übernehmen …** holst du Daten aus zwei anderen Programmen. Hast du keines davon benutzt, brauchst du
diesen Abschnitt nicht. Dein Katalog aus einer früheren Version von DCIM Toolbox wird ohne Zutun weiterbenutzt.

- **DIP Revisor** war bis Dezember 2026 eine Entwicklungsfassung von DCIM Toolbox mit eigenem Katalog.
- **Revisor** ist ein älteres, eigenständiges Programm zum Ordnen eines Archivs. Nach ihm heißt auch das Profil Revisor
  unter [Archiv prüfen](#archiv-prüfen).

Beende beide vorher. Ihre Dateien bleiben unverändert liegen.

- **DIP Revisor**: Das Fenster zeigt, wo der Katalog liegt und wie viele Dateien, Personen und Alben darin sind.
  **Katalog übernehmen …** öffnet ihn wie eine Sicherung, siehe [Katalog zurückspielen](#katalog-zurückspielen). Er
  ersetzt deinen ganzen Katalog in DCIM Toolbox samt Einstellungen, zusammenführen lassen sich beide nicht. Der bisherige
  wird vorher gesichert, so kannst du es [rückgängig machen](#das-zurückspielen-rückgängig-machen). Was du in DIP Revisor
  verschoben hast, kannst du danach in DCIM Toolbox nicht mehr zurücknehmen. Tu das bei Bedarf vorher dort.
- **Revisor**: **Revisor-Daten übernehmen** holt die Einstellungen für [Zeit und Ort](#zeit-und-ort-prüfen), die Kameras
  mit ihrem Ordner, das Archiv und die Orte, die du unter „Ortsangaben“ von Hand gesetzt hast. Die Einstellungen für Zeit
  und Ort ersetzen deine, Kameras und Archive, die du hier schon eingerichtet hast, bleiben. Kameras, für die in Revisor
  nur der Hersteller steht, ordnest du hier selbst zu. Orte gelten nur für Dateien in der Bibliothek: Nimm den Archivordner
  auf und übernimm noch einmal.

Übernimm zuerst den Katalog und dann die Daten von Revisor, denn der Katalog ersetzt alles. Die Journale deiner
Übertragungen und die Urteile der Sichtprüfung bleiben in Revisor; dort kannst du Übertragungen weiter zurücknehmen.

## Speicherkarten einlesen

Steckt eine Speicherkarte, erscheint in der Statusleiste unten **„Name der Karte“ einlesen …**. Dasselbe findest du
unter **Datei → Speicherkarte einlesen …**. Hast du ein Archiv mit Inbox in der Bibliothek, führt der Knopf in der
Statusleiste stattdessen auf die Seite [Import](#import), und die Karte kommt in die Inbox. Für ein anderes Ziel nimmst
du den Menüpunkt; der Rest dieses Abschnitts beschreibt sein Fenster. Eine Karte erkennt die App am Ordner DCIM oder an den Videoordnern von Sony
und Canon. Unter **Karte → Ordner wählen …** liest du auch einen beliebigen Ordner ein.

- **Ziel**: der Ordner, in den die Fotos und Videos kommen, etwa ein Bibliotheksordner oder die Inbox deines Archivs.
- **Ordnermuster**: wie unter [Dateien organisieren](#dateien-organisieren), voreingestellt
  `{jahr}/{jahr}-{monat}-{tag}`.
- **Umbenennen nach**: auf Wunsch neue Namen mit den Platzhaltern von **Umbenennen**, etwa `{datum}_{zeit}`. RAW und
  JPG einer Aufnahme behalten einen gemeinsamen Namen.
- **Zusätzlich sichern auf**: eine zweite Kopie in denselben Unterordnern, am besten auf einem anderen Laufwerk.

Die Vorschau zeigt je Datei das Ziel. **Schon eingelesen** heißt: Diese Datei kam von dieser Karte schon einmal.
**Liegt schon am Ziel** heißt: Dort liegt bereits eine Datei mit genau diesem Inhalt. Beide kopiert die App nicht noch
einmal. Hat am Ziel eine andere Datei denselben Namen, bekommt die neue „ (2)“.

**Einlesen** kopiert jede Datei, vergleicht die Kopie per Prüfsumme mit dem Original und gibt ihr erst dann ihren
Namen. Nichts wird überschrieben, auf der Karte wird nichts gelöscht. Sprachnotizen und XMP-Dateien gehen mit. Bricht
das Einlesen ab oder lässt sich eine Datei nicht lesen, nennt das Fenster, wie viele Dateien noch fehlen. Prüfe die
Karte und klicke noch einmal auf **Einlesen**: Die App setzt dort fort, wo sie aufgehört hat. Fertig ist ein Foto erst,
wenn auch die gewählte Sicherung und seine Begleitdateien stehen. Fehlt davon etwas, etwa weil das zweite Laufwerk voll
war, steht es beim nächsten Mal wieder in der Liste, mit dem Hinweis **Sicherung oder Begleitdateien fehlen noch**.
Wählst du dann keine Sicherung mehr, gilt es ohne sie als fertig. Fotos, die du früher ohne Sicherung eingelesen hast,
holt die App nicht nach. Ist ein Name in der Sicherung schon anders vergeben, bekommt die ganze Aufnahme dort „ (2)“.
Liegt am Ziel schon eine andere Begleitdatei mit dem Namen, etwa weil du sie bearbeitet hast, bleibt sie, und das Fenster
nennt sie einmal. Liegt das Ziel in einem Bibliotheksordner, gleicht sie die Bibliothek danach ab.

Lösche die Karte erst, wenn das Einlesen ohne Meldung fertig ist und in der Liste keine Datei mehr mit **Wird eingelesen**
oder **Nicht lesbar** steht. Kopiert werden nur Fotos, Videos und ihre Begleitdateien.

## Zeit und Ort prüfen

Auf Reisen bleibt die Kamera oft auf der Zeit von zu Hause, oder eine Drohne kennt keine Zeitzone. Dann stehen
Aufnahmen am falschen Tag oder mitten in der Nacht. **Bearbeiten → Zeit und Ort prüfen …** sucht danach, für die
Auswahl oder ohne Auswahl für alle angezeigten Dateien.

- **Heimatzeitzone**: In dieser Zone liest die App Kameras, die keinen Abstand zu UTC aufschreiben.
- **Nachtfenster**: Aufnahmen in diesen Stunden Ortszeit meldet sie als „Nachts aufgenommen“, voreingestellt 0 bis
  5 Uhr. Gleicher Anfang und gleiches Ende schalten das ab.
- **Neue Zeitgruppe nach**: So lange Pause, und die nächste Aufnahme gehört zu einer neuen Gruppe.

Die Liste zeigt je Kamera und Tag eine Zeile:

- **Falsche Zeitzone**: Die Zeit der Kamera passt nicht zur Zeitzone am Aufnahmeort. Den Ort kennt die App aus dem
  GPS, aus einem von Hand gesetzten Ort, von der Datei derselben Aufnahme (RAW neben JPEG) oder von einem anderen
  Gerät zur selben Zeit oder am selben Tag.
- **Uhr versetzt**: Die Aufnahmen passen erst um einige Stunden verschoben zu den Geräten mit verlässlicher Zeit
  (GPS-Zeit, oder Zeitzone und Ort stimmen überein). Meist lief die Uhr in Ortszeit, nur die Zeitzone fehlte.
- **Uhr weicht von GPS ab**: Die Kamerauhr geht anders als die Uhr des GPS-Empfängers.
- **Nachts aufgenommen** und **Ohne Ort**.

Für die Zeitzone am Ort braucht die App die Ortsdaten (**Datei → KI-Modelle und Ortsdaten …**).

Wähle Zeilen mit falscher Zeitzone und klicke **Zeit korrigieren**. Unten steht ein Beispiel, vorher und nachher. Die
App rechnet die Zeit aus der Zone der Kamera in die Zone des Orts um. Bei versetzter Uhr bleibt die Uhrzeit, nur die
Zeitzone ändert sich. Die Korrektur gilt im Katalog: in der Bibliothek, beim Organisieren und beim Einsortieren ins
Archiv. In die Dateien schreibt die App nur, wenn du **Auch in die Dateien schreiben** ankreuzt und bestätigst, und
nur bei JPEG und TIFF. Sie ersetzt dabei nur die Zeichen der vorhandenen Datumsfelder, alles andere bleibt.
**Korrekturen zurücknehmen** stellt die ursprüngliche Zeit wieder her, auch in den Dateien.

**Ort übernehmen** gibt Dateien ohne eigenen Ort den Ort des anderen Geräts zur selben Zeit. Er gilt wie ein von Hand
gesetzter Ort, siehe [Fotos ohne GPS verorten](#fotos-ohne-gps-verorten).

## Exportieren

Beim Export entstehen neue Dateien. Die Originale bleiben unverändert und vorhandene Dateien werden nicht überschrieben. Gibt es einen Namen schon, hängt DCIM Toolbox „(2)“ an.

1. Wähle Bilder oder Videos aus und drücke **Cmd + E** oder wähle **Bearbeiten → Exportieren …**. Für ganze Sammlungen siehe [Ganze Sammlungen exportieren](#ganze-sammlungen-exportieren).
2. Wähle den **Zielordner**. Beim ersten Mal schlägt DCIM Toolbox einen Ordner „Export“ neben deinen Bildern vor. Statt in einen Ordner kannst du auch direkt ins Internet hochladen, siehe [Hochladen mit rclone](#hochladen-mit-rclone), oder die Dateien an [Apple Fotos](#nach-apple-fotos-exportieren) geben.
3. Stelle ein, was du brauchst:
   - **Vorlage**: fertige Einstellungen für Instagram und Facebook, siehe [Vorlagen für Instagram und Facebook](#vorlagen-für-instagram-und-facebook). Sonst bleibt es bei **Eigene Einstellungen**.
   - **Format**: JPEG, PNG, WebP, AVIF, HEIC, TIFF oder PDF. **Original unverändert** kopiert die Dateien, wie sie sind. Dann gelten nur noch Zielordner und Dateiname.
   - **Vergrößern mit KI**: Rechts neben dem Format wählst du **Nicht vergrößern**, **KI: 2× größer** oder **KI: 4× größer**, siehe [Mit KI vergrößern](#mit-ki-vergrößern).
   - **Qualität**: von 1 bis 100, nicht bei PNG und TIFF.
   - **Nachschärfen**: Rechts neben der Qualität wählst du **Nicht nachschärfen**, **Schwach nachschärfen**, **Normal nachschärfen** oder **Stark nachschärfen**. DCIM Toolbox schärft nach dem Verkleinern, denn kleinere Bilder wirken am Bildschirm sonst weich. Das gilt für alle Formate außer **Original unverändert**. Transparente Bereiche bleiben, wie sie sind. Deine Wahl merkt sich DCIM Toolbox wie die Qualität.
   - **Größe**: **Originalgröße** oder kleiner, nach **Lange Kante**, **Breite × Höhe**, **Prozent** oder **Megapixel**. Das Seitenverhältnis bleibt. Kleine Bilder werden nicht vergrößert, außer du wählst [Vergrößern mit KI](#mit-ki-vergrößern).
   - **Dateigröße**: Mit dem Häkchen **Höchstens** legst du fest, wie viele MB eine Datei haben darf. DCIM Toolbox senkt dafür die Qualität. Reicht das nicht, wird das Bild kleiner. Bei PNG und TIFF geht das nicht.
   - **Dateiname**: dieselben Platzhalter wie beim [Umbenennen](#dateien-umbenennen). Unter dem Feld stehen die wichtigsten. Alle siehst du, wenn du mit der Maus auf das Feld zeigst.
   - **Übernehmen**: **EXIF-Angaben** samt Bildtexten und Schlagwörtern und **GPS-Koordinaten**, siehe [Aufnahmeort und andere Angaben](#aufnahmeort-und-andere-angaben).
   - **Wasserzeichen**: Text, Position, Deckkraft und Schriftgröße.
4. Klicke auf **Exportieren**.

Von PDF- und TIFF-Dateien exportiert DCIM Toolbox die erste Seite. Mit **Alle Seiten von PDF und TIFF (sonst nur die erste)** bekommst du jede Seite als eigene Datei. Das Häkchen erscheint nur, wenn solche Dateien dabei sind.

Videos wandelt DCIM Toolbox nicht um. Die App kopiert sie unverändert, egal welches Format du wählst.

[XMP-Begleitdateien](#xmp-begleitdateien-abgleichen) selbst werden nicht mitexportiert. Welche Bildtexte und Schlagwörter in die Kopien gelangen, bestimmst du unter [Übernehmen](#aufnahmeort-und-andere-angaben).

### Vorlagen für Instagram und Facebook

Eine Vorlage stellt alles passend ein: JPEG mit Qualität 85, **Normal nachschärfen**, Größe und Zuschnitt, ohne EXIF-Angaben und Aufnahmeort. Zu Instagram und Facebook lädt DCIM Toolbox nichts hoch. Die exportierten Dateien stellst du selbst dort ein.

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

- Bei mehreren Fotos und ganzen Sammlungen schneidet DCIM Toolbox aus der Mitte zu, wenn das Seitenverhältnis nicht passt. Möchtest du den Ausschnitt selbst bestimmen, exportiere die Fotos einzeln.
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

DCIM Toolbox geht in dieser Reihenfolge vor: zuschneiden, mit KI vergrößern, auf die eingestellte **Größe** bringen, nachschärfen. Das Modell heißt Real-ESRGAN und rechnet auf deinem Mac.

Gut zu wissen:

- **Die KI ergänzt Details, die nicht im Foto waren.** Gesichter und Schrift können danach seltsam aussehen. Sieh dir das Ergebnis an, bevor du es weitergibst.
- Das braucht Zeit. Auf einem Mac mit Apple-Chip dauert ein Foto mit 0,75 Megapixeln bei **KI: 2× größer** etwa 9 Sekunden, eines mit 3 Megapixeln etwa eine halbe Minute. Größere Fotos und **KI: 4× größer** dauern entsprechend länger.
- Die ungefähre Dateigröße unter der Vorschau rechnet ohne KI, damit sie sofort erscheint. Mit KI vergrößert wird erst beim Export.
- Das Ergebnis hat höchstens 50 Megapixel. Größere Fotos vergrößert DCIM Toolbox nur so weit, wie es passt, oder gar nicht.
- Deine Wahl merkt sich DCIM Toolbox wie Qualität und Nachschärfen, wenn du ohne Vorlage exportierst. Bei **Original unverändert** und ohne das Paket ist die Auswahl ausgegraut.
- Videos vergrößert DCIM Toolbox nicht, sie werden weiter unverändert kopiert.

### Ganze Sammlungen exportieren

1. Klicke in der Bibliothek mit der rechten Maustaste auf eine Sammlung und wähle **Sammlung exportieren …**. Oder wähle **Bearbeiten → Sammlungen exportieren …**. In einer geöffneten Sammlung genügt **Cmd + E**, wenn nichts ausgewählt ist.
2. Setze links das Häkchen bei allen Sammlungen, die du exportieren möchtest.
3. Stelle Zielordner, Format und alles Weitere ein wie oben und klicke auf **Exportieren**. Hast du noch nie exportiert, schlägt DCIM Toolbox hier den Ordner „Export“ in deinem Bilder-Ordner vor.

Jede Sammlung bekommt im Zielordner einen eigenen Unterordner mit ihrem ganzen Namen, etwa „Thailand › Bangkok“. Eine Sammlung nimmt alles mit, was in den Sammlungen darin liegt. Die Nummern im Dateinamen beginnen in jeder Sammlung von vorn. Liegt ein Bild in mehreren angehakten Sammlungen, wird es in jeden dieser Ordner exportiert.

DCIM Toolbox exportiert immer die ganze Sammlung, auch wenn gerade ein Filter eingestellt ist. Möchtest du nur die gefilterten Bilder, wähle sie vorher aus.

Sind Dateien nicht zu finden, steht das unten im Fenster, bevor du exportierst. **Anzeigen …** nennt sie. Meist ist eine Festplatte nicht verbunden. DCIM Toolbox überspringt diese Dateien, die übrigen kannst du trotzdem exportieren.

### Nach Apple Fotos exportieren

Auf dem Mac kannst du exportierte Fotos und Videos gleich an die App Fotos geben, zum Beispiel um sie über die iCloud-Fotomediathek aufs iPhone zu bekommen.

1. Öffne das Exportfenster und stelle Format, Größe und die übrigen Werte ein wie bei jedem Export.
2. Klicke neben dem **Zielordner** auf **Wählen …** und wähle **Apple Fotos**. Vor dem Feld steht dann „Apple Fotos:“, die Zeile heißt jetzt **Album**.
3. Trage ins Feld den Namen eines Albums ein. Gibt es das Album in Fotos noch nicht, wird es angelegt. Bleibt das Feld leer, landen die Dateien nur in der Mediathek.
4. Klicke auf **Exportieren**.

DCIM Toolbox exportiert zuerst in einen Zwischenordner, gibt die Dateien dann an Fotos und löscht den Zwischenordner wieder. Fotos legt eigene Kopien in seiner Mediathek an. Deine Originale bleiben unverändert.

Gut zu wissen:

- Beim ersten Mal fragt macOS, ob DCIM Toolbox Fotos steuern darf. Hast du das abgelehnt, erlaubst du es später in den Systemeinstellungen unter **Datenschutz & Sicherheit › Automation**.
- Bei [ganzen Sammlungen](#ganze-sammlungen-exportieren) wird jede Sammlung ein Album in Fotos mit ihrem ganzen Namen.
- Ist **EXIF-Angaben** angehakt, stehen Titel, Beschreibung und Schlagwörter in den Dateien. Fotos übernimmt sie beim Import.
- PDF nimmt Fotos nicht an. Wähle dafür ein anderes Format.
- Fotos fragt nicht nach, wenn ein Foto schon in der Mediathek liegt. Exportierst du dasselbe zweimal, ist es dort zweimal.
- Beim nächsten Öffnen des Exportfensters ist Apple Fotos wieder als Ziel gewählt. Mit **Wählen … → Ordner auf dem Mac …** kommst du zurück zu einem Ordner.
- Das Ziel gibt es nur auf dem Mac.

### Hochladen mit rclone

DCIM Toolbox kann die exportierten Dateien gleich zu einem Speicher im Internet oder zu einem eigenen Server hochladen, etwa zu pCloud oder per FTP. Dafür nutzt sie das freie Programm [rclone](https://rclone.org). Ausprobiert ist das Hochladen mit pCloud.

**Einmal vorbereiten:** Installiere rclone selbst, zum Beispiel mit Homebrew (`brew install rclone`). Richte dann mindestens ein Ziel ein, wie unter [Ziele zum Hochladen einrichten](#ziele-zum-hochladen-einrichten) beschrieben. Ohne rclone öffnet **Wählen …** wie bisher gleich die Auswahl eines Ordners auf dem Mac.

1. Öffne das Exportfenster wie oben und stelle Format, Größe und alles Weitere ein. Auch Vorlagen, Zuschnitt, Nachschärfen und Vergrößern mit KI gelten.
2. Klicke neben dem **Zielordner** auf **Wählen …** und wähle **Hochladen nach** mit dem Namen deines Ziels. Mit **Ordner auf dem Mac …** wählst du wie bisher einen Ordner. Ganz unten im Menü öffnet **Ziele zum Hochladen …** das Fenster zum Einrichten.
3. Vor dem Feld steht jetzt fest das Ziel, etwa `pcloud:`. Im Feld steht nur der Ordner beim Anbieter, etwa `DCIM Toolbox`. Er ist markiert, du kannst ihn gleich überschreiben, zum Beispiel mit `Fotos/Urlaub`. Unterordner trennst du mit /, fehlende Ordner legt DCIM Toolbox an. Lässt du das Feld leer, landen die Dateien in der obersten Ebene beim Anbieter. Ein anderes Ziel oder wieder einen Ordner auf dem Mac wählst du über **Wählen …**.
4. Klicke auf **Exportieren**.

DCIM Toolbox exportiert zuerst in einen Zwischenordner auf deinem Mac, lädt dann alles hoch und löscht den Zwischenordner danach wieder. Der Balken zählt erst die Dateien, dann zeigt er zum Beispiel „Hochladen: 12 MB von 30 MB“. **Abbrechen** beendet auch das Hochladen. Dann steht dort „Abgebrochen. Nichts wurde vollständig hochgeladen.“

Am Ende kannst du auf **Link kopieren** klicken. DCIM Toolbox holt dann über rclone einen öffentlichen Link zum Zielordner und legt ihn in die Zwischenablage. Das geht nur, wenn der Anbieter solche Links anbietet, sonst erscheint eine Meldung.

Gut zu wissen:

- **Wer den Link hat, sieht den ganzen Ordner**, auch Dateien, die schon vorher darin lagen. Nimm zum Teilen einen eigenen Ordner.
- Für jedes Ziel merkt sich DCIM Toolbox den zuletzt benutzten Ordner. Beim ersten Mal schlägt sie „DCIM Toolbox“ vor. Beim nächsten Öffnen des Exportfensters steht das zuletzt benutzte Ziel wieder vor dem Feld.
- Tippst du bei einem Ordner auf dem Mac Ziel und Ordner zusammen ins Feld, etwa `pcloud:Fotos`, teilt DCIM Toolbox das selbst in Ziel und Ordner auf.
- Bei [ganzen Sammlungen](#ganze-sammlungen-exportieren) bekommt jede Sammlung im Zielordner einen Unterordner.
- Videos werden unverändert hochgeladen, samt Aufnahmeort, siehe [Aufnahmeort und andere Angaben](#aufnahmeort-und-andere-angaben).
- Am Ziel ersetzt DCIM Toolbox nichts. Liegt dort schon eine Datei mit demselben Namen, bekommt die neue „(2)“ angehängt, wie bei Ordnern auf dem Mac.
- Instagram und Facebook kann rclone nicht. Dafür gibt es die [Vorlagen](#vorlagen-für-instagram-und-facebook).

### Ziele zum Hochladen einrichten

Wähle im Menü **Datei → Ziele zum Hochladen …** oder im Exportfenster unter **Wählen …** den Eintrag **Ziele zum Hochladen …**. Das Fenster zeigt alle Ziele, die in rclone eingerichtet sind, mit ihrer Art, etwa „pcloud · pCloud“. Fehlt rclone, steht dort, wie du es installierst. **Anleitung öffnen** zeigt dann die Anleitung auf der Seite von rclone in deinem Browser.

1. Klicke auf **Hinzufügen** und wähle die Art: **FTP**, **SFTP (SSH)**, **WebDAV**, **pCloud**, **Google Drive**, **Dropbox** oder **Microsoft OneDrive**.
2. Unter **Name** steht ein Vorschlag, etwa „ftp“. Unter diesem Namen erscheint das Ziel im Export, zum Beispiel als `ftp:Fotos`. Erlaubt sind Buchstaben ohne Umlaute, Ziffern, Punkt, Bindestrich und Unterstrich.
3. Fülle die übrigen Felder aus, siehe unten, und klicke auf **Einrichten**.

Danach prüft DCIM Toolbox gleich die Verbindung. Klappt sie, steht das Ziel in der Liste und im Exportmenü. Klappt sie nicht, entfernt DCIM Toolbox das Ziel wieder und zeigt die Meldung von rclone. Dann kannst du die Angaben berichtigen und es noch einmal versuchen.

**FTP, SFTP und WebDAV:** Gib **Server** (Name oder Adresse, ohne `ftp://` davor), **Port**, **Benutzer** und **Passwort** ein.

- Bei FTP ist **Verschlüsselt (FTPS)** angehakt. Das können die meisten Anbieter. Meldet der Server einen Fehler, nimm den Haken heraus, aber nur, wenn du weißt, dass er keine Verschlüsselung kann. **Ohne Verschlüsselung gehen Passwort und Fotos lesbar durchs Netz.**
- Bei SFTP kannst du unter **SSH-Schlüssel** den Pfad zu deiner Schlüsseldatei angeben, etwa `~/.ssh/id_ed25519`. Lass das Feld leer, wenn du dich mit Passwort oder über den ssh-agent anmeldest.
- Bei WebDAV trägst du statt des Servers die **Adresse** ein und wählst unter **Server** Nextcloud, ownCloud oder **Anderer WebDAV-Server**. Bei Nextcloud steht die Adresse unten links unter „Dateien-Einstellungen“.

**pCloud, Google Drive, Dropbox und Microsoft OneDrive:** Nach dem Klick auf **Einrichten** öffnet sich dein Browser. Melde dich dort beim Anbieter an und erlaube rclone den Zugriff. Danach geht es im Fenster weiter. Klickst du vorher auf **Abbrechen**, bleibt nichts zurück.

**Andere Anbieter**, etwa S3 oder SMB: Wähle unter **Hinzufügen** den Eintrag **Anderer Anbieter im Terminal …**. Das Terminal öffnet die Einrichtung von rclone, dort beantwortest du die Fragen. Kommst du danach ins Fenster zurück, steht das neue Ziel in der Liste.

Ein Ziel in der Liste auswählen und dann:

- **Verbindung prüfen** zeigt, ob rclone das Ziel erreicht.
- **Entfernen …** löscht das Ziel nach einer Rückfrage aus rclone. Es fehlt dann auch in anderen Programmen, die rclone nutzen. Deine Dateien beim Anbieter bleiben erhalten.

Die Zugangsdaten speichert rclone in seinen eigenen Einstellungen, DCIM Toolbox speichert nichts davon. Passwörter legt rclone dort nur verschleiert ab, nicht echt verschlüsselt: Wer diese Datei hat, kann sie zurückrechnen. DCIM Toolbox gibt dein Passwort nie im Klartext an rclone weiter, wo andere Programme es sehen könnten.

### Aufnahmeort und andere Angaben

Entferne neben **Übernehmen** das Häkchen bei **GPS-Koordinaten**, um die Koordinaten auch aus den IPTC-Ortsangaben wegzulassen. Ortsnamen und Adressen bleiben in den Bildtexten stehen. Möchtest du sie ebenfalls weglassen, entferne auch das Häkchen bei **EXIF-Angaben**. Ohne **EXIF-Angaben** fallen auch Datum, Kameradaten, [Bildtexte](#bildtexte) und Schlagwörter weg. PDF-Dateien enthalten diese Angaben nie. Die [Vorlagen für Instagram und Facebook](#vorlagen-für-instagram-und-facebook) entfernen beide Häkchen von selbst.

Mit **EXIF-Angaben** schreibt DCIM Toolbox deine Schlagwörter und die Bildtexte in die neuen Dateien, als XMP in JPEG, PNG, TIFF, WebP, AVIF und HEIC, Beschreibung, Ersteller und Copyright zusätzlich als EXIF. So sehen auch andere Programme, was du in DCIM Toolbox eingetragen hast. Was du in DCIM Toolbox geändert hast, gilt vor dem, was in der Datei steht. Kennt der Katalog eine Datei noch nicht, etwa in der Ordneransicht oder vor dem ersten Abgleich, nimmt DCIM Toolbox die Bildtexte aus der Datei. Einen Bildtext, den du gelöscht hast, bekommt auch die Kopie nicht. Videos und mit **Original unverändert** kopierte Dateien bleiben, wie sie sind.

**Achtung:** Videos und mit **Original unverändert** kopierte Dateien behalten alle Angaben samt Aufnahmeort, auch wenn **GPS-Koordinaten** nicht angehakt ist. Das Fenster weist unten darauf hin. Wähle für Fotos ein anderes Format, wenn der Ort nicht mitgehen soll. Aus Videos kann DCIM Toolbox ihn nicht entfernen.

## Drucken

DCIM Toolbox verteilt deine Fotos auf Seiten und zeigt sie vor dem Drucken. Die Originale bleiben unverändert.

1. Wähle die Bilder aus und drücke **Cmd + P** oder wähle **Datei → Drucken …**. Du findest den Befehl auch mit einem Rechtsklick auf die Auswahl. Statt der Bilder siehst du jetzt die Seite **Drucken**: links die Vorschau, rechts unter **Seite** die Einstellungen.
2. Wähle eine [Vorlage](#vorlagen-zum-drucken) oder stelle selbst ein. Wähle **Drucker**, **Papier** und **Ausrichtung**. Zur Wahl stehen die Papiergrößen, die der Drucker anbietet. Ist ein Drucker in macOS nur unter seiner Netzadresse eingetragen, zeigt DCIM Toolbox stattdessen sein Modell, zum Beispiel „Canon G600 series“.
3. Stelle den **Rand** ein oder setze das Häkchen **Randlos**. Es ist ausgegraut, wenn der Drucker dieses Papier nicht randlos anbietet. Braucht er einen breiteren Rand als eingestellt, nimmt DCIM Toolbox den breiteren und weist darauf hin. Was beim [Randlosdruck](#randlos-drucken) wegfällt, zeigt die Vorschau.
4. Wähle die [Aufteilung](#fotos-auf-der-seite-aufteilen) und sieh dir die Seiten links an. Mit den Pfeilen darunter blätterst du. Einzelne Fotos kannst du [drehen und zuschneiden](#ein-foto-einzeln-drehen-und-zuschneiden).
5. Klicke auf **Drucken …**. Es öffnet sich das Druckfenster von macOS. Dort stellst du Papiersorte, Qualität und Farbprofil ein und startest den Druck.

Ist der Druck unterwegs, kehrt DCIM Toolbox zu der Ansicht zurück, aus der du gekommen bist, und nennt unten in der Statusleiste, wie viele Seiten sie an den Drucker geschickt hat. Möchtest du nicht drucken, klicke auf **Schließen**, auf den Pfeil oben links oder drücke Esc.

Für eine ganze Sammlung klicke in der Bibliothek mit der rechten Maustaste darauf und wähle **Sammlung drucken …**. In einer geöffneten Sammlung genügt **Cmd + P**, wenn nichts ausgewählt ist. DCIM Toolbox druckt dann die ganze Sammlung, auch wenn gerade ein Filter eingestellt ist.

Wählst du im Druckfenster von macOS eine andere Papiergröße oder Ausrichtung, teilt DCIM Toolbox die Fotos dafür neu auf. Die Vorschau zeigt das nicht mehr. Stelle beides deshalb am besten schon in DCIM Toolbox ein.

### Fotos auf der Seite aufteilen

| Aufteilung | Ergebnis |
|---|---|
| **Ein Foto je Seite** | Jedes Foto so groß, wie es auf die Seite passt |
| **Mehrere je Seite** | Ein Raster, zum Beispiel 2 × 2. Du bestimmst, wie viele Fotos nebeneinander und untereinander stehen |
| **Feste Größe** | 9 × 13, 10 × 15, 13 × 18, 15 × 20 oder 20 × 30 cm oder **Eigene Größe**. DCIM Toolbox legt so viele auf eine Seite, wie passen |
| **Kontaktabzug mit Dateinamen** | Viele kleine Bilder mit ihrem Namen darunter, anfangs 4 × 5 je Seite |

Der **Abstand** gilt zwischen den Fotos. Passt die Aufteilung nicht auf das Papier, steht das in der Vorschau.

Unter **Darstellung** wählst du, was mit Fotos geschieht, die ein anderes Seitenverhältnis haben:

- **Ganzes Foto zeigen** lässt nichts weg. Neben dem Foto kann Papier frei bleiben.
- **Fläche füllen** schneidet ab, was übersteht. Bei **Feste Größe** ist das voreingestellt, damit 10 × 15 cm auch 10 × 15 cm werden. Verschiebe den Ausschnitt in der Vorschau mit der Maus. Nach einem Klick auf das Foto geht das auch mit den Pfeiltasten.

Mit dem Häkchen **Fotos drehen, wenn sie so größer werden** dreht DCIM Toolbox ein Querformat auf einer hohen Seite um 90 Grad. Es ist anfangs gesetzt. Beim Kontaktabzug dreht und beschneidet DCIM Toolbox nichts.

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

Eine Vorlage stellt Papier, Rand, Aufteilung und Darstellung ein. Den Drucker wählst du selbst. Kennt er das Papier der Vorlage nicht, bleibt das bisherige, und unten steht ein Hinweis. Bietet er das Papier nicht randlos an, druckt DCIM Toolbox mit Rand.

Eigene Vorlagen: Stelle alles ein, klicke auf **Als Vorlage sichern …** und gib einen Namen ein. Gibt es schon eine eigene Vorlage mit diesem Namen, wird sie ersetzt. Deine Vorlagen stehen in der Liste unter den mitgelieferten. Änderst du nach der Wahl einer Vorlage eine Einstellung, steht in der Liste wieder „Eigene Einstellungen“. Um eine eigene Vorlage zu entfernen, wähle sie, klicke auf **Löschen** und bestätige die Rückfrage. Mitgelieferte Vorlagen lassen sich nicht löschen.

### Randlos drucken

Randlos druckt der Drucker etwas über das Papier hinaus, damit kein weißer Streifen bleibt. Was dort liegt, fehlt auf dem Ausdruck. Die Vorschau zeigt diese Grenze als gestrichelte Linie, etwa 3 mm innerhalb des Papierrands. Achte darauf, dass nichts Wichtiges außerhalb liegt. Den genauen Wert verrät macOS nicht, er hängt vom Drucker ab.

### Reicht die Auflösung?

Unter der Vorschau steht rechts, mit wie vielen Punkten je Zoll gedruckt wird. Bei mehreren Fotos zählt das mit dem niedrigsten Wert. Unter 150 Punkten je Zoll warnt DCIM Toolbox, dass Fotos unscharf werden. Wähle dann eine kleinere Größe. Schneidest du ein Foto [von Hand](#ein-foto-einzeln-drehen-und-zuschneiden) weiter zu, rechnen Angabe und Warnung das mit ein. Für PDF-Dateien gibt es keine Angabe, weil DCIM Toolbox sie in der passenden Größe neu berechnet.

Schon vor dem Drucken siehst du im Info-Bereich, wie groß sich ein Foto drucken lässt. Wähle ein einzelnes Foto aus. In der Zeile **Druckgrößen** steht, welche gängigen Formate es **sehr gut** (ab 300 Punkten je Zoll) oder **gut** (ab 150) füllt und ab welcher Größe es **zu wenig Auflösung** hat. Geprüft werden 9 × 13, 10 × 15 und 13 × 18 cm, A4, 20 × 30 cm, A3 sowie 30 × 45, 40 × 60, 50 × 75 und 60 × 90 cm.

- Gerechnet wird randlos, das Foto füllt das Papier ganz. Hat es ein anderes Seitenverhältnis als das Papier, fällt etwas weg, und die Auflösung sinkt entsprechend.
- Zeigst du mit der Maus auf die Zeile, steht für jedes Format da, mit wie vielen Punkten je Zoll gedruckt wird und wie viel Prozent des Fotos wegfallen.
- Ist ein Standarddrucker eingerichtet, steht darunter, bis zu welchem dieser Formate er druckt, zum Beispiel „Canon G600 series druckt bis A4“. Dafür zählt das größte Papier, das sein Treiber anbietet. Gemeint ist der Standarddrucker von macOS, nicht der zuletzt beim Drucken gewählte.
- Die Zeile gibt es auch bei RAW-Dateien, mit ihrer vollen Auflösung, und bei TIFF. Bei Videos und PDF-Dateien fehlt sie.

### Als PDF speichern

Klicke auf **Als PDF speichern …** statt auf **Drucken …**. Die PDF-Datei enthält alle Seiten, wie die Vorschau sie zeigt. Das geht auch, wenn kein Drucker eingerichtet ist.

### Gut zu wissen

- **Auf echtem Papier ist das Drucken noch nicht geprüft**, nur als PDF und als Ausgabe des Druckertreibers in eine Datei. Drucke zuerst eine einzelne Seite zur Probe.
- Von Videos druckt DCIM Toolbox ein Standbild. Du kannst es nicht selbst aussuchen.
- Von PDF- und TIFF-Dateien druckt DCIM Toolbox die erste Seite. Mit **Alle Seiten von PDF und TIFF** druckst du jede. Das Häkchen erscheint nur, wenn solche Dateien dabei sind.
- Fehlt eine Datei oder lässt sie sich nicht lesen, steht das unten auf der Seite **Drucken**. Die übrigen kannst du trotzdem drucken. Nicht genannt werden Dateien einer Sammlung, die DCIM Toolbox schon beim letzten Abgleich nicht mehr gefunden hat.
- DCIM Toolbox merkt sich Drucker, Papier, Rand und Aufteilung, sobald du druckst oder ein PDF speicherst.
- **Schließen** oder Esc hält einen laufenden Druck oder das Speichern als PDF an. Ein halbes PDF bleibt nicht liegen.

## Kopieren, verschieben und löschen

- **Bearbeiten → Kopieren nach …** legt Kopien in einen anderen Ordner. Die Kopien beginnen ohne Sterne, Schlagwörter und Sammlungen.
- **Bearbeiten → Verschieben nach …** verschiebt die Dateien. Deine Angaben wandern mit.
- **Bearbeiten → In den Papierkorb** legt die Dateien in den Papierkorb des Mac. Bei mehreren Dateien fragt DCIM Toolbox nach, bei einer einzelnen nicht.

Gibt es am Ziel schon eine Datei mit diesem Namen, hängt DCIM Toolbox „(2)“ an.

### Dateien organisieren

Mit **Bearbeiten → Dateien organisieren …** verschiebst du Fotos und Videos in Ordner, die sich aus ihren Angaben ergeben, zum Beispiel nach Aufnahmedatum. Ohne Auswahl gilt es für alle angezeigten Dateien.

Einen ganzen Ordner räumst du mit einem Rechtsklick darauf in der Bibliothek auf: **Dateien organisieren …** nimmt alle Fotos und Videos darin samt Unterordnern und schlägt den Ordner selbst als Zielordner vor, ohne ihn für das nächste Mal zu merken. Aus `iphone` wird so etwa `iphone/2024/2024-05-17`. Dasselbe gibt es im Menü einer Sammlung, dann mit dem zuletzt benutzten Zielordner.

1. Wähle unter **Zielordner** mit **Wählen …**, wohin die Ordner kommen. Beim ersten Mal schlägt DCIM Toolbox den Bibliotheksordner der ersten Datei vor, danach den zuletzt benutzten Zielordner.
2. Wähle eine **Vorlage** oder schreib ein eigenes Muster unter **Ordner**. Ein Schrägstrich trennt Unterordner. Die Vorlage **Jahr / Jahr-Monat-Tag** (`{jahr}/{jahr}-{monat}-{tag}`) legt ein Foto vom 17. Mai 2024 unter `2024/2024-05-17` ab. Die Platzhalter sind dieselben wie beim [Umbenennen](#dateien-umbenennen), die Bausteine fügen sie ein. Mit **Speichern …** hältst du ein eigenes Muster als Vorlage fest, mit **Löschen** entfernst du eine eigene Vorlage wieder. Das zuletzt benutzte Muster steht beim nächsten Mal schon im Feld.
3. Der Baum zeigt, wo jede Datei landet. Nimm einzelne Dateien oder ganze Ordner mit dem Häkchen heraus.
4. Klicke auf **Verschieben**.

- Der Dateiname bleibt. Gibt es ihn am Ziel schon, hängt DCIM Toolbox „(2)“ an und schreibt das daneben. Überschrieben wird nie etwas.
- Fehlt einer Datei das Aufnahmedatum, nimmt das Muster das Änderungsdatum. Fehlt die Kamera, steht „Unbekannt“ im Ordnernamen. Solche Dateien haben einen roten Hinweis und sind zunächst abgewählt. Hake sie an, wenn sie trotzdem mitsollen.
- RAW und JPG mit demselben Namen landen immer im selben Ordner.
- Sterne, Schlagwörter, Sammlungen und Personen wandern mit, ebenso Sprachnotizen, XMP-Dateien und Entwicklungen aus ART.
- Dateien, die in deinem Archiv [so bleiben sollen](#so-lassen), lässt das Fenster aus und nennt ihre Zahl.
- Dateien, die schon im richtigen Ordner liegen, bleiben, wo sie sind. Leere Ordner bleiben stehen.
- Liegen alle Dateien in deinem [Archiv](#archiv-prüfen), schlägt das Fenster dessen Zielordner vor, auch beim Rechtsklick auf einen Ordner darin. Ohne eigene Einstellung ist das der Archivordner selbst. Sobald der Zielordner im Archiv liegt, gilt dessen Muster statt des zuletzt benutzten. Änderst du es, warnt dich das Fenster; als Vorgabe für das nächste Mal merkt es sich das Muster dann nicht. In ein Archiv mit dem Profil Revisor kommst du nur über [Ins Archiv einsortieren](#ins-archiv-einsortieren).
- Liegt der Zielordner außerhalb deiner Bibliotheksordner, erscheinen die Dateien danach nicht mehr in der Bibliothek, bis du den Ordner hinzufügst.

### Auf einen Ordner ziehen

Einzelne Fotos und Videos verschiebst du am schnellsten mit der Maus: Wähle sie im Raster aus und zieh sie links auf einen Ordner, unter **Bibliothek** oder unter **Ordner**. Der Ordner unter dem Zeiger wird hervorgehoben. Nach einer Rückfrage wie „2 Dateien nach „Urlaub 2024“ verschieben?“ und **Verschieben** liegen sie dort.

- Das geht nur mit Ordnern in deinen Bibliotheksordnern. Dateien, die schon in diesem Ordner liegen, bleiben, wo sie sind.
- Wie oben ziehen Sterne, Schlagwörter, Sammlungen, Sprachnotizen, XMP-Dateien und Entwicklungen aus ART mit. Ist ein Name am Ziel schon vergeben, bekommt die Datei eine Nummer wie „(2)“. Überschrieben wird nichts.
- Dateien aus dem Finder nimmt der Baum nicht an. Neue Ordner nimmst du mit **Datei → Bibliotheksordner …** auf.
- Solange ein Workflow, das Einsortieren oder das Einlesen einer Karte auf der Seite [Import](#import) läuft, nimmt die Seitenleiste nichts an.

### Sicher verschieben und zurücknehmen

Ob du mit **Verschieben nach …**, **Dateien organisieren …**, einem Workflow oder mit der Maus verschiebst: Die App
überschreibt nie eine Datei, auch nicht, wenn im selben Moment ein anderes Programm am Ziel eine anlegt. Hat sich eine
Datei seit dem Start des Verschiebens verändert, bleibt sie liegen, und die App nennt sie dir. Liegt das Ziel auf einem
anderen Laufwerk, kopiert die App die Datei, vergleicht die Kopie Byte für Byte über eine Prüfsumme mit dem Original und
löscht das Original erst danach.

Jedes Verschieben merkt sich die App in einem Journal. Mit **Bearbeiten → Letztes Verschieben zurücknehmen …** holst du
die Dateien des jüngsten Verschiebens an ihren alten Ort zurück, samt Sternen, Schlagwörtern, Sprachnotizen und
XMP-Dateien. Vorher fragt die App nach, etwa „2 Dateien an ihren alten Ort zurückbringen?“.

- Ordner, die beim Verschieben neu entstanden sind, entfernt die Rücknahme wieder, wenn sie leer sind. Liegt darin
  inzwischen eine andere Datei, bleibt der Ordner.
- Eine Datei, die du seitdem verändert hast, oder eine, deren alter Platz inzwischen belegt ist, bleibt, wo sie ist. Die
  Rückfrage nennt sie.
- Ein zweiter Aufruf nimmt das Verschieben davor zurück.
- Bricht die App mitten im Verschieben ab, etwa weil der Mac ausgeht, prüft sie beim nächsten Start, wie weit sie kam,
  und trägt das nach. Auch Begleitdateien, die noch am alten Ort liegen, zieht sie dann nach. Ist ein Laufwerk gerade
  nicht angeschlossen, holt sie es bei einem späteren Start nach. Ist bei einer Datei nicht eindeutig, wo sie liegt, sagt
  sie dir das.
- Verschieben und Zurücknehmen gehen auch auf Laufwerken mit exFAT. Nur ein [Archiv](#archiv-prüfen) kannst du dort nicht führen.
- Umbenennen lässt sich so nicht zurücknehmen, ebenso wenig, was du vor Version 0.39.0 verschoben hast.
- Liegen die Dateien auf einem externen Laufwerk, nimm am besten zurück, bevor du es abziehst. Danach kann es sein, dass
  die App sie für verändert hält und liegen lässt.

### Archiv prüfen

Unter **Bearbeiten → Archiv prüfen …** prüft die App den Ordner, in dem deine Fotos und Videos geordnet liegen. Sie liest
dabei nur und ändert nichts im Archiv.

1. **Ordner registrieren …** wählt das Archiv. Das entfällt, wenn du den Ordner schon mit **Als Archiv hinzufügen** in
   die Bibliothek aufgenommen hast. Danach legst du seine Ordnung fest. Die App [erkennt sie](#ist-das-dein-archiv),
   wenn möglich, an den vorhandenen Ordnern und trägt sie ein:
   - **DIP-Standard** prüft die Ordner gegen ein Muster. Du wählst eine **Vorlage**, etwa **Jahr / Monat**, oder
     schreibst ein eigenes ins Feld **Ordnermuster**; unten im Fenster steht ein Beispiel. Dateinamen sind frei, solange
     **Dateinamen prüfen** nicht angekreuzt ist. Mit Häkchen erwartet die Prüfung Namen wie `2024-05-17-143000.jpg`.
     Dahinter darf ein Zähler stehen (`-01` oder ein Buchstabe wie in `2024-05-17-143000a.jpg`), nach einem `_` auch der
     Originalname: `2024-05-17-143000_IMG_0332.jpg`.
   - **Revisor** verlangt `Kamera/JJJJ/MM/TT` und Namen wie `2024-05-01-143000.jpg`, bei gleicher Sekunde mit `-01`,
     `-02` usw. Hier werden die Namen immer geprüft, das Kästchen ist deshalb gesperrt.

   Die App merkt sich, auf welchem Laufwerk und in welchem Ordner das Archiv liegt. Steckt eine andere Platte mit
   gleichem Namen, ist das Archiv nicht angeschlossen, liegt es auf einem Dateisystem ohne sicheres Verschieben (etwa
   exFAT) oder überschneidet es sich mit dem Katalog, prüft sie nicht und sagt dir, woran es liegt.

   Im selben Fenster stehen **Inbox-Ordner** und **Zielordner** fürs [Einsortieren](#ins-archiv-einsortieren).

   **Einstellen …** öffnet es später wieder. Ein anderes Profil, Muster oder ein anderer Inbox-Ordner gilt ab dem
   nächsten Prüflauf. Mit Läufen nach der alten Ordnung vergleicht der Bericht dann nur die Dateien, nicht die Befunde.
   **Dateinamen prüfen** wirkt dagegen sofort, auch auf die Berichte älterer Läufe.
   Registrierst du denselben Ordner noch einmal, stehen seine bisherigen Angaben schon da, und die Prüfläufe bleiben.

   **Entfernen …** führt den Ordner nicht mehr als Archiv: Nach einer Rückfrage löscht die App seine Prüfläufe,
   Prüfsummen und die Baseline aus dem Katalog, ebenso Inbox-Ordner, Zielordner, die Wahl
   bei **Dateinamen prüfen** und alles unter **So lassen**. Das lässt sich nicht zurücknehmen. Deine Dateien bleiben unverändert. In Workflows, die
   in dieses Archiv einsortieren, steht danach „Archiv fehlt“; wähle dort ein anderes aus.
2. **Prüfen** liest den Bestand ein und wendet die Regeln an. Das Muster muss am Ende des Ordnerpfads stehen; davor darf
   ein beliebiger Ordner liegen. Begleitdateien wie XMP zählen nicht.
3. **Mit Prüfsummen prüfen** liest zusätzlich jede Datei ganz und bildet eine SHA-256-Prüfsumme. Das dauert bei großen
   Archiven lange, nur so findet die Prüfung aber Dubletten. Stimmt der Bestand, bestätigst du diesen Lauf mit **Als
   Baseline bestätigen**.

Der Bericht ordnet die Befunde nach Art und nennt unter **Befunde nach Art** je Art die Zahl der Dateien und ihre Größe:

| Art | Was gemeldet wird |
|---|---|
| Dubletten | Dateien mit genau gleichem Inhalt, nur nach einem Lauf mit Prüfsummen. **Schon im Archiv** heißt: Die Kopie liegt in der Inbox, dieselbe Datei auch im Archiv. Alle anderen heißen **Doppelt**. |
| Falscher Ordner | Der Ordner folgt nicht der Ordnung, etwa „Weicht vom Muster ab“, „Ungültiges Datum“ oder „Datumsteile passen nicht zusammen“ (`2024/2023-05-01`). |
| Datum passt nicht zum Ordner | Der Ordner passt zum Muster, der Dateiname nennt aber ein anderes Jahr, einen anderen Monat oder Tag, zum Beispiel `2024/06/2024-03-14-115115.jpg`. Verglichen wird nur, was das Muster enthält. |
| Abweichender Name | Der Dateiname folgt nicht der erwarteten Form. Beim Profil DIP-Standard nur, wenn **Dateinamen prüfen** angekreuzt ist. |

- Bei Dubletten steht unter **Gleich wie** die Datei, mit der die Kopie übereinstimmt. Sie selbst zählt nicht als Befund.
  Die App nimmt dafür eine Datei im Archiv vor einer in der Inbox, dann die im richtigen Ordner und die mit richtigem
  Namen ohne Zähler. Eine Datei, die [so bleiben soll](#so-lassen), geht allen vor.
- Ein Datum im Namen erkennt die App auch in anderen Schreibweisen, etwa `IMG_20240517_143000.jpg`. Ohne Trennzeichen
  zählt es nur mit der Uhrzeit dahinter. Das Aufnahmedatum in der Datei prüft sie hier nicht.
- In der Inbox zählen nur Dubletten, dort liegt ja noch Unsortiertes.
- **Ordner mit den meisten Befunden** zeigt bis zu 15 Einträge, damit du siehst, wo sich das Aufräumen lohnt.

#### So lassen

Manche Ordner liegen mit Absicht anders, etwa `2025/10/Hochzeit` in einem Archiv nach Jahr und Monat. Damit sie nicht immer
wieder als Befund erscheinen und niemand sie versehentlich auflöst:

1. Klicke unter dem Bericht auf **Befunde …** und wähle oben die Art, etwa **Falscher Ordner**. Die Ordner mit den meisten
   Befunden stehen zuerst; aufgeklappt siehst du ihre Dateien.
2. Wähle Ordner oder einzelne Dateien und klicke auf **So lassen**. An den Dateien ändert das nichts.

- Falscher Ordner, Datum und Name zählen dort nicht mehr als Befund. Das gilt sofort, auch für die Berichte älterer Läufe.
- **Ins Archiv einsortieren**, **Dateien organisieren** und Workflows verschieben nichts daraus. Von Hand verschieben
  kannst du die Dateien weiterhin.
- Ein Ordner gilt samt allem darin, auch für Neues. Bei einer einzelnen Datei bleiben die übrigen Dateien derselben Aufnahme
  mit, etwa das RAW zum JPG.
- Dubletten meldet der Bericht dort weiterhin. Als Bezug nimmt er dann die Datei im geschützten Ordner.
- Gemerkt wird der Ort. Benennst du den Ordner um oder verschiebst ihn, wähle ihn neu aus.
- Das ganze Archiv und die Inbox lassen sich nicht so lassen.

Was so bleibt, steht im Bericht unter **So gelassen** und im Fenster **Befunde** unter derselben Art. Dort hebt **Wieder
prüfen** es auf.

Der Bericht zeigt die Befunde nur an: Er verschiebt, benennt um und löscht nichts. Er entsteht aus dem gespeicherten Lauf,
deshalb erscheinen die Befunde auch bei älteren Läufen, Dubletten nur bei solchen mit Prüfsummen.

Jeder spätere Bericht vergleicht mit der Baseline, ohne Baseline mit dem vorigen Lauf. Er zeigt neue, weiterhin offene und
behobene Befunde sowie neue, fehlende, verschobene und geänderte Dateien. Besonders wichtig ist **Inhalt ohne Spur
verändert**: Größe und Änderungszeit sind gleich, der Inhalt nicht. Das deutet auf einen Fehler des Laufwerks; hol die
Datei dann aus einer Sicherung zurück.

**Bericht sichern …** schreibt den Bericht als HTML, Markdown, Text, CSV oder JSON. Im Fenster zeigt der Bericht je
Liste die ersten 300 Einträge, die gesicherte Datei alle. Die App behält die letzten zehn Läufe je Archiv und die
Baseline. Sie liegen im Katalog und gehören damit zur Katalogsicherung.

Dasselbe geht im Terminal, etwa für eine regelmäßige Prüfung. Die Kommandozeile gibt es vorerst nur, wenn du die App
aus dem Quelltext startest (`uv run dcim-toolbox-cli …`), in der fertigen App ist sie noch nicht enthalten. Sie benutzt
denselben Katalog wie die App, beende diese deshalb vorher:

```bash
dcim-toolbox-cli archive register /Volumes/Fotos/Archiv --pattern "{jahr}/{monat}"
dcim-toolbox-cli archive names on
dcim-toolbox-cli archive keep 2025/10/Hochzeit
dcim-toolbox-cli check --hash
dcim-toolbox-cli baseline confirm LAUF
dcim-toolbox-cli report --format html --output bericht.html
```

Ohne `--pattern` gilt beim ersten Registrieren `{jahr}/{jahr}-{monat}-{tag}`, später bleibt die bisherige Ordnung.
`--profile revisor` wählt das Profil Revisor. `archive names on` schaltet **Dateinamen prüfen** ein, `archive names off`
wieder aus; das wirkt nur beim Profil DIP-Standard. `archive keep` lässt einen Ordner oder eine Datei so,
`archive unkeep` hebt das auf, `archive kept` listet alles auf.

`check` und `report` enden mit 0 ohne Befund, mit 1 bei Befunden (auch Dubletten) oder Abweichungen, mit 2 bei
einem Fehler oder einem unvollständigen Lauf. `--data-dir` wählt wie beim Start der App einen anderen Datenordner.

### Archive in der Seitenleiste

In der Bibliothek stehen deine Archive links unter **Ordner**, beim jeweiligen Laufwerk. Du erkennst sie am eigenen
Symbol. Fährst du mit der Maus darüber, siehst du, nach welchem Muster das Archiv geordnet ist.

- Die Inbox ist der eigene Abschnitt [Import](#import) gleich unter **Alle Medien**, mit der Zahl der Dateien darin. Er
  erscheint, wenn das Archiv zur Bibliothek gehört. Unter **Alle Medien** und in der
  **Zeitleiste** erscheinen sie erst nach dem Einsortieren, sonst stünde dort vieles doppelt. Suche, **Favoriten**,
  **Erkunden** und **Aufräumen** beziehen sie mit ein.
- Ein Archiv in grauer Schrift ist registriert, aber nicht in der Bibliothek: Seine Fotos und Videos sind nicht erfasst.
  Ein Klick öffnet **Archiv prüfen**. Mit einem Rechtsklick und **Zur Bibliothek hinzufügen** nimmst du es auf, ohne
  dass die App noch einmal nach der Ordnung fragt. Grau ist es auch, solange darin noch nichts erfasst ist.

Ein Rechtsklick auf ein Archiv bietet:

- **Archiv prüfen …** und **Ins Archiv einsortieren …** öffnen das jeweilige Fenster, das Archiv ist schon gewählt.
  Einsortieren geht auch mit einem Rechtsklick auf **Import**.
- **Archiv einstellen …** ändert Profil, Muster, **Dateinamen prüfen**, Inbox-Ordner und Zielordner, wie
  **Einstellen …** im Fenster „Archiv prüfen“.
- **Nicht mehr als Archiv führen …** tut dasselbe wie **Entfernen …** dort: Prüfläufe, Prüfsummen und Baseline gehen nach
  einer Rückfrage verloren, deine Dateien bleiben, wo sie sind.

Jeden anderen Bibliotheksordner, der nicht schon in einem Archiv liegt, machst du mit einem Rechtsklick und **Als Archiv
führen …** zum Archiv. Die App erkennt seine Ordnung und fragt danach wie bei **Ordner registrieren …**.

### Import

Unter **Import** siehst du, was in der Inbox deines Archivs liegt, aufgeteilt in drei Reiter:

| Reiter | Was darin liegt | Unter dem Bild |
|---|---|---|
| **Neu** | noch nicht im Archiv | der Ordner, in den die Datei käme |
| **Schon im Archiv** | bitgleich mit einer Datei im Archiv | der Ordner dieser Datei |
| **Zu klären** | was das Einsortieren liegen lassen würde, etwa ohne Aufnahmedatum oder doppelt in der Inbox | der Grund |

Mehr steht im Tooltip. Hat ein Bild Sterne, eine Farbe oder Schlagwörter, stehen diese statt des Ordners darunter.
Ansehen, bewerten und filtern geht wie in jeder Ansicht.

Steckt eine Speicherkarte, steht sie unter den Reitern, mit der Zahl der neuen Dateien. **Einlesen …** kopiert sie nach
einer Rückfrage in die Inbox, in einen Unterordner mit dem Namen der Karte. Dort wählst du auf Wunsch auch einen Ordner
für eine zweite Kopie.

- Die Namen bleiben, wie die Kamera sie vergeben hat. Ordner nach Datum legt erst das Einsortieren an.
- Jede Kopie wird per Prüfsumme mit dem Original verglichen. Auf der Karte wird nichts gelöscht.
- Es läuft im Hintergrund, **Abbrechen** steht oben rechts. Ein neuer Klick auf **Einlesen …** setzt fort.
- Danach stehen die Bilder unter **Neu**, oder unter **Schon im Archiv**, wenn es sie dort bitgleich gibt.

Unter **Neu** sortierst du mit dem Knopf oben rechts ein: die ausgewählten Dateien, ohne Auswahl alle angezeigten.

1. Die App liest die Dateien und vergleicht sie noch einmal mit dem Archiv.
2. Eine Zusammenfassung nennt die Ordner und was in der Inbox bleibt. Erst mit **Einsortieren** geht es los.
3. Verschoben wird im Hintergrund, du kannst weiterarbeiten. **Abbrechen** hält an, schon Einsortiertes bleibt im Archiv.

Wählst du von einer Aufnahme nur das RAW oder nur das JPG, geht die andere Datei mit. Überschrieben wird nichts.
**Bearbeiten → Letztes Verschieben zurücknehmen …** bringt alles zurück. Solange einsortiert wird, warten andere Befehle,
die ganze Ordner verschieben. Für einzelne Ordner im Archiv gibt es weiter [Ins Archiv einsortieren](#ins-archiv-einsortieren).

Unter **Schon im Archiv** räumst du mit demselben Knopf die Dubletten weg: die ausgewählten, ohne Auswahl alle angezeigten.

1. Nach deiner Zustimmung liest die App jede Datei und ihre Kopie im Archiv noch einmal ganz und vergleicht sie.
2. Sind beide gleich, kommt die Datei aus der Inbox in den Papierkorb. Die im Archiv bleibt immer.
3. Sterne, Farben, Schlagwörter und Sammlungen gehen auf die Datei im Archiv über, ohne dort etwas zu ersetzen.

Das läuft im Hintergrund und dauert bei Zehntausenden Dateien Stunden. **Abbrechen** geht jederzeit, der Rest bleibt
dann in der Inbox. Liegen bleibt auch, was sich verändert hat oder eine XMP- oder andere Begleitdatei hat, die neben der Kopie im Archiv fehlt oder dort anders ist. Platz wird erst frei, wenn du den Papierkorb
leerst. Wartet unter **Zu klären** ein RAW, weil sein JPG schon im Archiv liegt, steht es danach unter **Neu**.

Die Aufteilung nutzt die Prüfsummen aus dem letzten [Prüflauf](#archiv-prüfen) mit Prüfsummen und liest keine Datei neu.
Ist eine Datei seitdem dazugekommen oder verändert und eine im Archiv genau gleich groß, steht sie unter **Zu klären** als
„Noch nicht mit dem Archiv verglichen“. Was die App noch nicht eingelesen hat, steht unter **Neu**, noch ohne Ziel.

### Ins Archiv einsortieren

Unter **Bearbeiten → Ins Archiv einsortieren …** (oder **Einsortieren …** im Fenster „Archiv prüfen“) legst du neue
Fotos und Videos an ihren Platz im Archiv. Das Archiv muss dafür registriert und angeschlossen sein.

- **Inbox-Ordner** ist der Ordner im Archiv, in den du Neues ablegst, voreingestellt `Inbox`. Die Archivprüfung lässt
  ihn aus. **Zielordner** ist der Ordner, unter dem das Muster beginnt; leer heißt: im Archiv selbst. Beides steht auch
  unter **Archiv einstellen …**.
- **Einsortieren aus** wählt die Inbox oder einen anderen Ordner im Archiv, etwa um ältere Ordner nachzuordnen.
- **Vorschau** zeigt je Datei das Ziel oder, warum sie liegen bleibt: ohne Aufnahmedatum, ohne Uhrzeit (Profil
  Revisor), Kamera ohne Ordner, bereits im Archiv, doppelt in dieser Auswahl, kein Foto oder Video oder weil
  sie [so bleiben soll](#so-lassen). Gehören mehrere
  Dateien zu einer Aufnahme (gleicher Name, etwa RAW und JPG) und kann eine davon nicht, warten alle.
- Beim Profil **Revisor** braucht jede Kamera einmal einen Ordnernamen. Die App schlägt einen vor (aus „FUJIFILM X-T5“
  wird „Fujifilm“), du änderst ihn bei Bedarf und klickst **Zuordnen**. Das gilt dann für alle Archive.
- **Einsortieren** verschiebt die Dateien sicher wie überall in der App, Begleitdateien eingeschlossen. Danach entfernt
  sie leer gewordene Ordner, die Inbox selbst bleibt. **Bearbeiten → Letztes Verschieben zurücknehmen …** legt auch die
  Ordner wieder an.

Ob eine Datei schon im Archiv liegt, erkennt die App am Inhalt (SHA-256), nicht am Namen. Sie liest dafür nur Dateien
gleicher Größe; Prüfsummen aus einem Prüflauf mit **Mit Prüfsummen prüfen** spart sie sich.

Im Workflow heißt derselbe Schritt **Ins Archiv einsortieren**. Er sortiert die Dateien ein, die bis dahin übrig sind,
und meldet, wie viele liegen bleiben. Die Gründe siehst du im Fenster. Ein Workflow verschiebt höchstens einmal, also
entweder **In Ordner verschieben** oder **Ins Archiv einsortieren**.

### Sprachnotizen und XMP-Dateien

Manche Kameras, etwa von Nikon, legen eine Sprachnotiz mit demselben Namen neben das Foto, zum Beispiel `DSC_1234.WAV` neben `DSC_1234.NEF`. Lightroom und andere Programme legen ähnlich eine XMP-Datei an, `DSC_1234.xmp` oder `DSC_1234.NEF.xmp`. Der RAW-Editor ART speichert deine Entwicklung in `DSC_1234.NEF.arp`, je nach Einstellung dort auch in `DSC_1234.arp`. Mit dem Foto verbunden sind diese Begleitdateien nur über den Namen. Deshalb nimmt DCIM Toolbox Sprachnotizen (WAV, M4A), XMP-Dateien, Entwicklungen aus ART (ARP) und weitere Begleitdateien (AAE vom iPhone, DOP, PP3, ON1, SRT, LRF, LRV und THM von Drohnen und Actionkameras) mit, wenn du eine Datei umbenennst, kopierst, verschiebst oder in den Papierkorb legst, auch unter [Duplikate](#duplikate-und-fast-gleiche-bilder). Bekommt die Datei einen neuen Namen, etwa „(2)“ am Ziel, bekommt ihn die Begleitdatei auch.

- Eine Begleitdatei ohne die Endung des Fotos im Namen, etwa `DSC_1234.WAV`, gehört zu allen Dateien dieser Aufnahme, also zu RAW und JPG. Beim Umbenennen, Verschieben und Löschen geht sie erst mit, wenn keine Datei der Aufnahme im alten Ordner bleibt. Wähle RAW und JPG deshalb zusammen aus. Bekommen beide verschiedene Namen, folgt sie dem RAW. Beim Kopieren wird sie immer mitkopiert.
- Eine Begleitdatei mit vollem Namen, etwa `DSC_1234.NEF.xmp`, gehört nur zu dieser einen Datei und geht immer mit ihr. Das gilt auch, wenn daneben `DSC_1234.NEF.jpg` liegt.
- Tauschen Dateien beim Umbenennen im Stapel ihre Namen oder rücken sie um eine Nummer weiter, behält jede ihre eigenen Begleitdateien.
- Schließe ein Foto in ART, bevor du es umbenennst oder verschiebst. ART speichert die Entwicklung erst beim Schließen und kennt den neuen Ort nicht.
- Liegt beim Umbenennen am neuen Namen schon eine Begleitdatei eines anderen Fotos, nennt DCIM Toolbox sie und benennt nichts um. Wähle einen anderen Namen oder räume die Datei vorher weg.
- Gibt es beim Verschieben oder Kopieren am Ziel schon eine Datei mit dem Namen der Begleitdatei, bleibt die Begleitdatei, wo sie war. DCIM Toolbox überschreibt nichts.
- Beim [Export](#exportieren) gehen Begleitdateien nicht mit. In der Bibliothek erscheinen sie nicht als eigene Dateien.

## Gelöschte Dateien und Bereinigung

Löschst du eine Datei, blendet DCIM Toolbox ihren Eintrag aus. Deine Angaben bleiben zunächst erhalten:

- Taucht die Datei wieder am selben Ort auf, etwa aus dem Papierkorb, sind nach dem nächsten Abgleich auch ihre Angaben wieder da.
- Fehlt sie länger als 30 Tage, löscht DCIM Toolbox den Eintrag beim nächsten vollständigen Abgleich.

Möchtest du nicht warten:

1. Wähle **Datei → Fehlende Dateien bereinigen …**. DCIM Toolbox gleicht zuerst die Bibliothek ab.
2. Lies, wie viele Dateien fehlen und ob Angaben verloren gehen.
3. Klicke auf **Einträge löschen** oder **Abbrechen**.

Das löscht nur Einträge im Katalog, keine Bilder. Gelöschte Einträge lassen sich nur aus einer [Datensicherung](#datensicherung) zurückholen. Das Zurückspielen ersetzt aber den ganzen Katalog, nicht nur einzelne Einträge.

Ist ein Laufwerk nicht verbunden oder ein Ordner leer oder nicht lesbar, lässt DCIM Toolbox die Einträge dort unangetastet. Du kannst eine externe Festplatte also länger als 30 Tage abgezogen lassen.

## RAW-Dateien

RAW-Dateien enthalten die Rohdaten der Kamera. DCIM Toolbox zeigt sie mit der Marke „RAW“. Die App kennt unter anderem RAF, CR2, CR3, NEF, ARW, DNG, ORF und RW2.

In der Einzelansicht siehst du zuerst das Bild, das die Kamera in die Datei gelegt hat. Mit **R** oder dem Knopf **RAW** berechnet DCIM Toolbox das Bild aus den Rohdaten. Das dauert etwas länger und kann andere Farben ergeben. Solange steht unten auf dem Bild **RAW wird entwickelt …**. Beim nächsten Bild beginnt DCIM Toolbox wieder mit dem Kamerabild.

Beim Export ist es umgekehrt: Ohne weitere Einstellung entwickelt DCIM Toolbox aus den Rohdaten. Möchtest du die Farben der Kamera, setze das Häkchen bei **RAW: Bild der Kamera nehmen statt zu entwickeln**. Je nach Kamera ist dieses Bild kleiner als die volle Auflösung. Mit dem Format **Original unverändert** kopierst du die RAW-Datei selbst.

Beim [Drucken](#drucken) nimmt DCIM Toolbox das Bild der Kamera. Nur wenn es für die gewählte Größe zu klein ist, entwickelt sie aus den Rohdaten.

## Videos

Ein Video startet, sobald du es öffnest. In der Leiste darunter findest du Abspielen, Position und Lautstärke. Die Leertaste hält an und spielt weiter. **M** schaltet den Ton aus und ein. DCIM Toolbox merkt sich die Lautstärke.

DCIM Toolbox kennt unter anderem MP4, MOV, M4V, AVI, MKV und WebM. Bewerten, Schlagwörter, vorgeschlagene Schlagwörter, [Bildtexte](#bildtexte), Sammlungen, Umbenennen, Bitgleiche Dateien, Fast gleiche Bilder und **Unscharf** funktionieren auch mit Videos. Vergleichen, Gesichtserkennung und **Augen zu** nicht. Beim [Export](#exportieren) werden Videos unverändert kopiert, samt Aufnahmeort. Beim [Drucken](#drucken) kommt ein Standbild aufs Papier.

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
| Cmd + Q | DCIM Toolbox beenden |

### In der Seitenleiste

| Taste | Wirkung |
|---|---|
| ↑ ↓ | Eintrag auswählen |
| ← → | Eintrag zu- oder aufklappen |
| Return oder Enter | Ausgewählten Eintrag öffnen |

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
| K | Scharfe Kanten zeigen oder ausblenden |
| R | RAW: Kamerabild oder Entwicklung |
| M | Video: Ton aus oder ein |
| Esc oder Enter | Zurück zur Übersicht |

### Beim Vergleichen, in Duplikaten und auf der Karte

| Taste | Wirkung |
|---|---|
| + und − | Zoomen (Vergleich und Karte) |
| Z | Einpassen oder 100 % (Vergleich) |
| K | Scharfe Kanten zeigen oder ausblenden (Vergleich und Fast gleiche Bilder) |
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

1. Wähle **Datei → Katalog sichern …**. DCIM Toolbox zeigt, was gesichert wird und wie viel Platz die Datei höchstens braucht.
2. Klicke auf **Sichern …** und wähle einen Ort, am besten auf einem anderen Laufwerk.
3. Warte, bis **Gesichert und geprüft** erscheint, und klicke auf **Fertig**.

Es entsteht eine einzelne Datei mit der Endung `.dcimcat`. Du musst DCIM Toolbox dafür nicht beenden.

| Enthalten | Nicht enthalten |
|---|---|
| Personen mit Namen, Gesichter und Ignorierte | Fotos und Videos |
| Sterne, Farben, Schlagwörter und Sammlungen, auch offene und verworfene Vorschläge | Miniaturen, DCIM Toolbox erzeugt sie neu |
| Bibliotheksordner, Workflows und Einstellungen | KI-Modelle und Ortsdaten, du kannst sie neu laden |
| Archive mit Prüfläufen, korrigierte Aufnahmezeiten und was von Speicherkarten schon eingelesen ist | Die Journale für [Letztes Verschieben zurücknehmen](#sicher-verschieben-und-zurücknehmen) |

Die Datei ist nicht verschlüsselt und enthält Namen und Gesichtsmerkmale. Gib sie deshalb nicht weiter.

DCIM Toolbox sichert nicht regelmäßig von selbst. Sichere den Katalog deshalb immer wieder, vor allem nach viel Arbeit an Personen, Schlagwörtern oder Sammlungen.

### Katalog zurückspielen

Das Zurückspielen ersetzt den ganzen jetzigen Katalog und die Einstellungen. Nur die Sprache, die Fenstergröße und der Ort des Katalogordners dieses Mac bleiben. Deine Fotos und Videos bleiben unverändert.

1. Auf einem neuen Mac: Kopiere möglichst zuerst deine Fotos und verbinde externe Laufwerke.
2. Wähle **Datei → Katalog zurückspielen …** und öffne die Sicherung. Sie endet auf `.dcimcat`, bei DIP Workbench auf `.dipcat` und bei Bildwerk auf `.bildwerk`.
3. Sieh nach, von wann sie ist und was darin steckt.
4. Prüfe unter **Wo liegen deine Fotos und Videos jetzt?** die Ordner. Steht bei einem **nicht gefunden**, wähle ihn aus, klicke auf **Anderen Ort wählen …** und zeige DCIM Toolbox den neuen Ort. Andere fehlende Ordner stellt DCIM Toolbox nach Möglichkeit genauso um. Liegt der Zielordner eines gespeicherten Workflows in einem umgestellten Ordner, zieht er mit.
5. Klicke auf **Zurückspielen**.

Fotos, die DCIM Toolbox am neuen Ort unverändert findet, muss sie nicht neu analysieren. Fehlende Fotos kannst du später an denselben Ort kopieren. DCIM Toolbox blendet sie so lange aus und behält ihre Angaben mindestens 30 Tage, gerechnet ab dem nächsten Abgleich.

Auf einem neuen Mac brauchst du auch die [KI-Modelle und Ortsdaten](#ki-modelle-und-ortsdaten-laden) wieder. Liegt ein [Archiv](#archiv-prüfen) jetzt auf einem anderen Laufwerk oder in einem neuen Ordner, registriere es dort noch einmal; Prüfläufe und Einstellungen bleiben.

Stammt die Sicherung aus einer neueren Version von DCIM Toolbox, wird sie abgelehnt. Aktualisiere dann zuerst die App.

### Das Zurückspielen rückgängig machen

Vor jedem Zurückspielen sichert DCIM Toolbox den jetzigen Katalog von selbst. Die letzten 5 Stände bleiben erhalten.

1. Wähle **Datei → Katalog zurückspielen …**.
2. Öffne im Auswahlfenster im Katalogordner den Ordner `backups`, also `~/Pictures/DCIM Toolbox/backups`, wenn du den Katalog nicht verschoben hast. Bist du von DIP Workbench umgestiegen, heißt der Katalogordner meist noch so.
3. Öffne die Datei **Vor dem Zurückspielen** mit dem passenden Datum und spiele sie wie oben zurück.

### Wo der Katalog liegt

Wie bei Lightroom liegen Katalog, Miniaturen und die Sicherungen vor dem Zurückspielen zusammen in einem Ordner, dem Katalogordner. Er liegt anfangs in deinem Ordner „Bilder“ unter `~/Pictures/DCIM Toolbox`. Einstellungen, KI-Modelle, Ortsdaten und die Journale fürs Zurücknehmen gehören zu diesem Mac und bleiben in `~/Library/Application Support/DCIM Toolbox`, die Kartenbilder in `~/Library/Caches/DCIM Toolbox`.

Bis Version 0.28 lag der Katalog ebenfalls in diesem Ordner, der bis 0.39.1 `DIP Workbench` hieß. Steigst du von dort um, kopiert DCIM Toolbox ihn beim ersten Start einmal in den Katalogordner, prüft die Kopie und nimmt Sicherungen und Miniaturen mit. Miniaturen, die nicht mitkommen, legt sie neu an. Die alte Datei bleibt dort als `catalog vor dem Umzug.db` liegen. Läuft alles, kannst du sie löschen. Hat noch eine andere App den Katalog offen, bleibt er für diesen Start am alten Ort, und DCIM Toolbox versucht den Umzug beim nächsten Start wieder.

So verschiebst du den Katalogordner, etwa auf ein externes Laufwerk:

1. Wähle **Datei → Katalog verschieben …**. Oben steht, wo der Katalog jetzt liegt.
2. Klicke auf **Verschieben …** und wähle den neuen Ort. Ist der gewählte Ordner leer, kommt der Katalog direkt hinein, sonst in einen neuen Ordner `DCIM Toolbox` darin. Liegt dort schon ein Katalog, bricht DCIM Toolbox ab.
3. Warte, bis **Fertig** erscheint. Die Miniaturen ziehen danach im Hintergrund nach.

Du musst DCIM Toolbox dafür nicht beenden. Läuft gerade ein Workflow oder ein XMP-Abgleich, warte, bis er fertig ist. Am alten Ort bleibt kein Katalog zurück.

Ist der Katalogordner beim Start nicht erreichbar, etwa weil das Laufwerk fehlt, fragt DCIM Toolbox nach. Schließ das Laufwerk an und klicke auf **Nochmal versuchen**. Mit **Anderen Ordner wählen …** öffnest du einen anderen Katalogordner. Liegt darin noch kein Katalog, beginnt dort ein neuer, leerer.

Du kannst den Katalogordner auch von Hand kopieren, aber nur, wenn DCIM Toolbox beendet ist. Eine solche Kopie lässt sich nicht über das Menü zurückspielen. Ein zurückgespielter Katalog landet immer im jetzigen Katalogordner.

## Datenschutz

### Was auf deinem Mac bleibt

Deine Fotos und Videos, alle Angaben im Katalog, die Gesichtserkennung, die Vorschläge für Schlagwörter, die Suche nach Bildinhalten, das Vergrößern mit KI und die Prüfung auf Unschärfe und geschlossene Augen. DCIM Toolbox hat kein Benutzerkonto. Fotos und Videos lädt sie nur hoch, wenn du beim Export ausdrücklich ein Ziel aus rclone wählst, siehe [Hochladen mit rclone](#hochladen-mit-rclone). Beim [Export nach Apple Fotos](#nach-apple-fotos-exportieren) gibt DCIM Toolbox die Dateien nur an die App Fotos auf deinem Mac. Ist dort die iCloud-Fotomediathek eingeschaltet, lädt Fotos sie zu iCloud hoch.

Der Katalog enthält Namen und Merkmale der erkannten Gesichter. Er ist nicht verschlüsselt. Wer deinen Benutzerordner oder das Laufwerk mit dem [Katalogordner](#wo-der-katalog-liegt) lesen kann, kann auch den Katalog lesen. Dasselbe gilt für jede [Sicherung des Katalogs](#katalog-sichern): Wer die Datei hat, kann Namen und Gesichtsmerkmale lesen.

### Was ins Netz geht

| Wann | Wohin | Was dort ankommt |
|---|---|---|
| Du klickst auf **Herunterladen** | huggingface.co (KI-Modelle), download.geonames.org (Ortsdaten) | Deine IP-Adresse, welche Datei du lädst und die Version von DCIM Toolbox |
| Du hast **Kartenbilder laden** zugestimmt und eine Karte ist zu sehen | tile.openstreetmap.org | Deine IP-Adresse, der gezeigte Kartenausschnitt und die Version von DCIM Toolbox |
| Du richtest ein Ziel ein oder klickst auf **Verbindung prüfen** | der Anbieter oder Server des Ziels | Deine IP-Adresse und deine Anmeldung, also Benutzer und Passwort oder die Erlaubnis aus dem Browser. rclone fragt dabei die Ordner der obersten Ebene ab |
| Du richtest pCloud, Google Drive, Dropbox oder OneDrive ein | die Anmeldeseite des Anbieters in deinem Browser | Was du dort eingibst. Der Anbieter erfährt, dass du rclone den Zugriff erlaubst |
| Du exportierst zu einem Ziel aus rclone | der Anbieter, den du in rclone eingerichtet hast, etwa pCloud | Die exportierten Dateien mit allem, was sie enthalten, auch Aufnahmeort, EXIF-Angaben, Bildtexte und Schlagwörter, wenn du sie nicht abwählst. Dazu deine IP-Adresse und deine Anmeldung bei diesem Anbieter |
| Du klickst nach dem Hochladen auf **Link kopieren** | derselbe Anbieter | Die Bitte um einen öffentlichen Link zum Zielordner. Wer den Link hat, sieht den ganzen Ordner |

Die Zustimmung zu den Kartenbildern gilt dauerhaft, auch für die kleine Karte im Info-Bereich. Bei einem Bild mit GPS-Daten zeigt der Ausschnitt die Umgebung des Aufnahmeorts.

Die Ortsnamen ermittelt DCIM Toolbox nach dem Download ohne Internet.

Das Einrichten, Prüfen und Hochladen erledigt rclone, ein eigenes Programm, das du selbst installierst. Es gehört nicht zu DCIM Toolbox. Was der Anbieter mit deinen Dateien macht, regeln seine Bedingungen.

## Häufige Fragen

### Verändert DCIM Toolbox meine Fotos?

Den Inhalt ändern nur zwei Befehle: **Datum aus Dateinamen schreiben …** nach einer Vorschau und **Zeit und Ort prüfen …**, wenn du **Auch in die Dateien schreiben** ankreuzt und bestätigst. Beide ändern nur Angaben zur Aufnahmezeit, nicht das Bild. Umbenennen, Verschieben und Löschen betreffen die Dateien selbst, aber nicht ihr Bild. Was du beim Export einstellst, etwa Zuschnitt oder Nachschärfen, gilt nur für die neuen Dateien.

### Warum finde ich keine Personen?

Prüfe der Reihe nach:

1. Ist unter **Datei → KI-Modelle und Ortsdaten …** die Gesichtserkennung vorhanden?
2. Liegt der Ordner in der Bibliothek?
3. Ist unter **Datei → KI beim Abgleich** ein Häkchen bei **Gesichter erkennen**? Ohne es wertest du Ordner [von Hand aus](#erst-einlesen-später-mit-ki-auswerten).
4. Ist die Erfassung fertig? Unten rechts darf kein Fortschritt mehr stehen.
5. Gibt es weniger als drei ähnliche Gesichter? Dann sieh unter **Unbekannte** nach.

### Warum sehe ich keine vorgeschlagenen Schlagwörter?

Prüfe der Reihe nach:

1. Ist unter **Datei → KI-Modelle und Ortsdaten …** das Paket „Schlagwörter vorschlagen“ vorhanden?
2. Liegt der Ordner in der Bibliothek?
3. Ist unter **Datei → KI beim Abgleich** ein Häkchen bei **Schlagwörter vorschlagen**? Ohne es wertest du Ordner [von Hand aus](#erst-einlesen-später-mit-ki-auswerten).
4. Ist die Auswertung fertig? Unten rechts darf kein Fortschritt mehr stehen.
5. Ist es ein Foto, eine RAW-Datei oder ein Video? Für PDF, TIFF und PSD gibt es keine Vorschläge.

Bei manchen Bildern ist sich das Modell bei keinem Begriff sicher genug. Dann bleibt die Liste leer.

### Warum ist ein Bild nicht in der Bibliothek zu sehen?

Vielleicht wurde es nach dem letzten Abgleich hinzugefügt. Wähle **Datei → Bibliothek neu abgleichen**. Prüfe auch, ob noch ein Filter oder das Häkchen **Nur ohne Sammlung** eingestellt ist. Liegt es in der Inbox deines Archivs, findest du es unter [Import](#import) statt unter **Alle Medien**.

### Ich habe Dateien im Finder verschoben. Sind meine Angaben weg?

Nein, solange Name und Inhalt gleich geblieben sind und der neue Ordner zur Bibliothek gehört. DCIM Toolbox ordnet sie beim nächsten Abgleich zu. Benenne Dateien lieber in DCIM Toolbox um. Ein im Finder umbenanntes Bild gilt als neue Datei ohne Angaben.

Hast du eine Datei kopiert statt verschoben und fehlt beim Abgleich das Laufwerk mit dem Original, behält das Original seine Angaben. Die Kopie bekommt dieselben, solange Name, Größe und Änderungszeit gleich sind. Danach gelten sie getrennt: Änderst du die Sterne der Kopie, bleiben die des Originals.

### Wie ziehe ich auf einen neuen Mac um?

Sichere auf dem alten Mac den Katalog mit **Datei → Katalog sichern …** und kopiere deine Fotos und Videos getrennt. Spiele die Sicherung auf dem neuen Mac zurück, siehe [Katalog zurückspielen](#katalog-zurückspielen). Liegen die Fotos dort an einem anderen Ort, gibst du ihn dabei an.

### Warum fehlt bei einem bearbeiteten Foto der Name der Person?

Hat ein anderes Programm die Datei geändert, untersucht DCIM Toolbox sie neu. Erkennbare Gesichter behalten dabei ihren Namen. Wurde ein Gesicht abgeschnitten oder stark verändert, musst du es noch einmal benennen. Sterne, Farben, Schlagwörter und Sammlungen bleiben.

### Kann ich die Kartenbilder wieder abschalten?

In der Oberfläche gibt es dafür zurzeit keinen Schalter.

### Darf ich DCIM Toolbox zweimal öffnen?

Nein. Zwei gleichzeitig laufende Programme würden in denselben Katalog schreiben.

### Unter welcher Lizenz steht DCIM Toolbox?

DCIM Toolbox ist freie Software unter der GNU GPL, Version 3 oder neuer, ohne jede Gewährleistung. Den Text und die Lizenzen aller mitgelieferten Teile zeigt **DCIM Toolbox → Über DCIM Toolbox** mit dem Knopf **Lizenzen …**. KI-Modelle, Ortsdaten und Karten haben eigene Lizenzen.

Einige mitgelieferte Teile stehen unter der GPL oder LGPL. Wo es ihren Quelltext gibt, steht oben im selben Fenster und in der Datei `Quelltexte.txt` im DMG.

### Wie viel Platz braucht DCIM Toolbox?

Alle Zusatzdaten zusammen belegen etwa 1,6 GB, mehr als die Hälfte davon das Paket „Schlagwörter vorschlagen“. Dazu kommt der [Katalogordner](#wo-der-katalog-liegt) mit dem Katalog, bis zu 5 Sicherungen aus der Zeit vor einem Zurückspielen und den Miniaturen. Beim Abgleich der Bibliothek legt DCIM Toolbox die Miniaturen gleich mit an, damit das Raster später sofort Bilder zeigt. Ist auf der Platte weniger als 1 GB frei, lässt sie das aus. Der Zwischenspeicher darf 2 GB oder 64 KB je Datei der Bibliothek belegen, je nachdem, was größer ist. Wird er größer, löscht DCIM Toolbox beim Start und nach dem Abgleich die Miniaturen, die am längsten nicht gebraucht wurden.
