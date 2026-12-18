"""Hält die Regeln aus docs/layout-regeln.md ein."""

import ast
import re
from pathlib import Path

import pytest

from dip_workbench.ui import theme

UI = Path(theme.__file__).parent
FILES = sorted(p for p in UI.glob("*.py") if p.name != "theme.py")
# 0 und 1 (Rahmen), 2 (eng zusammengehörige Teile), 3 (Innenrand der Umschaltleiste)
_FREE = {0, 1, 2, 3}
_SPACING = {"setSpacing", "addSpacing", "setContentsMargins", "setHorizontalSpacing", "setVerticalSpacing"}


def _luminance(color: str) -> float:
    parts = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    r, g, b = (c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in parts)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a: str, b: str) -> float:
    light, dark = sorted((_luminance(a), _luminance(b)), reverse=True)
    return (light + 0.05) / (dark + 0.05)


@pytest.mark.parametrize("path", FILES, ids=lambda p: p.name)
def test_only_theme_values(path):
    """Abstände, Farben und Schriftgrößen kommen aus theme.py. Ausnahme: „# Layout: Grund“ in der Zeile."""
    source = path.read_text()
    lines = source.splitlines()
    wrong = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) \
                and re.fullmatch(r"#[0-9a-fA-F]{3,8}", node.value):
            wrong.append((node.lineno, f"Farbe {node.value}"))
        if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)):
            continue
        name = node.func.attr
        if name in ("setPixelSize", "setPointSize") and not isinstance(node.args[0], ast.Name):
            wrong.append((node.lineno, name))
        if name in _SPACING:
            for value in node.args:
                free = isinstance(value, ast.Constant) and value.value in _FREE
                if not free and not isinstance(value, ast.Name):
                    wrong.append((node.lineno, f"{name}({ast.unparse(value)})"))
    wrong = [f"{path.name}:{line} {what}" for line, what in wrong if "# Layout: " not in lines[line - 1]]
    assert not wrong, "\n".join(wrong)


def test_text_is_readable():
    assert theme.LIGHT.keys() == theme.DARK.keys()
    for colors in (theme.LIGHT, theme.DARK):
        for ground in ("canvas", "chrome", "raised", "hover"):
            for text in ("text", "muted", "error"):
                assert contrast(colors[text], colors[ground]) >= 4.5, (text, ground)
        assert contrast(colors["text"], colors["select"]) >= 4.5
        assert contrast(colors["on_ink"], colors["ink"]) >= 4.5


def test_controls_share_one_height(app):
    from PySide6.QtWidgets import QComboBox, QDoubleSpinBox, QLineEdit, QPushButton, QSpinBox

    from dip_workbench.ui.widgets import IconButton
    theme.theme.install("light")
    for widget in (QPushButton("Text"), QLineEdit(), QComboBox(), QSpinBox(), QDoubleSpinBox(), IconButton("folder", "x")):
        widget.ensurePolished()
        assert widget.sizeHint().height() == theme.CONTROL or widget.height() == theme.CONTROL, type(widget)


def test_dialogs_fit_and_show_all_text(app, tmp_path):
    from PySide6.QtCore import QSettings
    from PySide6.QtWidgets import QCheckBox, QLabel

    from dip_workbench.catalog import Catalog
    from dip_workbench.ui.backup_dialogs import BackupDialog
    from dip_workbench.ui.common import Tasks
    from dip_workbench.ui.dialogs import RenameDialog
    from dip_workbench.ui.organize_dialog import OrganizeDialog
    from dip_workbench.ui.workflow_rules import TargetsDialog
    from dip_workbench.ui.export_dialog import ExportDialog
    from dip_workbench.ui.print_dialog import PrintView
    from dip_workbench.ui.widgets import ElidedLabel
    from test_core import photo
    theme.theme.install("light")
    tasks = Tasks(app)
    settings = QSettings(str(tmp_path / "s.ini"), QSettings.Format.IniFormat)
    image, catalog = photo(tmp_path / "a.jpg"), Catalog(tmp_path / "catalog.db")
    album = catalog.create_album("Ein Album")
    for name in ("film.mp4", "scan.tif", "x.raf"):
        (tmp_path / name).write_bytes(b"nur der Name")
    catalog.add_to_album(album, [image, str(tmp_path / "film.mp4"), str(tmp_path / "scan.tif"), str(tmp_path / "x.raf")])
    for dialog in (RenameDialog([image], tasks, settings), OrganizeDialog([image], [], tasks, settings),
                   TargetsDialog(str(tmp_path), ((image, str(tmp_path / "2024" / "a.jpg")),)),
                   BackupDialog(catalog, settings, tasks),
                   ExportDialog(tasks, settings, paths=[image]), ExportDialog(tasks, settings, paths=[image, image]),
                   ExportDialog(tasks, settings, catalog=catalog, chosen=(album,)),
                   PrintView(catalog.album_paths(album) + [str(tmp_path / "fehlt.jpg")], tasks, settings)):
        kind = type(dialog)
        dialog.show()
        app.processEvents()
        assert dialog.height() <= 720, kind  # passt auf einen kleinen Laptop
        for label in dialog.findChildren(QLabel):
            if label.isVisible() and not label.wordWrap() and not isinstance(label, ElidedLabel):
                assert label.width() >= label.sizeHint().width(), label.text()
            if label.isVisible() and label.wordWrap():
                assert label.height() >= label.heightForWidth(label.width()), label.text()
        for box in dialog.findChildren(QCheckBox):
            assert not box.isVisible() or box.width() >= box.sizeHint().width(), box.text()
        if kind is ExportDialog:
            assert dialog._metadata.isVisible() and dialog._gps.isVisible()
        dialog.close()
    tasks.shutdown()
    catalog.close()
