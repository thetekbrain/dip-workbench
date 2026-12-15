import shutil

import av
import numpy as np
import pytest
from PIL import Image

from dip_workbench import duplicates, formats, indexer, videos
from test_core import catalog, photo  # noqa: F401


def scene(second: float, seed: int) -> Image.Image:
    """Jede Sekunde ein anderes Motiv, darin langsame Bewegung."""
    rng = np.random.default_rng((seed, int(second)))
    motif = Image.fromarray(rng.integers(0, 255, (9, 14), dtype=np.uint8)).resize((480, 320), 3)
    left = int(second % 1 * 40)
    return motif.crop((left, 0, left + 400, 320)).convert("RGB")


def make(path, length=12.0, start=0.0, seed=1, size=(320, 240), rate=20, other_after=None, codec="libx264"):
    with av.open(str(path), "w") as container:
        stream = container.add_stream(codec, rate=rate)
        context = stream.codec_context
        context.width, context.height, context.pix_fmt, context.gop_size = *size, "yuv420p", 60
        for i in range(int((length - start) * rate)):
            time = start + i / rate
            changed = other_after is not None and time >= other_after
            image = scene(time, seed + 100 if changed else seed).resize(size)
            container.mux(stream.encode(av.VideoFrame.from_image(image)))
        container.mux(stream.encode())
    return str(path)


def search(catalog, cancelled=lambda: False):  # noqa: F811
    return duplicates.find_similar(catalog, lambda *_: None, cancelled)


@pytest.fixture
def library(tmp_path, catalog):  # noqa: F811
    root = tmp_path / "lib"
    root.mkdir()
    catalog.add_root(str(root))
    return root, lambda: indexer.run(catalog, tmp_path / "m", lambda *_: None, lambda: False)


def test_similar_videos(catalog, library):  # noqa: F811
    root, index = library
    original = make(root / "a.mp4")
    same = [original, make(root / "b klein.mp4", size=(160, 120), rate=15, codec="mpeg4"),
            make(root / "c vorn gekürzt.mp4", start=0.7), make(root / "d hinten gekürzt.mp4", length=8),
            str(shutil.copy(original, root / "e kopie.mp4"))]
    make(root / "f anderes ende.mp4", other_after=5)
    make(root / "g kurzer ausschnitt.mp4", length=3)
    make(root / "h fremd.mp4", seed=7)
    index()
    assert search(catalog) == [same]
    assert duplicates.find_identical(catalog, lambda *_: None, lambda: False).groups == [[original, same[-1]]]
    catalog.keep_all(same)
    assert search(catalog) == []


def test_video_prints_are_kept_and_renewed(catalog, library, monkeypatch):  # noqa: F811
    root, index = library
    paths = [make(root / "a.mp4"), make(root / "b.mp4", size=(160, 120))]
    index()
    assert search(catalog, lambda: True) is None
    assert search(catalog) == [paths]
    read = []
    real = videos.keyframes
    monkeypatch.setattr(videos, "keyframes", lambda p, c: (read.append(p), real(p, c))[1])
    assert search(catalog) == [paths] and not read
    make(root / "b.mp4", seed=5)  # Inhalt ersetzt
    index()
    assert search(catalog) == [] and read == [paths[1]]


def test_broken_black_and_photo(catalog, library):  # noqa: F811
    root, index = library
    (root / "defekt.mp4").write_bytes(b"kein Video")
    for name in ("schwarz 1.mp4", "schwarz 2.mp4"):
        with av.open(str(root / name), "w") as container:
            stream = container.add_stream("mpeg4", rate=10)
            stream.codec_context.width, stream.codec_context.height, stream.codec_context.pix_fmt = 160, 120, "yuv420p"
            for _ in range(30):
                container.mux(stream.encode(av.VideoFrame.from_image(Image.new("RGB", (160, 120)))))
            container.mux(stream.encode())
    formats.load(make(root / "film.mp4")).save(root / "standbild.png")
    index()
    assert search(catalog) == []  # Schwarz sagt nichts aus, Fotos und Videos bleiben getrennt


def test_long_videos_are_sampled_coarser(tmp_path, monkeypatch):
    path = make(tmp_path / "a.mp4")
    monkeypatch.setattr(videos, "_MAX_SAMPLES", 30)
    coarse = videos.fingerprint(path)
    monkeypatch.setattr(videos, "_SEEK_STEP", 0.2)
    jumping = videos.fingerprint(path)
    monkeypatch.undo()
    fine = videos.fingerprint(path)
    assert len(coarse) < len(fine) / 3
    assert videos.similar(coarse, fine) and videos.similar(jumping, fine)


def test_longer_video_is_recommended(tmp_path):
    files = [duplicates.read_details(p) for p in (
        make(tmp_path / "kurz.mp4", start=1, size=(640, 480)), make(tmp_path / "lang.mp4"))]
    advice = duplicates.recommend(files)
    assert advice.best == 1 and "längeres Video" in advice.reasons
    assert "die Videos sind verschieden lang" in advice.doubts
    assert duplicates.is_shorter(files[0], files) and not duplicates.is_shorter(files[1], files)
