# DIP Workbench: Testplan

Was die App können muss und wie das geprüft wird. Die Bedienung steht im [Benutzerhandbuch](benutzerhandbuch.md), der Aufbau der Tests im [Entwicklerhandbuch](entwicklerhandbuch.md#tests).

- **Muss:** Geht das nicht, wird die Version nicht installiert.
- **Soll:** Ein Fehler kommt in die [TODO.md](../TODO.md), die Version darf trotzdem erscheinen.
- **Automatisch:** Name des Tests in `tests/`. Alle laufen mit `uv run pytest -q`.
- **Von Hand:** Nummer aus der [Liste unten](#von-hand-prüfen).

Automatische Tests arbeiten mit erzeugten Bildern und Gesichtsdaten. Echte KI-Modelle, echte Kameradateien und das Verhalten auf dem Bildschirm prüfen sie nicht.

## Anforderungen

### Daten schützen

| Die App … | Stufe | Automatisch | Von Hand |
|---|---|---|---|
| ändert den Inhalt von Fotos nur beim Schreiben eines fehlenden Datums | Muss | `test_write_jpeg_keeps_everything_else`, `test_write_video`, `test_write_jpeg_without_exif_and_failure` | |
| sichert den Katalog, auch während geschrieben wird | Muss | `test_backup_round_trip`, `test_backup_while_writing`, `test_failed_backup_keeps_previous`, `test_back_up_and_restore_catalog` | |
| spielt ihn zurück, auch mit neuen Ordnern, ohne neue Analyse | Muss | `test_restore_moves_folders_without_new_analysis`, `test_other_folders_follow`, `test_home_folder_is_guessed`, `test_two_folders_in_one_place`, `test_older_backup_is_extended` | |
| verliert beim Zurückspielen nichts | Muss | `test_restore_keeps_missing_files`, `test_restore_saves_current_catalog_first`, `test_unusable_backups`, `test_unusable_backup_changes_nothing` | |
| führt vorhandene Kataloge ohne Verlust weiter | Muss | `test_old_catalog_is_extended` | H1 |
| behält Angaben, wenn Dateien umbenannt oder verschoben werden | Muss | `test_rename_swap_keeps_catalog`, `test_catalog_follows_external_move`, `test_moved_files_keep_their_notes` | |
| löscht nur in den Papierkorb | Muss | `test_rename_and_trash_flow` | H2 |
| benennt im Raster und in der Zeitleiste einzelne Fotos, RAW-Dateien und Videos direkt unter der Vorschau um. F2, Enter oder erneuter Klick auf den Namen, Esc bricht ab. Endung, Katalog und Begleitdateien bleiben erhalten. Bei mehreren Dateien öffnet sich der Stapeldialog | Muss | `test_inline_rename`, `test_inline_timeline`, `test_rename_one` | |
| nimmt Sprachnotizen (WAV, M4A) und XMP-Dateien mit gleichem Namen beim Umbenennen, Verschieben, Kopieren und Löschen mit; eine geteilte Notiz von RAW und JPG geht erst mit, wenn keine Datei der Aufnahme zurückbleibt; überschreibt nie | Muss | `test_sidecars.py`, `test_trash_takes_voice_note` | |
| vergisst gelöschte Dateien erst nach der Schonfrist | Muss | `test_hidden_then_purged`, `test_clean_up_missing` | |
| lässt Einträge auf getrennten Laufwerken unangetastet | Muss | `test_disconnected_drive`, `test_unreachable_folders_stay_untouched`, `test_present_files_are_never_forgotten` | H4 |
| lädt nur nach Zustimmung etwas aus dem Netz | Muss | | H12 |

### Ansehen und sortieren

| Die App … | Stufe | Automatisch | Von Hand |
|---|---|---|---|
| zieht den Katalog beim ersten Start mit Sicherungen und Miniaturen nach `~/Pictures/DIP Workbench` um und lässt eine Kopie von vorher liegen; mit `--data-dir` bleibt alles im Datenordner | Muss | `test_adopt_moves_catalog_backups_and_thumbnails`, `test_start_chooses_folder` | |
| verschiebt Katalog, Sicherungen und Miniaturen über Datei → Katalog verschieben, auch während die App läuft, und lehnt Ordner mit einem Katalog ab | Muss | `test_move_running_catalog`, `test_move_from_menu`, `test_target_for` | |
| übernimmt beim Zurückspielen den Ort des Katalogordners nicht, er gehört zum Mac | Muss | `test_restore_keeps_catalog_folder` | |
| fragt beim Start nach, wenn der Katalogordner fehlt: nochmal versuchen, anderen Ordner wählen oder beenden | Muss | `test_unreachable_folder` | |
| lädt sichtbare Miniaturen zuerst, verwirft überholte Aufträge und lädt in Scrollrichtung voraus | Muss | `test_visible_first_and_stale_requests_dropped`, `test_prefetch_leaves_room_for_visible` | |
| legt Miniaturen beim Abgleich an, auch für schon erfasste Dateien, dekodiert eingebettete RAW-Vorschauen verkleinert und passt den Zwischenspeicher an die Bibliothek an | Muss | `test_prepare_during_index`, `test_embedded_preview_decoded_small`, `test_disk_limit_grows_with_library` | |
| zeigt beim Blättern große Fotos schon beim ersten Zeichnen gefiltert | Muss | `test_viewer_filters_before_first_paint` | |
| passt große Fotos ohne starke Treppen- und Flimmermuster ein und zeigt sie bei 100 % in voller Auflösung | Muss | `test_viewer_suppresses_aliasing_when_fitted` | |
| erhält dünne Linien auch bei manueller Verkleinerung und beim Verschieben des Ausschnitts | Muss | `test_viewer_resamples_visible_area_at_manual_zoom` | |
| zeigt alle unterstützten Formate | Muss | `test_formats_load`, `test_sixteen_bit_and_transparency`, `test_multipage`, `test_video_thumbnail`, `test_jpeg_xl` | H3 |
| bewertet, filtert und sortiert | Muss | `test_browse_rate_filter` | |
| stellt die Breiten beider Seitenleisten nach einem Neustart wieder her, auch wenn eine Leiste beim Beenden ausgeblendet war | Muss | `test_sidebar_widths_survive_restart` | |
| zeigt Fotos und Videos im Filmstreifen in Rasterreihenfolge, folgt beim Blättern, öffnet beim Anklicken und fordert nur sichtbare Miniaturen an | Muss | `test_viewer_filmstrip`, `test_filmstrip_loads_only_visible_thumbnails` | |
| kennzeichnet Videos im Filmstreifen mit dem Wiedergabe-Zeichen oben rechts an der Vorschau, wie im Raster | Muss | `test_filmstrip_marks_videos` | |
| ändert die Höhe des Filmstreifens beim Ziehen oder mit der Tastatur, skaliert dabei die Miniaturen und speichert die Größe. Der Kartenstreifen behält seine Größe | Muss | `test_viewer_resize_filmstrip` | |
| zeigt Bilder einzeln mit Zoom, Seiten und Vollbild | Muss | `test_viewer` | H5 |
| vergleicht 2 bis 4 Bilder mit gemeinsamem Zoom | Soll | `test_compare_syncs_zoom` | |
| legt 2 Bilder mit verschiebbarer Linie übereinander und wechselt mit S zu nebeneinander | Soll | `test_compare_with_slider` | |
| hat Zurück und Werkzeuge im Betrachter und im Vergleich oben wie die Übersicht und die Videowiedergabe unter dem Bild | Soll | `test_controls_on_top` | |
| zeigt Fotos auf P3-Bildschirmen in Display P3, Miniaturen, Export und Druck in sRGB | Soll | `test_wide_colors_keep_p3_and_convert_srgb`, `test_for_screen_only_after_switching_on` | H20 |
| zeigt über 100 % scharfe Pixel mit Raster, abschaltbar, und den gewählten Hintergrund | Soll | `test_sharp_pixels_and_grid`, `test_background_choices` | |
| schiebt mit zwei Fingern auf dem Trackpad, zoomt mit Mausrad und Spreizen | Soll | `test_trackpad_moves_wheel_zooms` | |
| dreht und spiegelt nur im Katalog, Raster, Betrachter, Gesichter, Export und Druck folgen, die Datei bleibt | Muss | `test_turn_image_and_box_agree`, `test_turn_steps_compose`, `test_turn_in_catalog_export_and_print`, `test_turn_column_added_to_old_catalog`, `test_turn_from_the_menu` | |
| zeigt Prompts von KI-Bildgeneratoren aus PNG-Dateien im Info-Bereich | Kann | `test_prompts_from_png` | |
| spielt Videos mit Ton ab | Soll | `test_video_volume` | H6 |
| zeigt im Menü „Bearbeiten“ nur eigene Befehle | Soll | `test_macos_adds_nothing_to_edit_menu` | |
| scrollt so weit, wie der Finger sich bewegt | Soll | `test_scrolling_follows_finger` | |
| öffnet Dateien aus dem Finder | Soll | `test_open_path_from_finder` | |
| zeigt alle Texte auf Deutsch und Englisch, auch Datum, Länder und vorgeschlagene Schlagwörter | Muss | `test_every_text_is_translated`, `test_placeholders_match`, `test_no_text_bypasses_the_translation`, `test_counts_dates_and_places`, `test_keywords_are_known_in_both_languages`, `test_english_window` | H14 |
| bleibt für bisherige Benutzer deutsch und richtet sich neu installiert nach dem System | Muss | `test_language_choice` | H14 |
| versteht Namensmuster in beiden Sprachen | Muss | `test_name_patterns_in_both_languages` | |
| sieht hell und dunkel ordentlich aus | Soll | `test_appearance_and_layout`, `test_only_theme_values`, `test_text_is_readable`, `test_controls_share_one_height`, `test_dialogs_fit_and_show_all_text`, `test_side_panels_toggle`, `test_scrollbar_only_when_needed`, `test_info_panel_scrolls` | H7 |

### Ordner und Bibliothek

| Die App … | Stufe | Automatisch | Von Hand |
|---|---|---|---|
| zeigt Laufwerke und öffnet ihre Ordner | Muss | `test_browsable_drives`, `test_mac_volumes`, `test_other_systems`, `test_drives_and_include_folder` | H4 |
| startet mit „Alle Medien“, ohne Bibliothek mit einer Begrüßung, und zeigt beim Wechsel zu „Ordner“ den letzten Ordner | Muss | `test_start_shows_welcome_then_library` | |
| zeigt beim Abgleich Gefundenes in „Alle Medien“ von selbst, Auswahl und Sortierung bleiben | Soll | `test_all_media_follow_the_index` | |
| prüft beim Abgleich zuerst und zählt dann nur Dateien, die noch Arbeit brauchen | Soll | `test_index_counts_only_pending_files` | |
| zeigt mit „Nur ohne Sammlung“ nur Dateien, die in keiner Sammlung liegen, auch zusammen mit anderen Filtern | Muss | `test_only_without_album` | |
| zeigt „Alle Medien“ nach Aufnahmedatum als Zeitleiste: Monatsüberschriften, Jahresleiste mit Monat beim Darüberfahren und Springen, Kacheln an der richtigen Stelle für Maus, Aufziehen und Pfeiltasten über Monatsgrenzen; bei anderer Sortierung oder Ansicht gewöhnliches Raster | Muss | `test_all_media_as_timeline` | |
| fasst die Seitenleiste zusammen: Personen, Orte, Schlagwörter, Kameras, Bildprofile unter „Erkunden“, Duplikate und unscharfe Fotos unter „Aufräumen“ | Muss | `test_review_blurry_and_closed_eyes`, `test_cameras_in_sidebar` | |
| verschachtelt Sammlungen beliebig tief: anlegen darin, umbenennen, verschieben (nicht in sich selbst), löschen samt Inhalt nach Rückfrage; die übergeordnete zeigt und zählt alles darin einmal; gleiche Namen auf verschiedenen Ebenen; „sammlung:“ findet auch die darin liegenden; alte Alben bleiben erhalten | Muss | `test_nested_collections`, `test_search_finds_what_lies_inside`, `test_older_catalog_keeps_its_albums`, `test_nested_collections_in_the_sidebar` | |
| nimmt einen Ordner direkt in die Bibliothek auf | Muss | `test_drives_and_include_folder`, `test_library_folders` | |
| erfasst die Bibliothek auch ohne KI-Modelle | Muss | `test_index_without_models`, `test_library` | |
| lädt Modelle nur, wenn sie ausdrücklich angehakt sind | Muss | `test_download_dialog_ticks_only_present` | H12 |
| ordnet nach Ordnern und Laufwerken | Soll | `test_library_folder_tree`, `test_drives_in_library`, `test_folder_in_info_panel` | |
| ordnet nach Kameras und Objektiven | Soll | `test_camera_name`, `test_gear_in_catalog`, `test_cameras_in_sidebar` | |
| liest Bildprofile von Fujifilm und Nikon und filtert danach | Soll | `test_fujifilm_film_simulation`, `test_nikon_picture_control`, `test_profiles_in_catalog_and_old_catalogs`, `test_picture_profiles_in_sidebar` | |
| misst beim Abgleich die Schärfe, auch bei Rauschen, Verwackeln und wenig Kontrast, bei Personen am Gesicht, kleine Gesichter im Bokeh zählen nicht (ältere Kataloge messen Fotos mit Gesichtern einmal neu); Himmel und glatte Flächen gelten nicht als unscharf | Soll | `test_sharp_and_blurry`, `test_shaken_in_one_direction`, `test_nothing_to_measure`, `test_sharp_face_counts_more_than_background`, `test_small_faces_in_the_bokeh_do_not_count`, `test_older_catalog_measures_photos_with_faces_again`, `test_index_measures_sharpness` | |
| erkennt geschlossene Augen mit dem Zusatzmodell; Zwinkern, zur Seite gedrehte und ignorierte Gesichter zählen nicht, Gesichter unter 1 % der Bildfläche auch nicht | Soll | `test_eye_openness`, `test_index_finds_closed_eyes` | |
| zeigt unter „Aussortieren“ vermutlich unscharfe Fotos und solche mit geschlossenen Augen, mit Hinweis im Info-Bereich; ältere Kataloge bekommen die neuen Spalten | Soll | `test_review_blurry_and_closed_eyes`, `test_old_catalog_gets_new_columns` | |
| zeigt im Info-Bereich, für welche Druckgrößen ein Foto sehr gut, gut oder zu wenig aufgelöst ist, mit Zuschnitt und bis zu welcher Größe der Standarddrucker druckt; nicht bei Videos und PDF | Soll | `test_print_sizes_for_a_photo`, `test_print_sizes_text`, `test_photo_size_skips_video_and_pdf`, `test_printer_label`, `test_review_blurry_and_closed_eyes` | |
| zeigt Schlagwörter als Kacheln mit Anzahl | Soll | `test_tags_as_tiles` | |
| zeigt nach einer Bildinhaltssuche den Suchtext und kehrt mit **Zurück** oder dem X im Feld zur vorigen Ansicht zurück | Muss | `test_search_can_be_ended` | |
| führt mit **Zurück** oder Cmd+[ zur Übersicht der Schlagwörter, Vorschläge oder Personen, aus der etwas geöffnet wurde; über die Seitenleiste Geöffnetes hat kein Zurück | Muss | `test_back_to_overview` | |
| bricht eine laufende Suche ab, wenn du das Feld leerst oder etwas anderes öffnest | Soll | `test_running_search_gives_way` | |
| versteht Felder in der Suche wie sterne:>3, datum:2026-04, kamera:, schlagwort:, person:, typ:video, ohne:sammlung, ist:unscharf, auf Deutsch und Englisch, auch verneint; Felder allein brauchen kein KI-Modell, mit freien Wörtern sucht es nur unter den Treffern nach Bildinhalten; Unverständliches wird mit Hilfe gemeldet | Muss | `test_parse_fields_and_words`, `test_find_in_the_library`, `test_search_with_fields` | |
| findet Bildtexte mit titel:, beschreibung:, ersteller:, überschrift:, fotograf:, copyright:, anlass:, text: und ohne:copyright | Muss | `test_texts_in_the_catalog` | |
| liest Titel, Beschreibung, Ersteller, Copyright und Anlass aus EXIF, IPTC, XMP, einer XMP-Datei daneben und Videos; ändert sie im Info-Bereich, für mehrere mit Rückfrage, wenn vorher Verschiedenes dastand; die Originale bleiben unverändert | Muss | `test_read_texts`, `test_edit_captions`, `test_texts_in_the_catalog` | |
| liest beim ersten Abgleich Sterne, Farbe und Schlagwörter ein und respektiert eigene Änderungen | Muss | `test_index_marks_once` | |
| liest und schreibt für RAW, JPEG und Video XMP auf Wunsch und automatisch, fragt bei Konflikten, trennt gemeinsame Dateien und bewahrt fremde Angaben, Sprachfassungen und zwischenzeitliche Änderungen | Muss | `test_xmp.py`, `test_xmp_actions` | |
| speichert IPTC-Vorlagen für Ersteller, Copyright, Kontakte und Nutzungsbedingungen und zeigt alte und neue Werte für Fotos und Videos. Anwenden, Abbrechen und Löschen prüfen. Leere Felder lassen vorhandene Angaben stehen | Muss | `test_apply_template_to_photo_and_video`, `test_iptc_template_dialog` | |
| IPTC Core und Extension mit getrenntem Titel und Überschrift, mehreren Erstellern, Kontakten und Orten bearbeiten und als XMP lesen und schreiben, GPS auf Wunsch auslassen | Muss | `test_iptc_core_extension`, `test_iptc_contacts_and_places`, `test_iptc_records` | |
| zeigt in den Auswahlfeldern der Filterleiste jeden Eintrag vollständig, auch bei 1280 Breite | Soll | `test_filter_boxes_show_whole_text` | |
| filtert nach Name, Ort und Schlagwort ab dem Wortanfang, ohne die Dateiendung | Soll | `test_text_filter_matches_word_starts` | |
| schlägt Schlagwörter für Fotos und Videos vor, jede Datei wird nur einmal ausgewertet | Muss | `test_index_suggests_once_for_photos_and_videos` | |
| vergibt nie ein Schlagwort von selbst, Verworfenes und wieder Entferntes kommt nicht zurück, auch nicht nach einer Änderung der Datei | Muss | `test_decided_suggestions_stay_decided` | |
| übernimmt oder verwirft Vorschläge einzeln, für eine Auswahl und nach Rückfrage für alle angezeigten | Muss | `test_settle_suggestions`, `test_many_files_at_once` | |
| unterscheidet eine Person und mehrere, blauen, teils bewölkten und bedeckten Himmel | Soll | `test_one_or_several_people`, `test_kind_of_sky` | |
| wertet bei einer neuen Begriffsliste alle Dateien neu aus, Verworfenes bleibt verworfen | Muss | `test_new_terms_evaluate_again` | |
| schlägt nur Begriffe vor, die das Modell kennt, und ordnet Menschen nicht nach Geschlecht, Beruf oder Herkunft ein | Muss | `test_terms_exist_in_model`, `test_people_are_not_classified` | |
| verortet Fotos und Videos ohne GPS von Hand: „Ohne Ort“ unter Orte mit Anzahl, Filmstreifen unter der Karte mit Info-Bereich zur Auswahl, Klick oder Ziehen setzt den Ort, ⌘Z nimmt ihn zurück, Ortssuche nach Namen fliegt hin; nur im Katalog, GPS der Kamera bleibt, Ort bleibt beim Neueinlesen, geht beim Export und an behaltene Kopien mit, lässt sich entfernen | Soll | `test_set_and_clear_location`, `test_set_location_survives_reading_the_file_again`, `test_deleted_copy_passes_its_location_on`, `test_search_places`, `test_export_writes_the_set_location`, `test_place_photos_on_the_map` | |
| findet Orte und zeigt die Weltkarte | Soll | `test_metadata_and_gps`, `test_places`, `test_world_map`, `test_groups_split_when_zooming_in`, `test_same_place_and_speed` | H8 |
| findet Bilder nach ihrem Inhalt | Soll | | H9 |

### Personen

| Die App … | Stufe | Automatisch | Von Hand |
|---|---|---|---|
| fasst ab drei ähnlichen Gesichtern eine Person zusammen | Muss | `test_persons`, `test_similarity_transform` | H10 |
| lässt jedes Gesicht am Foto oder mit dem Stift benennen | Muss | `test_name_face_from_photo`, `test_name_person_with_pencil`, `test_loose_faces_and_manual_persons` | H10 |
| behält Namen, wenn ein Foto bearbeitet wurde | Muss | `test_changed_file_keeps_its_persons`, `test_library_uses_name_and_keeps_faces` | |
| lässt niemanden unbemerkt verschwinden | Muss | `test_name_of_hidden_person_shows_them_again` | |
| ignoriert Fremde einzeln, mehrere oder alle und holt sie zurück | Muss | `test_ignore_strangers`, `test_choose_several_faces_by_clicking` | H10 |
| zeigt Gesichtsrahmen zum Benennen und Ignorieren | Soll | `test_face_frames_in_viewer` | H11 |

### Duplikate

| Die App … | Stufe | Automatisch | Von Hand |
|---|---|---|---|
| erkennt nur wirklich gleiche Dateien als bitgleich | Muss | `test_identical_across_types`, `test_links_are_not_copies`, `test_results_are_cached_and_invalidated`, `test_cancel_and_unreadable`, `test_identical_files` | |
| markiert keine Kopie mit eigenen Angaben | Muss | `test_copies_with_own_notes_are_kept` | |
| erkennt kleiner gerechnete, umgewandelte und gekürzte Videos, meldet aber keine mit nur gleichem Anfang | Muss | `test_similar_videos`, `test_long_videos_are_sampled_coarser` | |
| vergleicht Videos nur einmal und nach Änderungen neu, kommt mit defekten und schwarzen Videos zurecht | Muss | `test_video_prints_are_kept_and_renewed`, `test_broken_black_and_photo` | |
| schlägt bei verschieden langen Videos das längere vor | Soll | `test_longer_video_is_recommended` | |
| stellt fast gleiche Bilder gegenüber und begründet den Vorschlag | Soll | `test_recommendation`, `test_review_similar`, `test_inherit_notes_and_kept_pairs` | |
| meldet RAW und JPG einer Aufnahme nicht als Duplikat | Soll | `test_raw_pairs_are_not_duplicates` | |

### Stapelverarbeitung

| Die App … | Stufe | Automatisch | Von Hand |
|---|---|---|---|
| baut und speichert Workflows für Fotos und Videos, prüft die Vorschau vor dem Ausführen und sichert Abläufe mit dem Katalog | Muss | `test_workflow_from_navigation`, `test_workflow_preview_and_execution`, `test_saved_steps_survive_backup_and_missing_album` | |
| wählt einzelne Fotos und Videos per Häkchen im Raster und in der Workflow-Vorschau an und ab und führt den Ablauf nur für angehakte Dateien aus | Muss | `test_workflow_from_navigation` | |
| organisiert Fotos und Videos nach einem Ordnermuster wie `{jahr}/{jahr}-{monat}-{tag}`: Zielbaum als Vorschau, einzeln abwählbar, fehlende Aufnahmedaten zunächst abgewählt, belegte Namen bekommen „(2)“, RAW und JPG bleiben zusammen, Katalog und Begleitdateien ziehen mit | Muss | `test_plan_by_date`, `test_plan_marks_missing_values_and_skips_placed_files`, `test_plan_avoids_existing_files`, `test_run_moves_companions_and_catalog`, `test_organize_files` | |
| verschiebt Fotos und Videos per Drag & Drop auf einen Ordner der Bibliothek oder des Ordnerbaums, nach Rückfrage; nur in Bibliotheksordner, nur Dateien aus der App, schon dort liegende bleiben; Katalog und Begleitdateien ziehen mit | Muss | `test_drop_only_into_library_folders`, `test_drag_photos_onto_library_folder` | |
| startet Workflows und „Dateien organisieren …“ aus dem Rechtsklickmenü eines Bibliotheksordners (mit Unterordnern, Ordner als Ziel) oder einer Sammlung | Muss | `test_folder_and_album_menu_start_workflow_and_organize` | |
| Workflows beginnen beim Betreten der Seite leer, ein ungespeicherter Entwurf entfällt, gespeicherte Workflows stehen links | Muss | `test_workflow_from_navigation` | |
| filtert in Workflows nach Bedingungen mit UND, ODER und NICHT (UND bindet stärker) | Muss | `test_conditions_and_before_or`, `test_steps_are_validated_and_round_trip` | |
| filtert in Workflows nach Objektiv und Bildtexten (enthält, ist, ausgefüllt), bietet bisher vergebene Schlagwörter, Kameras, Objektive und Bildtexte zur Auswahl | Muss | `test_lens_and_iptc_conditions`, `test_iptc_template_step_in_the_workflow_page` | |
| wendet in Workflows eine IPTC-Vorlage auf Fotos und Videos an, zeigt geänderte Felder vorab, behält die Werte der Vorlage im Baustein, schreibt XMP bei eingeschalteter Automatik | Muss | `test_template_step_shows_and_applies_changes`, `test_iptc_template_step_in_the_workflow_page` | |
| verschiebt in Workflows mit WENN/DANN/SONST-Regeln, zeigt Ziele, lässt Dateien ohne Angabe oder passende Regel liegen, nur ein Verschieben je Workflow, Katalog und Begleitdateien ziehen mit | Muss | `test_filter_and_move_in_preview_and_execution`, `test_move_skips_files_without_date`, `test_move_step_in_the_workflow_page` | |
| zieht den Zielordner gespeicherter Workflows beim Zurückspielen mit umgestellten Ordnern mit | Muss | `test_move_target_of_workflows_follows` | |
| benennt nach Vorlagen um, ohne etwas zu überschreiben | Muss | `test_rename_templates`, `test_dates_and_templates`, `test_rename_swap_keeps_catalog` | |
| exportiert in andere Formate und Größen, vergrößert nie | Muss | `test_convert`, `test_export_sizes`, `test_export_pdf`, `test_batch_dialog` | |
| exportiert ganze Sammlungen in eigene Unterordner und nennt fehlende Dateien vorher | Muss | `test_export_albums`, `test_export_albums_window` | H15 |
| kopiert Originale und Videos beim Export unverändert | Muss | `test_export_originals_and_videos`, `test_export_videos_only_copies` | |
| gibt beim Export Bildtexte und Schlagwörter als XMP mit, Beschreibung, Ersteller und Copyright auch als EXIF; hier gelöschte fehlen auch in der Kopie | Muss | `test_export_writes_texts` | |
| lässt nach Abbruch oder Fehler keine halben Dateien liegen | Muss | `test_export_cancel_and_failure_leave_nothing_behind` | |
| schneidet beim Export ein einzelnes Foto zu, das Original bleibt ganz | Soll | `test_export_crop`, `test_crop_by_dragging`, `test_export_one_picture` | H15 |
| hält eine gewünschte Dateigröße ein und zeigt die voraussichtliche | Soll | `test_export_to_a_file_size`, `test_export_one_picture` | |
| exportiert mit Vorlagen für Instagram und Facebook in genau den nötigen Maßen, ohne Aufnahmeort | Soll | `test_export_templates`, `test_export_templates_in_the_window` | H17 |
| schärft beim Export nach dem Verkleinern nach, Transparenz bleibt | Soll | `test_sharpening_after_resize`, `test_export_templates_in_the_window` | |
| vergrößert beim Export mit KI (Real-ESRGAN) in Kacheln ohne Nähte, höchstens 50 Megapixel, und merkt sich die Wahl | Kann | `test_upscale_in_tiles_without_seams`, `test_export_upscales_before_resize`, `test_export_remembers_upscaling` | |
| lädt nach dem Export über ein installiertes rclone hoch (Ziel fest vor dem Feld, nur der Ordner bearbeitbar), ersetzt am Ziel nichts, räumt den Zwischenordner auf und holt auf Wunsch einen Link | Kann | `test_split_target`, `test_remotes`, `test_upload_reports_progress_and_copies`, `test_upload_error_and_cancel`, `test_upload_never_replaces_files_at_the_target`, `test_link`, `test_export_uploads_with_rclone` | |
| gibt den Export an Apple Fotos weiter (Ziel „Apple Fotos“ unter „Wählen …“, Album wahlweise, ganze Sammlungen als Alben in Fotos), verweigert PDF, räumt den Zwischenordner auf, merkt sich das Ziel; nur auf dem Mac sichtbar | Kann | `test_send_in_chunks_with_album`, `test_send_stops_when_cancelled`, `test_send_reports_missing_permission`, `test_accepts`, `test_only_on_the_mac`, `test_export_to_apple_photos` | |
| richtet Ziele in rclone ein (FTP, SFTP, WebDAV, Cloud-Dienste mit Anmeldung im Browser), prüft die Verbindung, entfernt Ziele; Passwörter nie im Klartext als Argument, Abbrechen lässt nichts Halbes zurück | Kann | `test_create_ftp_with_hidden_password`, `test_create_errors_and_cancel`, `test_name_problem`, `test_remotes_dialog_set_up_check_remove`, `test_add_remote_cancel_while_waiting_for_browser`, `test_add_remote_cancel_leaves_nothing` | |
| entfernt auf Wunsch Aufnahmeort und EXIF | Muss | `test_convert_strips_gps_and_metadata` | |
| teilt Fotos auf Druckseiten auf: einzeln, mehrere, feste Größe, Kontaktabzug | Muss | `test_cells_fill_the_page`, `test_fixed_sizes_use_the_paper_well`, `test_layouts_in_the_window` | H16 |
| druckt, was die Vorschau zeigt, und verändert kein Foto | Muss | `test_prints_into_a_pdf`, `test_moving_the_visible_part` | H16 |
| hält den Rand des Druckers ein und bietet randlos nur an, wo er es kann | Soll | `test_margins_respect_the_printer`, `test_papers_of_a_printer` | H16 |
| zeigt die Druckansicht als eigene Seite im Hauptfenster; Schließen oder Esc kehrt zurück, wo du warst | Muss | `test_main_window_prints_selection_and_albums` | H16 |
| schneidet jedes Foto einzeln weiter zu, dreht es und setzt es zurück; nicht im Kontaktabzug | Soll | `test_zoom_and_turn_by_hand`, `test_each_photo_on_its_own`, `test_moving_the_visible_part` | H16 |
| bietet Vorlagen wie „2 × 10 × 15 cm auf A4“, sichert eigene und löscht sie wieder | Soll | `test_templates` | |
| zeigt beim Randlosdruck mit einer Linie, was über den Rand hinaus gedruckt wird und wegfällt | Soll | `test_borderless_shows_what_is_lost` | H16 |
| warnt vor zu wenig Auflösung und nennt Dateien, die fehlen oder defekt sind | Soll | `test_resolution`, `test_layouts_in_the_window`, `test_broken_picture_leaves_its_field_empty` | |
| lässt beim Abbrechen kein halbes PDF liegen | Muss | `test_cancelling_leaves_no_file` | |
| liest das Datum aus Dateinamen und kennzeichnet 12 Uhr als Platzhalter | Soll | `test_date_from_name`, `test_placeholder_time_is_shown` | |
| zeigt die Lizenzen aller mitgelieferten Teile unter „Über DIP Workbench“ | Muss | `test_collects_texts_and_names_gaps`, `test_license_window` | |

## Von Hand prüfen

Vor jeder Installation H1, danach die Punkte, deren Bereich sich geändert hat. Nimm Kopien von Fotos, keine Originale. Trage Datum und Ergebnis ein.

| Nr. | So geht es | Erwartet | Zuletzt geprüft |
|---|---|---|---|
| H1 | Nach der Installation die Bibliothek öffnen | Anzahl der Dateien, Personen und Schlagwörter wie vorher | |
| H2 | Ein kopiertes Foto löschen, im Finder zurücklegen, **Bibliothek neu abgleichen** | Foto liegt erst im Papierkorb, danach ist es mit Sternen wieder da | |
| H3 | Je eine echte RAF-, HEIC-, PDF- und MP4-Datei öffnen, beim RAF zusätzlich **R** drücken | Bild erscheint richtig herum und in glaubhaften Farben | |
| H4 | Externe Festplatte anschließen, Ordner aufnehmen, Platte auswerfen, App neu starten | Platte erscheint und verschwindet von allein, Einträge bleiben als „nicht verbunden“ | |
| H5 | Auf dem Trackpad zoomen, Bild verschieben, **F** drücken | Bild folgt den Fingern, Vollbild geht an und mit F wieder aus | |
| H6 | Video abspielen, Lautstärke ändern, **M** drücken | Bild und Ton laufen, Einstellung bleibt beim nächsten Video | |
| H7 | Darstellung zwischen **Hell** und **Dunkel** wechseln, Fenster schmal ziehen | Alles lesbar, nichts abgeschnitten, Abstände gleichmäßig | |
| H8 | Karte öffnen, in eine Gruppe hineinzoomen, einen Ort wählen | Gruppe zieht sich auseinander, Fotos liegen am richtigen Ort | |
| H9 | Nach etwas suchen, das sicher auf einem Foto ist, zum Beispiel „Auto“ | Passendes Foto unter den ersten Treffern | |
| H10 | Ein Profilfoto einer bekannten Person mit ihrem Namen benennen, drei Fremde anklicken und ignorieren | Foto steht bei der Person, Fremde sind weg und stehen unter **Ignorierte** | |
| H11 | Gruppenfoto doppelklicken, auf einen Rahmen klicken, **G** drücken | Rahmen sitzen auf den Gesichtern, Menü öffnet sich, G blendet sie aus | |
| H12 | Mit neuem Datenordner starten: `uv run dip-workbench --data-dir /tmp/dip-workbench-test` | Kein Download und keine Kartenbilder ohne Zustimmung | |
| H13 | Unter **Schlagwörter → Vorschläge** einen Begriff öffnen, Falsche auswählen und verwerfen, den Rest übernehmen | Schlagwort steht nur an den richtigen Fotos, der Begriff verschwindet aus den Vorschlägen | |
| H14 | **Ansicht → Sprache → English**, App neu starten, **File → Open Folder …** öffnen, danach zurück auf Deutsch | Fenster, Menüs und der Öffnen-Dialog von macOS sind englisch, danach wieder deutsch | |
| H15 | Rechtsklick auf eine Sammlung mit Foto und Video → **Sammlung exportieren …**; danach ein RAW-Foto mit Zuschnitt 4:3 und höchstens 2 MB exportieren | Unterordner mit allen Dateien, Video spielt; Foto zeigt genau den Ausschnitt und ist kleiner als 2 MB | |
| H16 | Ein Foto mit Cmd + P drucken: randlos auf 10 × 15 cm, dann zwei Fotos in fester Größe 10 × 15 auf A4. Im Druckfenster von macOS einmal ein anderes Papier wählen | Nichts fehlt am Rand, 10 × 15 ist nachgemessen 10 × 15 cm, Farben wie erwartet, mit anderem Papier stimmt die Aufteilung | |
| H17 | Ein Querformat mit der Vorlage „Instagram: Hochformat 4:5“ exportieren, Ausschnitt verschieben, auf dem Handy hochladen | Instagram schneidet nichts weiter ab, das Foto zeigt den gewählten Ausschnitt | |
| H18 | Nach dem Wechsel von Bildwerk auf DIP Workbench zum ersten Mal starten, danach eine alte Sicherung `.bildwerk` auswählen | Alle Fotos, Personen, Sammlungen und Einstellungen sind da, nichts wird neu geladen; die alte Sicherung lässt sich öffnen | |
| H19 | Einen großen Ordner zur Bibliothek hinzufügen, danach Darstellung hell und dunkel wechseln | Unten sind Fortschrittsbalken und **Anhalten** ganz zu sehen, die Leiste bleibt gleich hoch | |
| H20 | Ein iPhone-Foto mit kräftigem Rot oder Grün im Betrachter neben Apple Fotos ansehen, dazu ein JPEG in sRGB | Farben wirken in beiden Programmen gleich, das sRGB-Bild nicht bunter als in Vorschau | |

## Wann gilt eine Version als gut?

1. Alle automatischen Tests laufen durch.
2. Der Katalog ist gesichert.
3. H1 und die Handprüfungen der geänderten Bereiche sind in Ordnung.
4. Kein offener Fehler bei einer Muss-Anforderung.

Jeder gefundene Fehler bekommt zuerst einen Test, der ihn zeigt, und wird dann behoben. Neue Funktionen kommen mit einer Zeile in die Tabellen oben.
