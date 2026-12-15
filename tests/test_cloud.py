import json
import os
import pathlib
import sys
import textwrap

import pytest

from dip_workbench import cloud


def fake_rclone(tmp_path, body: str) -> str:
    """Ersatz für rclone: ein kleines Python-Programm, das die Antworten von rclone nachahmt."""
    number = len(list(tmp_path.glob("rclone*.py")))
    program = tmp_path / f"rclone{number}.py"
    program.write_text("import json, sys, time, shutil, pathlib\nargs = sys.argv[1:]\n" + textwrap.dedent(body))
    script = tmp_path / f"rclone{number}"
    # Über die Shell, weil der Pfad zu Python Leerzeichen enthalten kann
    script.write_text(f'#!/bin/sh\nexec "{sys.executable}" "{program}" "$@"\n')
    os.chmod(script, 0o755)
    return str(script)


def test_split_target():
    known = ["pcloud", "mein drive"]
    assert cloud.split("pcloud:Fotos/Urlaub/", known) == ("pcloud", "Fotos/Urlaub")
    assert cloud.split("pcloud:", known) == ("pcloud", "")
    assert cloud.split("mein drive:x", known) == ("mein drive", "x")
    assert cloud.split("dropbox:Fotos", known) is None
    assert cloud.split("/Users/ich/Bilder", known) is None


def test_remotes(tmp_path):
    rclone = fake_rclone(tmp_path, """
        print(json.dumps([{"name": "pcloud", "type": "pcloud"}, {"name": "nas", "type": "sftp"}]))
    """)
    assert cloud.remotes(rclone) == ["pcloud", "nas"]
    broken = fake_rclone(tmp_path, "print('kaputt')")
    assert cloud.remotes(broken) == []


def test_upload_reports_progress_and_copies(tmp_path):
    rclone = fake_rclone(tmp_path, """
        if args[0] == "lsf":
            sys.exit(0)
        source, target = pathlib.Path(args[1]), pathlib.Path(args[2])
        total = sum(f.stat().st_size for f in source.rglob("*") if f.is_file())
        print(json.dumps({"level": "notice", "stats": {"bytes": total // 2, "totalBytes": total}}), file=sys.stderr)
        shutil.copytree(source, target, dirs_exist_ok=True)
        print(json.dumps({"level": "notice", "stats": {"bytes": total, "totalBytes": total}}), file=sys.stderr)
    """)
    source = tmp_path / "export"
    (source / "Album").mkdir(parents=True)
    (source / "Album" / "a.jpg").write_bytes(b"x" * 100)
    seen = []
    assert cloud.upload(rclone, source, str(tmp_path / "ziel"), lambda done, total: seen.append((done, total)))
    assert (tmp_path / "ziel" / "Album" / "a.jpg").read_bytes() == b"x" * 100
    assert seen == [(50, 100), (100, 100)]


def test_upload_error_and_cancel(tmp_path):
    failing = fake_rclone(tmp_path, """
        if args[0] == "lsf":
            sys.exit(0)
        print(json.dumps({"level": "error", "msg": "Anmeldung abgelaufen"}), file=sys.stderr)
        sys.exit(1)
    """)
    with pytest.raises(RuntimeError, match="Anmeldung abgelaufen"):
        cloud.upload(failing, tmp_path, "pcloud:x", lambda *_: None)
    slow = fake_rclone(tmp_path, "if args[0] != 'lsf': time.sleep(30)")
    assert cloud.upload(slow, tmp_path, "pcloud:x", lambda *_: None, cancelled=lambda: True) is False


def test_upload_never_replaces_files_at_the_target(tmp_path):
    """Was am Ziel schon liegt, bleibt; neue Dateien mit gleichem Namen bekommen „ (2)“ wie beim Export."""
    rclone = fake_rclone(tmp_path, """
        if args[0] == "lsf":
            if not pathlib.Path(args[3]).exists():
                print("NOTICE: Failed to lsf: error in ListJSON: directory not found", file=sys.stderr)
                sys.exit(3)
            for f in sorted(pathlib.Path(args[3]).rglob("*")):
                if f.is_file():
                    print(f.relative_to(args[3]).as_posix())
            sys.exit(0)
        assert "--ignore-existing" in args
        shutil.copytree(args[1], args[2], dirs_exist_ok=True)
    """)
    target = tmp_path / "ziel"
    first = tmp_path / "erster"
    (first / "Album").mkdir(parents=True)
    (first / "Album" / "a.jpg").write_bytes(b"alt")
    (first / "b.jpg").write_bytes(b"alt")
    assert cloud.upload(rclone, first, str(target), lambda *_: None)  # Ordner gab es noch nicht
    second = tmp_path / "zweiter"
    (second / "Album").mkdir(parents=True)
    (second / "Album" / "a.jpg").write_bytes(b"neu")
    (second / "b.jpg").write_bytes(b"neu")
    (second / "c.jpg").write_bytes(b"neu")
    assert cloud.upload(rclone, second, str(target), lambda *_: None)
    assert (target / "Album" / "a.jpg").read_bytes() == b"alt"
    assert (target / "Album" / "a (2).jpg").read_bytes() == b"neu"
    assert (target / "b.jpg").read_bytes() == b"alt"
    assert (target / "b (2).jpg").read_bytes() == b"neu"
    assert (target / "c.jpg").read_bytes() == b"neu"


def test_link(tmp_path):
    rclone = fake_rclone(tmp_path, "print('https://example.com/geteilt')")
    assert cloud.link(rclone, "pcloud:Fotos") == "https://example.com/geteilt"
    refusing = fake_rclone(tmp_path, """
        print("2026/12/15 NOTICE: Failed to link: doesn't support public links", file=sys.stderr)
        sys.exit(1)
    """)
    with pytest.raises(RuntimeError, match="public links"):
        cloud.link(refusing, "nas:x")


SETUP = """
    log = pathlib.Path(__file__).with_suffix(".log")
    with log.open("a") as f:
        f.write(json.dumps(args) + "\\n")
    store = pathlib.Path(__file__).with_suffix(".json")
    remotes = json.loads(store.read_text()) if store.exists() else {}
    if args[0] == "obscure":
        print("X" + sys.stdin.read()[::-1])
    elif args[:2] == ["config", "create"]:
        if args[3] == "pcloud":
            time.sleep(30)  # wartet auf die Anmeldung im Browser
        if "host=kaputt" in args:
            print("2026/12/15 12:00:00 CRITICAL: Failed to create: kaputt", file=sys.stderr)
            sys.exit(1)
        remotes[args[2]] = args[3]
        store.write_text(json.dumps(remotes))
    elif args[:2] == ["config", "delete"]:
        remotes.pop(args[2], None)
        store.write_text(json.dumps(remotes))
    elif args[0] == "listremotes":
        print(json.dumps([{"name": n, "type": t} for n, t in remotes.items()]))
    elif args[0] == "lsf":
        if args[4] == "aus:":
            print("2026/12/15 12:00:00 ERROR : Verbindung abgelehnt", file=sys.stderr)
            sys.exit(1)
"""


def calls(rclone):
    """Aufrufe des Ersatz-rclone, je als Liste der Argumente."""
    log = pathlib.Path(rclone).with_suffix(".log")
    return [json.loads(line) for line in log.read_text().splitlines()]


def test_create_ftp_with_hidden_password(tmp_path):
    rclone = fake_rclone(tmp_path, SETUP)
    ftp = next(p for p in cloud.PROVIDERS if p.key == "ftp")
    assert cloud.suggest_name(ftp, {}) == "ftp"
    assert cloud.create(rclone, "ftp", ftp, {"host": " ftp.example.com ", "port": "21", "user": "ich",
                                             "pass": "geheim", "explicit_tls": "true"})
    assert cloud.remote_types(rclone) == {"ftp": "ftp"}
    assert cloud.suggest_name(ftp, {"ftp": "ftp"}) == "ftp2"
    create = next(c for c in calls(rclone) if c[:2] == ["config", "create"])
    assert create == ["config", "create", "ftp", "ftp", "host=ftp.example.com", "port=21", "user=ich",
                      "pass=Xmieheg", "explicit_tls=true", "--no-obscure"]
    assert not any("geheim" in arg for c in calls(rclone) for arg in c)  # nie im Klartext als Argument
    cloud.check(rclone, "ftp")
    cloud.delete(rclone, "ftp")
    assert cloud.remotes(rclone) == []


def test_create_errors_and_cancel(tmp_path):
    rclone = fake_rclone(tmp_path, SETUP)
    ftp = next(p for p in cloud.PROVIDERS if p.key == "ftp")
    with pytest.raises(RuntimeError) as error:
        cloud.create(rclone, "x", ftp, {"host": "kaputt"})
    assert str(error.value) == "Failed to create: kaputt"
    pcloud = next(p for p in cloud.PROVIDERS if p.key == "pcloud")
    assert cloud.create(rclone, "wolke", pcloud, {}, cancelled=lambda: True) is False
    assert ["config", "delete", "wolke"] in calls(rclone)  # nichts Halbes bleibt zurück
    with pytest.raises(RuntimeError, match="Verbindung abgelehnt"):
        cloud.check(rclone, "aus")


def test_name_problem():
    assert cloud.name_problem("mein-ftp_2.x", {"pcloud": ""}) == ""
    assert cloud.name_problem("pcloud", {"pcloud": ""})
    for bad in ("", "mit leer", "ümlaut", "a:b", "-x", "x" * 41):
        assert cloud.name_problem(bad, {}), bad
