"""Schärfe messen und geschlossene Augen erkennen."""

import sqlite3

import numpy as np
import pytest
from PIL import Image, ImageDraw, ImageFilter

from dip_workbench import indexer, quality
from dip_workbench.catalog import Catalog
from dip_workbench.ml import EyeModel, Face, eye_openness


def textured(width=1800, height=1200, seed=1) -> Image.Image:
    """Bild mit Struktur in vielen Größen, wie ein Foto mit Details."""
    rng = np.random.default_rng(seed)
    base = np.zeros((height, width), np.float32)
    for size in (4, 16, 64, 256):
        small = rng.normal(0, 1, (height // size + 1, width // size + 1))
        base += np.kron(small, np.ones((size, size)))[:height, :width] * size ** 0.5
    base = (base - base.min()) / (base.max() - base.min()) * 255
    im = Image.fromarray(base.astype(np.uint8)).convert("RGB")
    draw = ImageDraw.Draw(im)
    for i in range(20):
        draw.rectangle((50 + i * 80, 100 + i * 30, 120 + i * 80, 200 + i * 30), outline="white", width=3)
    return im


def noisy(im: Image.Image, strength: float) -> Image.Image:
    values = np.asarray(im, np.float32) + np.random.default_rng(2).normal(0, strength, (im.height, im.width, 3))
    return Image.fromarray(np.clip(values, 0, 255).astype(np.uint8))


def test_sharp_and_blurry():
    sharp = textured()
    assert quality.sharpness(sharp) > 0.6
    assert quality.sharpness(sharp.filter(ImageFilter.GaussianBlur(0.7))) > quality.BLURRY
    assert quality.sharpness(sharp.filter(ImageFilter.GaussianBlur(3))) < quality.BLURRY
    # Wenig Kontrast macht ein Foto nicht unscharf
    flat = Image.blend(Image.new("RGB", sharp.size, "gray"), sharp, 0.3)
    assert quality.sharpness(flat) > quality.BLURRY
    # Rauschen täuscht keine Schärfe vor und nimmt sie auch nicht
    assert quality.sharpness(noisy(sharp, 4)) > 0.6
    assert quality.sharpness(noisy(sharp.filter(ImageFilter.GaussianBlur(3)), 4)) < quality.BLURRY


def test_shaken_in_one_direction():
    values = np.asarray(textured(), np.float32)
    shaken = sum(np.roll(values, k, axis=1) for k in range(40)) / 40
    assert quality.is_blurry(quality.sharpness(Image.fromarray(shaken.astype(np.uint8))))


def test_nothing_to_measure():
    assert quality.sharpness(Image.new("RGB", (800, 600), (120, 120, 120))) == quality.UNKNOWN
    sky = Image.linear_gradient("L").resize((1800, 1200)).convert("RGB")
    assert quality.sharpness(sky) == quality.UNKNOWN
    assert not quality.is_blurry(quality.UNKNOWN) and not quality.is_blurry(None)


def test_sharp_face_counts_more_than_background():
    sharp = textured()
    portrait = sharp.filter(ImageFilter.GaussianBlur(6))
    portrait.paste(sharp.crop((600, 300, 900, 700)), (600, 300))
    box = (600 / 1800, 300 / 1200, 300 / 1800, 400 / 1200)
    assert quality.is_blurry(quality.sharpness(portrait.filter(ImageFilter.GaussianBlur(3)), [box]))
    assert not quality.is_blurry(quality.sharpness(portrait, [box]))


def test_small_faces_in_the_bokeh_do_not_count():
    # Scharfes Motiv vorn, weicher Hintergrund mit kleinen Gesichtern darin, wie bei einem Foto mit Bokeh
    sharp = textured()
    photo = sharp.filter(ImageFilter.GaussianBlur(6))
    photo.paste(sharp.crop((0, 600, 1800, 1200)), (0, 600))
    small = [(100 / 1800, 100 / 1200, 120 / 1800, 120 / 1200), (900 / 1800, 150 / 1200, 100 / 1800, 100 / 1200)]
    assert all(w * h < quality.SUBJECT_FACE for _, _, w, h in small)
    assert not quality.is_blurry(quality.sharpness(photo, small))
    # Ein großes Gesicht im weichen Teil ist das Motiv: dann gilt das Foto als unscharf
    big = (300 / 1800, 50 / 1200, 400 / 1800, 450 / 1200)
    assert quality.is_blurry(quality.sharpness(photo, [*small, big]))


def eye(center, width, height):
    """Punkte eines Auges in der Reihenfolge von EyeModel._EYES: außen, innen, oben/unten paarweise."""
    x, y = center
    return {"outer": (x - width / 2, y), "inner": (x + width / 2, y),
            "pairs": [((x + dx * width, y - height / 2), (x + dx * width, y + height / 2)) for dx in (-0.25, 0, 0.25)]}


def landmarks(left, right):
    points = np.zeros((106, 2))
    for indices, shape in zip(EyeModel._EYES, (left, right)):
        outer, inner, *pairs = indices
        points[outer], points[inner] = shape["outer"], shape["inner"]
        for (top, bottom), (a, b) in zip(pairs, shape["pairs"]):
            points[top], points[bottom] = a, b
    return points


def test_eye_openness():
    open_eyes = landmarks(eye((40, 50), 20, 6), eye((80, 50), 20, 6))
    assert eye_openness(open_eyes, EyeModel._EYES) == pytest.approx(0.3)
    closed = landmarks(eye((40, 50), 20, 1), eye((80, 50), 20, 1))
    assert eye_openness(closed, EyeModel._EYES) < quality.EYES_CLOSED
    # Zwinkern: ein Auge offen reicht
    assert eye_openness(landmarks(eye((40, 50), 20, 1), eye((80, 50), 20, 6)), EyeModel._EYES) > quality.EYES_CLOSED
    # Stark zur Seite gedreht: nicht beurteilbar
    assert eye_openness(landmarks(eye((40, 50), 20, 1), eye((80, 50), 6, 1)), EyeModel._EYES) == -1


def test_old_catalog_gets_new_columns(tmp_path):
    Catalog(tmp_path / "c.db").close()
    with sqlite3.connect(tmp_path / "c.db") as db:
        db.execute("ALTER TABLE files DROP COLUMN sharpness")
        db.execute("ALTER TABLE faces DROP COLUMN eyes")
    catalog = Catalog(tmp_path / "c.db")
    assert catalog.review_counts() == (0, 0)
    catalog.close()


def test_older_catalog_measures_photos_with_faces_again(tmp_path):
    for name in ("a.jpg", "b.jpg"):
        Image.new("RGB", (60, 40)).save(tmp_path / name)
    catalog = Catalog(tmp_path / "c.db")
    with_face, without = catalog.ensure(str(tmp_path / "a.jpg")), catalog.ensure(str(tmp_path / "b.jpg"))
    catalog.save_faces(with_face, [Face((0.1, 0.1, 0.05, 0.05), 0.9, np.eye(1, 512, dtype=np.float32)[0])])
    catalog.save_sharpness(with_face, 0.2)
    catalog.save_sharpness(without, 0.2)
    catalog.close()
    with sqlite3.connect(tmp_path / "c.db") as db:
        db.execute("PRAGMA user_version=1")
    catalog = Catalog(tmp_path / "c.db")
    assert not catalog.index_state(with_face)[5] and catalog.index_state(without)[5]
    catalog.save_sharpness(with_face, 0.2)
    catalog.close()
    catalog = Catalog(tmp_path / "c.db")  # nur einmal
    assert catalog.index_state(with_face)[5]
    catalog.close()


@pytest.fixture
def library(tmp_path):
    folder = tmp_path / "Bilder"
    folder.mkdir()
    textured().save(folder / "scharf.jpg", quality=95)
    textured(seed=3).filter(ImageFilter.GaussianBlur(4)).save(folder / "unscharf.jpg", quality=95)
    Image.new("RGB", (600, 400), (90, 140, 200)).save(folder / "himmel.jpg")
    catalog = Catalog(tmp_path / "catalog.db")
    catalog.add_root(str(folder))
    yield catalog, folder
    catalog.close()


def test_index_measures_sharpness(library, tmp_path):
    catalog, folder = library
    assert indexer.run(catalog, tmp_path / "ohne-modelle", lambda *_: None, lambda: False)
    assert catalog.blurry_paths() == [str(folder / "unscharf.jpg")]
    assert catalog.review_counts() == (1, 0)
    assert catalog.review_notes(str(folder / "unscharf.jpg")) == (True, [])
    assert catalog.review_notes(str(folder / "himmel.jpg")) == (False, [])
    # Gemessen wird nur einmal
    progress = []
    assert indexer.run(catalog, tmp_path / "ohne-modelle", lambda n, total, path, stage: progress.append(total),
                       lambda: False)
    assert set(progress) == {0}


def test_index_finds_closed_eyes(library, tmp_path, monkeypatch):
    catalog, folder = library
    assert indexer.run(catalog, tmp_path / "ohne-modelle", lambda *_: None, lambda: False)
    sharp = catalog.ensure(str(folder / "scharf.jpg"))
    vector = np.eye(1, 512, dtype=np.float32)[0]
    catalog.save_faces(sharp, [Face((0.1, 0.1, 0.3, 0.3), 0.9, vector), Face((0.5, 0.1, 0.3, 0.3), 0.9, vector),
                               Face((0.9, 0.9, 0.01, 0.01), 0.9, vector)])
    measured = []

    class FakeEyes:
        def __init__(self, _directory):
            pass

        def openness(self, im, faces):
            measured.extend(faces)
            return [(face_id, 0.05 if x < 0.3 else (0.3 if x < 0.9 else -1.0)) for face_id, x, *_ in faces]

    monkeypatch.setattr(indexer, "EyeModel", FakeEyes)
    monkeypatch.setattr(indexer.assets, "available", lambda _dir, key: key == "eyes")
    assert indexer.run(catalog, tmp_path / "modelle", lambda *_: None, lambda: False)
    assert len(measured) == 3
    assert catalog.closed_eyes_paths() == [str(folder / "scharf.jpg")]
    assert catalog.review_counts() == (1, 1)
    assert catalog.review_notes(str(folder / "scharf.jpg")) == (False, [""])  # noch ohne Namen
    catalog._db.execute("INSERT INTO persons(id,name) VALUES(7,'Anna')")
    catalog._db.execute("UPDATE faces SET person_id=7 WHERE eyes<0.1")
    assert catalog.review_notes(str(folder / "scharf.jpg")) == (False, ["Anna"])
    # Ignorierte Personen und abgelehnte Gesichter zählen nicht
    catalog._db.execute("UPDATE persons SET hidden=2 WHERE id=7")
    assert catalog.review_counts() == (1, 0) and catalog.review_notes(str(folder / "scharf.jpg")) == (False, [])
    catalog._db.execute("UPDATE persons SET hidden=0 WHERE id=7")
    assert catalog.review_counts() == (1, 1)
    catalog._db.execute("UPDATE faces SET rejected=1 WHERE eyes<0.1")
    assert catalog.review_counts() == (1, 0)
    # Ein kleines Gesicht im Hintergrund, das nach unten schaut, zählt nicht (unter 1 % der Bildfläche)
    catalog._db.execute("UPDATE faces SET eyes=0.05,rejected=0,person_id=NULL WHERE x>0.8")
    assert catalog.review_counts() == (1, 0) and catalog.closed_eyes_paths() == []
    catalog._db.execute("UPDATE faces SET w=0.1,h=0.1 WHERE x>0.8")
    assert catalog.closed_eyes_paths() == [str(folder / "scharf.jpg")]
    measured.clear()
    assert indexer.run(catalog, tmp_path / "modelle", lambda *_: None, lambda: False)
    assert not measured
