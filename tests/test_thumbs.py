import io
import os
import threading
import time
from types import SimpleNamespace

import rawpy
from PIL import Image
from PySide6.QtWidgets import QApplication

from dip_workbench import formats, indexer
from dip_workbench.catalog import Catalog
from dip_workbench.ui import thumbs as thumbs_module
from dip_workbench.ui.thumbs import SIZE, Thumbnails


def _photos(folder, count):
    folder.mkdir()
    paths = []
    for number in range(count):
        path = folder / f"{number:02}.jpg"
        Image.new("RGB", (64, 48), (number * 8, 90, 120)).save(path)
        paths.append(str(path))
    return paths


def _wait(condition, seconds=10):
    end = time.monotonic() + seconds
    while not condition():
        assert time.monotonic() < end
        QApplication.processEvents()
        time.sleep(0.01)


def test_visible_first_and_stale_requests_dropped(app, tmp_path, monkeypatch):
    paths = _photos(tmp_path / "fotos", 20)
    started, gate = [], threading.Event()
    original = Thumbnails._load

    def load(self, path):
        started.append(path)
        gate.wait(10)
        return original(self, path)

    monkeypatch.setattr(Thumbnails, "_load", load)
    thumbs = Thumbnails(tmp_path / "cache")
    thumbs._tasks.pool.waitForDone()  # Aufräumen läuft vorher
    workers = thumbs._workers
    thumbs.request_grid(paths[:workers + 2], paths[10:20])
    _wait(lambda: len(started) == workers)
    assert set(started) == set(paths[:workers])  # Vorausladen wartet, bis Sichtbares läuft
    # Neuer Ausschnitt: alte Wünsche, die noch nicht liefen, fallen weg
    thumbs.request_grid([paths[19]], [])
    gate.set()
    _wait(lambda: thumbs.lookup(paths[19]) is not None)
    thumbs._tasks.pool.waitForDone()
    QApplication.processEvents()
    assert set(started) == set(paths[:workers]) | {paths[19]}
    thumbs.shutdown()


def test_prefetch_leaves_room_for_visible(app, tmp_path, monkeypatch):
    paths = _photos(tmp_path / "fotos", 12)
    started, gate = [], threading.Event()
    original = Thumbnails._load

    def load(self, path):
        started.append(path)
        gate.wait(10)
        return original(self, path)

    monkeypatch.setattr(Thumbnails, "_load", load)
    thumbs = Thumbnails(tmp_path / "cache")
    thumbs._tasks.pool.waitForDone()
    thumbs.request_grid([], paths)
    _wait(lambda: len(started) == thumbs._workers // 2)
    time.sleep(0.05)
    assert len(started) == thumbs._workers // 2
    gate.set()
    _wait(lambda: all(thumbs.lookup(p) is not None for p in paths))
    thumbs.shutdown()


def test_revision_after_drop(app, tmp_path):
    thumbs = Thumbnails(tmp_path / "cache")
    before = thumbs.revision
    thumbs.drop_pending()
    thumbs.invalidate("x")
    assert thumbs.revision == before + 2
    thumbs.shutdown()


def test_disk_limit_grows_with_library(app, tmp_path, monkeypatch):
    assert thumbs_module._disk_limit(0) == thumbs_module._MIN_DISK
    assert thumbs_module._disk_limit(200_000) == 200_000 * thumbs_module._BYTES_PER_FILE
    cache = tmp_path / "cache"
    (cache / "ab").mkdir(parents=True)
    for number in range(10):
        file = cache / "ab" / f"{number}.jpg"
        file.write_bytes(b"x" * 100)
        os.utime(file, (number, number))
    monkeypatch.setattr(thumbs_module, "_MIN_DISK", 0)
    monkeypatch.setattr(thumbs_module, "_BYTES_PER_FILE", 100)
    thumbs = Thumbnails(cache, library_size=lambda: 8)
    thumbs._tasks.pool.waitForDone()
    left = sorted(int(f.stem) for f in (cache / "ab").glob("*.jpg"))
    assert left == list(range(3, 10))  # die ältesten zuerst, bis 90 % der Grenze
    thumbs.shutdown()


def test_prepare_during_index(app, tmp_path):
    paths = _photos(tmp_path / "fotos", 3)
    catalog = Catalog(tmp_path / "catalog.db")
    catalog.add_root(str(tmp_path / "fotos"))
    thumbs = Thumbnails(tmp_path / "cache")
    seen, stages = [], []

    def prepare(path, image):
        seen.append(path)
        thumbs.prepare(path, image)

    assert indexer.run(catalog, tmp_path / "m", lambda *_: None, lambda: False, thumbnail=prepare)
    assert sorted(seen) == paths
    assert all(thumbs._cache_path(p).is_file() for p in paths)
    # Ein zweiter Lauf holt nur fehlende Miniaturen nach, etwa nach geleertem Cache
    thumbs._cache_path(paths[0]).unlink()
    seen.clear()
    assert indexer.run(catalog, tmp_path / "m", lambda *a: stages.append(a[3]), lambda: False, thumbnail=prepare)
    assert sorted(seen) == paths and thumbs._cache_path(paths[0]).is_file()
    assert stages[0] == indexer.CHECK and stages[-1] == indexer.THUMBNAILS  # eigene Anzeige beim Nachholen
    thumbs.shutdown()
    catalog.close()


def test_embedded_preview_decoded_small():
    buffer = io.BytesIO()
    Image.new("RGB", (4000, 3000), "gray").save(buffer, "JPEG")
    raw = SimpleNamespace(
        extract_thumb=lambda: SimpleNamespace(format=rawpy.ThumbFormat.JPEG, data=buffer.getvalue()),
        sizes=SimpleNamespace(flip=0))
    full = formats._embedded_preview(raw)
    small = formats._embedded_preview(raw, SIZE)
    assert full.size == (4000, 3000)
    assert SIZE <= max(small.size) <= 1000  # JPEG-Stufe 1/4 statt voller Größe


def test_used_thumbnails_kept_longest(app, tmp_path):
    paths = _photos(tmp_path / "fotos", 1)
    thumbs = Thumbnails(tmp_path / "cache")
    thumbs.prepare(paths[0], None)
    cached = thumbs._cache_path(paths[0])
    os.utime(cached, (0, 0))
    thumbs._load(paths[0])  # aus dem Zwischenspeicher gelesen
    assert cached.stat().st_mtime > time.time() - 60
    thumbs.shutdown()
