"""Bibliotheksordner im Hintergrund erfassen."""

from __future__ import annotations

import logging
import os
from collections.abc import Callable, Iterator
from pathlib import Path

from PIL import Image

from . import assets, cleanup, formats, metadata, quality, xmp
from .catalog import Catalog
from .geo import Geocoder
from .ml import ClipModel, EyeModel, FaceModel, TagModel, difference_hash

log = logging.getLogger(__name__)
# Kantenlänge, mit der Bilder analysiert werden (entspricht Immichs Vorschaugröße)
_ANALYSIS_SIZE = 1440


CHECK, INDEX, THUMBNAILS = "check", "index", "thumbnails"  # Abschnitte für `progress`


def scan(root: str | Path, recursive: bool = True) -> Iterator[str]:
    """Unterstützte Dateien eines Ordners, ohne versteckte Dateien und Ordner."""
    for folder, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if not d.startswith(".")) if recursive else []
        for name in files:
            if not name.startswith(".") and formats.kind(name):
                yield os.path.join(folder, name)


def run(catalog: Catalog, model_dir: Path, progress: Callable[[int, int, str, str], None],
        cancelled: Callable[[], bool], clip: ClipModel | None = None, *,
        thumbnail: Callable[[str, Image.Image | None], None] | None = None) -> bool:
    """Alle Bibliotheksordner abgleichen. Läuft bei Wiederholung nur über Neues.

    Erst werden alle Dateien geprüft (Abschnitt `CHECK`), dann nur die eingelesen, die noch Arbeit brauchen (`INDEX`).
    So zählt die Anzeige nur, was wirklich zu tun ist. Zuletzt fehlende Miniaturen (`THUMBNAILS`). Liefert, ob der
    Abgleich vollständig durchlief.
    """
    paths = list(dict.fromkeys(p for root in catalog.roots() for p in scan(root)))
    cleanup.mark(catalog, known=paths)
    faces = FaceModel(model_dir) if assets.available(model_dir, "faces") else None
    if clip is None and assets.available(model_dir, "clip"):
        clip = ClipModel(model_dir)
    tagger = TagModel(model_dir) if assets.available(model_dir, "tags") else None
    eyes = EyeModel(model_dir) if assets.available(model_dir, "eyes") else None
    progress(0, 0, "", CHECK)
    pending = []
    for path in paths:
        if cancelled():
            break
        try:
            if _needs_work(catalog, path, faces, clip, tagger, eyes):
                pending.append(path)
        except Exception as error:
            log.warning("%s nicht geprüft: %s", path, error)
    for number, path in enumerate(pending, 1):
        if cancelled():
            break
        progress(number, len(pending), path, INDEX)
        try:
            image = _index_file(catalog, path, faces, clip, tagger, eyes)
            if thumbnail:
                thumbnail(path, image)
        except Exception as error:  # eine defekte Datei darf den Lauf nicht beenden
            log.warning("%s nicht indexiert: %s", path, error)
    if thumbnail:
        # Auch vor dieser Version erfasste Dateien und geleerte Caches nachholen.
        processed = set(pending)
        rest = [path for path in paths if path not in processed]
        for number, path in enumerate(rest, 1):
            if cancelled():
                return False
            if number % 50 == 1 or number == len(rest):  # Zählen kostet hier mehr als eine vorhandene Miniatur
                progress(number, len(rest), path, THUMBNAILS)
            thumbnail(path, None)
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


def _wanted(catalog: Catalog, file_id: int, path: str, faces, clip, tagger, eyes):
    """Was für eine Datei noch fehlt: (Metadaten, Kamera, Gesichter, Bildinhalt, Vorschläge, Schärfe, Augen)."""
    meta_done, faces_done, clip_done, gear_done, tags_done, sharp_done, eyes_done = catalog.index_state(file_id)
    kind = formats.kind(path)
    is_photo = kind in ("image", "raw")
    want_faces = bool(faces) and not faces_done and is_photo
    return (not meta_done, not gear_done, want_faces, bool(clip) and not clip_done,
            bool(tagger) and (not tags_done or want_faces) and kind in ("image", "raw", "video"),
            # Neu erkannte Gesichter ändern, wo gemessen wird
            (not sharp_done or want_faces) and kind in ("image", "raw", "video"),
            bool(eyes) and is_photo and (want_faces or not eyes_done))


def _needs_work(catalog: Catalog, path: str, faces, clip, tagger, eyes=None) -> bool:
    """Trägt die Datei ein und sagt, ob noch etwas zu lesen oder zu berechnen ist (wie `_index_file`)."""
    return any(_wanted(catalog, catalog.ensure(path), path, faces, clip, tagger, eyes))


def _index_file(catalog: Catalog, path: str, faces, clip, tagger=None, eyes=None) -> Image.Image | None:
    file_id = catalog.ensure(path)
    (want_meta, want_gear, want_faces, want_clip, want_tags, want_sharp,
     want_eyes) = _wanted(catalog, file_id, path, faces, clip, tagger, eyes)
    meta_done = not want_meta
    is_video = formats.kind(path) == "video"
    meta = None if meta_done and not want_gear else metadata.read(path)
    if meta:
        catalog.save_gear(file_id, *metadata.gear(meta))
        catalog.save_file_texts(file_id, meta.texts)
        catalog.import_marks(file_id, xmp.stars(meta.texts.get("imageRating", "")), xmp.color(meta.label),
                             meta.keywords)
    if meta_done and not any((want_faces, want_clip, want_tags, want_sharp, want_eyes)):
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
    views = None
    if want_tags:
        views = formats.video_samples(path) if is_video else [image]
        catalog.save_suggestions(file_id, tagger.suggest(views, catalog.face_number(file_id)))
    if want_eyes:
        catalog.save_eyes(eyes.openness(image, catalog.faces_without_eyes(file_id)))
    if want_sharp:
        if is_video:
            # Gemeldet wird ein Video nur, wenn es überall unscharf ist.
            values = [quality.sharpness(v) for v in (views or formats.video_samples(path))]
            catalog.save_sharpness(file_id, max(values, default=quality.UNKNOWN))
        else:
            catalog.save_sharpness(file_id, quality.sharpness(image, catalog.face_boxes(file_id)))

    return image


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
