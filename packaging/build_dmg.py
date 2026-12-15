"""Packt dist/DIP Workbench.app in ein Abbild zum Weitergeben. Aufruf: uv run python packaging/build_dmg.py"""

import hashlib
import plistlib
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import licenses  # noqa: E402

root = Path(__file__).parent.parent
app = root / "dist" / "DIP Workbench.app"
version = plistlib.loads((app / "Contents" / "Info.plist").read_bytes())["CFBundleShortVersionString"]
if f'version = "{version}"' not in (root / "pyproject.toml").read_text():
    raise SystemExit(f"Die gebaute App ist {version}, im Projekt steht eine andere Version. Erst neu bauen.")
target = root / "dist" / f"DIP-Workbench-{version}.dmg"
with tempfile.TemporaryDirectory() as folder:
    subprocess.run(["ditto", app, Path(folder) / "DIP Workbench.app"], check=True)
    (Path(folder) / "Programme").symlink_to("/Applications")
    subprocess.run(["ditto", root / "LICENSE", Path(folder) / "LICENSE.txt"], check=True)
    # Steht direkt neben der App, so verlangen es GPL und LGPL der mitgelieferten Teile
    (Path(folder) / "Quelltexte.txt").write_text(licenses.sources(version))
    subprocess.run(["hdiutil", "create", "-volname", f"DIP Workbench {version}", "-srcfolder", folder, "-format", "ULFO",
                    "-ov", target], check=True)
print("Fertig:", target)
checksum = hashlib.sha256(target.read_bytes()).hexdigest()
# So liest es `shasum -a 256 -c`. Gehört neben das Abbild zu den Releases
target.with_name(target.name + ".sha256").write_text(f"{checksum}  {target.name}\n")
print("SHA-256:", checksum)
