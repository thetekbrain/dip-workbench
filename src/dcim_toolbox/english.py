"""Englische Texte der Oberfläche. Schlüssel ist der deutsche Text im Programm.

Ein Paar steht für Einzahl und Mehrzahl, siehe `i18n.tr`. Platzhalter müssen dieselben Namen haben wie im Deutschen.
"""

TEXTS: dict[str, str | tuple[str, str]] = {
    "Filmstreifen": "Filmstrip",
    "Größe des Filmstreifens": "Filmstrip Size",
    "Nach oben ziehen zum Vergrößern, nach unten zum Verkleinern. Auch mit Pfeiltasten bedienbar.":
        "Drag up to enlarge or down to shrink. You can also use the arrow keys.",
    "Filmstreifen ein- oder ausblenden": "Show or Hide Filmstrip",
    "Dateien per Klick an- oder abwählen": "Click to include or exclude files",
    "Aktuelle Auswahl": "Current selection",
    "Alle {n:n} anzeigen": "Show all {n:n}",
    "Baustein bearbeiten": "Edit step",
    "Baustein entfernen": "Remove step",
    "Baustein hinzufügen": "Add step",
    "Bewertung filtern": "Filter by rating",
    "Der gespeicherte Workflow fehlt.": "The saved workflow is missing.",
    "Die gewählte Sammlung fehlt.": "The selected album is missing.",
    "Die Auswahl oder der Katalog hat sich geändert. Prüfe die neue Vorschau.":
        "The selection or catalog has changed. Check the updated preview.",
    "Diesen gespeicherten Workflow löschen?": "Delete this saved workflow?",
    "Gespeicherte Workflows": "Saved workflows",
    "Keine Änderungen.": "No changes.",
    "Medienquelle": "Media source",
    "Mindestens {stars}": "At least {stars}",
    "Nach Bewertung · {n:n} übrig": "After rating filter · {n:n} remaining",
    "Nach oben verschieben": "Move up",
    "Nach unten verschieben": "Move down",
    "Neuer Workflow": "New workflow",
    "Sammlung": "Album",
    "Sammlung auswählen": "Select album",
    "Sammlung fehlt": "Missing album",
    "Schlagwort": "Keyword",
    "Schlagwort setzen": "Add keyword",
    "Speichern": "Save",
    "Ungespeicherte Änderungen verwerfen?": "Discard unsaved changes?",
    "Vervollständige zuerst alle Bausteine.": "Complete all the steps first.",
    "Vervollständige die Bausteine und füge mindestens eine Aktion hinzu.":
        "Complete the steps and add at least one action.",
    "Vorschau wird berechnet …": "Preparing preview …",
    "Warte, bis der Workflow fertig ist.": "Wait for the workflow to finish.",
    "Weniger anzeigen": "Show fewer",
    "Workflow": "Workflow",
    "Workflow ausführen": "Run workflow",
    "Workflow ausgeführt.": "Workflow completed.",
    "Workflow löschen": "Delete workflow",
    "Workflow-Name": "Workflow name",
    "Workflows": "Workflows",
    "Wähle im Ordner oder in der Bibliothek Fotos oder Videos aus und öffne dann Workflows.":
        "Select photos or videos in Folders or Library, then open Workflows.",
    "{n:n} Dateien mit Änderungen": ("1 file with changes", "{n:n} files with changes"),
    "{n:n} ausgewählt": "{n:n} selected",
    "{n:n} ausgewählt · {missing:n} nicht verfügbar": "{n:n} selected · {missing:n} unavailable",
    "„{name}“ · {n:n} neu · {existing:n} bereits enthalten": "“{name}” · {n:n} new · {existing:n} already included",
    "„{name}“ · {n:n} neu · {existing:n} bereits verschlagwortet": "“{name}” · {n:n} new · {existing:n} already tagged",
    "IPTC-Vorlagen": "IPTC Templates",
    "IPTC-Vorlagen …": "IPTC Templates …",
    "Vorlagenname": "Template Name",
    "Neue Vorlage": "New Template",
    "Leere Felder lassen vorhandene Angaben unverändert.": "Blank fields leave existing values unchanged.",
    "Vorlage „{name}“ ersetzen?": "Replace the template “{name}”?",
    "Vorlage „{name}“ löschen?": "Delete the template “{name}”?",
    "IPTC-Vorschau": "IPTC Preview",
    "Dateien mit Änderungen – {files:n} · Ersetzungen – {replaced:n}": "Files with changes – {files:n} · Replacements – {replaced:n}",
    "Leer": "Empty",
    "Vorher – {value}": "Before – {value}",
    "Nachher – {value}": "After – {value}",
    "Vorlage anwenden": "Apply Template",
    "Die Bildtexte haben sich geändert. Öffne die Vorschau erneut.": "The captions have changed. Open the preview again.",
    "Die Vorlage würde keine Angaben ändern.": "The template would make no changes.",
    "Der Katalog hat sich währenddessen mehrmals geändert. Versuch es noch einmal.":
        "The catalog changed several times in the meantime. Try again.",
    "IPTC-Vorlage angewendet": "IPTC template applied",
    "IPTC-Vorschau wird vorbereitet …": "Preparing IPTC preview …",
    "Wähle zuerst Fotos oder Videos aus.": "Select photos or videos first.",
    "XMP-Dateien werden abgeglichen …": "Syncing XMP files …",
    "XMP · Geändert: {done} · Übersprungen: {skipped} · Fehler: {errors}":
        "XMP · Changed: {done} · Skipped: {skipped} · Errors: {errors}",
    "Warte mit dem Zurückspielen, bis der XMP-Abgleich fertig ist.": "Wait for XMP sync to finish before restoring.",
    "XMP-Begleitdateien": "XMP Sidecars",
    "„{file}“ enthält andere Angaben für {fields}. Die Werte im Katalog ersetzen?":
        "“{file}” has different values for {fields}. Replace the values in the catalog?",
    "„{file}“ enthält andere Angaben für {fields}. Die Werte in der XMP-Datei ersetzen?":
        "“{file}” has different values for {fields}. Replace the values in the XMP file?",
    "Mehrere XMP-Dateien passen zu dieser Datei.": "Several XMP files match this file.",
    "Keine reguläre XMP-Datei.": "Not a regular XMP file.",
    "XMP ist unlesbar oder größer als 4 MB.": "XMP is unreadable or larger than 4 MB.",
    "Das Feld enthält zusätzliche XMP-Angaben.": "The field contains additional XMP properties.",
    "Abweichende Angaben wurden nicht bestätigt.": "Conflicting values were not confirmed.",
    "Die Auswahl hat sich inzwischen geändert.": "The selection has changed in the meantime.",
    "Die XMP-Datei wurde inzwischen geändert.": "The XMP file has changed in the meantime.",
    "Die Originaldatei fehlt.": "The original file is missing.",
    "Keine XMP-Datei gefunden.": "No XMP file found.",
    "XMP-Begleitdateien schreiben …": "Write XMP Sidecars …",
    "XMP-Begleitdateien einlesen …": "Read XMP Sidecars …",
    "XMP bei Änderungen automatisch schreiben": "Automatically Write Changes to XMP",
    "Warte mit dem Beenden, bis der XMP-Abgleich fertig ist.": "Wait for XMP sync to finish before quitting.",
    # assets.py
    "Gesichtserkennung": "Face recognition",
    "InsightFace, nur nicht-kommerzielle Nutzung": "InsightFace, non-commercial use only",
    "Suche nach Bildinhalten": "Search by image content",
    "Schlagwörter vorschlagen": "Keyword suggestions",
    "Ortsnamen zu GPS-Koordinaten": "Place names for GPS coordinates",
    "{name}: Download unvollständig": "{name}: download incomplete",
    "{name}: Prüfsumme stimmt nicht": "{name}: checksum does not match",
    # backup.py
    "Die Sicherung ist beschädigt und lässt sich nicht verwenden.": "The backup is damaged and cannot be used.",
    "Das ist keine Sicherung von {app}.": "This is not a {app} backup.",
    "Die Sicherung stammt aus einer neueren Version ({version}). Aktualisiere zuerst {app}.":
        "The backup was made with a newer version ({version}). Update {app} first.",
    "Zwei Dateien aus der Sicherung hätten denselben Ort:\n{target}\nWähle für jeden Ordner einen eigenen Ort.":
        "Two files from the backup would end up in the same place:\n{target}\n"
        "Choose a separate location for each folder.",
    "Vor dem Zurückspielen": "Before restoring",
    "Die Sicherung ließ sich nicht fehlerfrei zurücklesen. Ist das Laufwerk in Ordnung?":
        "The backup could not be read back without errors. Is the drive all right?",
    # batch.py
    "Unbekannt": "Unknown",
    "Das Namensmuster ergibt einen leeren Dateinamen": "The name pattern results in an empty file name",
    "Unbekannter Platzhalter: {placeholder}": "Unknown placeholder: {placeholder}",
    "Das Bild lässt sich nicht auf die gewünschte Dateigröße bringen":
        "The image cannot be brought down to the requested file size",
    "{target} existiert bereits": "{target} already exists",
    "Am neuen Namen sind Begleitdateien im Weg: {files}. Wähle einen anderen Namen oder räume sie vorher weg.":
        "Companion files are in the way of the new name: {files}. Choose a different name or move them away first.",
    "Unten rechts": "Bottom right",
    "Unten links": "Bottom left",
    "Oben rechts": "Top right",
    "Oben links": "Top left",
    "Mitte": "Center",
    # catalog.py
    "Rot": "Red",
    "Gelb": "Yellow",
    "Grün": "Green",
    "Blau": "Blue",
    "Violett": "Purple",
    # duplicates.py
    "RAW-Datei": "RAW file",
    "längeres Video": "longer video",
    "höhere Auflösung": "higher resolution",
    "genaueres Aufnahmedatum": "more precise capture date",
    "Kameradaten": "camera data",
    "GPS-Koordinaten": "GPS coordinates",
    "größere Datei": "larger file",
    "die Videos sind verschieden lang": "the videos differ in length",
    "Datei wurde während des Lesens geändert": "File was changed while being read",
    "{name} bei einer anderen Datei": "{name} in another file",
    # metadata.py
    "Auflösung": "Resolution",
    "Kamera": "Camera",
    "Objektiv": "Lens",
    "Vergrößern mit KI": "AI upscaling",
    "Ziel aus rclone. Ändern kannst du es über „Wählen …“.": "Remote from rclone. Change it with “Choose …”.",
    "Ordner bei {name}, leer für die oberste Ebene": "Folder on {name}, empty for the top level",
    "Ordner bei {name}. Gibt es ihn noch nicht, wird er angelegt. Unterordner trennst du mit /.": "Folder on {name}. It is created if it doesn't exist yet. Separate subfolders with /.",
    "Ordner auf dem Mac. Zum Hochladen wählst du unter „Wählen …“ ein Ziel.": "Folder on this Mac. To upload, choose a remote under “Choose …”.",
    "Ordner auf dem Mac …": "Folder on this Mac …",
    "Hochladen nach {name}": "Upload to {name}",
    "Hochladen: {done} von {total}": "Uploading: {done} of {total}",
    "{n} Dateien nach {target} hochgeladen.": ("1 file uploaded to {target}.", "{n} files uploaded to {target}."),
    "Abgebrochen. Nichts wurde vollständig hochgeladen.": "Cancelled. Nothing was uploaded completely.",
    "Link kopieren": "Copy Link",
    "Der Anbieter gibt keinen Link heraus: {error}": "The provider doesn't give out a link: {error}",
    "Der Link ist in der Zwischenablage:\n{url}": "The link is on the clipboard:\n{url}",
    "rclone meldet Fehler {code}": "rclone reports error {code}",
    "Kein Link erhalten": "No link received",
    "Adresse": "Address",
    "Anderer Anbieter im Terminal …": "Other Provider in Terminal …",
    "Anderer WebDAV-Server": "Other WebDAV server",
    "Anleitung öffnen": "Open Instructions",
    "Benutzer": "User",
    "Bitte „{field}“ ausfüllen.": "Please fill in “{field}”.",
    "Breche ab …": "Cancelling …",
    "Das Passwort speichert rclone verschleiert in seinen Einstellungen, nicht {app}.": "rclone stores the password obscured in its own settings, not {app}.",
    "Das Ziel verschwindet aus rclone, auch für andere Programme, die rclone nutzen. Deine Dateien beim Anbieter bleiben erhalten.": "The remote is removed from rclone, also for other programs that use rclone. Your files at the provider are kept.",
    "Der Name darf nur Buchstaben ohne Umlaute, Ziffern, Punkt, Bindestrich und Unterstrich enthalten.": "The name may only contain letters without accents, digits, dots, hyphens and underscores.",
    "Die Verbindung zu „{name}“ klappt.": "The connection to “{name}” works.",
    "Die WebDAV-Adresse steht bei Nextcloud unten links unter „Dateien-Einstellungen“.": "In Nextcloud, the WebDAV address is at the bottom left under “Files settings”.",
    "Ein Ziel mit diesem Namen gibt es schon.": "A remote with this name already exists.",
    "Einrichten": "Set Up",
    "Einrichten hat nicht geklappt: {error}": "Setup failed: {error}",
    "Entfernen …": "Remove …",
    "Hinzufügen": "Add",
    "Keine Antwort vom Server.": "No answer from the server.",
    "Keine Verbindung zu „{name}“: {error}": "No connection to “{name}”: {error}",
    "Nach dem Klick auf „Einrichten“ öffnet sich dein Browser. Melde dich dort bei {provider} an und erlaube rclone den Zugriff. Danach geht es hier weiter.": "After you click “Set Up”, your browser opens. Sign in to {provider} there and allow rclone access. Then continue here.",
    "Name oder Adresse des Servers, ohne ftp:// davor": "Name or address of the server, without ftp:// in front",
    "Noch keine Ziele. Füge eines mit „Hinzufügen“ hinzu.": "No remotes yet. Add one with “Add”.",
    "Passwort": "Password",
    "Pfad zur Schlüsseldatei. Leer lassen, wenn du dich mit Passwort oder über den ssh-agent anmeldest.": "Path to the key file. Leave empty if you sign in with a password or through ssh-agent.",
    "Port": "Port",
    "Prüfe die Verbindung zu „{name}“ …": "Checking the connection to “{name}” …",
    "Prüfe die Verbindung …": "Checking the connection …",
    "Richte das Ziel im Terminal ein. Wenn du hierher zurückkommst, erscheint es in der Liste.": "Set up the remote in Terminal. When you come back here, it appears in the list.",
    "Richte „{name}“ ein …": "Setting up “{name}” …",
    "SSH-Schlüssel": "SSH key",
    "Server": "Server",
    "Unter diesem Namen erscheint das Ziel im Export, etwa als Name:Fotos.": "The remote appears under this name when exporting, for example as name:Photos.",
    "Verbindung prüfen": "Check Connection",
    "Verschlüsselt (FTPS)": "Encrypted (FTPS)",
    "Die meisten Anbieter können das. Ohne Verschlüsselung gehen Passwort und Fotos lesbar durchs Netz.": "Most providers support this. Without encryption, password and photos travel readably over the network.",
    "Falls der Server keine Verschlüsselung kann, nimm den Haken bei „Verschlüsselt (FTPS)“ heraus.": "If the server doesn't support encryption, untick “Encrypted (FTPS)”.",
    "Warte auf die Anmeldung im Browser …": "Waiting for you to sign in in the browser …",
    "Ziel entfernen": "Remove Remote",
    "Ziele zum Hochladen": "Upload Remotes",
    "Ziele zum Hochladen …": "Upload Remotes …",
    "Zu diesen Zielen kann der Export hochladen. Die Zugangsdaten speichert rclone, nicht {app}.": "Exports can upload to these remotes. rclone stores the credentials, not {app}.",
    "Zum Hochladen braucht {app} das freie Programm rclone. Installiere es, zum Beispiel mit Homebrew: brew install rclone. Öffne dieses Fenster danach wieder.": "To upload, {app} needs the free program rclone. Install it, for example with Homebrew: brew install rclone. Then open this window again.",
    "{provider} einrichten": "Set Up {provider}",
    "„{name}“ entfernen?": "Remove “{name}”?",
    "„{name}“ ist eingerichtet. Im Export findest du es unter „Wählen …“.": "“{name}” is set up. When exporting, you find it under “Choose …”.",
    "„{name}“ ist entfernt.": "“{name}” has been removed.",
    "Nicht vergrößern": "Don't upscale",
    "KI: 2× größer": "AI: 2× larger",
    "KI: 4× größer": "AI: 4× larger",
    "Vergrößert vor dem Anpassen der Größe mit Real-ESRGAN, etwa für kleine Ausschnitte oder alte Handyfotos. Die KI ergänzt dabei Details, die so nicht im Foto waren. Ergebnis höchstens 50 Megapixel.":
        "Upscales with Real-ESRGAN before resizing, for example small crops or old phone photos. The AI adds detail "
        "that wasn't in the photo. The result is at most 50 megapixels.",
    "Dafür fehlt noch das Modell. Du lädst es im Menü Datei unter „KI-Modelle und Ortsdaten …“.":
        "The model is still missing. Download it from the File menu under “AI Models and Place Data …”.",
    "Bildprofil": "Picture profile",
    "Bildprofile": "Picture Profiles",
    "Belichtung": "Exposure",
    "Blende": "Aperture",
    "ISO": "ISO",
    "Brennweite": "Focal length",
    "Beschreibung": "Description",
    "Alternativtext": "Alt Text (Accessibility)",
    "Stadt": "City",
    "Land": "Country",
    "Ländercode": "ISO Country Code",
    "Kontaktdaten": "Creator's Contact info",
    "Berufsbezeichnung": "Creator's Jobtitle",
    "Bildnachweis": "Credit Line",
    "Erstellungsdatum": "Date Created",
    "Verfasser der Beschreibung": "Caption/Description writer",
    "Ausführlicher Alternativtext": "Extended Description (Accessibility)",
    "Überschrift": "Headline",
    "Anweisungen": "Instructions",
    "Redaktionelles Genre": "Intellectual genre",
    "Auftragsnummer": "Job Identifier",
    "Bundesland": "Province/State",
    "Nutzungsbedingungen": "Rights Usage Terms",
    "Szenencodes": "IPTC Scene Code",
    "Quelle": "Source (Supply Chain)",
    "Themencodes": "IPTC Subject Code",
    "Ortsteil": "Sublocation",
    "Weitere Modellangaben": "Additional model info",
    "KI-Prompt": "AI Prompt Information",
    "Verfasser des KI-Prompts": "AI Prompt Writer Name",
    "KI-System": "AI System Used",
    "KI-Version": "AI System Version Used",
    "Kunstwerke und Objekte": "Artwork or object in the image",
    "Organisationscodes": "Code of featured Organisation",
    "Mitwirkende": "Contributor",
    "Rechteinhaber": "Copyright owner",
    "Themenbegriffe": "CV-Term About Image",
    "Data Mining": "Data Mining",
    "Bild-GUID": "Digital Image Identifier",
    "Digitale Quellenart": "Type of source for this photo",
    "Eingebettete Rechteangaben": "Embedded Encoded Rights Expression",
    "Ereignis-IDs": "Event ID",
    "Genres": "Genre",
    "Bildersteller": "Image Creator",
    "IPTC-Bewertung": "Rating",
    "Bildregionen": "Image Region(s)",
    "Registrierungen": "Registry Entry",
    "Bildlieferanten": "Image Supplier",
    "Bild-ID des Lieferanten": "Image Supplier Image Id",
    "Lizenzgeber": "Licensor",
    "Verlinkte Rechteangaben": "Linked Encoded Rights Expression",
    "Aufnahmeort": "Location Created",
    "Abgebildete Orte": "Location shown",
    "Maximale Höhe": "Maximum available height",
    "Maximale Breite": "Maximum available width",
    "Altersangabe Minderjähriger": "Minor Model Age Disclosure",
    "Alter der Modelle": "Model age",
    "Modellfreigaben (IDs)": "Model Release Id",
    "Status der Modellfreigabe": "Model Release Status",
    "Abgebildete Organisationen": "Name of featured Organisation",
    "Weitere Einschränkungen": "Constraint",
    "Abgebildete Personen": "Person shown",
    "Personendetails": "Person Shown (Details)",
    "Abgebildete Produkte": "Product Shown",
    "Objektfreigaben (IDs)": "Property Release Id",
    "Status der Objektfreigabe": "Property Release Status",
    "Rechte im Web": "Copyright Info URL",
    "Straße": "Address",
    "E-Mail": "Email(s)",
    "Telefon": "Phone(s)",
    "Postleitzahl": "Postal Code",
    "Region": "State/Province",
    "Webseite": "Web URL(s)",
    "Ungefähres Datum": "Circa Date Created",
    "Inhalt": "Content Description",
    "Beitrag": "Contribution Description",
    "Ersteller-IDs": "Creator ID",
    "Rechteinhaber-ID": "Current Copyright Owner ID",
    "Lizenzgeber-ID": "Current Licensor ID",
    "Material und Maße": "Physical Description",
    "Inventarnummer": "Source inventory number",
    "Inventarlink": "Source Inventory URL",
    "Stilepoche": "Style Period",
    "Vokabular-ID": "CV ID",
    "Begriffs-ID": "Term ID",
    "Begriff": "Name",
    "Präzisierung": "Refined Aboutness",
    "Rechteausdruck": "Rights expression",
    "Kodierung": "Encoding type",
    "Rechtesprache": "Rights expression language ID",
    "Kennungen": "Identifier",
    "Rollen": "Role",
    "Umriss": "Region Boundary",
    "Regions-ID": "Identifier",
    "Inhaltstypen": "Content Type",
    "Funktionen": "Role",
    "Form": "Shape",
    "Einheit": "Measuring Unit",
    "X": "X-Axis Coordinate",
    "Y": "Y-Axis Coordinate",
    "Breite": "Rectangle Width",
    "Radius": "Circle Radius",
    "Eckpunkte": "Polygon Vertices",
    "Link": "Link to Rights Expression",
    "GPS-Höhe": "GPS-Altitude",
    "Höhenbezug": "GPS-Altitude Ref",
    "Breitengrad": "GPS-Latitude",
    "Längengrad": "GPS-Longitude",
    "Orts-IDs": "Location ID",
    "Ortsname": "Location Name",
    "Weltregion": "World Region",
    "Merkmale": "Characteristics",
    "Personen-IDs": "Identifier",
    "GTIN": "GTIN",
    "Produkt-ID": "Identifier",
    "Eintrags-ID": "Item Identifier",
    "Register-ID": "Organisation Identifier",
    "Registerrolle": "Role",
    "Adresszusatz": "Additional address",
    "Telefonart 1": "Phone type 1",
    "Telefon 1": "Phone 1",
    "Telefonart 2": "Phone type 2",
    "Telefon 2": "Phone 2",
    "Ersteller-ID": "Creator ID",
    "Lieferanten-ID": "Supplier ID",
    "Bildlieferant": "Image supplier",
    "IPTC Core": "IPTC Core",
    "IPTC Extension": "IPTC Extension",
    "Mit Semikolon trennen": "Separate with semicolons",
    "JJJJ-MM-TT": "YYYY-MM-DD",
    "URI": "URI",
    "Bearbeiten ({count}) …": "Edit ({count}) …",
    "Hinzufügen …": "Add …",
    "Weiterer Eintrag": "Add another",
    "Eintrag entfernen": "Remove entry",
    "Ersteller": "Creator",
    "Copyright": "Copyright",
    "Dauer": "Duration",
    "Codec": "Codec",
    "Bildrate": "Frame rate",
    "B/s": "fps",
    # ml.py
    "Unerwarteter Datentyp {kind}": "Unexpected data type {kind}",
    "Begriffe und Schwellen des Modells passen nicht zusammen": "The model's terms and thresholds do not match",
    # redate.py
    "Die Datei hat schon ein Aufnahmedatum": "The file already has a capture date",
    "Das Datum ließ sich nicht eintragen": "The date could not be written",
    "Keine JPEG-Datei": "Not a JPEG file",
    "Die Datei enthält Herstellerdaten, die dabei beschädigt würden":
        "The file contains manufacturer data that would be damaged",
    "Die vorhandenen Metadaten sind zu groß": "The existing metadata is too large",
    "In diesen Dateityp kann kein Datum geschrieben werden": "Dates cannot be written to this file type",
    "Kein Platz für das Datum in dieser Videodatei": "No room for the date in this video file",
    # backup_dialogs.py
    "Sicherung von {app} ({pattern})": "{app} backup ({pattern})",
    "weniger als 1 MB": "less than 1 MB",
    "höchstens {size:.0f} MB": "at most {size:.0f} MB",
    "Katalog sichern": "Back Up Catalog",
    "Gesichert werden {summary}, dazu deine Bibliotheksordner und Einstellungen. Die Datei braucht {size} Platz.":
        "The backup covers {summary}, plus your library folders and settings. The file takes up {size}.",
    "Deine Fotos und Videos sind nicht enthalten. Sichere sie getrennt.":
        "Your photos and videos are not included. Back them up separately.",
    "Lege die Sicherung am besten auf ein anderes Laufwerk. Sie enthält Namen und Gesichtsmerkmale und ist nicht "
    "verschlüsselt. Gib sie deshalb nicht weiter.":
        "It is best to keep the backup on another drive. It contains names and facial features and is not encrypted, "
        "so do not share it.",
    "Abbrechen": "Cancel",
    "Sichern …": "Back Up …",
    "Wird gesichert und geprüft …": "Backing up and checking …",
    "Fertig": "Done",
    "Gesichert und geprüft: {summary}.\n\n{target}": "Backed up and checked: {summary}.\n\n{target}",
    "Es wurde nichts gesichert.": "Nothing was backed up.",
    "Katalog zurückspielen": "Restore Catalog",
    "Die Sicherung wird geprüft …": "Checking the backup …",
    "Wo liegen deine Fotos und Videos jetzt?": "Where are your photos and videos now?",
    "Anderen Ort wählen …": "Choose Another Location …",
    "Was noch fehlt, kannst du später an denselben Ort kopieren. {app} blendet es so lange aus und behält die "
    "Angaben mindestens {grace_days} Tage.":
        "You can copy anything still missing to the same location later. Until then {app} hides it and keeps its "
        "details for at least {grace_days} days.",
    "Zurückspielen": "Restore",
    "Sicherung vom {when} Uhr mit Version {version}: {summary}.": "Backup from {when}, version {version}: {summary}.",
    "Das ersetzt deinen jetzigen Katalog: {summary}. {app} sichert ihn vorher von selbst. Deine Fotos und Videos "
    "bleiben unverändert.":
        "This replaces your current catalog: {summary}. {app} backs it up automatically first. Your photos and "
        "videos are not changed.",
    "Diese Datei lässt sich nicht zurückspielen. An deinem Katalog hat sich nichts geändert.":
        "This file cannot be restored. Your catalog has not been changed.",
    "Schließen": "Close",
    "Wo liegt „{name}“ jetzt?": "Where is “{name}” now?",
    "Wird zurückgespielt …": "Restoring …",
    "Dein bisheriger Katalog ist unverändert.": "Your previous catalog is unchanged.",
    "{n:n} Fotos und Videos": ("1 photo or video", "{n:n} photos and videos"),
    "{n:n} benannte Personen": ("1 named person", "{n:n} named people"),
    "{n:n} Gesichter": ("1 face", "{n:n} faces"),
    "{n:n} Dateien mit Sternen oder Farbe": ("1 file with stars or a color", "{n:n} files with stars or a color"),
    "{n:n} Sammlungen": ("1 collection", "{n:n} collections"),
    "Schlagwörter": "Keywords",
    "Sammlungen": "Collections",
    "Dateien werden zugeordnet: {n:n} von {total:n}": "Matching files: {n:n} of {total:n}",
    "gefunden": "found",
    "nicht gefunden": "not found",
    "Bisher: {path}\nJetzt: {target}": "Before: {path}\nNow: {target}",
    "etwa {found:.0f} % gefunden": "about {found:.0f}% found",
    # dialogs.py
    "Platzhalter: {name}, {datum}, {zeit}, {jahr}, {monat}, {tag}, {kamera}, {n:3} (Nummer mit 3 Stellen), {tagnr:3} "
    "(Nummer je Tag). {datum:kurz} und {zeit:kurz} ohne Trennstriche.":
        "Placeholders: {name}, {date}, {time}, {year}, {month}, {day}, {camera}, {n:3} (number with 3 digits), "
        "{daynr:3} (number per day). {date:short} and {time:short} without hyphens.",
    "Alter Name": "Old name",
    "Datum": "Date",
    "Datum kurz": "Date, short",
    "Uhrzeit": "Time",
    "Uhrzeit kurz": "Time, short",
    "Jahr": "Year",
    "Monat": "Month",
    "Tag": "Day",
    "Nummer": "Number",
    "Nummer je Tag": "Number per day",
    "Datum und Uhrzeit": "Date and time",
    "Datum und Uhrzeit, kurz": "Date and time, short",
    "Datum und Nummer je Tag": "Date and number per day",
    "Datum, Uhrzeit und alter Name": "Date, time and old name",
    "Datum, Uhrzeit und Kamera": "Date, time and camera",
    "{n} Dateien exportiert.": ("1 file exported.", "{n} files exported."),
    "{changed} von {n} Dateien bekommen einen neuen Namen.":
        ("{changed} of 1 file will get a new name.", "{changed} of {n} files will get a new name."),
    "{n} Dateien exportieren": ("Export 1 File", "Export {n} Files"),
    "Wählen …": "Choose …",
    "Alle Seiten von PDF und TIFF (sonst nur die erste)": "All pages of PDF and TIFF (otherwise only the first)",
    "RAW: Bild der Kamera nehmen statt zu entwickeln":
        "RAW: use the camera's image instead of developing",
    "Schnell und mit den Farben der Kamera, aber je nach Modell kleiner als die volle Auflösung":
        "Fast and with the camera's colors, but depending on the model smaller than full resolution",
    "Übernehmen": "Include",
    "EXIF-Angaben": "EXIF data",
    "GPS-Koordinaten": "GPS coordinates",
    "Zielordner": "Destination",
    "Format": "Format",
    "Qualität": "Quality",
    "Größe": "Size",
    "Gib einen Namen ohne Schrägstrich, Doppelpunkt oder führenden Punkt ein.":
        "Enter a name without a slash, colon or leading period.",
    "Dateiname": "File name",
    "Wasserzeichen": "Watermark",
    "Exportieren": "Export",
    "{number} von {total}: {name}": "{number} of {total}: {name}",
    "Abgebrochen. {n} Dateien waren schon exportiert.":
        ("Canceled. 1 file had already been exported.", "Canceled. {n} files had already been exported."),
    "Speichern …": "Save …",
    "Das aktuelle Muster als eigene Vorlage speichern": "Save the current pattern as your own template",
    "Löschen": "Delete",
    "Diese eigene Vorlage löschen": "Delete this template of yours",
    "Aufnahmedatum": "Capture date",
    "Reihenfolge im Fenster": "Order in the window",
    "Vorlage": "Template",
    "Neuer Name": "New name",
    "Bausteine": "Elements",
    "Umbenennen": "Rename",
    "Aufnahmedaten werden gelesen …": "Reading capture dates …",
    "Eigenes Muster": "Custom pattern",
    "Vorlage speichern": "Save Template",
    "Name der Vorlage:": "Template name:",
    " Bei {untimed} ist die Uhrzeit unbekannt. Dort steht stattdessen eine Nummer, die jeden Tag bei 001 beginnt.":
        " For {untimed}, the time is unknown. A number starting at 001 each day is used instead.",
    "Datum aus Dateinamen schreiben": "Write Date from File Name",
    "Dateien werden geprüft …": "Checking files …",
    "Das Datum wird dauerhaft in deine Originaldateien geschrieben. Bild und Ton bleiben unverändert. Steht keine "
    "Uhrzeit im Namen, wird 12:00 Uhr als Platzhalter eingetragen.":
        "The date is written permanently to your original files. Picture and sound are not changed. If the name "
        "contains no time, 12:00 noon is entered as a placeholder.",
    "Schreiben": "Write",
    "{n} von {total} Dateien haben kein Aufnahmedatum, aber eins im Namen.":
        ("1 of {total} files has no capture date, but one in its name.",
         "{n} of {total} files have no capture date, but one in their name."),
    "Bei {total} geprüften Dateien gibt es nichts zu ergänzen.":
        ("Nothing to add for the file checked.", "Nothing to add for the {total} files checked."),
    " {unsupported} weitere sind weder JPEG noch MP4 oder MOV. Sie bleiben unverändert, die Bibliothek verwendet "
    "trotzdem das Datum aus dem Namen.":
        " Files that are neither JPEG nor MP4 or MOV: {unsupported}. They are not changed, but the library still uses "
        "the date from the name.",
    "In {n} Dateien schreiben": ("Write to 1 File", "Write to {n} Files"),
    "Anhalten": "Stop",
    "Datum in {written_count} von {plan_count} Dateien geschrieben.":
        "Date written to {written_count} of {plan_count} files.",
    "KI-Modelle und Ortsdaten": "AI Models and Place Data",
    "Herunterladen": "Download",
    " – vorhanden": " – installed",
    "{title} – vorhanden": "{title} – installed",
    "Download fehlgeschlagen: {error}": "Download failed: {error}",
    "Bibliotheksordner": "Library Folders",
    "Ordner hinzufügen": "Add Folder",
    "Anteil an der kurzen Kante des Bilds": "Share of the image's short edge",
    "Text": "Text",
    "Position": "Position",
    "Deckkraft": "Opacity",
    "Schriftgröße": "Font size",
    "Bitte einen vollständigen Ordnerpfad angeben.": "Please enter a full folder path.",
    "{n} Dateien konnten nicht exportiert werden.":
        ("1 file could not be exported.", "{n} files could not be exported."),
    "{n} Dateien umbenennen": ("Rename 1 File", "Rename {n} Files"),
    "{block} an der Schreibmarke einfügen": "Insert {block} at the cursor",
    "Nummerieren nach": "Number by",
    "Dieser Name gehört schon zu einer mitgelieferten Vorlage.": "This name already belongs to a built-in template.",
    "Dateien werden geprüft": "Checking files",
    "Diese Daten werden einmalig heruntergeladen. Danach arbeitet alles lokal, deine Bilder verlassen den "
    "Rechner nicht.":
        "This data is downloaded once. After that everything works locally, and your images never leave this computer.",
    "Dateien: {files}\nQuelle: {source}\nLizenz: {license}": "Files: {files}\nSource: {source}\nLicense: {license}",
    "Ordner hinzufügen …": "Add Folder …",
    "Entfernen": "Remove",
    "Bilder in diesen Ordnern und ihren Unterordnern erscheinen in Zeitleiste, Personen, Orten, Karte und Suche. Die "
    "Dateien bleiben, wo sie sind.":
        "Images in these folders and their subfolders appear in the timeline, people, places, map and search. The "
        "files stay where they are.",
    "Originale bleiben unverändert, vorhandene Dateien werden nicht überschrieben.":
        "Originals are not changed, and existing files are not overwritten.",
    "ab": "from",
    "Aufnahmedaten werden gelesen: {n} von {total}": "Reading capture dates: {n} of {total}",
    "{text}: {n} von {total}": "{text}: {n} of {total}",
    "Datum wird geschrieben": "Writing date",
    "Nicht geändert:\n": "Not changed:\n",
    "  (12 Uhr als Platzhalter)": "  (12 noon as a placeholder)",
    # main_window.py
    "Januar": "January",
    "Februar": "February",
    "März": "March",
    "April": "April",
    "Mai": "May",
    "Juni": "June",
    "Juli": "July",
    "August": "August",
    "September": "September",
    "Oktober": "October",
    "November": "November",
    "Dezember": "December",
    "Im Finder zeigen": "Show in Finder",
    "Im Dateimanager zeigen": "Show in File Manager",
    "„{name}“ ist jetzt in der Bibliothek": "“{name}” is now in the library",
    "„{name}“": "“{name}”",
    "Lädt …": "Loading …",
    "Hier sind keine Bilder oder Videos.": "There are no images or videos here.",
    "Dateien werden verglichen …": "Comparing files …",
    "{count} Kopien markiert": ("1 copy selected", "{count} copies selected"),
    "Ihre Einträge werden endgültig aus der Datenbank gelöscht, samt Gesichtern.":
        "Their entries, including faces, will be permanently deleted from the database.",
    "\n\nOhne Bereinigung bleiben sie ausgeblendet und werden {grace_days} Tage nach dem Verschwinden gelöscht.":
        "\n\nWithout cleaning up they stay hidden and are deleted {grace_days} days after they disappeared.",
    "kein Zugriff": "no access",
    "nicht erreichbar": "not reachable",
    "Bewertung": "Rating",
    "Farbe": "Color",
    "Name": "Name",
    "Sortierrichtung umkehren": "Reverse sort order",
    "Unterordner einbeziehen": "Include subfolders",
    "Nur ohne Sammlung": "Not in any collection",
    "Nur Dateien anzeigen, die noch in keiner Sammlung liegen": "Show only files that are not in any collection yet",
    "Größe der Miniaturen": "Thumbnail size",
    "Kopien markieren": "Select Copies",
    "In jeder Gruppe alle Dateien außer der ersten auswählen": "Select all files except the first in every group",
    "Gegenüberstellen": "Compare Side by Side",
    "Gruppen nacheinander vergleichen und entscheiden, was bleibt":
        "Compare the groups one by one and decide what to keep",
    "Person benennen …": "Name Person …",
    "Zurück": "Back",
    "Wieder die Übersicht anzeigen, von der du gekommen bist": "Show the overview you came from again",
    "Suche beenden und wieder anzeigen, was vorher zu sehen war": "End the search and show what was there before",
    "Zurück zur Karte": "Back to Map",
    "Navigation": "Navigation",
    "Infos": "Info",
    "Sprache": "Language",
    "{app} wechselt die Sprache beim nächsten Start.": "{app} will change the language the next time it starts.",
    "&Datei": "&File",
    "Ordner öffnen …": "Open Folder …",
    "Bibliotheksordner …": "Library Folders …",
    "Bibliothek neu abgleichen": "Rescan Library",
    "Bibliothek beim Start abgleichen": "Rescan Library at Startup",
    "Fehlende Dateien bereinigen …": "Clean Up Missing Files …",
    "KI-Modelle und Ortsdaten …": "AI Models and Place Data …",
    "KI beim Abgleich": "AI During Rescan",
    "Gesichter erkennen": "Detect Faces",
    "Bildinhalte für die Suche": "Image Content for Search",
    "Mit KI auswerten": "Analyze with AI",
    "Alles": "Everything",
    "Zum Auswerten fehlen noch die KI-Modelle.": "The AI models needed for the analysis are still missing.",
    "Kommt danach dran: {title}": "Up next: {title}",
    "Ausgewertet: {title}": "Analyzed: {title}",
    "Gilt ab dem nächsten Abgleich.": "Takes effect with the next rescan.",
    "Auswerten: {number} von {total}": "Analyzing: {number} of {total}",
    "Vorschläge sind beim Abgleich ausgeschaltet. Klick rechts auf einen Ordner oder Monat und wähle „Mit KI auswerten“.":
        "Suggestions are turned off during rescans. Right-click a folder or month and choose “Analyze with AI”.",
    "Die Gesichtserkennung ist beim Abgleich ausgeschaltet. Klick rechts auf einen Ordner oder Monat und wähle „Mit KI "
    "auswerten“.":
        "Face recognition is turned off during rescans. Right-click a folder or month and choose “Analyze with AI”.",
    "Der Inhalt dieses Bildes ist noch nicht ausgewertet. Klick rechts auf seinen Ordner in der Bibliothek und wähle „Mit "
    "KI auswerten“.":
        "The content of this image has not been analyzed yet. Right-click its folder in the library and choose “Analyze "
        "with AI”.",
    "Katalog sichern …": "Back Up Catalog …",
    "Katalog zurückspielen …": "Restore Catalog …",
    "&Bearbeiten​": "&Edit​",
    "&Ansicht": "&View",
    "Vergleichen (2 bis 4 Bilder)": "Compare (2 to 4 Images)",
    "Ähnliche Bilder finden": "Find Similar Images",
    "Vollbild": "Full Screen",
    "Diashow": "Slideshow",
    "Aktualisieren": "Refresh",
    "Darstellung": "Appearance",
    "Über {app}": "About {app}",
    "Bilder und Videos ansehen, sortieren und verarbeiten.\n\nOrtsdaten: GeoNames (CC BY 4.0). Karten: "
    "OpenStreetMap-Mitwirkende.\n\nFreie Software unter der GNU GPL, Version 3 oder neuer, ohne jede Gewährleistung.":
        "View, sort and process images and videos.\n\nPlace data: GeoNames (CC BY 4.0). Maps: OpenStreetMap "
        "contributors.\n\nFree software under the GNU GPL, version 3 or later, without any warranty.",
    # Exportvorlagen
    "Platzhalter: {name}, {datum}, {zeit}, {kamera}, {n:3} …": "Placeholders: {name}, {date}, {time}, {camera}, {n:3} …",
    "Eigene Einstellungen": "Custom settings", "Wie die Vorlage": "As in the template",
    "Instagram: möglichst ganzes Foto": "Instagram: whole photo if possible",
    "Instagram: Hochformat 3:4": "Instagram: portrait 3:4", "Instagram: Hochformat 4:5": "Instagram: portrait 4:5",
    "Instagram: Quadrat": "Instagram: square", "Instagram: Story 9:16": "Instagram: story 9:16",
    "Facebook: ganzes Foto": "Facebook: whole photo", "Facebook: Hochformat 4:5": "Facebook: portrait 4:5",
    "Facebook: Quadrat": "Facebook: square", "Facebook: Story 9:16": "Facebook: story 9:16",
    "Facebook: Titelbild einer Seite": "Facebook: page cover photo",
    "Stellt Format, Größe und Zuschnitt ein und lässt EXIF und Aufnahmeort weg. Danach kannst du alles noch ändern.":
        "Sets format, size and crop and leaves out EXIF data and the place. You can still change everything.",
    "Passt das Seitenverhältnis nicht, wird aus der Mitte zugeschnitten.":
        "If the aspect ratio does not match, photos are cropped from the center.",
    "Lizenzen …": "Licenses…", "Lizenzen": "Licenses", "Schließen": "Close",
    "Reihenfolge": "Default order",
    "{name} wird geöffnet …": "Opening {name} …",
    "Ordner zur Bibliothek hinzufügen": "Add Folder to Library",
    "Keine Duplikate gefunden.": "No duplicates found.",
    "Keine Datei passt zu den Filtern.": "No files match the filters.",
    "{n} Dateien": ("1 file", "{n} files"),
    "{n:n} Dateien": ("1 file", "{n:n} files"),
    "{shown} von {total} Dateien": ("{shown} of 1 file", "{shown} of {total} files"),
    ", {selected} ausgewählt": ", {selected} selected",
    "Alle Medien": "All Media",
    "Favoriten": "Favorites",
    "An diesem Tag": "On This Day",
    "Personen": "People",
    "Unbekannte": "Unknown",
    "Vorschläge": "Suggestions",
    "Karte": "Map",
    "Erkunden": "Explore",
    "Aufräumen": "Clean Up",
    "Bitgleiche Dateien": "Identical Files",
    "Fast gleiche Bilder": "Similar Images",
    "Ordner": "Folders",
    "Orte": "Places",
    "Kameras": "Cameras",
    "Zeitleiste": "Timeline",
    "Noch kein Ordner in der Bibliothek": "No folder in the library yet",
    "Auf eine Gruppe klicken oder hineinzoomen, um sie auseinanderzuziehen":
        "Click a group or zoom in to spread it out",
    "Keine offenen Vorschläge.": "No open suggestions.",
    "Gesichter werden verglichen …": "Comparing faces …",
    "Person benennen": "Name Person",
    "Name (ein vorhandener Name gehört zur selben Person):": "Name (an existing name means the same person):",
    ". {kept} weitere nicht, weil sie eigene Bewertungen, Farben, Schlagwörter, Sammlungen oder Bildtexte haben":
        ". Not selected because they have their own ratings, colors, keywords, collections or captions: {kept}",
    "Suche fast gleiche Bilder …": "Looking for similar images …",
    "Angaben übernehmen": "Transfer Details",
    "{moved} in den Papierkorb gelegt, noch {n} Gruppen":
        ("{moved} moved to the Trash, 1 group left", "{moved} moved to the Trash, {n} groups left"),
    "Alle behalten": "Keep All",
    "Nichts wurde in den Papierkorb gelegt: Die behaltene Datei ist nicht mehr da oder dieselbe "
    "wie eine, die weg soll. Die Bilder werden neu verglichen.":
        "Nothing was moved to the Trash: the file to keep is gone or is the same file as one to be removed. "
        "The pictures are being compared again.",
    "Suche läuft …": "Searching …",
    "Ähnlich wie {name}": "Similar to {name}",
    "Katalog zurückgespielt": "Catalog restored",
    "Prüfe Bibliothek …": "Checking library …",
    "Einlesen: {number} von {total}": "Reading: {number} of {total}",
    "Miniaturen: {number} von {total}": "Thumbnails: {number} of {total}",
    "Katalog verschieben …": "Move Catalog …",
    "Katalog verschieben": "Move Catalog",
    "Verschieben …": "Move …",
    "Warte mit dem Verschieben, bis der XMP-Abgleich fertig ist.": "Wait until the XMP sync has finished before moving.",
    "Katalog verschoben nach {folder}": "Catalog moved to {folder}",
    "Katalog, Miniaturen und Sicherungen liegen in:\n{folder}": "Catalog, thumbnails and backups are in:\n{folder}",
    "Einstellungen und KI-Modelle bleiben auf diesem Mac. Liegt der Katalog auf einem externen Laufwerk, schließ es vor dem Start von {app} an.": "Settings and AI models stay on this Mac. If the catalog is on an external drive, connect it before starting {app}.",
    "Neuer Ort für den Katalog": "New Location for the Catalog",
    "Wird verschoben …": "Moving …",
    "Katalog, Miniaturen und Sicherungen liegen jetzt in:\n{folder}\n\nDie Miniaturen ziehen im Hintergrund nach.": "Catalog, thumbnails and backups are now in:\n{folder}\n\nThe thumbnails follow in the background.",
    "Der Katalog liegt weiter in:\n{folder}": "The catalog is still in:\n{folder}",
    "Katalog nicht erreichbar": "Catalog Not Available",
    "{app} findet den Katalogordner nicht:\n{folder}": "{app} can’t find the catalog folder:\n{folder}",
    "Schließ das Laufwerk an, auf dem er liegt, und versuch es nochmal. Wählst du einen anderen Ordner ohne Katalog, beginnt dort ein neuer, leerer Katalog.": "Connect the drive it is on and try again. If you choose another folder without a catalog, a new, empty catalog starts there.",
    "Anderen Ordner wählen …": "Choose Another Folder …",
    "Nochmal versuchen": "Try Again",
    "Beenden": "Quit",
    "Katalogordner wählen": "Choose Catalog Folder",
    "Der Katalog liegt schon dort.": "The catalog is already there.",
    "In diesem Ordner liegt schon ein Katalog. Wähle einen anderen Ordner.": "This folder already contains a catalog. Choose another folder.",
    "Die Kopie des Katalogs ist fehlerhaft. Ist das Laufwerk in Ordnung?": "The copy of the catalog is damaged. Is the drive OK?",
    "Bereinigen": "Clean Up",
    "{n:n} Dateien gibt es nicht mehr.": ("1 file no longer exists.", "{n:n} files no longer exist."),
    "\n\n{noted:n} davon mit Bewertung, Farbe, Schlagwörtern oder Sammlungen. Diese Angaben gehen verloren.":
        "\n\nOf these, {noted:n} with a rating, color, keywords or collections. These details will be lost.",
    "Einträge löschen": "Delete Entries",
    "Neue Sammlung …": "New Collection …",
    "Neue Sammlung": "New Collection",
    "Name:": "Name:",
    "Verschieben nach": "Move To",
    "Kopieren nach": "Copy To",
    "Öffnen": "Open",
    "Zu Sammlung hinzufügen": "Add to Collection",
    "Name, Ort, Schlagwort": "Name, place, keyword",
    "Nur Dateien anzeigen, deren Name, Ort oder Schlagwort so beginnt":
        "Show only files whose name, place or keyword starts like this",
    "Typ": "Type",
    "Bilder": "Images",
    "Videos": "Videos",
    "Änderungsdatum": "Date modified",
    "Sortieren nach": "Sort by",
    "Navigation ein- oder ausblenden": "Show or hide navigation",
    "Weltkarte mit allen Fotos der Bibliothek": "World map with all photos in the library",
    "Infos ein- oder ausblenden": "Show or hide info",
    "Exportieren …": "Export …",
    "Umbenennen …": "Rename …",
    "Datum aus Dateinamen schreiben …": "Write Date from File Name …",
    "Kopieren nach …": "Copy To …",
    "Verschieben nach …": "Move To …",
    "In den Papierkorb": "Move to Trash",
    "{title} anzeigen": "Show {title}",
    "Wie das System": "Same as System",
    "Hell": "Light",
    "Dunkel": "Dark",
    "Ordner öffnen": "Open Folder",
    "In der Bibliothek": "In the Library",
    "{n:n} neue Dateien aufnehmen": ("Add 1 New File", "Add {n:n} New Files"),
    "Sie sind noch nicht in der Bibliothek. Ein Klick gleicht die Bibliothek neu ab.":
        "They are not in the library yet. Click to rescan the library.",
    "Zur Bibliothek hinzufügen": "Add to Library",
    "{folder}\nmit allen Unterordnern aufnehmen": "Add {folder}\nwith all its subfolders",
    " und enthält ": " and includes ",
    "Bibliothek": "Library",
    "Das ganze Startlaufwerk kann nicht in die Bibliothek. Wähle einen Ordner mit deinen Bildern und Videos.":
        "The entire startup disk cannot be added to the library. Choose a folder with your images and videos.",
    "Dieser Ordner kann nicht geladen werden.": "This folder cannot be loaded.",
    " Die Bibliothek wird noch erfasst, bitte später erneut aufrufen.":
        " The library is still being scanned, please try again later.",
    "Diese Sammlung ist noch leer. Wähle in einer anderen Ansicht Bilder oder Videos aus, klicke mit der rechten "
    "Maustaste darauf und dann auf „Zu Sammlung hinzufügen“.":
        "This collection is still empty. Select images or videos in another view, right-click them and choose “Add to "
        "Collection”.",
    " Links unten ist „Nur ohne Sammlung“ eingeschaltet.": " “Not in any collection” is turned on at the bottom left.",
    "Für Vorschläge fehlt noch das Modell. Du lädst es im Menü Datei unter „KI-Modelle und Ortsdaten …“.":
        "The model for suggestions is missing. Download it in the File menu under “AI Models and Place Data …”.",
    "{n:n} Schlagwörter": ("1 keyword", "{n:n} keywords"),
    "Noch keine Schlagwörter. Fotos auswählen und im Info-Bereich rechts eintragen.":
        "No keywords yet. Select photos and enter keywords in the info panel on the right.",
    "Ignorierte ({ignored:n})": "Ignored ({ignored:n})",
    "Zu den Unbekannten": "Go to Unknown",
    "Stift zum Benennen. Fremde anklicken und ignorieren.": "Use the pencil to name. Click strangers and ignore them.",
    "Alle Gesichter sind benannt oder ignoriert.": "All faces are named or ignored.",
    "Die ersten {most_faces} von {number:n}. ": "The first {most_faces} of {number:n}. ",
    "Für die Personenerkennung fehlen noch die KI-Modelle.": "The AI models for recognizing people are missing.",
    "{n:n} Personen werden ignoriert": ("1 person is being ignored", "{n:n} people are being ignored"),
    "Benennen …": "Name …",
    "{n} Personen zusammenlegen": "Merge {n} People",
    "Ausblenden": "Hide",
    "Ausgeblendete wieder zeigen": "Show Hidden Again",
    "{n} weitere Gesichter zugeordnet": ("1 more face assigned", "{n} more faces assigned"),
    "Person hinzufügen": "Add Person",
    "Fotos von {name} zeigen": "Show Photos of {name}",
    "Das ist nicht {name}": "This Is Not {name}",
    "Ignorieren": "Ignore",
    "Bitgleiche Dateien: {n} Gruppen": ("Identical Files: 1 group", "Identical Files: {n} groups"),
    "Der Vergleich ist fehlgeschlagen.": "The comparison failed.",
    "Dateien werden verglichen: {number} von {total}": "Comparing files: {number} of {total}",
    "Fast gleiche Bilder: {n} Gruppen": ("Similar Images: 1 group", "Similar Images: {n} groups"),
    "Für die Suche nach Bildinhalten fehlen noch die KI-Modelle.":
        "The AI models for searching image content are missing.",
    "Zusatzdaten": "Additional Data",
    "{text} Auswahl öffnen?": "{text} Open the selection?",
    "Abgleich abgebrochen: {error}": "Scan aborted: {error}",
    "\n\nNicht geprüft, weil nicht verbunden, nicht lesbar oder leer:\n":
        "\n\nNot checked because not connected, not readable or empty:\n",
    "\nund {n} weitere": "\nand {n} more",
    "{n:n} Einträge gelöscht": ("1 entry deleted", "{n:n} entries deleted"),
    "Sammlung löschen (Bilder bleiben)": "Delete Collection (Images Are Kept)",
    "Bibliotheksordner verwalten …": "Manage Library Folders …",
    "Auf der Karte zeigen": "Show on Map",
    "Behaltene Gruppen wieder vorschlagen": "Suggest Kept Groups Again",
    "Zum Vergleichen 2 bis 4 Bilder auswählen": "Select 2 to 4 images to compare",
    "„{name}“ bei {n:n} Dateien übernommen": ("“{name}” added to 1 file", "“{name}” added to {n:n} files"),
    "„{name}“ bei {n:n} Dateien verworfen": ("“{name}” dismissed for 1 file", "“{name}” dismissed for {n:n} files"),
    "„{name}“ bei allen {n:n} angezeigten Dateien übernehmen?":
        ("Add “{name}” to the file shown?", "Add “{name}” to all {n:n} files shown?"),
    "„{name}“ bei allen {n:n} angezeigten Dateien verwerfen?":
        ("Dismiss “{name}” for the file shown?", "Dismiss “{name}” for all {n:n} files shown?"),
    "Papierkorb": "Trash",
    "Speicherort": "Location",
    "Speicherort: {folder}": "Location: {folder}",
    "Die Datei ist nicht mehr dort oder das Laufwerk ist nicht verbunden.":
        "The file is no longer there, or the drive is not connected.",
    "Der Ordner ist nicht erreichbar.": "The folder cannot be reached.",
    "Aus Sammlung entfernen": "Remove from Collection",
    "Das ist nicht diese Person": "This Is Not This Person",
    "{app} beenden": "Quit {app}",
    "Keine": "None",
    "{name} lässt sich nicht öffnen: {error}": "{name} cannot be opened: {error}",
    "„{name}“ mit allen Unterordnern aufnehmen? Das Erfassen kann lange dauern.":
        "Add “{name}” with all its subfolders? Scanning can take a long time.",
    "Kann nicht geladen werden: {error}": "Cannot be loaded: {error}",
    "Die Bibliothek wird erfasst. Gleich erscheinen hier deine Bilder und Videos.":
        "The library is being scanned. Your images and videos will appear here shortly.",
    "Alles liegt noch in der Inbox deines Archivs. Sie steht links unter „Import“.":
        "Everything is still in the inbox of your archive. You find it on the left under “Import”.",
    "Import": "Import",
    "Import: {name}": "Import: {name}",
    "Neu": "New",
    "Schon im Archiv": "Already in archive",
    "Zu klären": "To clarify",
    "Noch nicht im Archiv. Unter jedem Bild steht der Ordner, in den es käme.":
        "Not in the archive yet. Below each image is the folder it would go to.",
    "Bitgleich mit einer Datei im Archiv. Unter jedem Bild steht deren Ordner.":
        "Identical to a file in the archive. Below each image is the folder of that file.",
    "Diese Dateien würde das Einsortieren liegen lassen. Unter jedem Bild steht der Grund.":
        "Sorting would leave these files where they are. The reason is below each image.",
    "Dafür einmal „Archiv prüfen“ mit Prüfsummen laufen lassen.": "Run “Check archive” once with checksums for this.",
    "{n:n} noch nicht eingelesen, Ziel offen": "{n:n} not scanned yet, destination open",
    "Unter dem Bild: der künftige Ordner": "Below the image: its future folder",
    "Unter dem Bild: der Ordner der Kopie": "Below the image: folder of the copy",
    "Unter dem Bild: der Grund": "Below the image: the reason",
    "Nicht mehr gleich oder nicht lesbar": "No longer identical or unreadable",
    "Dieselbe Datei wie im Archiv": "The same file as in the archive",
    "XMP oder andere Begleitdatei fehlt im Archiv": "XMP or other sidecar missing in the archive",
    "Ließ sich nicht in den Papierkorb legen": "Could not be moved to the Trash",
    "Vergleicht und räumt weg: {done} von {total}": "Comparing and clearing: {done} of {total}",
    "Was schon im Papierkorb liegt, bleibt dort": "What is already in the Trash stays there",
    "{n:n} in den Papierkorb …": "Move {n:n} to Trash …",
    "Alle in den Papierkorb …": "Move all to Trash …",
    "Nur die Dateien in der Inbox, die im Archiv bleiben. Vorher wird gefragt.":
        "Only the files in the inbox, those in the archive stay. You are asked first.",
    "Warte, bis die Dubletten weggeräumt sind, oder brich auf der Seite „Import“ ab.":
        "Wait until the duplicates are cleared, or cancel on the “Import” page.",
    "Zusammen {size}. Die Dateien im Archiv bleiben.": "{size} in total. The files in the archive stay.",
    "Vor jeder Datei liest die App sie und ihre Kopie im Archiv noch einmal ganz. Nur wenn beide gleich sind, kommt die "
    "Datei aus der Inbox in den Papierkorb. Bei vielen Dateien dauert das Stunden, abbrechen geht jederzeit.":
        "Before each file, the app reads it and its copy in the archive in full once more. Only if both are identical "
        "does the file from the inbox go to the Trash. With many files this takes hours, you can cancel at any time.",
    "Sterne, Farben, Schlagwörter und Sammlungen gehen auf die Datei im Archiv über.":
        "Stars, colors, tags and collections are passed on to the file in the archive.",
    "Syncthing gleicht diesen Ordner ab und löscht die Dateien dann auch auf anderen Geräten.":
        "Syncthing syncs this folder and will then delete the files on other devices too.",
    "{n:n} Dateien aus der Inbox in den Papierkorb legen?":
        ("Move 1 file from the inbox to the Trash?", "Move {n:n} files from the inbox to the Trash?"),
    "{n:n} Dateien in den Papierkorb gelegt": ("1 file moved to the Trash", "{n:n} files moved to the Trash"),
    "Einlesen …": "Import …",
    "Die neuen Dateien der Karte in die Inbox kopieren. Vorher wird gefragt.":
        "Copy the new files on the card to the inbox. You are asked first.",
    "{n:n} neu, {size}": "{n:n} new, {size}",
    "nichts Neues": "nothing new",
    "{n:n} schon eingelesen": "{n:n} already imported",
    "{n:n} nicht lesbar": "{n:n} not readable",
    "wird eingelesen": "importing",
    "wird gezählt …": "counting …",
    "Karte „{name}“": "Card “{name}”",
    "Prüfe die Karte und klicke noch einmal auf „Einlesen …“. Die App setzt dort fort.":
        "Check the card and click “Import …” again. The app continues from there.",
    "Karte wird eingelesen: {done} von {total}": "Importing card: {done} of {total}",
    "Karte wird eingelesen …": "Importing card …",
    "Was schon kopiert ist, bleibt in der Inbox": "What has already been copied stays in the inbox",
    "Warte, bis die Karte eingelesen ist, oder brich auf der Seite „Import“ ab.":
        "Wait until the card is imported, or cancel on the “Import” page.",
    "{n:n} Dateien von „{card}“ einlesen?": ("Import 1 file from “{card}”?", "Import {n:n} files from “{card}”?"),
    "Zusammen {size}. Sie kommen nach: {folder}": "{size} in total. They go to: {folder}",
    "{n:n} einsortieren …": "Sort {n:n} …",
    "Alle einsortieren …": "Sort all …",
    "Die ausgewählten Dateien ins Archiv einsortieren, nach einer Zusammenfassung":
        "Sort the selected files into the archive, after a summary",
    "Alle angezeigten Dateien ins Archiv einsortieren, nach einer Zusammenfassung":
        "Sort all files shown into the archive, after a summary",
    "Was schon einsortiert ist, bleibt im Archiv": "What has already been sorted stays in the archive",
    "Warte, bis das Einsortieren fertig ist.": "Wait for sorting to finish.",
    "und {n:n} weitere Ordner": ("and 1 more folder", "and {n:n} more folders"),
    "In der Inbox bleiben:": "Staying in the inbox:",
    "{n:n} Dateien ins Archiv einsortieren?": ("Sort 1 file into the archive?", "Sort {n:n} files into the archive?"),
    "Davon lässt sich nichts einsortieren.": "None of these files can be sorted.",
    "Überschrieben wird nichts. Rückgängig geht es mit „Bearbeiten → Letztes Verschieben zurücknehmen …“.":
        "Nothing is overwritten. You can undo this with “Edit → Undo Last Move …”.",
    "{n} Dateien wurden nicht einsortiert:": ("1 file was not sorted:", "{n} files were not sorted:"),
    "Hier ist nichts Neues.": "Nothing new here.",
    "Nichts davon liegt schon im Archiv.": "None of these files is in the archive already.",
    "Hier ist nichts zu klären.": "Nothing to clarify here.",
    "Kommt nach: {folder}": "Goes to: {folder}",
    "Noch nicht eingelesen": "Not scanned yet",
    "Noch nicht mit dem Archiv verglichen": "Not compared with the archive yet",
    "Doppelt in der Inbox": "Duplicate in the inbox",
    " (nicht erreichbar)": " (not reachable)",
    "Am {day}. {month} in früheren Jahren": "{month} {day} in Previous Years",
    "Ohne Kameraangabe": "No Camera Information",
    "Sammlung: {name}": "Collection: {name}",
    "Person: {name}": "Person: {name}",
    "Schlagwort: {tag}": "Keyword: {tag}",
    "Vorschlag: {name}": "Suggestion: {name}",
    "Wer ist das?": "Who is this?",
    "{n} Fotos von der Karte": ("1 Photo from the Map", "{n} Photos from the Map"),
    "Noch keine Vorschläge, die Bibliothek wird gerade ausgewertet.":
        "No suggestions yet, the library is being analyzed.",
    "{n:n} Vorschläge": ("1 suggestion", "{n:n} suggestions"),
    "Unbekannte Gesichter": "Unknown Faces",
    "Ignorierte Gesichter": "Ignored Faces",
    "Bleiben ausgeblendet, auch auf neuen Fotos.": "They stay hidden, in new photos too.",
    "Niemand wird ignoriert.": "Nobody is being ignored.",
    "Stift zum Benennen, Rechtsklick zum Zusammenlegen und Ausblenden.":
        "Use the pencil to name, right-click to merge or hide.",
    "{n:n} Personen": ("1 person", "{n:n} people"),
    "{number:n} Unbekannte": "{number:n} unknown",
    "{number:n} Ignorierte": "{number:n} ignored",
    "{n} ignorieren": "Ignore {n}",
    "Auswahl ignorieren": "Ignore Selected",
    "{n} zurückholen": "Bring Back {n}",
    "Auswahl zurückholen": "Bring Back Selected",
    "Alle ignorieren": "Ignore All",
    "Alle {n:n} Unbekannten ignorieren? Sie tauchen dann nicht mehr auf, auch nicht auf neuen Fotos. Unter "
    "„Ignorierte“ kannst du sie zurückholen.\n\nBenenne vorher, wen du kennst.":
        ("Ignore the unknown person? They will no longer appear, not in new photos either. You can bring them back "
         "under “Ignored”.",
         "Ignore all {n:n} unknown people? They will no longer appear, not in new photos either. You can bring them "
         "back under “Ignored”.\n\nName the people you know first."),
    "{n} Dateien konnten nicht gelesen werden": ("1 file could not be read", "{n} files could not be read"),
    "Vergleich fehlgeschlagen: {error}": "Comparison failed: {error}",
    "{n} Gruppen fast gleicher Bilder": ("1 group of similar images", "{n} groups of similar images"),
    "Suche: {text}": "Search: {text}",
    "Suche": "Search",
    "Für die Ähnlichkeitssuche fehlen noch die KI-Modelle.": "The AI models for finding similar images are missing.",
    "Ähnliche Bilder": "Similar Images",
    "Dieses Bild ist noch nicht in der Bibliothek erfasst.": "This image has not been scanned into the library yet.",
    "Es gibt keine Einträge gelöschter Dateien.": "There are no entries of deleted files.",
    "{n} Dateien verschoben": ("1 file moved", "{n} files moved"),
    "{n} Dateien kopiert": ("1 file copied", "{n} files copied"),
    "{n} Dateien in den Papierkorb legen?": ("Move 1 file to the Trash?", "Move {n} files to the Trash?"),
    "Nicht verschoben:\n": "Not moved:\n",
    "{n:n} verwerfen": "Dismiss {n:n}",
    "Den Vorschlag für die ausgewählten Dateien verwerfen": "Dismiss the suggestion for the selected files",
    "{n:n} übernehmen": "Accept {n:n}",
    "Den Vorschlag für die ausgewählten Dateien übernehmen": "Accept the suggestion for the selected files",
    "Alle verwerfen": "Dismiss All",
    "Den Vorschlag für alle angezeigten Dateien verwerfen": "Dismiss the suggestion for all files shown",
    "Alle übernehmen": "Accept All",
    "Den Vorschlag für alle angezeigten Dateien übernehmen": "Accept the suggestion for all files shown",
    "Ohne Objektivangabe": "No Lens Information",
    "Noch niemand gefunden. Von allein erscheint eine Person ab drei ähnlichen Gesichtern.":
        "Nobody found yet. A person appears automatically once there are three similar faces.",
    "Zurückholen": "Bring Back",
    "Nicht bereinigt: Der Abgleich lief nicht ganz durch.": "Not cleaned up: the scan did not finish.",
    "Vorschlag": "Suggestion",
    "Laufwerke": "Drives",
    " (nicht verbunden)": " (not connected)",
    "ohne Objektivangabe": "no lens information",
    "Unbenannt": "Unnamed",
    "10 × 15 cm randlos": "10 × 15 cm borderless",
    "2 × 10 × 15 cm auf A4": "2 × 10 × 15 cm on A4",
    "4 × 9 × 13 cm auf A4": "4 × 9 × 13 cm on A4",
    "A4 randlos": "A4 borderless",
    "Der gewählte Drucker kennt das Papier dieser Vorlage nicht.":
        "The chosen printer does not know the paper of this template.",
    "Die gewählte eigene Vorlage löschen": "Delete the chosen template of your own",
    "Die jetzigen Einstellungen als Vorlage sichern": "Save the current settings as a template",
    "Kontaktabzug auf A4": "Contact sheet on A4",
    "Randlos druckt der Drucker etwas über das Papier hinaus. Was außerhalb der gestrichelten Linie liegt, etwa {mm} "
    "mm, fällt weg.": "Borderless, the printer prints a little beyond the paper. What lies outside the dashed line, "
                     "about {mm} mm, is lost.",
    "Seite": "Page",
    "Vorlage sichern": "Save template",
    "Zurück (Esc)": "Back (Esc)",
    "Zurücksetzen": "Reset",
    "{n} Dateien nach „{folder}“ verschieben?": ("Move 1 file to “{folder}”?", "Move {n} files to “{folder}”?"),
    "Sterne, Schlagwörter, Sammlungen, XMP- und ART-Dateien und Sprachnotizen ziehen mit. Ein belegter Name bekommt eine Nummer, überschrieben wird nichts.":
        "Stars, keywords, collections, XMP and ART files and voice notes move along. A name that is taken gets a number; nothing is overwritten.",
    "Füge mit „Baustein hinzufügen“ die Schritte hinzu und speichere den Workflow.": "Add steps with “Add step” and save the workflow.",
    "Bildtext": "Image text",
    "ausgefüllt": "filled in",
    "Auswählen oder eintippen": "Choose or type",
    "IPTC-Vorlage anwenden": "Apply IPTC Template",
    "Vorlage auswählen": "Choose template",
    "{name} (wie gespeichert)": "{name} (as saved)",
    "Setzt: {fields}": "Sets: {fields}",
    "Vorlagen legst du unter Bearbeiten → IPTC-Vorlagen … an.": "Create templates under Edit → IPTC Templates ….",
    "IPTC-Änderungen anzeigen …": "Show IPTC Changes …",
    "Zeigt je Datei, welche Bildtexte die Vorlage ändert": "Shows which image texts the template changes in each file",
    "IPTC „{name}“ · {n:n} Dateien ändern sich":
        ("IPTC “{name}” · 1 file changes", "IPTC “{name}” · {n:n} files change"),
    "Art": "Type",
    "Sterne": "Stars",
    "mindestens": "at least",
    "höchstens": "at most",
    "genau": "exactly",
    "ist": "is",
    "enthält": "contains",
    "Foto": "Photo",
    "RAW": "RAW",
    "Video": "Video",
    "Bedingung hinzufügen": "Add Condition",
    "UND": "AND",
    "ODER": "OR",
    "UND bindet stärker als ODER: „A UND B ODER C“ heißt „(A und B) oder C“.": "AND binds tighter than OR: “A AND B OR C” means “(A and B) or C”.",
    "NICHT": "NOT",
    "Trifft zu, wenn die Bedingung nicht erfüllt ist": "Applies when the condition is not met",
    "Bedingung entfernen": "Remove Condition",
    "Zielordner wählen": "Choose destination folder",
    "Regel {n}": "Rule {n}",
    "Regel entfernen": "Remove Rule",
    "WENN": "IF",
    "DANN": "THEN",
    "Ordner, etwa {example}": "Folder, e.g. {example}",
    "Regel hinzufügen": "Add Rule",
    "Dateien, auf die Bedingungen zutreffen, in einen eigenen Ordner legen": "Put files that meet conditions into a folder of their own",
    "SONST": "ELSE",
    "Leer: nicht verschieben": "Empty: do not move",
    "Platzhalter wie beim Umbenennen. Ein Schrägstrich trennt Unterordner. Die erste zutreffende Regel gilt. Fehlt eine Angabe, bleibt die Datei liegen.": "Placeholders as for renaming. A slash separates subfolders. The first matching rule applies. If a value is missing, the file stays where it is.",
    "Ziele": "Destinations",
    "Nach Bedingungen filtern": "Filter by Conditions",
    "In Ordner verschieben": "Move to Folders",
    "Ziele anzeigen …": "Show Destinations …",
    "Zeigt als Ordnerbaum, wohin die Dateien verschoben werden": "Shows as a folder tree where the files will be moved",
    "Nur wenn": "Only if",
    "Ein Workflow kann nur einmal verschieben.": "A workflow can move files only once.",
    "Nach Bedingungen · {n:n} übrig": "By conditions · {n:n} left",
    "Verschieben · {n:n} Dateien": ("Move · 1 file", "Move · {n:n} files"),
    "{n:n} liegen schon richtig": "{n:n} already in place",
    "{n:n} ohne Angabe für das Muster bleiben liegen":
        ("1 lacking a value for the pattern stays put", "{n:n} lacking a value for the pattern stay put"),
    "{n:n} ohne passende Regel bleiben liegen":
        ("1 without a matching rule stays put", "{n:n} without a matching rule stay put"),
    "Workflow ausgeführt, {n} Dateien nicht verschoben: {first}":
        ("Workflow run, 1 file not moved: {first}", "Workflow run, {n} files not moved: {first}"),
    "Hier gibt es keine Fotos oder Videos.": "There are no photos or videos here.",
    "Warte, bis der laufende Workflow fertig ist.": "Wait until the running workflow has finished.",
    "Workflow für diese Sammlung …": "Workflow for This Collection …",
    "Workflow für diesen Ordner …": "Workflow for This Folder …",
    "Das Ordnermuster darf nicht „.“ oder „..“ enthalten.": "The folder pattern must not contain “.” or “..”.",
    "Das Ordnermuster ergibt keinen Ordner.": "The folder pattern does not produce a folder.",
    "Unterordner": "Subfolder",
    "Jahr / Jahr-Monat-Tag": "Year / year-month-day",
    "Jahr / Monat": "Year / month",
    "Jahr / Monat / Tag": "Year / month / day",
    "Kamera / Jahr": "Camera / year",
    "{n} Dateien organisieren": ("Organize 1 file", "Organize {n} files"),
    "Verschieben": "Move",
    "Kein Aufnahmedatum, Änderungsdatum verwendet": "No capture date, modification date used",
    "Keine Kamera angegeben": "No camera recorded",
    "Name schon vergeben, war {name}": "Name already taken, was {name}",
    "{n} Dateien werden verschoben.": ("1 file will be moved.", "{n} files will be moved."),
    "{n} liegen schon im richtigen Ordner.":
        ("1 is already in the right folder.", "{n} are already in the right folder."),
    "Abgewählt, weil eine Angabe für das Muster fehlt: {n}.": "Deselected because the pattern lacks a value: {n}.",
    "Dateien organisieren …": "Organize Files …",
    "Dateien organisieren": "Organize Files",
    "{n} Dateien werden verschoben …": ("Moving 1 file …", "Moving {n} files …"),
    "{n} Dateien wurden nicht verschoben:": ("1 file was not moved:", "{n} files were not moved:"),
    "Schieberegler": "Slider",
    "Zwei Bilder übereinanderlegen und mit einer Linie vergleichen (S)": "Overlay two images and compare them with a line (S)",
    "{count} Bilder im Vergleich": "Comparing {count} images",
    "KI-Prompt": "AI prompt",
    "Negativer Prompt": "Negative prompt",
    "KI-Einstellungen": "AI settings",
    "Nach rechts drehen": "Rotate Right",
    "Nach links drehen": "Rotate Left",
    "Spiegeln": "Flip Horizontal",
    "Drehen": "Rotate",
    "Mit Schieberegler vergleichen (2 Bilder)": "Compare with Slider (2 Images)",
    "Für den Schieberegler genau 2 Bilder auswählen": "Select exactly 2 images for the slider",
    "Hintergrund im Betrachter": "Viewer Background",
    "Schwarz": "Black",
    "Dunkelgrau": "Dark Gray",
    "Schachbrett unter dem Bild": "Checkerboard Behind the Image",
    "Pixel beim Vergrößern scharf zeigen": "Show Sharp Pixels When Zoomed In",
    "Unscharf": "Blurry",
    "Augen zu": "Eyes Closed",
    "Zum Springen klicken oder ziehen": "Click or drag to jump",
    "Neue Sammlung darin …": "New Collection Inside …",
    "Sammlung umbenennen": "Rename Collection",
    "Hier gibt es schon eine Sammlung „{name}“.": "There is already a collection “{name}” here.",
    "Dort gibt es schon eine Sammlung „{name}“.": "There is already a collection “{name}” there.",
    "Oberste Ebene": "Top Level",
    "Sammlung löschen": "Delete Collection",
    "„{name}“ enthält {n:n} weitere Sammlungen. Sie werden mit gelöscht, die Bilder bleiben.": (
        "“{name}” contains 1 more collection. It is deleted as well, the images are kept.",
        "“{name}” contains {n:n} more collections. They are deleted as well, the images are kept."),
    "Ohne Ort": "Without Location",
    "Fotos und Videos ohne GPS. Rechtsklick → Auf der Karte verorten": "Photos and videos without GPS. Right-click → Place on Map",
    "\nvon Hand gesetzt": "\nset by hand",
    "Auf der Karte verorten …": "Place on Map …",
    "Gesetzten Ort entfernen": "Remove Set Location",
    "Verorten": "Place on Map",
    "Fotos und Videos ohne Ort auf die Karte setzen": "Put photos and videos without a location on the map",
    "Ort suchen …": "Search place …",
    "Ortsname, zum Beispiel München oder Chiang Mai. Die Karte fliegt dorthin.": "Place name, for example Munich or Chiang Mai. The map flies there.",
    "Alle Fotos und Videos haben einen Ort.": "All photos and videos have a location.",
    "{n:n} ohne Ort. Wähle unten Fotos aus und klicke dann auf die Karte oder ziehe sie dorthin.": "{n:n} without location. Select photos below, then click the map or drag them there.",
    "{n:n} ausgewählt. Klicke auf die Karte, um ihren Ort zu setzen. ⌘Z nimmt es zurück.": "{n:n} selected. Click the map to set their location. ⌘Z undoes it.",
    "Nichts gefunden": "Nothing found",
    "Für die Suche fehlen die Ortsdaten. Du lädst sie im Menü Datei unter „KI-Modelle und Ortsdaten …“.": "The search needs the place data. You can download it in the File menu under “AI Models and Place Data …”.",
    "Diese Dateien haben schon einen Ort aus der Kamera.": "These files already have a location from the camera.",
    "Ort gesetzt für {n} Dateien.": ("Location set for 1 file.", "Location set for {n} files."),
    "Ort entfernt für {n} Dateien.": ("Location removed for 1 file.", "Location removed for {n} files."),
    "macOS erlaubt {app} nicht, Fotos zu steuern. Du erlaubst es in den Systemeinstellungen unter Datenschutz & Sicherheit › Automation.": "macOS does not allow {app} to control Photos. You can allow it in System Settings under Privacy & Security › Automation.",
    "Fotos hat die Dateien nicht übernommen: {error}": "Photos did not take the files: {error}",
    "Fotos legt eigene Kopien in seiner Mediathek an. Originale bleiben unverändert.": "Photos makes its own copies in its library. Originals stay unchanged.",
    "Apple Fotos:": "Apple Photos:",
    "Die Dateien gehen in die Mediathek von Fotos. Ändern kannst du das über „Wählen …“.": "The files go to the Photos library. You can change this under “Choose …”.",
    "Jede Sammlung wird ein Album in Fotos": "Each collection becomes an album in Photos",
    "Fehlt ein Album in Fotos, wird es angelegt.": "Missing albums are created in Photos.",
    "Album in Fotos, leer für keins": "Album in Photos, empty for none",
    "Gibt es das Album in Fotos noch nicht, wird es angelegt.": "If the album does not exist in Photos yet, it is created.",
    "Apple Fotos": "Apple Photos",
    "Album": "Album",
    "Fotos nimmt keine PDF-Dateien an. Wähle bitte ein anderes Format.": "Photos does not take PDF files. Please choose another format.",
    "Fotos nimmt dieses Format nicht an": "Photos does not take this format",
    "An Fotos übergeben: {done} von {total}": "Handed to Photos: {done} of {total}",
    "{n} Dateien an Apple Fotos übergeben.": ("1 file handed to Apple Photos.", "{n} files handed to Apple Photos."),
    "Abgebrochen. Nichts wurde an Fotos übergeben.": "Cancelled. Nothing was handed to Photos.",
    "Nichts wurde an Fotos übergeben.": "Nothing was handed to Photos.",
    "Titel": "Title",
    "Anlass": "Event",
    "Bildtexte": "Captions",
    "Verschieden": "Mixed",
    "Bei {n} von {total} Dateien steht unter „{field}“ schon etwas anderes, etwa „{example}“. Für alle ersetzen?":
        "{n} of {total} files already have something else under “{field}”, such as “{example}”. Replace for all?",
    "Kameradaten, Bildtexte und Schlagwörter mitgeben": "Include camera data, captions and keywords",
    "Suche, z. B. „Hund“ oder sterne:>3": "Search, e.g. “dog” or stars:>3",
    "Das verstehe ich nicht: {parts}": "I don't understand: {parts}",
    "Felder grenzen die Suche ein, mehrere gelten zusammen. Übrige Wörter suchen nach Bildinhalten.":
        "Fields narrow the search, several apply together. Other words search the image content.",
    "Ein Minus davor schließt aus, etwa -typ:video. Anführungszeichen halten Wörter zusammen.":
        "A minus in front excludes, such as -type:video. Quotation marks keep words together.",
    "ab 4 Sternen; auch 3, <=2 oder 2..4": "4 stars or more; also 3, <=2 or 2..4",
    "rot": "red",
    "Farbmarkierung": "Color label",
    "Monat; auch 2026, >2025 oder 2026-01..2026-03": "Month; also 2026, >2025 or 2026-01..2026-03",
    "Kamera enthält den Text": "Camera contains the text",
    "Objektiv enthält den Text": "Lens contains the text",
    "Bildprofil von Fujifilm oder Nikon": "Picture profile from Fujifilm or Nikon",
    "hund": "dog",
    "genau dieses Schlagwort": "exactly this keyword",
    "benannte Person": "named person",
    "Ort, Region oder Land": "City, region or country",
    "sommer": "summer",
    "Sammlung, deren Name das enthält, samt der darin liegenden": "Collection whose name contains it, including the ones inside it",
    "video": "video",
    "foto, raw, video oder dokument": "photo, raw, video or document",
    "Dateiname enthält das": "File name contains it",
    "urlaub": "holiday",
    "liegt in einem Ordner dieses Namens": "lies in a folder of this name",
    "sammlung": "collection",
    "sammlung, ort, schlagwort, person, sterne, farbe oder ein Bildtext":
        "collection, place, keyword, person, stars, color or a caption field",
    "hochzeit": "wedding",
    "Titel enthält das; ebenso beschreibung, copyright und anlass":
        "Title contains it; likewise description, copyright and event",
    "Ersteller in den Bildtexten": "Creator in the captions",
    "irgendein Bildtext enthält das": "any caption field contains it",
    "unscharf": "blurry",
    "unscharf, augen-zu oder favorit": "blurry, eyes-closed or favorite",
    "Als Vorlage sichern …": "Save as Template …",
    "Vorlage löschen": "Delete Template",
    "Die Vorlage „{name}“ löschen?": "Delete the template “{name}”?",
    "Das gewählte Foto im Feld um 90 Grad drehen": "Rotate the chosen photo in its field by 90 degrees",
    "Das gewählte Foto weiter zuschneiden; den Ausschnitt verschiebst du in der Vorschau":
        "Crop the chosen photo further; you move the visible part in the preview",
    "Drehung, Zuschnitt und Ausschnitt des gewählten Fotos wieder automatisch":
        "Set rotation, crop and visible part of the chosen photo back to automatic",
    "Druckgrößen": "Print sizes",
    "sehr gut: {sizes}": "very good: {sizes}",
    "gut: {sizes}": "good: {sizes}",
    "zu wenig Auflösung ab {size}": "too little resolution from {size}",
    "{printer} druckt bis {size}": "{printer} prints up to {size}",
    "{size}: {dpi} Punkte je Zoll": "{size}: {dpi} dots per inch",
    ", {percent} % fallen weg": ", {percent} % is cut off",
    "Randlos, das Papier ganz gefüllt:": "Borderless, filling the paper:",
    "Vermutlich unscharf": "Probably blurry",
    "Augen geschlossen": "Eyes closed",
    "vermutlich unscharf": "probably blurry",
    "Augen geschlossen: {names}": "Eyes closed: {names}",
    "Hinweis": "Note",
    "Geschlossene Augen erkennen": "Detect closed eyes",
    # map_view.py
    "© OpenStreetMap-Mitwirkende": "© OpenStreetMap contributors",
    "Kartenbilder laden": "Load Map Images",
    "Auf der großen Karte zeigen": "Show on the large map",
    "Nur Fotos aus diesem Bibliotheksordner zeigen": "Show only photos from this library folder",
    "Fotos anzeigen": "Show Photos",
    "Alle Fotos im sichtbaren Kartenausschnitt als Raster zeigen": "Show all photos in the visible map area as a grid",
    "Alle Ordner": "All Folders",
    "{n:n} Fotos mit Ort": ("1 photo with a location", "{n:n} photos with a location"),
    "{n:n} Fotos anzeigen": ("Show 1 Photo", "Show {n:n} Photos"),
    "Hineinzoomen (+)": "Zoom in (+)",
    "Herauszoomen (−)": "Zoom out (−)",
    "Alle Fotos zeigen": "Show all photos",
    "Für den Kartenhintergrund lädt {app} Kartenbilder von openstreetmap.org, hier\nund für die kleine Karte im "
    "Info-Bereich. Der Dienst sieht dabei deine IP-Adresse\nund den gezeigten Ausschnitt, nicht aber deine Fotos.":
        "For the map background, {app} loads map images from openstreetmap.org, here\nand for the small map in the "
        "info panel. The service sees your IP address\nand the area shown, but not your photos.",
    "Kartenbilder sind noch aus. Klick öffnet die große Karte.":
        "Map images are still off. Click to open the large map.",
    "Zurück zur Übersicht (Esc)": "Back to overview (Esc)",
    "Wird geladen …": "Loading …",
    "Karte wird vorbereitet …": "Preparing map …",
    "Hier gibt es keine Fotos mit GPS-Koordinaten.": "There are no photos with GPS coordinates here.",
    "{count} Fotos": "{count} photos",
    ", Klick zieht sie auseinander": ", click to spread them out",
    # panels.py
    "Strg+": "Ctrl+",
    "Person hinzufügen …": "Add Person …",
    "Jemanden eintragen, dessen Gesicht nicht erkannt wurde": "Add someone whose face was not recognized",
    "In {app}": "In {app}",
    "Alle Dateien dieses Ordners in {app} anzeigen": "Show all files in this folder in {app}",
    "Aufnahme": "Capture",
    "Dateigröße": "File size",
    "Alle ignorieren …": "Ignore All …",
    "{n} Sterne (Taste {n})": ("1 star (key 1)", "{n} stars (key {n})"),
    "Neue, mit Komma getrennt": "New, separated by commas",
    "Im Finder": "In Finder",
    "Dateimanager": "File Manager",
    "Ordner im Finder öffnen und die Datei markieren": "Open the folder in Finder and select the file",
    "Ordner im Dateimanager öffnen und die Datei markieren": "Open the folder in the file manager and select the file",
    "Weitere Person hinzufügen …": "Add Another Person …",
    "Dieser Person einen Namen geben": "Give this person a name",
    "Aufgenommen": "Captured",
    "Koordinaten": "Coordinates",
    "Ort": "Place",
    "{n} Schlagwörter aus der Datei übernehmen": ("Add 1 Keyword from File", "Add {n} Keywords from File"),
    "Person benennen (F2)": "Name person (F2)",
    "{n} Dateien ausgewählt": ("1 File Selected", "{n} Files Selected"),
    "Nichts ausgewählt": "Nothing Selected",
    "{name}: bei {count:n} von {n:n} Dateien": "{name}: in {count:n} of {n:n} files",
    "Höhe": "Altitude",
    "noch nicht zugeordnet": "not assigned yet",
    "{n} Bilder": ("1 image", "{n} images"),
    "\n12 Uhr ist ein Platzhalter": "\n12 noon is a placeholder",
    "\naus dem Dateinamen": "\nfrom the file name",
    # review.py
    "aus der Datei": "from the file",
    "aus dem Dateinamen": "from the file name",
    "nur Änderungsdatum": "modification date only",
    "Angaben": "Details",
    "Behalten": "Keep",
    ", ohne Uhrzeit": ", no time",
    "vorhanden": "available",
    "keine": "none",
    "Vorherige Gruppe (←)": "Previous group (←)",
    "Nächste Gruppe (→)": "Next group (→)",
    "Alle als Raster": "All as Grid",
    "Nichts löschen und diese Gruppe nicht mehr vorschlagen": "Delete nothing and do not suggest this group again",
    "Nicht behaltene Dateien in den Papierkorb legen (Entf)": "Move files that are not kept to the Trash (Del)",
    "Gruppe {number} von {groups_count}, {group_count} Dateien":
        "Group {number} of {groups_count}, {group_count} files",
    "Angaben werden gelesen …": "Reading details …",
    "Mindestens eine Datei muss bleiben.": "At least one file must be kept.",
    " Bewertung, Farbe, Schlagwörter und Sammlungen gehen auf „{name}“ über.":
        " Rating, color, keywords and collections are transferred to “{name}”.",
    ", kürzer": ", shorter",
    "{n} Dateien in den Papierkorb": ("Move 1 File to Trash", "Move {n} Files to Trash"),
    "Die Dateien sind gleichwertig.": "The files are equivalent.",
    "Angaben nicht lesbar: {error}": "Details not readable: {error}",
    "Keine fast gleichen Bilder mehr offen.": "No more similar images to review.",
    "Nicht lesbar: {error}": "Not readable: {error}",
    "Vorschlag: ": "Suggestion: ",
    "Sammlung {name}": "Collection {name}",
    "nicht eindeutig": "not clear",
    " Bitte prüfen: ": " Please check: ",
    # viewer.py
    "RAW aus den Rohdaten entwickeln": "Develop RAW from sensor data",
    "Vorheriges Bild (←)": "Previous image (←)",
    "Nächstes Bild (→)": "Next image (→)",
    "Vorherige Seite (Bild ↑)": "Previous page (Page Up)",
    "Nächste Seite (Bild ↓)": "Next page (Page Down)",
    "Gesichter zeigen (G)": "Show faces (G)",
    "Scharfe Kanten zeigen": "Show Sharp Edges",
    "Scharfe Kanten zeigen (K)": "Show sharp edges (K)",
    "Kaum scharfe Kanten gefunden": "Hardly any sharp edges found",
    "Vollbild (F)": "Full screen (F)",
    "Abspielen oder anhalten (Leertaste)": "Play or pause (Space)",
    "Ton einschalten (M)": "Unmute (M)",
    "Ton ausschalten (M)": "Mute (M)",
    "{number} von {n}": "{number} of {n}",
    "Seite {number} von {pages}": "Page {number} of {pages}",
    "Aus den Rohdaten entwickeln statt das Bild der Kamera zeigen (R)":
        "Develop from the raw data instead of showing the camera's image (R)",
    "Verkleinern (−)": "Zoom out (−)",
    "Vergrößern (+)": "Zoom in (+)",
    "Einpassen oder 100 % (Z)": "Fit or 100% (Z)",
    "Dieses Video hat keinen Ton": "This video has no sound",
    "Lautstärke: {percent} %": "Volume: {percent}%",
    "RAW wird entwickelt …": "Developing RAW …",
    "Video kann nicht abgespielt werden:\n{error}": "The video cannot be played:\n{error}",
    "Datei kann nicht angezeigt werden:\n{error}": "The file cannot be displayed:\n{error}",
    "{name}: nicht lesbar ({error})": "{name}: not readable ({error})",
    # welcome.py
    "Wähle den Ordner mit deinen Fotos und Videos. Alle Unterordner gehören dazu, weitere Ordner kannst du später "
    "ergänzen. Danach findest du deine Aufnahmen hier nach Datum, Ort und Schlagwort.":
        "Choose the folder with your photos and videos. All subfolders are included, and you can add more folders "
        "later. You will then find your shots here by date, place and keyword.",
    "Nur Ordner ansehen": "Just Browse Folders",
    "Ohne Bibliothek durch die Ordner blättern": "Browse folders without a library",
    "Welcher Ordner soll in die Bibliothek?": "Which folder should go into the library?",
    "Deine Dateien bleiben, wo sie sind. {app} kopiert und verändert dabei nichts.":
        "Your files stay where they are. {app} does not copy or change anything.",
    # widgets.py
    "Schlagwort „{text}“ entfernen": "Remove keyword “{text}”",
    "Vorschlag „{text}“ übernehmen": "Accept suggestion “{text}”",
    "Vorschlag „{text}“ verwerfen": "Dismiss suggestion “{text}”",
    # volumes.py
    "Dieser Computer": "This Computer",
    " auf {server}": " on {server}",
    "{name} ist nicht verbunden": "{name} is not connected",
    "Internes Laufwerk": "Internal drive",
    "Externes Laufwerk": "External drive",
    "Netzlaufwerk": "Network drive",
    # ui/export_dialog.py
    "Vorschau": "Preview",
    "Vorschau wird geladen …": "Loading preview …",
    "Keine Vorschau möglich": "No preview available",
    "Sammlungen exportieren": "Export Collections",
    "Original unverändert": "Original, unchanged",
    "Originalgröße": "Original size",
    "Lange Kante": "Long edge",
    "Breite × Höhe": "Width × height",
    "Prozent": "Percent",
    "Megapixel": "Megapixels",
    "Kleinere Bilder werden nie vergrößert": "Smaller images are never enlarged",
    "Höchstens so breit": "At most this wide",
    "Höchstens so hoch": "At most this high",
    "Höchstens": "At most",
    "Schärfen": "Sharpen",
    "Nicht nachschärfen": "Don't sharpen",
    "Schwach nachschärfen": "Sharpen lightly",
    "Normal nachschärfen": "Sharpen normally",
    "Stark nachschärfen": "Sharpen strongly",
    "Verkleinern macht Kanten weich. Leichtes Nachschärfen danach gleicht das für Bildschirme aus.":
        "Downsizing softens edges. Light sharpening afterwards makes up for it on screens.",
    "{app} senkt dafür die Qualität. Reicht das nicht, wird das Bild kleiner.":
        "{app} lowers the quality to get there. If that is not enough, the image gets smaller.",
    "Anzeigen …": "Show …",
    "Ohne Zuschnitt": "No crop",
    "Frei": "Free",
    "Wie das Original": "Same as original",
    "Zuschnitt": "Crop",
    "Hoch/Quer": "Swap",
    "Zwischen Hochformat und Querformat wechseln": "Switch between portrait and landscape",
    "Jede Sammlung bekommt einen eigenen Unterordner.": "Each collection gets its own subfolder.",
    "Etwa {size}": "About {size}",
    ", {width} × {height} Pixel": ", {width} × {height} pixels",
    "{n} Dateien sind nicht zu finden und fehlen im Export, zum Beispiel weil eine Festplatte nicht verbunden ist.":
        ("1 file cannot be found and will be missing from the export, for example because a drive is not connected.",
         "{n} files cannot be found and will be missing from the export, for example because a drive is not "
         "connected."),
    "Kopien enthalten alle Angaben der Originale, auch den Aufnahmeort.":
        "Copies contain all information from the originals, including the location.",
    "{n} Videos werden unverändert kopiert, mit allen Angaben und dem Aufnahmeort.":
        ("1 video is copied unchanged, with all information and its location.",
         "{n} videos are copied unchanged, with all information and their location."),
    "Nicht gefundene Dateien": "Files Not Found",
    "und {n} weitere": "and {n} more",
    "PDF-Dateien enthalten keine EXIF-Angaben": "PDF files do not contain EXIF data",
    "Sammlungen exportieren …": "Export Collections …",
# Drucken
    "Drucken": "Print", "Drucken …": "Print…", "Sammlung drucken …": "Print collection…", "Die Sammlung ist leer.": "The collection is empty.",
    "Kein Drucker eingerichtet": "No printer set up", "Drucker": "Printer", "Papier": "Paper",
    "Ausrichtung": "Orientation", "Hochformat": "Portrait", "Querformat": "Landscape", "Rand": "Margin",
    "Randlos": "Borderless", "Der Drucker bietet dieses Papier nicht randlos an":
        "The printer does not offer this paper without borders",
    "Aufteilung": "Layout", "Ein Foto je Seite": "One photo per page", "Mehrere je Seite": "Several per page",
    "Feste Größe": "Fixed size", "Kontaktabzug mit Dateinamen": "Contact sheet with file names",
    "Nebeneinander": "Side by side", "Untereinander": "One below the other", "Eigene Größe": "Custom size",
    "Fotobreite": "Photo width", "Fotohöhe": "Photo height", "Raster": "Grid", "Fotogröße": "Photo size",
    "Abstand": "Spacing", "Ganzes Foto zeigen": "Show the whole photo", "Fläche füllen": "Fill the area",
    "Beim Füllen fällt weg, was übersteht. Den Ausschnitt verschiebst du in der Vorschau.":
        "Filling cuts off whatever sticks out. Move the photo in the preview to choose what stays.",
    "Fotos drehen, wenn sie so größer werden": "Rotate photos if that makes them larger",
    "Alle Seiten von PDF und TIFF": "All pages of PDF and TIFF files",
    "Vorherige Seite": "Previous page", "Nächste Seite": "Next page", "Seite {page} von {pages}": "Page {page} of {pages}",
    "Als PDF speichern …": "Save as PDF…", "Als PDF speichern": "Save as PDF",
    "Fotos werden geladen …": "Loading photos…",
    "Keine der Dateien lässt sich drucken.": "None of the files can be printed.",
    "Das passt nicht auf dieses Papier. Wähle eine kleinere Größe, weniger Fotos je Seite oder einen schmaleren Rand.":
        "This does not fit on the paper. Choose a smaller size, fewer photos per page or a narrower margin.",
    "Das passt nicht auf das im Druckfenster gewählte Papier.":
        "This does not fit on the paper chosen in the print window.",
    "{dpi} Punkte je Zoll": "{dpi} dots per inch",
    "{n} Fotos haben für diese Größe zu wenig Auflösung und werden unscharf (unter {dpi} Punkte je Zoll).":
        ("1 photo has too little resolution for this size and will look blurry (below {dpi} dots per inch).",
         "{n} photos have too little resolution for this size and will look blurry (below {dpi} dots per inch)."),
    "{n} Dateien fehlen oder lassen sich nicht lesen: {names}":
        ("1 file is missing or cannot be read: {names}", "{n} files are missing or cannot be read: {names}"),
    "Von Videos wird ein Standbild gedruckt.": "Videos are printed as a still image.",
    "Der Drucker braucht auf diesem Papier einen breiteren Rand als eingestellt.":
        "On this paper the printer needs a wider margin than the one you set.",
    "Papiersorte, Qualität und Farbprofil wählst du im nächsten Fenster beim Drucker.":
        "Paper type, quality and color profile are chosen in the printer's window, which opens next.",
    "{n} Fotos konnten nicht geladen werden, ihre Felder bleiben leer.":
        ("1 photo could not be loaded, its space stays empty.", "{n} photos could not be loaded, their spaces stay empty."),
    "„{name}“ gespeichert": "“{name}” saved",
    "{n} Seiten an den Drucker geschickt": ("1 page sent to the printer", "{n} pages sent to the printer"),
    "Der Druck ließ sich nicht starten.": "Printing could not be started.",
    "Sammlung exportieren …": "Export Collection …",
    "Es gibt noch keine Sammlung.": "There are no collections yet.",
    # Sicheres Verschieben und Rücknahme (remediation.moves)
    "Sicheres Verschieben gibt es auf diesem System nicht.":
        "Safe moving is not available on this system.",
    "{path} hat sich verändert":
        "{path} has changed",
    "Die Kopie von {path} weicht vom Original ab":
        "The copy of {path} differs from the original",
    "{path} hat sich beim Kopieren verändert":
        "{path} changed while it was being copied",
    "{path} ist kein Ordner":
        "{path} is not a folder",
    "{path} fehlt oder ist keine gewöhnliche Datei":
        "{path} is missing or is not a regular file",
    "{path} lässt sich am alten Ort nicht löschen":
        "{path} cannot be removed from its previous location",
    "{path} hat sich seit dem Start verändert":
        "{path} has changed since the start",
    "Ordner ist nicht leer":
        "Folder is not empty",
    "Datei fehlt":
        "File is missing",
    "Datei wurde seitdem verändert":
        "File has changed since then",
    "Der alte Platz ist belegt":
        "The previous location is taken",
    "Der alte Ordner fehlt":
        "The previous folder is missing",
    "Verschieben zurücknehmen":
        "Undo Move",
    "Es gibt nichts zurückzunehmen.":
        "There is nothing to undo.",
    "Verschoben: {when}. Leere Ordner, die dabei entstanden sind, werden entfernt.":
        "Moved: {when}. Empty folders created by the move are removed.",
    "Zurücknehmen":
        "Undo",
    "Letztes Verschieben zurücknehmen …":
        "Undo Last Move …",
    "Beim letzten Verschieben wurde die App unterbrochen. Bei {n} Dateien ist nicht eindeutig, wo sie jetzt liegen. Sieh bitte am alten und am neuen Ort nach:":
        ("The app was interrupted while moving files. For 1 file it is unclear where it is now. Please check the old and the new location:",
         "The app was interrupted while moving files. For {n} files it is unclear where they are now. Please check the old and the new location:"),
    "{n} Dateien an ihren alten Ort zurückbringen?":
        ("Return 1 file to its previous location?",
         "Return {n} files to their previous location?"),
    "{n} Dateien bleiben, wo sie sind:":
        ("1 file stays where it is:",
         "{n} files stay where they are:"),
    "{n} Dateien zurückgebracht":
        ("1 file returned",
         "{n} files returned"),
    "{n} Dateien wurden nicht zurückgebracht:":
        ("1 file was not returned:",
         "{n} files were not returned:"),
    # Phase 3: Archiv prüfen
    'Unbekanntes Archiv':
        'Unknown archive',
    'Unbekannter Prüflauf: {run}':
        'Unknown check run: {run}',
    'Als Baseline taugt nur ein vollständiger Lauf mit Prüfsummen.':
        'Only a complete run with checksums can become the baseline.',
    'Einhängepunkt':
        'Mount point',
    'Laufwerk {mount}':
        'Drive {mount}',
    'Identität':
        'Identity',
    'Dateisystem':
        'File system',
    'Schreibrecht':
        'Write access',
    'Abgrenzung':
        'Separation',
    'Laufwerk nicht erkannt':
        'Drive not recognized',
    'Pfad':
        'Path',
    'Pfad ohne Verknüpfungen: {path}':
        'Path without links: {path}',
    'Laufwerk und Ordner wie registriert':
        'Drive and folder as registered',
    'Anderes Laufwerk als registriert':
        'Different drive than registered',
    '{filesystem} wird nicht unterstützt, nur APFS, HFS+, ext4, Btrfs oder XFS':
        '{filesystem} is not supported, only APFS, HFS+, ext4, Btrfs or XFS',
    'Laufwerk beschreibbar':
        'Drive is writable',
    'Laufwerk oder Ordner schreibgeschützt':
        'Drive or folder is read-only',
    'Getrennt vom Katalog und den Daten der App':
        "Separate from the catalog and the app's data",
    'Überschneidet sich mit {path}':
        'Overlaps with {path}',
    'Bitte den vollständigen Pfad zu einem Ordner angeben: {path}':
        'Please give the full path to a folder: {path}',
    'Das Laufwerk hat keine Kennung (UUID).':
        'The drive has no identifier (UUID).',
    'Archiv nicht gefunden. Ist die Festplatte angeschlossen? {path}':
        'Archive not found. Is the drive connected? {path}',
    'unbekannt':
        'unknown',
    'Datei hat sich seit dem Einlesen verändert':
        'File changed since it was scanned',
    'Datei hat sich beim Lesen verändert':
        'File changed while it was read',
    'Weicht vom Muster ab':
        'Does not match the pattern',
    'Ungültiges Datum':
        'Invalid date',
    'Ungültige Uhrzeit':
        'Invalid time',
    'Datumsteile passen nicht zusammen':
        "Date parts don't match",
    'Liegt nicht tief genug für das Muster':
        'Not deep enough for the pattern',
    'Keine Foto- oder Videodatei':
        'Not a photo or video file',
    '… und {count} weitere':
        '… and {count} more',
    'Prüfbericht {app}':
        '{app} Check Report',
    'ja':
        'yes',
    'nein':
        'no',
    'Prüflauf':
        'Check Run',
    'Empfehlungen':
        'Recommendations',
    'Befunde':
        'Findings',
    'Erledigte Befunde':
        'Closed Findings',
    'Unlesbar':
        'Unreadable',
    'Leere Ordner':
        'Empty Folders',
    'Dateien mit verändertem Inhalt bei gleicher Größe und Zeit aus einer Sicherung wiederherstellen: Das deutet auf einen Fehler des Laufwerks.':
        'Restore files whose content changed at the same size and time from a backup: this points to a drive fault.',
    'Fehlende Dateien mit Verschiebungen und Sicherungen abgleichen.':
        'Compare missing files with moves and backups.',
    'Geänderte Dateien anhand einer vertrauenswürdigen Kopie prüfen.':
        'Check changed files against a trusted copy.',
    'Der Lauf ist unvollständig: unlesbare Ordner und Dateien prüfen, dann erneut prüfen.':
        'The run is incomplete: check unreadable folders and files, then run the check again.',
    'Abweichende Dateien mit „Ins Archiv einsortieren“ an ihren Platz bringen, vorher die Vorschau ansehen.':
        'Move misplaced files to their place with “Sort into Archive”, after looking at the preview.',
    'Diesen Lauf als Baseline bestätigen, wenn der Bestand so stimmt.':
        'Confirm this run as the baseline if the archive is right as it is.',
    'Merkmal':
        'Item',
    'Wert':
        'Value',
    'Vergleich':
        'Comparison',
    'Inhalt ohne Spur verändert':
        'Content changed without a trace',
    'Fehlende Dateien':
        'Missing Files',
    'Geänderte Dateien':
        'Changed Files',
    'Verschobene Dateien':
        'Moved Files',
    'Neue Dateien':
        'New Files',
    'Empfehlung':
        'Recommendation',
    'Datei':
        'File',
    'Grund':
        'Reason',
    'Stand':
        'Status',
    'Fehler':
        'Error',
    'Für dieses Archiv gibt es noch keinen Prüflauf.':
        'There is no check run for this archive yet.',
    'Aktuell':
        'Current',
    'Neu':
        'New',
    'Weiterhin offen':
        'Still open',
    'Behoben':
        'Resolved',
    'Verschoben':
        'Moved',
    'DIP-Standard':
        'DIP standard',
    'Revisor':
        'Revisor',
    'Archiv':
        'Archive',
    'Profil':
        'Profile',
    'Regeln':
        'Rules',
    'Lauf':
        'Run',
    'Beginn':
        'Start',
    'Ende':
        'End',
    'Vollständig':
        'Complete',
    'Mit Prüfsummen':
        'With checksums',
    'Dateien':
        'Files',
    'Geprüft':
        'Checked',
    'Ohne Befund':
        'Without findings',
    'Betroffene Dateien':
        'Affected files',
    'Verknüpfungen (nicht gelesen)':
        'Links (not followed)',
    'Vorher':
        'Before',
    'Jetzt':
        'Now',
    'Der Vergleichslauf gehört zu einem anderen Archiv.':
        'The comparison run belongs to another archive.',
    'Befunde zuvor':
        'Findings before',
    'Neue Befunde':
        'New findings',
    'Behobene Befunde':
        'Resolved findings',
    'Bestätigte Baseline':
        'Confirmed baseline',
    'Voriger Lauf':
        'Previous run',
    'andere Regeln, nicht vergleichbar':
        'different rules, not comparable',
    'Kein Katalog unter {path}. Starte die App einmal oder gib --data-dir an.':
        'No catalog at {path}. Start the app once or pass --data-dir.',
    'Registriert: {root} (Nummer {id})':
        'Registered: {root} (number {id})',
    'Baseline bestätigt: {run}':
        'Baseline confirmed: {run}',
    'Archiv nicht registriert: {problems}':
        'Archive not registered: {problems}',
    'Kein Archiv registriert.':
        'No archive registered.',
    'Mehrere Archive registriert: bitte --archive angeben.':
        'Several archives registered: please pass --archive.',
    'Prüfsummen: {done} von {total}':
        'Checksums: {done} of {total}',
    'DIP-Standard: Ordner nach dem Muster „{pattern}“':
        'DIP standard: folders following the pattern “{pattern}”',
    'Revisor: Kamera/JJJJ/MM/TT und Namen wie JJJJ-MM-TT-HHmmss':
        'Revisor: Camera/YYYY/MM/DD and names like YYYY-MM-DD-HHmmss',
    'Archiv prüfen':
        'Check Archive',
    'Ordner registrieren …':
        'Register Folder …',
    'Mit Prüfsummen prüfen':
        'Check with Checksums',
    'Liest jede Datei ganz und bildet SHA-256. Dauert bei großen Archiven lange.':
        'Reads every file in full and computes SHA-256. Takes long for large archives.',
    'Als Baseline bestätigen':
        'Confirm as Baseline',
    'Bericht sichern …':
        'Save Report …',
    'Prüfen':
        'Check',
    'Ordner als Archiv registrieren':
        'Register Folder as Archive',
    '{when}\nDateien: {files}':
        '{when}\nFiles: {files}',
    'Dateinamen prüfen':
        'Check file names',
    'Erwartet JJJJ-MM-TT-HHmmss. Zähler und Originalname dürfen dahinter stehen, zum Beispiel 2024-05-17-143000_IMG_0332.jpg.':
        'Expects YYYY-MM-DD-HHmmss. A counter and the original name may follow, for example 2024-05-17-143000_IMG_0332.jpg.',
    'Dateinamen werden geprüft':
        'File names are checked',
    'Beim Profil Revisor werden Dateinamen immer geprüft.':
        'The Revisor profile always checks file names.',
    'Dateinamen werden nicht geprüft':
        'File names are not checked',
    'Datum im Namen passt nicht zum Ordner':
        'Date in the name does not match the folder',
    'Schon im Archiv':
        'Already in the archive',
    'Doppelt':
        'Duplicate',
    'Dubletten':
        'Duplicates',
    'Falscher Ordner':
        'Wrong folder',
    'Datum passt nicht zum Ordner':
        'Date does not match the folder',
    'Abweichender Name':
        'Unexpected name',
    'Befunde nach Art':
        'Findings by type',
    'Ordner mit den meisten Befunden':
        'Folders with the most findings',
    'Gleich wie':
        'Same as',
    'Datum im Namen':
        'Date in the name',
    'Dubletten ansehen: Sie haben denselben Inhalt wie eine andere Datei. Gelöscht wird nichts von allein.':
        'Review duplicates: they have the same content as another file. Nothing is deleted automatically.',
    'HTML-Bericht (*.html)':
        'HTML report (*.html)',
    'Markdown (*.md)':
        'Markdown (*.md)',
    'Text (*.txt)':
        'Text (*.txt)',
    'Tabelle (*.csv)':
        'Table (*.csv)',
    'JSON (*.json)':
        'JSON (*.json)',
    'Bericht sichern':
        'Save Report',
    'Bericht gesichert':
        'Report saved',
    'Ordnung wird erkannt …':
        'Detecting the order …',
    'Keine eindeutige Ordnung erkannt. Wähle sie selbst.':
        'No clear order detected. Choose it yourself.',
    'Hier liegen noch keine Fotos oder Videos. Wähle die Ordnung selbst.':
        'There are no photos or videos here yet. Choose the order yourself.',
    'Ordnung erkannt: {share} % der geprüften Dateien passen.':
        'Order detected: {share}% of the checked files match.',
    'Ordnung nicht erkannt: {error}':
        'Order not detected: {error}',
    'Als Archiv hinzufügen':
        'Add as Archive',
    'Ist das dein Archiv?':
        'Is this your archive?',
    'Ein Archiv hat eine feste Ordnung. Die App prüft, ob alles richtig liegt, und sortiert Neues ein. Beim Hinzufügen bleiben deine Dateien, wo sie sind.':
        'An archive has a fixed order. The app checks that everything is in its place and sorts in new files. Adding it leaves your files where they are.',
    'Nur Bibliothek':
        'Library Only',
    '„{name}“ gehört schon zur Bibliothek.':
        '“{name}” is already in the library.',
    'Archiv „{name}“ hinzufügen':
        'Add Archive “{name}”',
    'Archiv einstellen':
        'Archive Settings',
    'Archiv einstellen …':
        'Archive Settings …',
    'Ordner im Archiv, in dem Neues auf das Einsortieren wartet':
        'Folder in the archive where new files wait to be sorted',
    'Archiv, geordnet nach „{pattern}“':
        'Archive, ordered by “{pattern}”',
    'Inbox des Archivs: wartet auf das Einsortieren':
        'Inbox of the archive: waiting to be sorted',
    'Noch nichts erfasst':
        'Nothing indexed yet',
    'Nicht in der Bibliothek, Rechtsklick zum Hinzufügen':
        'Not in the library, right-click to add it',
    'Als Archiv führen':
        'Use as Archive',
    'Als Archiv führen …':
        'Use as Archive …',
    'Nicht mehr als Archiv führen …':
        'Stop Using as Archive …',
    '„{name}“ ist jetzt ein Archiv':
        '“{name}” is now an archive',
    'DIP-Standard: eigenes Ordnermuster, Namen bleiben':
        'DIP standard: your own folder pattern, names stay',
    'Beispiel: {path}':
        'Example: {path}',
    'Einstellen …':
        'Settings …',
    'Entfernen …':
        'Remove …',
    'Nicht mehr als Archiv führen. Die Dateien bleiben, wo sie sind.':
        'Stop treating it as an archive. The files stay where they are.',
    'Gilt ab dem nächsten Prüflauf':
        'Applies from the next check',
    'Archiv entfernen':
        'Remove Archive',
    '„{name}“ nicht mehr als Archiv führen?':
        'Stop treating “{name}” as an archive?',
    'Prüfläufe, Prüfsummen, Baseline und die Einstellungen des Archivs samt „So lassen“ werden aus dem Katalog gelöscht. Workflows, die in dieses Archiv einsortieren, brauchen danach ein neues Ziel. Das lässt sich nicht zurücknehmen. Deine Fotos und Videos bleiben unverändert.':
        'Checks, checksums, the baseline and the archive settings including “Leave as Is” are deleted from the catalog. Workflows that sort into this archive will need a new target. This cannot be undone. Your photos and videos stay unchanged.',
    'Wird entfernt …':
        'Removing …',
    'Archiv entfernt':
        'Archive removed',
    'Dieses Archiv folgt dem Profil Revisor. Nutze dafür Bearbeiten → Ins Archiv einsortieren …':
        'This archive follows the Revisor profile. Use Edit → Sort into Archive … for it',
    'Der Zielordner liegt in deinem Archiv, deshalb gilt dessen Muster. Doppelte Dateien erkennt nur „Ins Archiv einsortieren“.':
        'The target folder is in your archive, so the archive’s pattern applies. Only “Sort into Archive” detects duplicates.',
    'Achtung: Dein Archiv ist nach „{pattern}“ geordnet. Mit einem anderen Muster meldet die Prüfung diese Dateien als falsch einsortiert.':
        'Caution: your archive is ordered by “{pattern}”. With another pattern, the check reports these files as misplaced.',
    'Noch kein Archiv registriert. Wähle den Ordner, in dem deine Fotos und Videos geordnet liegen, und danach seine Ordnung. Die Prüfung liest nur, sie ändert nichts im Archiv.':
        'No archive registered yet. Choose the folder where your photos and videos are kept in order, and then its order. The check only reads; it changes nothing in the archive.',
    'Profil: {profile}':
        'Profile: {profile}',
    'Bestand wird eingelesen …':
        'Scanning the archive …',
    'Wird abgebrochen …':
        'Cancelling …',
    'Nicht registriert. {problems}':
        'Not registered. {problems}',
    'Baseline':
        'Baseline',
    'Prüfsummen':
        'Checksums',
    'unvollständig':
        'incomplete',
    'Abgebrochen':
        'Cancelled',
    'Prüflauf gespeichert':
        'Check run saved',
    'Prüfbericht':
        'Check Report',
    'Archiv prüfen …':
        'Check Archive …',
    # Phase 4: Einsortieren
    'Archiv nicht bereit: {problem}':
        'Archive not ready: {problem}',
    'Ins Archiv einsortieren …':
        'Sort into Archive …',
    'Ins Archiv einsortieren':
        'Sort into Archive',
    'Inbox':
        'Inbox',
    'Ordner im Archiv …':
        'Folder in the Archive …',
    'Ordner im Archiv, unter dem das Muster beginnt':
        'Folder in the archive where the pattern starts',
    'Einsortieren aus':
        'Sort from',
    'Inbox-Ordner':
        'Inbox folder',
    'Einsortieren':
        'Sort In',
    'Ordner im Archiv wählen':
        'Choose Folder in the Archive',
    '{done} von {total} einsortiert':
        '{done} of {total} sorted in',
    'das Archiv selbst':
        'the archive itself',
    'Ziel':
        'Target',
    'Noch kein Archiv registriert. Registriere es unter Bearbeiten → Archiv prüfen …':
        'No archive registered yet. Register it under Edit → Check Archive …',
    'Profil Revisor: Kamera/JJJJ/MM/TT, Namen wie JJJJ-MM-TT-HHmmss':
        'Revisor profile: Camera/YYYY/MM/DD, names like YYYY-MM-DD-HHmmss',
    'Profil DIP-Standard: Ordner nach „{pattern}“, die Namen bleiben':
        'DIP standard profile: folders following “{pattern}”, names stay',
    'Der Ordner liegt nicht im Archiv.':
        'The folder is not in the archive.',
    'Keine Dateien gefunden.':
        'No files found.',
    'Zuordnen':
        'Assign',
    '{camera} ({count} Dateien) in Ordner':
        ('{camera} (1 file) into folder', '{camera} ({count} files) into folder'),
    '{n} Dateien einsortieren':
        ('Sort In 1 File', 'Sort In {n} Files'),
    '{count} leere Ordner entfernt':
        ('1 empty folder removed', '{count} empty folders removed'),
    'Vergleich mit dem Archiv: {done} von {total}':
        'Comparing with the archive: {done} of {total}',
    'Verschiebt {done} von {total}':
        'Moving {done} of {total}',
    'ohne Angabe':
        'not stated',
    'Einsortieren …':
        'Sort In …',
    'Archiv auswählen':
        'Choose archive',
    'Archiv fehlt':
        'Archive missing',
    'Einsortieren · {n:n} Dateien':
        ('Sort in · 1 file', 'Sort in · {n:n} files'),
    '{n:n} bleiben liegen, siehe Bearbeiten → Ins Archiv einsortieren':
        ('1 stays where it is, see Edit → Sort into Archive', '{n:n} stay where they are, see Edit → Sort into Archive'),
    'Bitte einen Ordner im Archiv ohne „.“ am Anfang angeben.':
        'Please give a folder in the archive that does not start with “.”.',
    'Bitte einen Ordner für die Inbox angeben.':
        'Please give a folder for the inbox.',
    'Das Ziel darf nicht in der Inbox liegen.':
        'The target must not be inside the inbox.',
    'Bitte einen einfachen Ordnernamen ohne „/“ und ohne Punkt am Anfang.':
        'Please use a plain folder name without “/” and not starting with a dot.',
    'Der Ordner ist wieder da':
        'The folder exists again',
    'Bitte einen Ordner im Archiv wählen, nicht das ganze Archiv.':
        'Please choose a folder in the archive, not the whole archive.',
    'Für die Inbox den Inbox-Lauf verwenden.':
        'Use the inbox run for the inbox.',
    'Der Ordner enthält die Inbox: {folder}':
        'The folder contains the inbox: {folder}',
    'Den Ordner gibt es im Archiv nicht: {folder}':
        'The folder does not exist in the archive: {folder}',
    'Wird einsortiert':
        'Will be sorted in',
    'Liegt schon richtig':
        'Already in place',
    'Ohne Aufnahmedatum':
        'No capture date',
    'Ohne Uhrzeit':
        'No capture time',
    'Kamera ohne Ordner':
        'Camera without folder',
    'Bereits im Archiv':
        'Already in the archive',
    'Doppelt in dieser Auswahl':
        'Duplicate in this selection',
    'Wartet auf eine Datei derselben Aufnahme':
        'Waiting for a file of the same capture',
    'Nicht lesbar':
        'Not readable',
    'Kein Foto oder Video':
        'Not a photo or video',
    # „So lassen“
    'Soll so bleiben': 'To be left as is',
    'So lassen': 'Leave as Is',
    'So gelassen': 'Left as is',
    'So gelassene Dateien': 'Files left as is',
    'Wieder prüfen': 'Check Again',
    'Befunde …': 'Findings …',
    'Befunde nach Ordner ansehen und auswählen, was so bleiben soll':
        'View findings by folder and choose what should be left as is',
    'Ordner und Dateien': 'Folders and files',
    'Datei oder Ordner': 'File or folder',
    'Dateien, die sonst Befunde wären': 'Files that would otherwise be findings',
    '{kind}: {n:n}': '{kind}: {n:n}',
    'Dateien ohne Befund dadurch: {n:n}': 'Findings spared: {n:n} files',
    'Hier zählen Ordner, Datum und Name nicht als Befund, und die App sortiert nichts daraus um. „Wieder prüfen“ hebt das auf.':
        'Here, folder, date and name do not count as findings, and the app does not sort anything out of them. '
        '“Check Again” undoes this.',
    'Dubletten sind nur zum Ansehen: „So lassen“ gilt für Ordner, Datum und Name. Neben jeder Datei steht die, mit der sie übereinstimmt.':
        'Duplicates are shown for viewing only: “Leave as Is” applies to folder, date and name. Next to each file is the '
        'one it matches.',
    '„So lassen“ gilt für einen Ordner samt allem darin, auch für Neues, oder für einzelne Dateien. Die Dateien selbst bleiben unverändert.':
        '“Leave as Is” applies to a folder with everything in it, including new files, or to single files. The files '
        'themselves stay unchanged.',
    'Bleiben wegen „So lassen“, wo sie sind: {n}.': 'Staying where they are because of “Leave as Is”: {n}.',
    'Wähle eine Datei oder einen Ordner im Archiv, nicht das ganze Archiv.':
        'Choose a file or folder in the archive, not the whole archive.',
    'Die Inbox lässt sich nicht so lassen: Dort wartet Neues auf das Einsortieren.':
        'The inbox cannot be left as is: new files wait there to be sorted.',
    'Nicht unter „So lassen“: {path}': 'Not left as is: {path}',
    'Wird wieder geprüft: {path}': 'Will be checked again: {path}',
    'Im Archiv nicht gefunden: {path}': 'Not found in the archive: {path}',
    'Bleibt so: {path}': 'Left as is: {path}',
    # Phase 5: Zeit und Ort
    'Die Datei hat kein Aufnahmedatum, das sich ersetzen ließe':
        'The file has no capture date that could be replaced',
    'Keine TIFF-Datei':
        'Not a TIFF file',
    'Zeit und Ort prüfen …':
        'Check Time and Place …',
    'Kamera ohne Angabe, gelesen als {offset}':
        'Camera without offset, read as {offset}',
    'Kamera {offset}':
        'Camera {offset}',
    '{n} Fotos und Videos mit Aufnahmedatum geprüft.':
        ('Checked 1 photo or video with a capture date.', 'Checked {n} photos and videos with a capture date.'),
    'Uhr versetzt':
        'Clock shifted',
    'Falsche Zeitzone':
        'Wrong time zone',
    'Uhr weicht von GPS ab':
        'Clock differs from GPS',
    'Nachts aufgenommen':
        'Taken at night',
    '{camera}, in {country} gilt {expected}':
        '{camera}, {country} uses {expected}',
    'Passt um {hours} Std. versetzt zu {devices}':
        'Matches {devices} when shifted by {hours} h',
    '{hours} Std. gegen die GPS-Zeit':
        '{hours} h against the GPS time',
    'Ortszeit im Nachtfenster':
        'Local time within the night window',
    'Kein Ort, auch nicht von einem anderen Gerät':
        'No place, not even from another device',
    'Ort von {device}':
        'Place from {device}',
    'Zeit und Ort prüfen':
        'Check Time and Place',
    'So lange Pause, und die nächste Aufnahme beginnt eine neue Zeitgruppe.':
        'After a pause this long, the next capture starts a new time group.',
    'Heimatzeitzone':
        'Home time zone',
    'Nachtfenster':
        'Night window',
    'Neue Zeitgruppe nach':
        'New time group after',
    'Auch in die Dateien schreiben (JPEG und TIFF)':
        'Also write into the files (JPEG and TIFF)',
    'Ersetzt das Aufnahmedatum in der Datei. Andere Dateien werden nur im Katalog korrigiert.':
        'Replaces the capture date in the file. Other files are corrected in the catalog only.',
    'Korrekturen zurücknehmen':
        'Undo Corrections',
    'Ort übernehmen':
        'Take Over Place',
    'Dateien ohne eigenen Ort bekommen den Ort des anderen Geräts zur selben Zeit.':
        'Files without a place of their own get the place of the other device at the same time.',
    'Zeit korrigieren':
        'Correct Time',
    '{n} Orte übernommen':
        ('1 place taken over', '{n} places taken over'),
    'Ort von der Datei derselben Aufnahme':
        'Place from the file of the same capture',
    ' Uhr':
        '',
    ' Min.':
        ' min',
    'bis':
        'to',
    'Erklärung':
        'Explanation',
    'Bitte eine Zeitzone wie Europe/Berlin wählen.':
        'Please choose a time zone like Europe/Berlin.',
    'Ohne Ortsdaten lässt sich die Zeitzone am Ort nicht prüfen. Du lädst sie im Menü Datei unter „KI-Modelle und Ortsdaten …“.':
        'Without place data the time zone at the place cannot be checked. Load it in the File menu under “AI Models and Place Data …”.',
    'Keine Auffälligkeiten.':
        'Nothing unusual.',
    '{n} Zeiten korrigieren':
        ('Correct 1 Time', 'Correct {n} Times'),
    'Beispiel {name}: {before} → {after}':
        'Example {name}: {before} → {after}',
    'Wähle eine Zeile mit falscher Zeitzone, um die Zeit zu korrigieren.':
        'Choose a row with a wrong time zone to correct the time.',
    '{n} Zeiten korrigiert':
        ('1 time corrected', '{n} times corrected'),
    '{n} Korrekturen zurückgenommen':
        ('1 correction undone', '{n} corrections undone'),
    '{n} Dateien geändert':
        ('1 file changed', '{n} files changed'),
    '{count} von {total}':
        '{count} of {total}',
    'In {n} Dateien das Aufnahmedatum ersetzen? „Korrekturen zurücknehmen“ schreibt es wieder zurück.':
        ('Replace the capture date in 1 file? “Undo Corrections” writes it back.', 'Replace the capture date in {n} files? “Undo Corrections” writes it back.'),
    'Unbekannte Kamera':
        'Unknown camera',
    'Die Uhrzeit ist bei der Zeitumstellung doppeldeutig.':
        'The time is ambiguous at the daylight saving change.',
    'Die Uhrzeit gibt es in dieser Zeitzone nicht.':
        'The time does not exist in this time zone.',
    # Phase 6: Speicherkarten
    'Speicherkarte einlesen …':
        'Import Memory Card …',
    '„{name}“ einlesen …':
        'Import “{name}” …',
    'Speicherkarte einlesen':
        'Import Memory Card',
    'Ordner wählen …':
        'Choose Folder …',
    'Umbenennen nach':
        'Rename to',
    'Zusätzlich sichern auf':
        'Also back up to',
    'Ordnermuster':
        'Folder pattern',
    'Auf der Karte wird nichts gelöscht. Jede Kopie wird per Prüfsumme mit dem Original verglichen, schon Eingelesenes nicht noch einmal kopiert.':
        'Nothing on the card is deleted. Every copy is compared with the original by checksum, and files already imported are not copied again.',
    'Einlesen':
        'Import',
    '{done} von {total} eingelesen':
        '{done} of {total} imported',
    'Ordner wählen':
        'Choose Folder',
    'Karte oder Ordner wählen':
        'Choose Card or Folder',
    'Bitte eine Karte oder einen Ordner wählen.':
        'Please choose a card or a folder.',
    'Bitte einen Zielordner wählen.':
        'Please choose a target folder.',
    'Bitte einen Ordner für die Sicherung wählen.':
        'Please choose a folder for the backup.',
    'Keine Fotos oder Videos gefunden.':
        'No photos or videos found.',
    'Kopiert {done} von {total}':
        'Copying {done} of {total}',
    '{n} Dateien einlesen':
        ('Import 1 File', 'Import {n} Files'),
    '{n} Dateien fehlen noch. Prüfe die Karte und klicke noch einmal auf „Einlesen“, um fortzusetzen.':
        ('1 file is still missing. Check the card and click “Import” again to continue.', '{n} files are still missing. Check the card and click “Import” again to continue.'),
    'Karte wird gelesen …':
        'Reading card …',
    'Wird eingelesen':
        'Will be imported',
    'Schon eingelesen':
        'Already imported',
    'Liegt schon am Ziel':
        'Already at the target',
    'Sicherung':
        'Backup',
    'Ziel und Sicherung müssen verschieden sein.':
        'Target and backup must be different.',
    'Den Ordner gibt es nicht: {folder}':
        'The folder does not exist: {folder}',
    '{name} darf nicht auf der Karte liegen.':
        '{name} must not be on the card.',
    'Sicherung oder Begleitdateien fehlen noch':
        'Backup or companion files still missing',
    'Die Kopie ist gerade nicht erreichbar: {path}':
        'The copy cannot be reached right now: {path}',
    'Datum aus der Dateizeit':
        'Date from the file time',
    'Auf {folder} ist nicht genug Platz.':
        'There is not enough space on {folder}.',
    'Am Ziel liegt schon eine andere Datei: {path}':
        'A different file is already at the target: {path}',
    'Die Sicherung von {path} weicht ab':
        'The backup of {path} differs',
    # Phase 7: Daten übernehmen
    'Der Katalog von {name} lässt sich nicht lesen: {error}':
        'The catalog of {name} cannot be read: {error}',
    'Daten übernehmen':
        'Import Data',
    'Daten übernehmen …':
        'Import Data …',
    'Beende DIP Revisor und Revisor vorher. Ihre Daten bleiben unverändert liegen. Übernimm zuerst den Katalog und dann die Daten von Revisor: Der Katalog ersetzt alles.':
        'Quit DIP Revisor and Revisor first. Their data stays unchanged. Import the catalog first and then the Revisor data: the catalog replaces everything.',
    'Katalog wird gelesen …':
        'Reading catalog …',
    'Katalog übernehmen …':
        'Import Catalog …',
    'Revisor-Daten werden gelesen …':
        'Reading Revisor data …',
    'Revisor-Daten übernehmen':
        'Import Revisor Data',
    'Kein Katalog von DIP Revisor gefunden.':
        'No DIP Revisor catalog found.',
    '{path}\nDateien: {files}, Personen: {persons}, Alben: {albums}. Ersetzt den Katalog dieser App; der bisherige wird vorher gesichert.':
        '{path}\nFiles: {files}, people: {persons}, albums: {albums}. Replaces the catalog of this app; the current one is backed up first.',
    'Keine Daten von Revisor gefunden.':
        'No Revisor data found.',
    'Zeit und Ort: Heimatzone {zone}, Nacht {start} bis {end} Uhr, Abstand {gap} Minuten':
        'Time and place: home zone {zone}, night {start} to {end} o’clock, gap {gap} minutes',
    '{n} Kameras mit ihrem Ordner':
        ('1 camera with its folder', '{n} cameras with their folder'),
    'Ohne Modell, nicht übernommen: {makes}':
        'Without model, not imported: {makes}',
    'Archiv: {path}':
        'Archive: {path}',
    '{n} Orte von Hand':
        ('1 place set by hand', '{n} places set by hand'),
    '{n} Orte gehören zu Dateien, die nicht mehr dort liegen':
        ('1 place belongs to a file that is no longer there', '{n} places belong to files that are no longer there'),
    'Übernommen: {n} Kameras':
        ('Imported: 1 camera', 'Imported: {n} cameras'),
    '{n} Orte':
        ('1 place', '{n} places'),
    'das Archiv':
        'the archive',
    '{n} Orte gehören zu Dateien außerhalb der Bibliothek. Nimm den Archivordner in die Bibliothek auf und übernimm noch einmal.':
        ('1 place belongs to a file outside the library. Add the archive folder to the library and import again.', '{n} places belong to files outside the library. Add the archive folder to the library and import again.'),
    'Katalog von DIP Revisor übernehmen':
        'Import DIP Revisor Catalog',
}

# Schlagwörter heißen englisch wie ihr Schlüssel in `keywords.py`, außer diesen
KEYWORDS = {
    "firework": "Fireworks", "costume": "Costume", "protest": "Demonstration", "eagle": "Bird of prey", "rat": "Mouse",
    "hippo": "Hippopotamus", "seashell": "Shell", "wildflower": "Wildflowers", "leaf": "Leaves",
    "ice": "Ice and frost", "grassland": "Meadow", "swamp": "Bog", "dusk": "Twilight", "constellation": "Stars",
    "lightning": "Thunderstorm", "plaza": "Square", "castle": "Castle or palace", "graveyard": "Cemetery",
    "railway station": "Train station", "repair": "Renovation", "stair": "Stairs", "door": "Door or gate",
    "childs room": "Children's room", "cafe": "Café", "store": "Shop", "icecream": "Ice cream",
    "vegetable": "Vegetables", "potato": "Potatoes", "champagne": "Sparkling wine", "recreational vehicle": "Motorhome",
    "police car": "Police", "trolley": "Tram", "train track": "Railway tracks", "plane": "Airplane",
    "cruise ship": "Ship", "canoe": "Canoe or kayak", "marathon": "Running", "swim": "Swimming", "diver": "Diving",
    "surf": "Surfing", "ski": "Skiing", "snowboard": "Snowboarding", "sleigh": "Sled", "climb": "Climbing",
    "hike": "Hiking", "gym": "Fitness", "equestrian": "Horse riding", "boxing": "Martial arts", "board game": "Game",
    "street art": "Graffiti", "smartphone": "Phone", "jewellery": "Jewelry", "hat": "Hat or cap", "shoe": "Shoes",
    "document": "Text or document", "monochrome": "Black and white", "group": "People",
    "partly cloudy": "Sky with clouds", "cloudy": "Cloudy sky", "flower": "Flower", "football": "Football",
}
