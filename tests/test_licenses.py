"""Lizenzen der App: jede mitgelieferte Bibliothek ist erfasst, das Fenster zeigt den Text."""

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "packaging"))
import licenses  # noqa: E402


def test_collects_texts_and_names_gaps(tmp_path, monkeypatch):
    for name in ("libx264.165.dylib", "libavif.16.dylib", "libavcodec.63.dylib", "libfribidi.0.dylib"):
        (tmp_path / name).touch()
    text, missing = licenses.collect(tmp_path, {"PIL"})
    assert "- libavif: BSD" in text and "- x264: GPL 2.0 oder neuer" in text and missing == []
    assert text.count("GNU GENERAL PUBLIC LICENSE") >= 2 and "FFmpeg, FriBidi" in text
    monkeypatch.setitem(licenses._LIBRARIES, "libneu", ("Neu", "MIT", "gibt-es-nicht.txt"))
    (tmp_path / "libneu.1.dylib").touch()
    assert licenses.collect(tmp_path, set())[1] == ["Neu"]
    (tmp_path / "libfremd.dylib").touch()
    with pytest.raises(SystemExit, match="libfremd"):
        licenses.collect(tmp_path, set())


def test_license_window(app):
    from dip_workbench.ui.dialogs import LicenseDialog, QPlainTextEdit
    dialog = LicenseDialog()
    text = dialog.findChild(QPlainTextEdit)
    assert text.isReadOnly() and "GNU GENERAL PUBLIC LICENSE" in text.toPlainText()


def test_sources_name_exact_versions():
    text = licenses.sources("9.9.9")
    assert "v9.9.9" in text and "qt-everywhere-src-6.12.1.tar.xz" in text and "{" not in text
    assert "ffmpeg-9.1.tar.xz" in text and "pyav-ffmpeg/tree/9.1-2" in text and "pillow_heif/tree/v1.9.0" in text
