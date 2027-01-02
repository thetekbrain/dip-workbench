# Stand

Kurze Übergabe zwischen Sitzungen. Offene Wünsche stehen in `TODO.md`, Erledigtes je Commit in `docs/HISTORY.md`.
Das Repository ist öffentlich: keine privaten Namen, Pfade oder Angaben zu Fotos eintragen.

Zuletzt geändert: 02.01.2027

## Jetzt

0.39.0 ist veröffentlicht, DIP Revisor ist darin aufgegangen und archiviert. 0.39.1 ist veröffentlicht.
In `main` liegt 0.40.0 mit wählbarer KI beim Abgleich, noch ohne Release. Dazu kommt der neue Name DCIM Toolbox (bis 0.39.1 DIP Workbench).

## Work in Progress

Nichts offen. Zuletzt fertig: scharfe Kanten farbig (0.40.0), siehe `docs/HISTORY.md`. Die Schwelle (`THRESHOLD` in `peaking.py`) soll
der Benutzer an eigenen Fotos beurteilen (Porträts, Handyfotos, hohe ISO). Seine Fotos nie ungefragt nutzen.

## Übergabe vom 01.01.2027: Fotos auf nicht verbundenen Laufwerken

- **Plan:** sechs Schritte in `docs/vorschlag-offline-fotos.md`, die drei Entscheidungen des Benutzers stehen am Ende.
- **Stand:** Schritt 1 ist gebaut und geprüft. Im Raster fehlen Fotos nicht verbundener Laufwerke noch, das kommt mit Schritt 3.
- **Nächster Schritt dazu:** Schritt 2, Aktionen teilen die Auswahl auf. Mit den Resten aus Schritt 1 in `TODO.md`. Beginnen, sobald der
  Benutzer es sagt.
- **Reihenfolge, abgesprochen:** erst Offline-Fotos, danach getrennte Leseverbindungen für `Catalog`. Linux-Tests sind zurückgestellt.
- **Klon auf dem zweiten Mac:** Hooks eingerichtet. `git push` lädt von dort nur zu GitHub. GitLab ergänzen, sobald das Repository dort
  `dcim-toolbox` heißt.

## Nächster Schritt

Offline-Fotos, Schritt 2, sobald der Benutzer es sagt.

Auf GitHub heißt das Repository `dcim-toolbox`, auf GitLab fehlt das noch. 0.40.0 bauen, ausprobieren und veröffentlichen, nur nach Freigabe. Danach das Erfassen beschleunigen und
die offenen Hauptfunktionen aus `TODO.md`. Die Anbindung von ART ist optional und kommt später.
Findet ein Testlauf auf GitHub keinen freien Mac-Rechner, bricht er nach 15 Minuten ohne einen Test ab. Dann später neu starten.

## Offene Probleme

- In einem Stück dauert der vollständige Testlauf rund 15 Minuten, auf GitHub brach ein Fenstertest dabei nach 60 Sekunden ab. Deshalb
  laufen die Tests jetzt in Paketen (`scripts/run-tests.py`). Die eigentliche Ursache, vermutlich nicht freigegebene Hauptfenster in den
  Tests, ist nicht untersucht.

## Geprüft

Am 02.01.2027, scharfe Kanten farbig: alle 836 Tests grün, unabhängig geprüft, im dritten Anlauf PASS, Projektprüfung PASS.
Nicht geprüft: die gebaute App, RAW-Dateien einer Kamera und die Schwelle an echten Fotos.

Am 01.01.2027, „Fast gleiche Bilder“: alle 769 Tests grün, unabhängig geprüft, Projektprüfung PASS. Nicht geprüft: echter Papierkorb,
Netzlaufwerke und die gebaute App.

Am 01.01.2027, Offline-Fotos Schritt 1: alle 757 Tests grün, unabhängig geprüft, im dritten Anlauf PASS. Nicht geprüft: echte Laufwerke
zum Abziehen, Netzlaufwerke und die gebaute App.

Am 01.01.2027, Häkchen im Ordnerbaum und Hinweis auf neue Dateien: alle 634 Tests grün, unabhängig geprüft. Die letzten kleinen
Korrekturen sind nur durch Tests geprüft. Nicht geprüft: die gebaute App und Netzlaufwerke.

Am 30.12.2026, Ordner und Orte: alle 627 Tests grün, unabhängig geprüft. Danach die Regel für Stadtteile noch einmal angepasst
(Umkreis, Brasilien, Iran), nur durch Tests geprüft. Nicht geprüft: die gebaute App.

Am 30.12.2026, neuer Name: alle 618 Tests grün, unabhängig geprüft, App gebaut und mit leerem Datenordner gestartet. Nicht geprüft:
der Umzug mit der echten alten App.

Am 30.12.2026, 0.40.0: alle 612 Tests grün, unabhängig geprüft. Nicht geprüft: die gebaute App und echte KI-Modelle.

Am 30.12.2026, 0.39.1: alle 605 Tests grün, auch auf GitHub, und die gebaute App mit Testfotos ausprobiert.

Am 29.12.2026, gemeinsamer Stand: alle 592 Tests grün, auch auf GitHub, dazu Zufallsläufe mit Abstürzen auf APFS, HFS+ und exFAT
(Testabbilder) ohne verlorene oder falsch zugeordnete Datei. Vorher einzeln: 0.38.2 mit 395, DIP Revisor mit 532 Tests grün.
Kopie eines Katalogs aus 0.38.x: nach dem Öffnen alle vorhandenen Angaben gleich, nur neue Tabellen und eine neue Spalte. Sicherung und
Zurückspielen ohne Abweichung, 0.38.2 öffnet den Katalog danach weiter. Übernahme aus DIP Revisor: gleiche Zahl in allen Tabellen.
