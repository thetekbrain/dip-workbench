import subprocess

import pytest

from dip_workbench import apple_photos


class Run:
    """Statt osascript: merkt sich die Aufrufe, Fotos „übernimmt“ alles."""

    def __init__(self, returncode=0, stderr=""):
        self.calls, self.returncode, self.stderr = [], returncode, stderr

    def __call__(self, args, input, capture_output, text):
        self.calls.append(args)
        return subprocess.CompletedProcess(args, self.returncode, str(len(args) - 3), self.stderr)


def test_send_in_chunks_with_album(monkeypatch, tmp_path):
    run = Run()
    monkeypatch.setattr(subprocess, "run", run)
    files = [tmp_path / f"b{i}.jpg" for i in range(30)]
    seen = []
    count = apple_photos.send([(" Urlaub ", files), ("", files[:2])], lambda *a: seen.append(a))
    assert count == 32
    assert [call[:3] for call in run.calls] == [["osascript", "-", "Urlaub"], ["osascript", "-", "Urlaub"],
                                                ["osascript", "-", ""]]
    assert run.calls[0][3:] == [str(f) for f in files[:25]] and run.calls[1][3:] == [str(f) for f in files[25:]]
    assert seen == [(25, 32), (30, 32), (32, 32)]


def test_send_stops_when_cancelled(monkeypatch, tmp_path):
    run = Run()
    monkeypatch.setattr(subprocess, "run", run)
    assert apple_photos.send([("", [tmp_path / "a.jpg"])], cancelled=lambda: True) == 0
    assert not run.calls


def test_send_reports_missing_permission(monkeypatch, tmp_path):
    monkeypatch.setattr(subprocess, "run", Run(1, "execution error: Not authorized to send Apple events (-1743)"))
    with pytest.raises(RuntimeError, match="Automation"):
        apple_photos.send([("", [tmp_path / "a.jpg"])])
    monkeypatch.setattr(subprocess, "run", Run(1, "Fehler"))
    with pytest.raises(RuntimeError, match="Fehler"):
        apple_photos.send([("", [tmp_path / "a.jpg"])])


def test_accepts():
    assert apple_photos.accepts("a.JPG") and apple_photos.accepts("film.mov") and apple_photos.accepts("x.NEF")
    assert not apple_photos.accepts("seite.pdf") and not apple_photos.accepts("ebene.psd")


def test_only_on_the_mac(monkeypatch):
    monkeypatch.setattr(apple_photos.sys, "platform", "linux")
    assert not apple_photos.available()
