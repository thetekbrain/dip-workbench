# DCIM Toolbox: Layout-Regeln

Grundlage ist das eigene Layout-Regelwerk (`~/Developer/personal/layout-regelwerk`), übertragen auf Qt. Dieses Dokument gilt für DCIM Toolbox. Das Regelwerk selbst enthält vor allem CSS und wird nicht kopiert.

Die Maße stehen nur in `src/dcim_toolbox/ui/theme.py`. `tests/test_layout.py` prüft, was sich automatisch prüfen lässt.

## Grundsätze

1. **Die Fotos sind der Inhalt.** Die Oberfläche bleibt grau. Farbe tragen nur Sterne, Farbmarkierungen und Fehler, auf dem Foto selbst auf Wunsch die [scharfen Kanten](#auf-fotos-und-karten). Der Akzent des Regelwerks ist hier `ink` (fast schwarz oder fast weiß).
2. **Zurückhaltung.** Keine Verläufe, kein Leuchten, keine Emojis, keine Zierlinien. Höchstens ein Hauptknopf pro Ansicht.
3. **Ein Maß, überall.** Nichts pro Ansicht „ein bisschen“ anpassen.
4. **Flach.** Karten haben einen Rahmen und keinen Schatten.

## Abstände

| Name | Wert | Wofür |
|---|---|---|
| `TIGHT` | 4 | Symbol zu Text, sehr enge Gruppen |
| `GAP` | 8 | innerhalb einer Gruppe, zwischen Knöpfen |
| `ROW` | 12 | zwischen Formularzeilen, oben und unten in Leisten |
| `PAD` | 16 | Rand von Leisten und Bereichen, zwischen Blöcken |
| `GROUP` | 24 | Rand von Dialogen, zwischen Abschnitten |

- Als Zahl erlaubt sind nur 0, 1 (Rahmen), 2 (Titel und Unterzeile, Symbolknöpfe nebeneinander) und 3 (Innenrand der Umschaltleiste).
- Nicht rechnen: kein `GAP + 2`, sondern den nächsten Wert nehmen.
- Links und rechts derselbe Rand. Was untereinander steht, beginnt auf derselben Linie.
- Eine begründete Ausnahme bekommt in derselben Zeile den Kommentar `# Layout: Grund`.

## Höhen und Ecken

| Baustein | Höhe | Radius |
|---|---|---|
| Knopf, Symbolknopf | 32 (`CONTROL`) | 10 |
| Eingabefeld, Auswahlfeld, Zahlenfeld | 32 | 8 |
| Karte, Gruppenrahmen | – | 12 |
| Zeile in der Navigation und in Menüs | 28 | – |
| Marke mit Text | – | rund |

**Innere Ecke = äußere Ecke − Abstand.** Beispiel Umschaltleiste: außen 10, Abstand 3, innen 7. Reicht ein Bild bis an den Rand einer Karte, sind die Ecken dort eckig.

## Schrift

| Rolle | Größe | Stärke | Wofür |
|---|---|---|---|
| `title` | 17 | 600 | Titel der Ansicht, einmal |
| Standard | 13 | 400 | alles andere |
| `section` | 12 | 600 | Überschrift eines Abschnitts |
| `muted` | 12 | 400 | Angaben und Hinweise |

Kleiner als 12 wird nichts. Rangfolge zuerst über Größe und Stärke, dann über `muted`, nie über Farbe.

## Symbole

Die Symbole stammen aus keiner Bibliothek. Claude hat sie für DCIM Toolbox als SVG-Pfade geschrieben, sie stehen in `_ICONS` in `theme.py`. Neue Symbole folgen derselben Machart: Raster 24 × 24, Linie 1,7, runde Enden, einfarbig. Werden Symbole aus einer Bibliothek übernommen, gehören Name, Version und Lizenz hierher.

## Text

- Text hat auf jeder Fläche mindestens 4,5:1 Kontrast. Auf ausgewählten Flächen (`select`) gilt das nur für `text`, nicht für `muted`.
- Texte so kurz, dass sie bei 1280 Punkten Fensterbreite nicht abgeschnitten werden. Was trotzdem gekürzt werden kann, zeigt den vollen Text als Tooltip.

## Dialoge und Menüs

- Knöpfe rechts unten, der Hauptknopf ganz rechts, Abbrechen davor.
- Beschriftung links, Feld rechts, beide auf einer Höhe (`_form` in `dialogs.py`).
- Menüs mindestens 168 breit. Kontextmenüs öffnen am Mauszeiger.

## Bewegung

DCIM Toolbox animiert nur, was etwas erklärt, zum Beispiel das Auseinanderziehen auf der Karte. Nichts dauert länger als 300 ms, nichts federt. Einzige Ausnahme ist der Flug zu einem anderen Kartenausschnitt (420 ms). Zeigen mit der Maus ändert nur die Fläche, nie Größe oder Lage.

## Auf Fotos und Karten

Auf Bildern sind halbdurchsichtiges Schwarz und Weiß erlaubt. Feste Farben für Kartenbilder stehen in `MAP`, weil die Karte in beiden Darstellungen hell ist.

Hinweise zum gezeigten Bild, etwa „Kaum scharfe Kanten gefunden“, stehen unten mittig auf dem Bild (`#overlay`): weiße Schrift auf halbdurchsichtigem Schwarz, Abstand `PAD` zum Rand. In der Leiste oben würden sie den Dateinamen verdrängen.

**Ausnahme scharfe Kanten:** Wer sie einschaltet (K, anfangs aus), sieht sie in deckendem Pink (`PEAKING` in `ui/theme.py`) auf dem Foto. Schwarz, Weiß oder Halbdurchsichtiges wären von Kanten im Motiv nicht zu unterscheiden. Pink kommt in Fotos selten vor und steht auf hellem wie dunklem Grund heraus. Die Farbe ist Teil der Bildanzeige, Knöpfe und Leisten bleiben grau.

## Was hier bewusst anders ist als im Regelwerk

- Grauer Akzent statt Blau, damit die Farben der Fotos nicht verfälscht wirken.
- Grundschrift 13 statt 14 und Zeilen mit 28 statt 44, weil eine Fotoverwaltung viel auf einmal zeigt.
- Dialogrand 24 statt 16.
- Menüs haben eckige Ecken. Qt braucht für runde ein durchsichtiges Fenster.
- Symbolknöpfe bekommen keinen Tastaturfokus. Ihre Befehle stehen auch im Menü oder haben eine Taste.

## Vor dem Abschluss

1. `uv run pytest -q tests/test_layout.py`
2. Geänderte Ansicht hell und dunkel ansehen, bei 1280 × 740 und schmal.
3. Nichts abgeschnitten, Kanten auf einer Linie, Abstände gleichmäßig?
