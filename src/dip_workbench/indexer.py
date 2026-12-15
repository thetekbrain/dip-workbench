"""Bibliotheksordner im Hintergrund erfassen."""

from __future__ import annotations

import logging
import os
from collections.abc import Callable, Iterator
from pathlib import Path

from . import assets, cleanup, formats, metadata
from .catalog import Catalog
from .geo import Geocoder
from .ml import ClipModel, FaceModel, TagModel, difference_hash

log = logging.getLogger(__name__)
# Kantenlänge, mit der Bilder analysiert werden (entspricht Immichs Vorschaugröße)
_ANALYSIS_SIZE = 1440


def scan(root: str | Path, recursive: bool = True) -> Iterator[str]:
    """Unterstützte Dateien eines Ordners, ohne versteckte Dateien und Ordner."""
    for folder, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if not d.startswith(".")) if recursive else []
        for name in files:
            if not name.startswith(".") and formats.kind(name):
                yield os.path.join(folder, name)


def run(catalog: Catalog, model_dir: Path, progress: Callable[[int, int, str], None],
        cancelled: Callable[[], bool], clip: ClipModel | None = None) -> bool:
    """Alle Bibliotheksordner abgleichen. Läuft bei Wiederholung nur über Neues.

    Erst werden alle Dateien geprüft (`progress(0, 0, "")`), dann nur die eingelesen, die noch Arbeit brauchen. So
    zählt die Anzeige nur, was wirklich zu tun ist. Liefert, ob der Abgleich vollständig durchlief.
    """
    paths = list(dict.fromkeys(p for root in catalog.roots() for p in scan(root)))
    cleanup.mark(catalog, known=paths)
    faces = FaceModel(model_dir) if assets.available(model_dir, "faces") else None
    if clip is None and assets.available(model_dir, "clip"):
        clip = ClipModel(model_dir)
    tagger = TagModel(model_dir) if assets.available(model_dir, "tags") else None
    progress(0, 0, "")
    pending = []
    for path in paths:
        if cancelled():
            break
        try:
            if _needs_work(catalog, path, faces, clip, tagger):
                pending.append(path)
        except Exception as error:
            log.warning("%s nicht geprüft: %s", path, error)
    for number, path in enumerate(pending, 1):
        if cancelled():
            break
        progress(number, len(pending), path)
        try:
            _index_file(catalog, path, faces, clip, tagger)
        except Exception as error:  # eine defekte Datei darf den Lauf nicht beenden
            log.warning("%s nicht indexiert: %s", path, error)
    if faces:
        catalog.assign_persons()
    if assets.available(model_dir, "geo"):
        assign_places(catalog, model_dir, cancelled)
    if cancelled():
        return False
    # Erst nach einem vollständigen Lauf: Bis dahin könnte eine fehlende Datei nur verschoben
    # sein, und ihr Eintrag wandert dann mit.
    if removed := cleanup.purge_expired(catalog):
        log.info("%d Einträge gelöschter Dateien entfernt", removed)
    return True


def _needs_work(catalog: Catalog, path: str, faces, clip, tagger) -> bool:
    """Trägt die Datei ein und sagt, ob noch etwas zu lesen oder zu berechnen ist (wie `_index_file`)."""
    file_id = catalog.ensure(path)
    meta_done, faces_done, clip_done, gear_done, tags_done = catalog.index_state(file_id)
    kind = formats.kind(path)
    want_faces = bool(faces) and not faces_done and kind in ("image", "raw")
    return (not (meta_done and gear_done) or want_faces or (bool(clip) and not clip_done)
            or (bool(tagger) and (not tags_done or want_faces) and kind in ("image", "raw", "video")))


def _index_file(catalog: Catalog, path: str, faces, clip, tagger=None) -> None:
    file_id = catalog.ensure(path)
    meta_done, faces_done, clip_done, gear_done, tags_done = catalog.index_state(file_id)
    is_photo = formats.kind(path) in ("image", "raw")
    want_faces = faces and not faces_done and is_photo
    want_clip = clip and not clip_done
    want_tags = tagger and (not tags_done or want_faces) and formats.kind(path) in ("image", "raw", "video")
    meta = None if meta_done and gear_done else metadata.read(path)
    if meta:
        catalog.save_gear(file_id, *metadata.gear(meta))
    if meta_done and not want_faces and not want_clip and not want_tags:
        return
    image = None
    try:
        image = formats.load(path, _ANALYSIS_SIZE)
    except Exception as error:
        log.warning("%s nicht lesbar: %s", path, error)
    if not meta_done:
        taken = metadata.capture_date(path, meta)
        catalog.save_metadata(file_id, taken.isoformat(" ", "seconds"), meta.lat, meta.lon,
                              difference_hash(image) if image else None)
    if image is None:
        return
    if want_faces:
        catalog.save_faces(file_id, faces.analyze(image))
    if want_clip:
        catalog.save_clip(file_id, clip.embed_image(image))
    if want_tags:
        views = formats.video_samples(path) if formats.kind(path) == "video" else [image]
        catalog.save_suggestions(file_id, tagger.suggest(views, catalog.face_number(file_id)))


def assign_places(catalog: Catalog, data_dir: Path, cancelled: Callable[[], bool]) -> None:
    pending = catalog.without_place()
    if not pending:
        return
    geocoder = Geocoder(data_dir / "cities500.zip", data_dir / "admin1CodesASCII.txt")
    for file_id, lat, lon in pending:
        if cancelled():
            return
        place = geocoder.lookup(lat, lon)
        # Leere Angaben heißen „geprüft, aber kein Ort in der Nähe“.
        catalog.save_place(file_id, *((place.city, place.region, place.country)
                                      if place else ("", "", "")))
