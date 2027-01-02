# DCIM Toolbox: Testplan

Was die App können muss und wie das geprüft wird. Die Bedienung steht im [Benutzerhandbuch](benutzerhandbuch.md), der Aufbau der Tests im [Entwicklerhandbuch](entwicklerhandbuch.md#tests).

- **Muss:** Geht das nicht, wird die Version nicht installiert.
- **Soll:** Ein Fehler kommt in die [TODO.md](../TODO.md), die Version darf trotzdem erscheinen.
- **Automatisch:** Name des Tests in `tests/`. Alle laufen mit `uv run python scripts/run-tests.py`.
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
| speichert Angaben ohne Laufwerk: Sterne, Farbe, Drehung, Schlagwörter, Bildtexte, IPTC-Vorlage, XMP-Werte, Sammlungen, Personen und „Alle behalten“ bei Fotos und Videos; dabei wird unter der Katalogsperre keine Datei abgefragt | Muss | `test_notes_without_the_file`, `test_no_file_access_under_the_lock`, `test_unknown_missing_file_writes_nothing` | |
| lässt dem Original auf einem fehlenden Laufwerk seine Angaben; eine Kopie neben ihm bekommt einen eigenen Eintrag mit denselben Angaben | Muss | `test_copy_beside_a_missing_drive_gets_its_own_entry`, `test_unreadable_mount_list_keeps_the_original`, `test_other_errors_keep_the_original`, `test_which_entry_moves` | |
| speichert Angaben für eine Auswahl, in der alter und neuer Pfad einer verschobenen Datei zugleich stehen, genau einmal, in jeder Reihenfolge; ändert sich der Katalog immer wieder, meldet sie das und schreibt nichts | Muss | `test_old_and_new_path_together`, `test_template_with_old_and_new_path`, `test_several_new_files_for_one_entry`, `test_retries_are_limited` | |
| löscht nur in den Papierkorb | Muss | `test_rename_and_trash_flow` | H2 |
| benennt im Raster und in der Zeitleiste einzelne Fotos, RAW-Dateien und Videos direkt unter der Vorschau um. F2, Enter oder erneuter Klick auf den Namen, Esc bricht ab. Endung, Katalog und Begleitdateien bleiben erhalten. Bei mehreren Dateien öffnet sich der Stapeldialog | Muss | `test_inline_rename`, `test_inline_timeline`, `test_rename_one` | |
| nimmt Sprachnotizen (WAV, M4A), XMP-Dateien, Entwicklungen aus ART (ARP) und AAE, DOP, PP3, ON1, SRT, LRF, LRV, THM mit gleichem Namen beim Umbenennen, Verschieben, Kopieren und Löschen mit; eine geteilte Begleitdatei von RAW und JPG geht erst mit, wenn keine Datei der Aufnahme zurückbleibt; auch beim Tauschen und Nachrücken von Namen im Stapel behält jedes Foto seine Begleitdateien, ebenso bei Umlauten in beiden Unicode-Formen und nach einem Fehler im Katalog; überschreibt nie | Muss | `test_sidecars.py`, `test_trash_takes_voice_note` | |
| lässt `x.NEF.arp` und `x.NEF.xmp` beim RAW, wenn nur `x.NEF.jpg` gelöscht, umbenannt oder verschoben wird | Muss | `test_double_extension_leaves_the_raw_its_companions`, `test_renamed_to_a_double_extension` | |
| benennt nichts um, wenn am neuen Namen eine fremde Begleitdatei liegt, und nennt sie; Tauschen und Nachrücken gehen weiter | Muss | `test_rename_stops_before_a_leftover_companion`, `test_rename_next_to_a_companion_in_use`, `test_rename_and_trash_flow` | |
| Verschieben mit Journal: Fortsetzen nach Absturz, Rücknahme auch nach Tausch und Nachrücken von Namen, Begleitdateien beim richtigen Foto, auch über Laufwerke hinweg, nach einem Absturz und bei anderer Schreibweise der Namen | Muss | `test_safe_moves.py` | |
| Verschieben und Einlesen klappen auch auf Laufwerken ohne exklusives Umbenennen (exFAT) und überschreiben dort nichts; Fehlermeldungen des Laufwerks nach gelungenem Schritt kosten keine Datei | Muss | `test_safe_moves.py`, `test_leftovers_of_a_crash_on_exfat_are_cleared_but_not_empty_files_of_the_user` | |
| Einlesen: Fertig ist ein Foto erst mit Sicherung und Begleitdateien; nach Fehler oder Absturz holt der nächste Lauf nach, was fehlt, auch wenn die Kopie schon einsortiert ist | Muss | `test_a_failed_backup_is_made_up_for`, `test_companions_are_made_up_for_after_a_crash`, `test_backup_follows_after_the_photo_was_sorted_in`, `test_an_older_plan_finds_the_photo_where_it_was_sorted_in`, `test_a_copy_on_a_missing_drive_is_not_taken_for_removed` | |
| Einlesen mit Sicherung: Platz zählt nur für das, was fehlt; ein belegter Name gibt der ganzen Aufnahme eine Nummer, überschrieben wird nichts | Muss | `test_space_counts_only_what_is_missing_in_the_backup`, `test_a_taken_name_in_the_backup_gives_the_whole_shot_a_number`, `test_an_edited_companion_at_the_target_does_not_keep_the_photo_open` | |
| Wiederanlauf wartet auf ein fehlendes Laufwerk, lässt Begleitdateien liegen, deren Foto der Benutzer selbst bewegt hat, und arbeitet trotz eines Fehlers die übrigen Läufe ab | Muss | `test_safe_moves.py` | |
| vergisst gelöschte Dateien erst nach der Schonfrist | Muss | `test_hidden_then_purged`, `test_clean_up_missing` | |
| lässt Einträge auf getrennten Laufwerken unangetastet | Muss | `test_disconnected_drive`, `test_unreachable_folders_stay_untouched`, `test_present_files_are_never_forgotten` | H4 |
| lädt nur nach Zustimmung etwas aus dem Netz | Muss | | H12 |

### Ansehen und sortieren

| Die App … | Stufe | Automatisch | Von Hand |
|---|---|---|---|
| zieht den Katalog beim ersten Start mit Sicherungen und Miniaturen nach `~/Pictures/DCIM Toolbox` um und lässt eine Kopie von vorher liegen; mit `--data-dir` bleibt alles im Datenordner | Muss | `test_adopt_moves_catalog_backups_and_thumbnails`, `test_start_chooses_folder` | |
| übernimmt beim ersten Start die Einstellungen und Modelle der App unter ihrem früheren Namen, auch wenn der Katalog woanders liegt; läuft die alte App noch, bleibt alles am alten Ort; ein Katalog unter dem früheren Namen in „Bilder“ wird gefunden | Muss | `test_data_of_the_former_app_name_moves_along`, `test_settings_move_along_when_the_catalog_lives_elsewhere`, `test_settings_move_along_without_the_drive`, `test_default_folder_keeps_a_catalog_under_the_former_name` | |
| verschiebt Katalog, Sicherungen und Miniaturen über Datei → Katalog verschieben, auch während die App läuft, und lehnt Ordner mit einem Katalog ab | Muss | `test_move_running_catalog`, `test_move_from_menu`, `test_target_for` | |
| übernimmt beim Zurückspielen den Ort des Katalogordners nicht, er gehört zum Mac | Muss | `test_restore_keeps_catalog_folder` | |
| fragt beim Start nach, wenn der Katalogordner fehlt: nochmal versuchen, anderen Ordner wählen oder beenden | Muss | `test_unreachable_folder` | |
| lädt sichtbare Miniaturen zuerst, verwirft überholte Aufträge und lädt in Scrollrichtung voraus | Muss | `test_visible_first_and_stale_requests_dropped`, `test_prefetch_leaves_room_for_visible` | |
| gleicht die Bibliothek beim Start nur ab, wenn **Datei → Bibliothek beim Start abgleichen** angehakt ist (anfangs ja); von Hand geht es immer | Soll | `test_index_at_start_can_be_switched_off` | |
| legt Miniaturen beim Abgleich an, auch für schon erfasste Dateien, dekodiert eingebettete RAW-Vorschauen verkleinert und passt den Zwischenspeicher an die Bibliothek an | Muss | `test_prepare_during_index`, `test_embedded_preview_decoded_small`, `test_disk_limit_grows_with_library` | |
| zeigt beim Blättern große Fotos schon beim ersten Zeichnen gefiltert | Muss | `test_viewer_filters_before_first_paint` | |
| passt große Fotos ohne starke Treppen- und Flimmermuster ein und zeigt sie bei 100 % in voller Auflösung | Muss | `test_viewer_suppresses_aliasing_when_fitted` | |
| erhält dünne Linien auch bei manueller Verkleinerung und beim Verschieben des Ausschnitts | Muss | `test_viewer_resamples_visible_area_at_manual_zoom` | |
| zeigt alle unterstützten Formate | Muss | `test_formats_load`, `test_sixteen_bit_and_transparency`, `test_multipage`, `test_video_thumbnail`, `test_jpeg_xl` | H3 |
| bewertet, filtert und sortiert | Muss | `test_browse_rate_filter` | |
| stellt die Breiten beider Seitenleisten nach einem Neustart wieder her, auch wenn eine Leiste beim Beenden ausgeblendet war | Muss | `test_sidebar_widths_survive_restart` | |
| wechselt zwischen Ordner, Bibliothek und Workflows und zwischen den Reitern der Seite „Import“ auch über die Bedienungshilfen | Soll | `test_side_choice_reacts_to_accessibility_press`, `test_import_page_shows_tabs` | |
| öffnet Einträge der Seitenleiste mit der Eingabetaste, Pfeiltasten wählen nur aus | Soll | `test_return_opens_sidebar_entries` | |
| zeigt Fotos und Videos im Filmstreifen in Rasterreihenfolge, folgt beim Blättern, öffnet beim Anklicken und fordert nur sichtbare Miniaturen an | Muss | `test_viewer_filmstrip`, `test_filmstrip_loads_only_visible_thumbnails` | |
| kennzeichnet Videos im Filmstreifen mit dem Wiedergabe-Zeichen oben rechts an der Vorschau, wie im Raster | Muss | `test_filmstrip_marks_videos` | |
| ändert die Höhe des Filmstreifens beim Ziehen oder mit der Tastatur, skaliert dabei die Miniaturen und speichert die Größe. Der Kartenstreifen behält seine Größe | Muss | `test_viewer_resize_filmstrip` | |
| zeigt Bilder einzeln mit Zoom, Seiten und Vollbild | Muss | `test_viewer` | H5 |
| vergleicht 2 bis 4 Bilder mit gemeinsamem Zoom | Soll | `test_compare_syncs_zoom` | |
| hebt auf Wunsch scharfe Kanten farbig hervor (K, Knopf, Menü), merkt sich die Wahl, anfangs aus; ausgeschaltet wird nichts gerechnet und die Anzeige bleibt gleich; bei Videos ist der Knopf gesperrt | Soll | `test_switch_is_remembered_and_off_costs_nothing`, `test_video_has_no_overlay` | |
| färbt nur wirklich Scharfes: unscharfe und verrauschte Bilder und glatte Flächen bleiben fast ohne Farbe, bei scharfem Hintergrund und weichem Vordergrund nur der Hintergrund; ein scharfes Motiv mit gleich gerichteten Kanten behält vor weichem Hintergrund seine Farbe; schräge scharfe Kanten werden gefärbt; sonst steht unten im Bild „Kaum scharfe Kanten gefunden“ | Soll | `test_sharp_is_marked_blurred_is_not`, `test_noise_and_smooth_areas_get_no_color`, `test_strong_contrast_does_not_make_a_soft_edge_sharp`, `test_only_the_sharp_background_is_marked`, `test_sharp_subject_before_soft_structured_background_keeps_its_color`, `test_slanted_sharp_edges_are_marked`, `test_nothing_found_is_said` | |
| erkennt kein Verwackeln: Kanten quer zur Bewegung verlieren ihre Farbe, Kanten längs dazu bleiben gefärbt | Soll | `test_camera_shake_removes_only_edges_across_the_motion` | |
| rechnet die Farbe neu, wenn ein RAW entwickelt wird und wenn die Seite eines PDF wechselt, und färbt auch die Bilder der Duplikatprüfung | Soll | `test_raw_gets_new_colors_when_developed`, `test_every_pdf_page_has_its_own_colors`, `test_duplicates_are_marked` | |
| zeigt bei 1280 Breite, mit beiden Seitenleisten und mehreren Dateien, den Hinweis ganz und übliche Kameranamen (8 + 3 Zeichen) ungekürzt mit Tooltip, auch bei RAW, auf Deutsch und Englisch, ebenso mehrere Seiten; notfalls weicht „3 von 20“; der Knopf „RAW“ hat für Bedienungshilfen einen sprechenden Namen | Soll | `test_note_and_name_fit_at_1280` | |
| passt die obere Leiste des Betrachters nur neu ein, wenn sich Breite, Beschriftungen oder Knöpfe ändern; beim Zoomen und Verschieben flackert nichts | Soll | `test_bar_is_fitted_only_when_something_changes` | |
| legt die Farbe beim Zoomen, Drehen und Vergleichen deckungsgleich auf das Bild, feine Linien bleiben auch eingepasst sichtbar; kleine, schmale, graue und durchsichtige Bilder gehen | Soll | `test_overlay_follows_zoom_and_turning`, `test_compare_marks_every_picture`, `test_thin_lines_survive_every_level`, `test_small_and_narrow_images`, `test_grayscale_and_transparency`, `test_strips_give_the_same_result` | |
| sucht scharfe Kanten im Hintergrund, erst im geladenen Bild; beim schnellen Blättern entsteht keine Warteschlange | Soll | `test_outdated_results_are_dropped_without_a_queue`, `test_thumbnail_placeholder_is_not_analyzed` | |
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
| zeigt alle Texte auf Deutsch und Englisch, auch Datum, Länder und vorgeschlagene Schlagwörter | Muss | `test_every_text_is_translated`, `test_placeholders_match`, `test_no_text_bypasses_the_translation`, `test_counts_dates_and_places`, `test_counted_files_have_a_singular`, `test_keywords_are_known_in_both_languages`, `test_english_window` | H14 |
| bleibt für bisherige Benutzer deutsch und richtet sich neu installiert nach dem System | Muss | `test_language_choice` | H14 |
| versteht Namensmuster in beiden Sprachen | Muss | `test_name_patterns_in_both_languages` | |
| sieht hell und dunkel ordentlich aus | Soll | `test_appearance_and_layout`, `test_only_theme_values`, `test_text_is_readable`, `test_controls_share_one_height`, `test_dialogs_fit_and_show_all_text`, `test_side_panels_toggle`, `test_scrollbar_only_when_needed`, `test_info_panel_scrolls` | H7 |

### Ordner und Bibliothek

| Die App … | Stufe | Automatisch | Von Hand |
|---|---|---|---|
| zeigt Laufwerke und öffnet ihre Ordner | Muss | `test_browsable_drives`, `test_mac_volumes`, `test_other_systems`, `test_drives_and_include_folder` | H4 |
| startet mit „Alle Medien“, ohne Bibliothek mit einer Begrüßung, und zeigt beim Wechsel zu „Ordner“ den letzten Ordner | Muss | `test_start_shows_welcome_then_library` | |
| zeigt in der Jahresleiste von „Alle Medien“ jede Zahl ganz, auch ganz unten | Soll | `test_year_labels_stay_inside_the_bar` | |
| zeigt beim Abgleich Gefundenes in „Alle Medien“ von selbst, Auswahl und Sortierung bleiben | Soll | `test_all_media_follow_the_index` | |
| führt Ordner und Zeitleiste in der Seitenleiste beim Einlesen laufend nach, Aufgeklapptes und Auswahl bleiben | Soll | `test_sidebar_timeline_grows_while_indexing`, `test_folder_counts_grow_while_reading`, `test_folder_counts_grow_while_checking`, `test_collapsed_folder_stays_collapsed` | |
| bleibt bei 100.000 Dateien und mehr bedienbar: Nachführen bricht kein laufendes Laden ab, Sortieren dauert Sekunden, Auswahl bleibt dabei | Muss | `test_growing_library_does_not_restart_loading`, `test_sorting_many_files_is_quick`, `test_sorting_keeps_selection_and_follows_changes` | |
| schaltet Gesichter, Schlagwörter und Bildinhalte beim Abgleich einzeln aus und wertet Ordner, Jahre und Monate gezielt aus, auch während eines Abgleichs | Soll | `test_index_without_ai_then_one_folder`, `test_ai_steps_can_be_chosen`, `test_job_continues_after_move_dialog`, `test_stopped_index_stays_stopped`, `test_restore_brings_back_ai_steps` | |
| prüft beim Abgleich zuerst und zählt dann nur Dateien, die noch Arbeit brauchen | Soll | `test_index_counts_only_pending_files` | |
| zeigt mit „Nur ohne Sammlung“ nur Dateien, die in keiner Sammlung liegen, auch zusammen mit anderen Filtern | Muss | `test_only_without_album` | |
| zeigt „Alle Medien“ nach Aufnahmedatum als Zeitleiste: Monatsüberschriften, Jahresleiste mit Monat beim Darüberfahren und Springen, Kacheln an der richtigen Stelle für Maus, Aufziehen und Pfeiltasten über Monatsgrenzen; bei anderer Sortierung oder Ansicht gewöhnliches Raster | Muss | `test_all_media_as_timeline` | |
| fasst die Seitenleiste zusammen: Personen, Orte, Schlagwörter, Kameras, Bildprofile unter „Erkunden“, Duplikate und unscharfe Fotos unter „Aufräumen“ | Muss | `test_review_blurry_and_closed_eyes`, `test_cameras_in_sidebar` | |
| verschachtelt Sammlungen beliebig tief: anlegen darin, umbenennen, verschieben (nicht in sich selbst), löschen samt Inhalt nach Rückfrage; die übergeordnete zeigt und zählt alles darin einmal; gleiche Namen auf verschiedenen Ebenen; „sammlung:“ findet auch die darin liegenden; alte Alben bleiben erhalten | Muss | `test_nested_collections`, `test_search_finds_what_lies_inside`, `test_older_catalog_keeps_its_albums`, `test_nested_collections_in_the_sidebar` | |
| nimmt einen Ordner direkt in die Bibliothek auf | Muss | `test_drives_and_include_folder`, `test_library_folders` | |
| erfasst die Bibliothek auch ohne KI-Modelle | Muss | `test_index_without_models`, `test_library` | |
| nennt im Fenster „KI-Modelle und Ortsdaten“ den Speicherort und öffnet ihn; der Text bleibt beim Laden ganz lesbar | Soll | `test_download_dialog_names_the_folder_and_keeps_its_text` | |
| lädt Modelle nur, wenn sie ausdrücklich angehakt sind | Muss | `test_download_dialog_ticks_only_present` | H12 |
| ordnet nach Ordnern und Laufwerken und zeigt die Ordner über einem Bibliotheksordner | Soll | `test_library_folder_tree`, `test_folders_above`, `test_folders_above_the_library_are_shown`, `test_archive_above_a_library_folder_is_shown_once`, `test_drives_in_library`, `test_folder_in_info_panel` | |
| markiert im Ordnerbaum Ordner der Bibliothek und meldet beim Öffnen neue Dateien darin, auch in Unterordnern; ein Klick nimmt sie auf | Soll | `test_library_folders_are_marked_in_the_folder_tree`, `test_new_files_are_announced_in_the_folder_view`, `test_new_files_after_stopping_the_scan`, `test_outdated_counts_of_new_files_are_ignored`, `test_rescan_hides_the_new_files`, `test_closing_stops_counting`, `test_count_new` | |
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
| schreibt bei eingeschalteter XMP-Automatik mehrere schnell aufeinanderfolgende Änderungen vollständig, etwa Bewertung und gleich danach ein Schlagwort | Muss | `test_other_field_changes_meanwhile`, `test_same_field_changes_meanwhile`, `test_xmp_actions` | |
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
| findet Orte und zeigt die Weltkarte | Soll | `test_metadata_and_gps`, `test_places`, `test_districts_belong_to_their_city`, `test_districts_below_their_city`, `test_world_map`, `test_groups_split_when_zooming_in`, `test_same_place_and_speed` | H8 |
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
| stellt bei fast gleichen Bildern und Videos nie eine Datei sich selbst gegenüber (Verknüpfung, Hardlink, andere Schreibweise) und legt nichts weg, wenn keine andere Datei bleibt | Muss | `test_similar_ignores_links_and_second_ways`, `test_similar_after_changed_spelling`, `test_discard_similar_keeps_the_last_file` | |
| meldet RAW und JPG einer Aufnahme nicht als Duplikat | Soll | `test_raw_pairs_are_not_duplicates` | |

### Stapelverarbeitung

| Die App … | Stufe | Automatisch | Von Hand |
|---|---|---|---|
| baut und speichert Workflows für Fotos und Videos, prüft die Vorschau vor dem Ausführen und sichert Abläufe mit dem Katalog | Muss | `test_workflow_from_navigation`, `test_workflow_preview_and_execution`, `test_saved_steps_survive_backup_and_missing_album` | |
| wählt einzelne Fotos und Videos per Häkchen im Raster und in der Workflow-Vorschau an und ab und führt den Ablauf nur für angehakte Dateien aus | Muss | `test_workflow_from_navigation` | |
| organisiert Fotos und Videos nach einem Ordnermuster wie `{jahr}/{jahr}-{monat}-{tag}`: Zielbaum als Vorschau, einzeln abwählbar, fehlende Aufnahmedaten zunächst abgewählt, belegte Namen bekommen „(2)“, RAW und JPG bleiben zusammen, Katalog und Begleitdateien ziehen mit, auch bei gleichnamigen Aufnahmen und nach einem Abbruch beim richtigen Foto | Muss | `test_plan_by_date`, `test_plan_marks_missing_values_and_skips_placed_files`, `test_plan_avoids_existing_files`, `test_run_moves_companions_and_catalog`, `test_run_keeps_companions_of_equal_names_apart`, `test_organize_files` | |
| verschiebt Fotos und Videos per Drag & Drop auf einen Ordner der Bibliothek oder des Ordnerbaums, nach Rückfrage; nur in Bibliotheksordner, nur Dateien aus der App, schon dort liegende bleiben; Katalog und Begleitdateien ziehen mit | Muss | `test_drop_only_into_library_folders`, `test_drag_photos_onto_library_folder` | |
| startet Workflows und „Dateien organisieren …“ aus dem Rechtsklickmenü eines Bibliotheksordners (mit Unterordnern, Ordner als Ziel) oder einer Sammlung | Muss | `test_folder_and_album_menu_start_workflow_and_organize` | |
| Workflows beginnen beim Betreten der Seite leer, ein ungespeicherter Entwurf entfällt, gespeicherte Workflows stehen links | Muss | `test_workflow_from_navigation` | |
| filtert in Workflows nach Bedingungen mit UND, ODER und NICHT (UND bindet stärker) | Muss | `test_conditions_and_before_or`, `test_steps_are_validated_and_round_trip` | |
| filtert in Workflows nach Objektiv und Bildtexten (enthält, ist, ausgefüllt), bietet bisher vergebene Schlagwörter, Kameras, Objektive und Bildtexte zur Auswahl | Muss | `test_lens_and_iptc_conditions`, `test_iptc_template_step_in_the_workflow_page` | |
| wendet in Workflows eine IPTC-Vorlage auf Fotos und Videos an, zeigt geänderte Felder vorab, behält die Werte der Vorlage im Baustein, schreibt XMP bei eingeschalteter Automatik | Muss | `test_template_step_shows_and_applies_changes`, `test_iptc_template_step_in_the_workflow_page` | |
| verschiebt in Workflows mit WENN/DANN/SONST-Regeln, zeigt Ziele, lässt Dateien ohne Angabe oder passende Regel liegen, nur ein Verschieben je Workflow, Katalog und Begleitdateien ziehen mit | Muss | `test_filter_and_move_in_preview_and_execution`, `test_move_skips_files_without_date`, `test_move_step_in_the_workflow_page` | |
| verschiebt beim Organisieren, „Verschieben nach …“, in Workflows und per Drag & Drop exklusiv (nie überschreiben, auch nicht bei gleichzeitigem Anlegen), lässt seit dem Start veränderte oder ersetzte Dateien liegen, legt neue Ordner als eigene Schritte an und führt ein Journal je Lauf | Muss | `test_moves_create_folders_and_never_overwrite`, `test_exclusive_rename_refuses_an_existing_target`, `test_a_source_that_changes_during_the_run_stays`, `test_a_replaced_source_with_the_same_size_and_time_stays` | |
| verschiebt über Laufwerksgrenzen per Kopie unter Zwischennamen, prüft sie per SHA-256 und löscht das Original erst danach; eine fehlerhafte Kopie lässt das Original unberührt, ein nicht löschbares Original (schreibgeschützte Karte) die Kopie entfernen | Muss | `test_moving_across_drives_copies_checks_and_removes_the_original`, `test_a_faulty_copy_leaves_the_original`, `test_a_read_only_source_is_not_copied_twice` | |
| nimmt das letzte Verschieben nach Rückfrage zurück, samt Katalog und Begleitdateien; entfernt nur leere, beim Verschieben angelegte Ordner (eine `.DS_Store` geht mit); veränderte Dateien und belegte alte Plätze bleiben | Muss | `test_undo_restores_files_and_removes_only_empty_new_folders`, `test_undo_refuses_an_occupied_old_place`, `test_companions_move_with_their_file_and_back`, `test_drag_photos_onto_library_folder` | |
| klärt nach einem Absturz mitten im Verschieben beim Start, ob ein Schritt ankam, trägt ihn im Katalog nach und meldet nicht eindeutige Dateien | Muss | `test_recover_finishes_a_step_that_landed`, `test_recover_marks_an_untouched_step_and_reports_unclear_ones`, `test_recover_finishes_a_copy_whose_original_was_not_yet_removed`, `test_interrupted_move_is_settled_at_start` | |
| zieht den Zielordner gespeicherter Workflows beim Zurückspielen mit umgestellten Ordnern mit | Muss | `test_move_target_of_workflows_follows` | |
| registriert ein Archiv mit Laufwerkskennung und Ordnernummer; prüft vor jedem Lauf Einhängepunkt, Identität, Dateisystem, Schreibrecht und Abstand zum Katalog, liest dabei nur | Muss | `test_registration_recognises_the_same_folder_only`, `test_a_check_refuses_an_archive_that_is_not_ready`, `test_a_check_reads_only_and_records_findings` | |
| meldet aus einem gespeicherten Lauf, ohne neu zu lesen: Dubletten (nur mit Prüfsummen, in der Inbox als „Schon im Archiv“), falschen Ordner, Datum im Namen gegen Ordner und abweichende Namen, nach Art gruppiert mit Zahl und Größe; ändert nichts | Muss | `test_all_kinds_of_findings_come_from_the_stored_run`, `test_duplicates_without_checksums_do_not_count_as_resolved`, `test_dates_are_read_from_many_kinds_of_names`, `test_a_run_keeps_the_inbox_it_was_checked_with` | |
| „So lassen“: Ordner samt Inhalt oder einzelne Dateien samt ihrer Aufnahme zählen nicht mehr als falscher Ordner, Datum oder Name; Dubletten bleiben gemeldet, die geschützte Kopie ist der Bezug; Einsortieren, Organisieren und Workflows lassen sie liegen; nicht für Archiv und Inbox; Fenster „Befunde“ und CLI | Muss | `test_entries_cover_folders_shots_and_other_spellings`, `test_the_archive_and_its_inbox_cannot_be_kept`, `test_kept_places_are_no_findings_but_duplicates_stay`, `test_kept_places_are_not_sorted`, `test_kept_places_stay_when_organizing_and_in_workflows`, `test_findings_window_keeps_and_releases`, `test_command_line_keeps_and_releases` | |
| prüft Dateinamen im Profil DIP-Standard nur, wenn es für das Archiv eingeschaltet ist: `JJJJ-MM-TT-HHmmss`, Zähler und Originalname dahinter erlaubt | Muss | `test_free_names_allow_counter_and_original_name`, `test_name_check_is_an_option_of_the_archive` | |
| prüft Ordner nach dem Muster des Archivs (Profil DIP-Standard) oder nach Kamera/JJJJ/MM/TT und Zeitstempelnamen (Profil Revisor); Begleitdateien zählen nicht | Muss | `test_dip_profile_checks_folders_against_the_organize_pattern`, `test_profiles_follow_their_own_pattern` | |
| vergleicht mit der bestätigten Baseline: neue, offene und behobene Befunde, neue, fehlende, verschobene, geänderte und still veränderte Dateien; Baseline nur aus vollständigem Lauf mit Prüfsummen; eine beim Lesen veränderte Datei zählt nicht | Muss | `test_baseline_reveals_moved_changed_missing_and_silently_altered_files`, `test_a_file_that_changes_while_hashing_does_not_count` | |
| behält die letzten Läufe und die Baseline, Berichte als Text, Markdown, HTML, CSV und JSON | Muss | `test_old_runs_are_pruned_but_the_baseline_stays`, `test_reports_render_in_every_format` | |
| Fenster „Archiv prüfen“ und `dcim-toolbox-cli`: registrieren, prüfen, Baseline bestätigen, Bericht sichern, nie über eine vorhandene Datei (CLI) | Muss | `test_archive_dialog_registers_checks_confirms_and_saves`, `test_command_line_registers_checks_and_reports` | |
| fragt beim Hinzufügen eines Ordners überall gleich „Ist das dein Archiv?“, registriert auf Wunsch gleich mit; nicht bei Ordnern, die schon zu einem Archiv gehören; die Begrüßung bietet ein registriertes Archiv an | Muss | `test_adding_a_folder_asks_once_for_the_archive` | |
| erkennt Ordnung und Inbox aus den Ordnernamen, bei großen Beständen aus einer Stichprobe über alle Jahre; was du selbst eingibst, bleibt | Muss | `test_order_is_detected`, `test_detection_finds_the_inbox_and_tolerates_strays`, `test_large_folders_are_sampled_across_all_top_folders`, `test_detected_order_does_not_overwrite_manual_changes` | |
| Archiv in der Seitenleiste: Kennzeichen, Inbox als eigener Abschnitt „Import“ und nicht in „Alle Medien“ und Zeitleiste, Archive außerhalb der Bibliothek stehen auch da; Menü zum Prüfen, Einsortieren, Einstellen, Entfernen und „Als Archiv führen …“ | Muss | `test_archive_in_the_library_tree` | |
| Import-Seite: Neu, Schon im Archiv und Zu klären mit Ziel, Kopie oder Grund; Reiter wechseln, nach dem Abgleich nachgeführt | Muss | `test_split_sorts_the_inbox_into_three`, `test_import_page_shows_tabs` | |
| Einsortieren von der Import-Seite: Auswahl oder alles, Rückfrage, Abbrechen, Zurücknehmen; Aufnahmen bleiben zusammen | Muss | `test_sorting_from_the_import_page`, `test_sorting_reports_what_stays`, `test_whole_shots_stay_together` | |
| Dubletten der Inbox in den Papierkorb: nur nach Rückfrage und erneutem Lesen beider Dateien, nie die einzige Datei, Angaben gehen auf die Kopie im Archiv über; Geschütztes und Dateien mit eigener Begleitdatei bleiben | Muss | `test_discard_only_what_is_still_the_same`, `test_discard_never_takes_the_only_file`, `test_discard_keeps_sidecars_and_protected`, `test_discard_stops`, `test_discarding_from_the_import_page` | |
| Speicherkarte auf der Import-Seite: neue Dateien zählen, nach Rückfrage in die Inbox kopieren, Sicherung, Lesefehler, fortsetzen; die Prüfsummen dienen dem Vergleich mit dem Archiv | Muss | `test_card_goes_to_the_inbox_with_its_checksums`, `test_card_dialog_checks_the_backup`, `test_import_page_reads_a_card` | |
| Aufteilung zählt Prüfsummen nur bei unveränderten Dateien, Profil Revisor braucht einen Ordner für die Kamera | Muss | `test_checksums_count_only_for_unchanged_files`, `test_profile_revisor_needs_a_folder_for_the_camera` | |
| Ordnung des Archivs: Muster beim Registrieren wählen, später ändern, beim erneuten Registrieren behalten; Archiv nach Rückfrage entfernen, Dateien bleiben; Nummern aus Workflows werden nicht neu vergeben | Muss | `test_registering_again_keeps_the_order_and_numbers_are_not_reused`, `test_archive_dialog_changes_the_order_and_removes`, `test_order_dialog_shows_an_example_and_refuses_bad_patterns` | |
| „Dateien organisieren“ nimmt im Archiv dessen Zielordner und Muster, warnt bei Abweichung, verweist beim Profil Revisor auf „Ins Archiv einsortieren“ und merkt sich das Muster nicht als Vorgabe | Muss | `test_organizing_follows_the_archive`, `test_find_returns_the_innermost_archive` | |
| zieht registrierte Archive beim Zurückspielen mit umgestellten Ordnern mit, Läufe und Baseline bleiben | Muss | `test_restore_moves_the_registered_archive_along` | |
| sortiert Inbox und Ordner nach dem Profil des Archivs ein: DIP-Muster mit „ (2)“, Revisor `Kamera/JJJJ/MM/TT` mit Zeitnamen und `-01` über alle Endungen; Begleitdateien ziehen mit | Muss | `test_inbox_run_sorts_by_profile_and_cleans_up_and_undoes`, `test_revisor_profile_names_by_time_and_waits_for_unknown_cameras` | |
| lässt liegen: ohne Aufnahmedatum, Kamera ohne Ordner, bereits im Archiv (SHA-256, auch aus dem Prüflauf), doppelt in der Auswahl, kein Foto oder Video; eine blockierte Datei hält ihre ganze Aufnahme zurück | Muss | `test_files_already_in_the_archive_stay_in_the_inbox`, `test_a_blocked_file_holds_back_its_whole_capture` | |
| entfernt leer gewordene Ordner im Journal, nie die Inbox; die Rücknahme legt sie wieder an | Muss | `test_emptied_folders_come_back_on_undo_even_when_nested`, `test_inbox_run_sorts_by_profile_and_cleans_up_and_undoes` | |
| prüft Inbox, Zielordner, Ordnerlauf und Kameraordner; die Archivprüfung lässt die Inbox aus | Muss | `test_scopes_and_settings_are_checked`, `test_the_archive_check_leaves_the_inbox_alone` | |
| Fenster „Ins Archiv einsortieren“: Vorschau, Kamera zuordnen, einsortieren, Ordner wählen | Muss | `test_sort_dialog_previews_teaches_cameras_and_sorts` | |
| Workflow-Baustein „Ins Archiv einsortieren“: Vorschau, Ausführung, Speichern, höchstens ein verschiebender Baustein | Muss | `test_archive_step_sorts_the_remaining_files_into_the_archive` | |
| rechnet Zeitzonen um, erkennt doppelte und fehlende Uhrzeiten bei der Zeitumstellung | Muss | `test_zones_convert_and_refuse_daylight_saving_gaps` | |
| meldet je Kamera und Tag falsche Zeitzone, Abweichung von der GPS-Zeit und Nacht; ohne Abstand gilt die Heimatzone | Muss | `test_a_camera_left_on_home_time_abroad_is_flagged_per_series` | |
| leiht Orte von Hand gesetzt, von der Datei derselben Aufnahme, aus der Zeitgruppe oder vom Gerät am Tag; sonst „Ohne Ort“ | Muss | `test_places_come_from_manual_positions_or_other_devices_else_missing` | |
| erkennt eine versetzte Uhr an verlässlichen Geräten; korrigiert dann nur den Abstand, nicht die Uhrzeit | Muss | `test_time_clusters_lend_places_and_reveal_a_shifted_camera` | |
| ersetzt in JPEG und TIFF nur die Zeichen der Datumsfelder, Herstellerdaten bleiben, Rücknahme Byte für Byte | Muss | `test_correct_replaces_only_the_date_fields_in_place` | |
| korrigiert im Katalog, behält es beim erneuten Einlesen, schreibt nur auf Wunsch, nimmt zurück; Ordnen nutzt die korrigierte Zeit | Muss | `test_corrections_live_in_the_catalog_and_reach_the_files_only_on_request` | |
| Fenster „Zeit und Ort prüfen“: Hinweise, Beispiel, Ort übernehmen, korrigieren mit Rückfrage, zurücknehmen | Muss | `test_time_dialog_corrects_writes_on_request_takes_places_and_undoes` | |
| erkennt Karten an DCIM und Videoordnern, liest nur Fotos und Videos, keine versteckten Ordner | Muss | `test_cards_are_recognised_by_their_folders` | |
| kopiert geprüft ins Ziel und in die Sicherung, Begleitdateien mit, Karte unverändert; schon Eingelesenes und gleicher Inhalt am Ziel werden nicht noch einmal kopiert | Muss | `test_import_copies_verified_to_target_and_backup_and_never_twice` | |
| Ordnermuster und Umbenennen beim Einlesen; Ziel und Sicherung nicht auf der Karte und verschieden | Muss | `test_rename_and_pattern_and_checks` | |
| setzt nach Abbruch und Lesefehler fort, räumt Reste halber Kopien weg | Muss | `test_an_aborted_or_failing_import_continues_where_it_stopped` | |
| überschreibt nie anderen Inhalt am Ziel | Muss | `test_copy_never_overwrites_other_content` | |
| Entwicklungen aus ART und Begleitdateien mit Umlauten gehen beim Einsortieren, Zurücknehmen und Einlesen mit | Muss | `test_art_development_and_umlauts_follow_into_the_archive_and_back`, `test_art_development_and_umlauts_are_copied_along` | |
| Fenster „Speicherkarte einlesen“: Vorschau, Sicherung, Lesefehler nennen, fortsetzen | Muss | `test_ingest_dialog_previews_imports_and_resumes` | |
| Statusleiste bietet eine verbundene Karte an und verschwindet ohne Karte | Muss | `test_main_window_offers_a_connected_card` | |
| Katalog von DIP Revisor finden, nur lesend kopieren, verpacken und zurückspielen; bisheriger Katalog wird gesichert | Muss | `test_dip_catalog_is_packed_read_only_and_restored` | |
| Schlüssel der Orte wie in Revisor (SHA-256 über JSON) | Muss | `test_revisor_digest_matches_node` | |
| Revisor: Einstellungen, Kameras, Archiv und Orte nur lesend holen; Eigenes bleibt; Orte nur für Dateien der Bibliothek | Muss | `test_revisor_data_is_read_and_applied` | |
| Fenster „Daten übernehmen“: Vorschau beider Apps, Revisor-Daten übernehmen, Katalog weiterreichen | Muss | `test_takeover_dialog_reads_both_and_applies_revisor` | |
| Menü „Daten übernehmen“ spielt den verpackten Katalog zurück und räumt auf | Muss | `test_takeover_menu_restores_the_package` | |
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
| zeigt die Lizenzen aller mitgelieferten Teile unter „Über DCIM Toolbox“ | Muss | `test_collects_texts_and_names_gaps`, `test_license_window` | |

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
| H12 | Mit neuem Datenordner starten: `uv run dcim-toolbox --data-dir /tmp/dcim-toolbox-test` | Kein Download und keine Kartenbilder ohne Zustimmung | |
| H13 | Unter **Schlagwörter → Vorschläge** einen Begriff öffnen, Falsche auswählen und verwerfen, den Rest übernehmen | Schlagwort steht nur an den richtigen Fotos, der Begriff verschwindet aus den Vorschlägen | |
| H14 | **Ansicht → Sprache → English**, App neu starten, **File → Open Folder …** öffnen, danach zurück auf Deutsch | Fenster, Menüs und der Öffnen-Dialog von macOS sind englisch, danach wieder deutsch | |
| H15 | Rechtsklick auf eine Sammlung mit Foto und Video → **Sammlung exportieren …**; danach ein RAW-Foto mit Zuschnitt 4:3 und höchstens 2 MB exportieren | Unterordner mit allen Dateien, Video spielt; Foto zeigt genau den Ausschnitt und ist kleiner als 2 MB | |
| H16 | Ein Foto mit Cmd + P drucken: randlos auf 10 × 15 cm, dann zwei Fotos in fester Größe 10 × 15 auf A4. Im Druckfenster von macOS einmal ein anderes Papier wählen | Nichts fehlt am Rand, 10 × 15 ist nachgemessen 10 × 15 cm, Farben wie erwartet, mit anderem Papier stimmt die Aufteilung | |
| H17 | Ein Querformat mit der Vorlage „Instagram: Hochformat 4:5“ exportieren, Ausschnitt verschieben, auf dem Handy hochladen | Instagram schneidet nichts weiter ab, das Foto zeigt den gewählten Ausschnitt | |
| H18 | Nach dem Wechsel von DIP Workbench auf DCIM Toolbox zum ersten Mal starten, danach eine alte Sicherung `.dipcat` auswählen | Alle Fotos, Personen, Sammlungen und Einstellungen sind da, nichts wird neu geladen; die alte Sicherung lässt sich öffnen | |
| H19 | Einen großen Ordner zur Bibliothek hinzufügen, danach Darstellung hell und dunkel wechseln | Unten sind Fortschrittsbalken und **Anhalten** ganz zu sehen, die Leiste bleibt gleich hoch | |
| H20 | Ein iPhone-Foto mit kräftigem Rot oder Grün im Betrachter neben Apple Fotos ansehen, dazu ein JPEG in sRGB | Farben wirken in beiden Programmen gleich, das sRGB-Bild nicht bunter als in Vorschau | |

## Wann gilt eine Version als gut?

1. Alle automatischen Tests laufen durch.
2. Der Katalog ist gesichert.
3. H1 und die Handprüfungen der geänderten Bereiche sind in Ordnung.
4. Kein offener Fehler bei einer Muss-Anforderung.

Jeder gefundene Fehler bekommt zuerst einen Test, der ihn zeigt, und wird dann behoben. Neue Funktionen kommen mit einer Zeile in die Tabellen oben.
