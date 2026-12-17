"""Stellt beim Bauen die Lizenzen aller Teile zusammen, die in der fertigen App stecken.

Texte kommen aus den installierten Paketen, der Rest liegt in packaging/licenses/. Kommt eine Bibliothek dazu, die
hier fehlt, bricht der Bau ab.
"""

import ast
import re
import sys
import sysconfig
from importlib.metadata import distribution, packages_distributions
from pathlib import Path

root = Path(__file__).parent.parent
_OWN = root / "packaging" / "licenses"

# Anfang des Dateinamens -> (Name, Lizenz, Datei in packaging/licenses oder Paket, dessen Text sie mit abdeckt)
_LIBRARIES = {
    "libav": ("FFmpeg", "LGPL 2.1 oder neuer, in der Fassung von PyAV mit GPL-Teilen", "LGPL-2.1.txt"),
    "libsw": ("FFmpeg", "LGPL 2.1 oder neuer, in der Fassung von PyAV mit GPL-Teilen", "LGPL-2.1.txt"),
    "libavif": ("libavif", "BSD", "pillow"), "libx264": ("x264", "GPL 2.0 oder neuer", "GPL-2.0.txt"),
    "libx265": ("x265", "GPL 2.0 oder neuer", "GPL-2.0.txt"), "libheif": ("libheif", "LGPL 3.0", "LGPL-3.0.txt"),
    "libde265": ("libde265", "LGPL 3.0", "LGPL-3.0.txt"), "libSvtAv1Enc": ("SVT-AV1", "BSD", "svt-av1.txt"),
    "libdav1d": ("dav1d", "BSD", "dav1d.txt"), "libfreetype": ("FreeType", "FreeType License", "freetype.txt"),
    "libfribidi": ("FriBidi", "LGPL 2.1 oder neuer", "LGPL-2.1.txt"),
    "libharfbuzz": ("HarfBuzz", "MIT", "harfbuzz.txt"), "libopus": ("Opus", "BSD", "opus.txt"),
    "libsharpyuv": ("libwebp", "BSD", "webp.txt"), "libwebp": ("libwebp", "BSD", "webp.txt"),
    "libunibreak": ("libunibreak", "zlib", "libunibreak.txt"), "libvmaf": ("VMAF", "BSD", "vmaf.txt"),
    "libvpx": ("libvpx", "BSD", "vpx.txt"), "libjasper": ("JasPer", "JasPer License 2.0", "jasper.txt"),
    "libjpeg": ("libjpeg-turbo", "IJG und BSD", "jpeg-turbo.txt"),
    "liblcms2": ("Little CMS", "MIT", "little-cms2.txt"), "libraw_r": ("LibRaw", "LGPL 2.1 oder CDDL 1.0", "rawpy"),
    "libpdfium": ("PDFium", "BSD und Apache 2.0", "pypdfium2"), "libonnxruntime": ("ONNX Runtime", "MIT", "onnxruntime"),
    "libpython": ("Python", "PSF License", "python"), "libtiff": ("libtiff", "libtiff", "pillow"),
    "libopenjp2": ("OpenJPEG", "BSD", "pillow"), "libbrotli": ("Brotli", "MIT", "pillow"),
    "liblzma": ("XZ Utils", "0BSD", "pillow"), "libpng": ("libpng", "libpng", "pillow"),
    "libxcb": ("libxcb", "MIT", "pillow"), "libXau": ("libXau", "MIT", "pillow"), "libz.": ("zlib-ng", "zlib", "pillow"),
    "libpyside6": ("Qt und Qt für Python", "LGPL 3.0", "LGPL-3.0.txt"),
    "libshiboken6": ("Qt und Qt für Python", "LGPL 3.0", "LGPL-3.0.txt"),
}
# Pakete ohne eigenen Text
_PACKAGES = {"shiboken6": "LGPL-3.0.txt", "tokenizers": "Apache-2.0.txt"}
# Fest in ein Paket eingebaute Bibliotheken, die keine eigene Datei mitbringen: Paket -> (Name, Lizenz, Text)
_BUNDLED = {"pillow-jxl-plugin": [("libjxl mit skcms und Brotli", "BSD und MIT", "libjxl.txt"),
                                  ("Highway", "Apache 2.0 oder BSD", "Apache-2.0.txt")]}
_INTRO = """DIP Workbench ist freie Software unter der GNU General Public License, Version 3 oder neuer. Es kommt ohne jede
Gewährleistung. Der vollständige Text steht als erster unten.

DIP Workbench is free software under the GNU General Public License, version 3 or later, without any warranty.

Qt steht unter der LGPL 3.0. Qt enthält Teile weiterer Projekte, aufgelistet unter
https://doc.qt.io/qt-6/licenses-used-in-qt.html

KI-Modelle, Ortsdaten und Kartenbilder gehören nicht zur App. Ihre Lizenzen stehen im Fenster „KI-Modelle und
Ortsdaten“. Die Gesichtsmodelle von InsightFace sind nur für nicht-kommerzielle Nutzung freigegeben.

In dieser App stecken:
"""


def _library(name: str) -> tuple[str, str, str]:
    """Der längste passende Anfang gilt, damit libavif nicht als FFmpeg zählt."""
    matches = [start for start in _LIBRARIES if name.startswith(start)]
    if not matches:
        raise SystemExit(f"Lizenz unbekannt: {name}. Bitte in packaging/licenses.py eintragen.")
    return _LIBRARIES[max(matches, key=len)]


def _package_text(name: str) -> str:
    files = [f for f in distribution(name).files or [] if re.search(r"licen[sc]e|copying|notice", f.name, re.I)
             and f.suffix in ("", ".txt", ".md", ".LibRaw", ".unicode", ".rst") or "BUILD_LICENSES" in str(f)]
    unused = ("android", "musl", "windows", "linux", "_vendor")
    return "\n\n".join(f.locate().read_text(errors="replace").strip() for f in sorted(files)
                       if not any(word in str(f).lower() for word in unused))


def collect(app: Path, modules: set[str]) -> tuple[str, list[str]]:
    """Text für das Lizenzfenster und die Teile, deren Text noch fehlt."""
    parts, texts, missing = {}, {}, []

    def add(name, license, source):
        parts[name] = license
        if source in texts:
            texts[source][0].append(name)
            return
        if source.endswith(".txt"):
            file = _OWN / source
            text = file.read_text() if file.exists() else ""
        elif source == "python":
            text = (Path(sysconfig.get_path("stdlib")) / "LICENSE.txt").read_text()
        else:
            text = _package_text(source)
        if text:
            texts[source] = [name], text
        else:
            missing.append(name)

    known = packages_distributions()
    for name in sorted({package for module in modules for package in known.get(module, ())}, key=str.lower):
        if name in ("dip-workbench", "pyinstaller") or name.startswith("PySide6"):
            continue  # Qt für Python zählt über seine Bibliotheken
        meta = distribution(name).metadata
        license = meta.get("License-Expression") or (meta.get("License") or "").strip().split("\n")[0]
        if not license or license.startswith("Copyright"):
            license = {"ExifRead": "BSD", "tokenizers": "Apache 2.0"}.get(name, "siehe unten")
        add(name, license, _PACKAGES.get(name, name))
        for bundled in _BUNDLED.get(name, ()):
            add(*bundled)
    for file in sorted(app.rglob("*.dylib")):
        if "/Qt/plugins/" not in str(file):
            add(*_library(file.name))
    listing = "\n".join(f"- {name}: {license}" for name, license in sorted(parts.items(), key=lambda p: p[0].lower()))
    blocks = [f"{'=' * 80}\nDIP Workbench\n{'=' * 80}\n\n{(root / 'LICENSE').read_text().strip()}"]
    blocks += [f"{'=' * 80}\n{', '.join(dict.fromkeys(names))}\n{'=' * 80}\n\n{text.strip()}"
               for names, text in texts.values()]
    version = distribution("dip-workbench").version
    blocks.insert(0, sources(version).strip())
    return f"{_INTRO}\n{listing}\n\n\n" + "\n\n\n".join(blocks) + "\n", sorted(set(missing))


# Für diese Fassungen stimmen die Adressen in quelltexte.txt. Ändert sich eine, die Adressen dort neu nachsehen
SOURCE_VERSIONS = {"PySide6": "6.12.1", "av": "19.1.0", "pillow-heif": "1.9.0", "rawpy": "0.28.0",
                   "pillow-jxl-plugin": "1.3.8"}
_FFMPEG = {"av": ("9.1", "9.1-2")}  # FFmpeg und die Marke der Bauanleitung pyav-ffmpeg je PyAV-Fassung


def sources(version: str) -> str:
    """Wo es den Quelltext der GPL- und LGPL-Teile gibt. Bricht ab, wenn sich ein Paket geändert hat."""
    changed = [f"{name} {distribution(name).version} statt {wanted}" for name, wanted in SOURCE_VERSIONS.items()
               if distribution(name).version != wanted]
    if changed:
        raise SystemExit("Quellangaben veraltet: " + ", ".join(changed) + ". packaging/quelltexte.txt anpassen.")
    qt = SOURCE_VERSIONS["PySide6"]
    ffmpeg, build = _FFMPEG["av"]
    return (root / "packaging" / "quelltexte.txt").read_text().format(
        version=version, qt=qt, qt_minor=qt.rsplit(".", 1)[0], av=SOURCE_VERSIONS["av"], ffmpeg=ffmpeg,
        ffmpeg_build=build, heif=SOURCE_VERSIONS["pillow-heif"], rawpy=SOURCE_VERSIONS["rawpy"],
        jxl=SOURCE_VERSIONS["pillow-jxl-plugin"])


def modules(table: Path) -> set[str]:
    """Oberste Namen aller Module, die PyInstaller aus Paketen eingesammelt hat.

    Die Liste als Python-Wert lesen: PyInstaller bricht lange Pfade an Leerzeichen um, etwa in „DIP Workbench“.
    """
    _, entries = ast.literal_eval(table.read_text())
    return {name.split(".")[0] for name, source, _ in entries if "site-packages" in (source or "")}


if __name__ == "__main__":
    text, gaps = collect(Path(sys.argv[1]), modules(root / "build" / "dip_workbench" / "PYZ-00.toc"))
    Path(sys.argv[2]).write_text(text)
    print(len(text), "Zeichen, Text fehlt:", gaps)
