"""Wird von `test_i18n.py` mit DIP_WORKBENCH_LANG=en gestartet: öffnet alle Ansichten und sammelt deutsche Reste.

Ein eigener Prozess, weil die Sprache mit dem ersten Import feststeht.
"""

import json
import os
import re
import sys
import time
from pathlib import Path

from PIL import Image
from PySide6.QtCore import QLocale
from PySide6.QtGui import QAction
from PySide6.QtWidgets import (QAbstractButton, QApplication, QComboBox, QDialog, QGroupBox, QLabel, QLineEdit, QMenu,
                               QMessageBox, QTreeWidget, QTreeWidgetItemIterator, QWidget)

from dip_workbench import i18n
from dip_workbench.ui import dialogs
from dip_workbench.ui.backup_dialogs import BackupDialog
from dip_workbench.ui.export_dialog import ExportDialog
from dip_workbench.ui.main_window import MainWindow
from dip_workbench.ui.organize_dialog import OrganizeDialog
from dip_workbench.ui.print_dialog import PrintView

_GERMAN = re.compile(r"[äöüßÄÖÜ„]|\b(und|oder|der|die|das|nicht|kein\w*|mit|von|Datei\w*|Ordner|Bilder|Bild|Suche|Alle|"
                     r"Ort|Orte|Tag|Jahr|Karte|Person\w+|Schlagw\w+|Sammlung\w*|Typ|Farbe|Abbrechen|Ansicht)\b")
work = Path(sys.argv[1])
found, checked = set(), set()


def wait(condition, seconds=10):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        app.processEvents()
        if condition():
            return
        time.sleep(0.01)
    raise AssertionError("Zeit abgelaufen")


def texts(widget: QWidget):
    for child in (widget, *widget.findChildren(QWidget)):
        yield child.toolTip()
        if isinstance(child, (QLabel, QAbstractButton)):
            yield child.text()
        if isinstance(child, QGroupBox):
            yield child.title()
        if isinstance(child, QLineEdit):
            yield child.placeholderText()
        if isinstance(child, QComboBox):
            yield from (child.itemText(i) for i in range(child.count()))
        if isinstance(child, QDialog):
            yield child.windowTitle()
        if isinstance(child, QTreeWidget):
            iterator = QTreeWidgetItemIterator(child)
            while item := iterator.value():
                yield item.text(0)
                iterator += 1
    yield from (action.text() for action in widget.findChildren(QAction))
    yield from (menu.title() for menu in widget.findChildren(QMenu))


def check(widget: QWidget) -> None:
    app.processEvents()
    for text in filter(None, texts(widget)):
        checked.add(text)
        if text != "Deutsch" and _GERMAN.search(text.replace(str(work), "")):
            found.add(text)


app = QApplication([])
QLocale.setDefault(QLocale(QLocale.Language.English))
for name in ("question", "information", "warning"):
    setattr(QMessageBox, name, lambda parent, title, text, *rest: (
        checked.update((title, text)), QMessageBox.StandardButton.No)[1])
pictures = work / "pics"
pictures.mkdir()
for number in range(3):
    exif = Image.Exif()
    exif[271], exif[272] = "FUJIFILM", "X-T5"
    exif.get_ifd(0x8769)[36867] = f"2024:05:1{number} 14:30:00"
    exif.get_ifd(0x8769)[33437] = 2.8
    Image.effect_noise((400, 300), 40 + 20 * number).convert("RGB").save(pictures / f"IMG_{number}.jpg", exif=exif)
(pictures / "IMG_0 copy.jpg").write_bytes((pictures / "IMG_0.jpg").read_bytes())
Image.new("RGB", (60, 40), "red").save(pictures / "IMG-20240820-WA0001.jpg")

window = MainWindow(work / "data", work / "cache")
window.resize(1280, 740)
window.show()
check(window)
window._include_folder(str(pictures))
wait(lambda: not window._indexing and window.model.rowCount() == 5)
one, two = str(pictures / "IMG_0.jpg"), str(pictures / "IMG_1.jpg")
window.catalog.save_place(window.catalog.ensure(one), "Munich", "Bavaria", "Deutschland")
album = window.catalog.create_album("Trip")
window._add_to_album(album, [one])
window._load_library_tree()
check(window)
wide = window.minimumSizeHint().width()
hint = all(f.fontMetrics().horizontalAdvance(f.placeholderText()) < f.width() - 48
           for f in (window._filter, window._search))
iterator = QTreeWidgetItemIterator(window._library)
views = []
while entry := iterator.value():
    views.append(tuple(entry.data(0, 0x0100)))
    iterator += 1
for view in (*views, ("album", window.catalog.create_album("Empty"), "Empty")):
    if view[0] in ("explore", "cleanup", "folders", "drive", "albums", "places", "cameras", "timeline"):
        continue
    window.show_library(view)
    end = time.monotonic() + 0.25
    while time.monotonic() < end:
        app.processEvents()
    check(window)
    checked.add(window.grid.empty_text)
    if _GERMAN.search(window.grid.empty_text):
        found.add(window.grid.empty_text)
window.show_library(("all",))
wait(lambda: window.model.rowCount() == 5)
for paths in ([one], [one, two]):
    window.info_panel.show_paths(paths)
    wait(lambda: not window.tasks._open if hasattr(window.tasks, "_open") else True)
    end = time.monotonic() + 0.3
    while time.monotonic() < end:
        app.processEvents()
    check(window)
window.open_viewer(one)
check(window)
window.close_viewer()
window._side_choice.button(0).click()
check(window)
window.review.set_groups([[one, two]])
window.pages.setCurrentWidget(window.review)
wait(lambda: window.review.cards)
check(window)

too_small = []
for make in (lambda: ExportDialog(window.tasks, window.settings, window, [one, two]),
             lambda: ExportDialog(window.tasks, window.settings, window, [one]),
             lambda: ExportDialog(window.tasks, window.settings, window, catalog=window.catalog, chosen=(album,)),
             lambda: PrintView([one, two], window.tasks, window.settings, window),
             lambda: dialogs.RenameDialog([one, two], window.tasks, window.settings, window),
             lambda: OrganizeDialog([one, two], window.catalog.roots(), window.tasks, window.settings, window),
             lambda: dialogs.DateDialog([str(pictures / "IMG-20240820-WA0001.jpg")], window.catalog, window.tasks,
                                        window),
             lambda: dialogs.LibraryDialog(window.catalog, window),
             lambda: dialogs.DownloadDialog(work / "data" / "models", window.tasks, window),
             lambda: BackupDialog(window.catalog, window.settings, window.tasks, window)):
    dialog = make()
    if isinstance(dialog, PrintView):  # eine Seite im Hauptfenster, so groß wie dieses
        dialog.resize(1280, 800)
    dialog.show()
    end = time.monotonic() + 0.3
    while time.monotonic() < end:
        app.processEvents()
    check(dialog)
    for label in dialog.findChildren(QLabel):
        if label.isVisible() and label.wordWrap() and label.height() < label.heightForWidth(label.width()):
            too_small.append(label.text())
    for button in dialog.findChildren(QAbstractButton):
        if button.isVisible() and button.width() < button.minimumSizeHint().width():
            too_small.append(button.text())
    if isinstance(dialog, dialogs.RenameDialog):
        template = dialog._template.currentText()
    dialog.close()
print(json.dumps({"found": sorted(found), "missing": sorted(i18n.missing), "checked": len(checked), "wide": wide,
                  "hint": hint, "cut": too_small, "template": template,
                  "places": [v for v in texts(window._library) if v in ("Germany", "Deutschland")]}))
sys.stdout.flush()
os._exit(0)
