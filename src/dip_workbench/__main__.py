"""Programmstart."""

from __future__ import annotations

import argparse
import logging
import os
import signal
import sys
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(prog="dip-workbench", description="Bilder ansehen und sortieren")
    parser.add_argument("ordner", nargs="?", help="Ordner oder Datei, die beim Start geöffnet wird")
    parser.add_argument("--data-dir", type=Path, help="eigener Ort für Katalog, Modelle und Cache")
    args = parser.parse_args()
    logging.basicConfig(level=os.environ.get("DIP_WORKBENCH_LOG", "WARNING"))

    from PySide6.QtCore import QCoreApplication, QEvent, QLibraryInfo, QLocale, QSettings, QStandardPaths, QTranslator
    from PySide6.QtGui import QIcon
    from PySide6.QtWidgets import QApplication

    from . import backup, i18n
    QCoreApplication.setApplicationName("DIP Workbench")
    locations = QStandardPaths.StandardLocation
    data_dir = args.data_dir or backup.adopt(Path(QStandardPaths.writableLocation(locations.AppDataLocation)))
    cache_dir = (args.data_dir / "cache" if args.data_dir
                 else backup.adopt(Path(QStandardPaths.writableLocation(locations.CacheLocation))))
    if "DIP_WORKBENCH_LANG" not in os.environ:
        settings = QSettings(str(data_dir / "settings.ini"), QSettings.Format.IniFormat)
        i18n.language = i18n.choose(settings, data_dir, QLocale.system().uiLanguages())

    # Erst jetzt: Manche Texte stehen schon beim Laden der Module fest
    from .ui.main_window import MainWindow
    from .ui.theme import draw_app_icon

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

    app = App(sys.argv[:1])
    if not getattr(sys, "frozen", False):  # die fertige App bringt ihr Symbol selbst mit
        app.setWindowIcon(QIcon(draw_app_icon(512)))
    QLocale.setDefault(QLocale(QLocale.Language.English if i18n.language == "en" else QLocale.Language.German))
    translator = QTranslator(app)
    if i18n.language == "de" and translator.load("qtbase_de",
                                                 QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath)):
        app.installTranslator(translator)
    signal.signal(signal.SIGINT, signal.SIG_DFL)

    window = MainWindow(data_dir, cache_dir)
    if args.ordner:
        window.open_path(os.path.abspath(args.ordner))
    window.show()
    app.window = window
    if app.waiting:
        window.open_path(app.waiting)
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
