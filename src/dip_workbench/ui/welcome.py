"""Begrüßung, solange noch kein Ordner in der Bibliothek ist."""

from __future__ import annotations

from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from ..i18n import tr
from .theme import GAP, PAD, ROW
from .widgets import role


class WelcomePage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        title = role(QLabel(tr("Welcher Ordner soll in die Bibliothek?")), "title")
        text = QLabel(tr("Wähle den Ordner mit deinen Fotos und Videos. Alle Unterordner gehören dazu, weitere "
                      "Ordner kannst du später ergänzen. Danach findest du deine Aufnahmen hier nach Datum, "
                      "Ort und Schlagwort."), wordWrap=True)
        promise = role(QLabel(tr("Deine Dateien bleiben, wo sie sind. DIP Workbench kopiert und verändert dabei nichts."),
                              wordWrap=True), "muted")
        self.add = QPushButton(tr("Ordner hinzufügen …"))
        self.add.setDefault(True)
        self.browse = QPushButton(tr("Nur Ordner ansehen"))
        self.browse.setToolTip(tr("Ohne Bibliothek durch die Ordner blättern"))
        buttons = QHBoxLayout()
        buttons.setSpacing(GAP)
        buttons.addWidget(self.add)
        buttons.addWidget(self.browse)
        buttons.addStretch(1)
        block = QWidget()
        block.setFixedWidth(460)
        column = QVBoxLayout(block)
        column.setContentsMargins(0, 0, 0, 0)
        column.setSpacing(ROW)
        column.addWidget(title)
        column.addWidget(text)
        column.addWidget(promise)
        column.addSpacing(ROW)
        column.addLayout(buttons)
        # Ohne Ausrichtung in der Mitte: Sonst rechnet Qt umbrochene Zeilen nicht mit
        middle = QHBoxLayout()
        middle.addStretch(1)
        middle.addWidget(block)
        middle.addStretch(1)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(PAD, PAD, PAD, PAD)
        layout.addStretch(2)
        layout.addLayout(middle)
        layout.addStretch(3)
