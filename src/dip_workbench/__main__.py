"""Programmstart."""

from __future__ import annotations

import argparse
import logging
import os
import signal
import sys
from pathlib import Path


def _catalog_dir(settings, data_dir: Path, cache_dir: Path, development: bool) -> tuple[Path, bool]:
    """(Katalogordner, ob er in den Einstellungen steht). Zieht den Katalog beim ersten Start einmal um."""
    from . import catalog_folder
    if stored := settings.value(catalog_folder.KEY, ""):
        return Path(stored), True
    if development:  # mit --data-dir bleibt alles in dem Ordner
        return data_dir, False
    folder = catalog_folder.default_folder()
    try:
        catalog_folder.adopt(data_dir, folder, cache_dir / "thumbs")
        folder.mkdir(parents=True, exist_ok=True)
    except Exception as error:  # etwa weil die App noch läuft: beim nächsten Start wieder versuchen
        logging.warning("Katalog nicht umgezogen: %s", error)
        return data_dir, False
    settings.setValue(catalog_folder.KEY, str(folder))
    settings.sync()
    return folder, False


def main() -> int:
    parser = argparse.ArgumentParser(prog="dip-workbench", description="Bilder ansehen und sortieren")
    parser.add_argument("ordner", nargs="?", help="Ordner oder Datei, die beim Start geöffnet wird")
    parser.add_argument("--data-dir", type=Path, help="eigener Ort für Katalog, Modelle und Cache")
    args = parser.parse_args()
    logging.basicConfig(level=os.environ.get("DIP_WORKBENCH_LOG", "WARNING"))

    from PySide6.QtCore import QCoreApplication, QEvent, QLibraryInfo, QLocale, QSettings, QStandardPaths, QTranslator
    from PySide6.QtGui import QIcon
    from PySide6.QtWidgets import QApplication

    from . import backup, catalog_folder, i18n
    QCoreApplication.setApplicationName("DIP Workbench")
    locations = QStandardPaths.StandardLocation
    data_dir = args.data_dir or backup.adopt(Path(QStandardPaths.writableLocation(locations.AppDataLocation)))
    cache_dir = (args.data_dir / "cache" if args.data_dir
                 else backup.adopt(Path(QStandardPaths.writableLocation(locations.CacheLocation))))
    data_dir.mkdir(parents=True, exist_ok=True)
    settings = QSettings(str(data_dir / "settings.ini"), QSettings.Format.IniFormat)
    catalog_dir, chosen = _catalog_dir(settings, data_dir, cache_dir, args.data_dir is not None)
    if "DIP_WORKBENCH_LANG" not in os.environ:
        i18n.language = i18n.choose(settings, data_dir, QLocale.system().uiLanguages())

    # Erst jetzt: Manche Texte stehen schon beim Laden der Module fest
    from .ui.main_window import MainWindow
    from .ui.theme import draw_app_icon
    from .ui.common import use_wide_colors

    class App(QApplication):
        """Nimmt auf dem Mac Dateien an, die der Finder oder das Dock übergibt."""

        window = None
        waiting = None

        def event(self, event) -> bool:
            if event.type() == QEvent.Type.FileOpen and event.file():
                if self.window:
                    self.window.open_path(event.file())
                else:
                    self.waiting = event.file()
                return True
            return super().event(event)

    use_wide_colors()  # vor der QApplication, sonst gilt es nicht für die Fenster
    app = App(sys.argv[:1])
    if not getattr(sys, "frozen", False):  # die fertige App bringt ihr Symbol selbst mit
        app.setWindowIcon(QIcon(draw_app_icon(512)))
    QLocale.setDefault(QLocale(QLocale.Language.English if i18n.language == "en" else QLocale.Language.German))
    translator = QTranslator(app)
    if i18n.language == "de" and translator.load("qtbase_de",
                                                 QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath)):
        app.installTranslator(translator)
    signal.signal(signal.SIGINT, signal.SIG_DFL)

    if chosen and not catalog_dir.is_dir():  # etwa ein externes Laufwerk, das nicht angeschlossen ist
        from .ui.catalog_dialogs import ask_unreachable
        catalog_dir = ask_unreachable(catalog_dir)
        if catalog_dir is None:
            return 0
        settings.setValue(catalog_folder.KEY, str(catalog_dir))
        settings.sync()
    window = MainWindow(data_dir, cache_dir, catalog_dir)
    if args.ordner:
        window.open_path(os.path.abspath(args.ordner))
    window.show()
    app.window = window
    if app.waiting:
        window.open_path(app.waiting)
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
