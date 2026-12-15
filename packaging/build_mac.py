"""Baut dist/DIP Workbench.app samt Programmsymbol. Aufruf: uv run python packaging/build_mac.py"""

import os
import shutil
import subprocess
from pathlib import Path

os.environ["QT_QPA_PLATFORM"] = "offscreen"

from PySide6.QtGui import QGuiApplication  # noqa: E402

import licenses  # noqa: E402

from dip_workbench.ui.theme import draw_app_icon  # noqa: E402

root = Path(__file__).parent.parent
iconset = root / "build" / "DIP Workbench.iconset"
shutil.rmtree(iconset, ignore_errors=True)
iconset.mkdir(parents=True)
app = QGuiApplication([])
for size in (16, 32, 128, 256, 512):
    draw_app_icon(size).save(str(iconset / f"icon_{size}x{size}.png"))
    draw_app_icon(2 * size).save(str(iconset / f"icon_{size}x{size}@2x.png"))
subprocess.run(["iconutil", "-c", "icns", iconset, "-o", root / "build" / "DIP Workbench.icns"], check=True)
subprocess.run(["pyinstaller", "--noconfirm", "--distpath", root / "dist", "--workpath", root / "build",
                root / "packaging" / "dip_workbench.spec"], check=True, cwd=root)
shutil.rmtree(root / "dist" / "DIP Workbench", ignore_errors=True)  # Zwischenstand, steckt in der App

# Welche Teile in der App stecken, steht erst jetzt fest. Danach neu signieren, weil sich der Inhalt ändert.
bundle = root / "dist" / "DIP Workbench.app"
text, missing = licenses.collect(bundle, licenses.modules(root / "build" / "dip_workbench" / "PYZ-00.toc"))
(bundle / "Contents" / "Resources" / "dip_workbench" / "licenses.txt").write_text(text)
subprocess.run(["codesign", "--force", "--sign", "-", bundle], check=True)
subprocess.run(["codesign", "--verify", "--deep", bundle], check=True)
if missing:
    print("Vor dem Veröffentlichen ergänzen, Lizenztext fehlt:", ", ".join(missing))
print("Fertig:", root / "dist" / "DIP Workbench.app")
