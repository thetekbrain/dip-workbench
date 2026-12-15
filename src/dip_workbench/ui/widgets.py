"""Kleine, mehrfach verwendete Bedienelemente."""

from __future__ import annotations

from PySide6.QtCore import QPoint, QRect, QSize, Qt, Signal
from PySide6.QtGui import QColor, QFont, QFontMetrics, QPainter, QPen
from PySide6.QtWidgets import (QAbstractButton, QAbstractItemView, QComboBox, QFrame, QHBoxLayout, QLabel, QLayout,
                               QSizePolicy, QStyle, QStyleOptionComboBox, QToolButton, QWidget)

from ..i18n import tr
from .theme import CONTROL, GAP, theme

_SCROLL_STEP = 20  # Qt rechnet 120 Radeinheiten in drei Schritte um, 20 ergibt genau den Fingerweg


def role(label: QLabel, name: str) -> QLabel:
    """Schriftrolle setzen: title, section, muted oder error."""
    label.setProperty("role", name)
    return label


def rule() -> QWidget:
    line = QWidget(objectName="rule")
    line.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
    line.setFixedHeight(1)
    return line


def natural_scrolling(view: QAbstractItemView) -> None:
    """Der Inhalt folgt dem Finger auf dem Trackpad genau, wie in anderen Programmen.

    Von sich aus nimmt Qt die Höhe einer ganzen Kachel als Schritt und rast dadurch um ein Vielfaches davon.
    """
    view.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
    view.setHorizontalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
    # Erst danach, denn der Wechsel der Art überlässt den Schritt wieder Qt.
    for bar in (view.verticalScrollBar(), view.horizontalScrollBar()):
        bar.setSingleStep(_SCROLL_STEP)


class IconButton(QToolButton):
    def __init__(self, icon: str, tip: str, slot=None, size: int = CONTROL, color: str = "text", parent=None):
        super().__init__(parent)
        self._icon, self._color = icon, color
        self.setToolTip(tip)
        self.setAccessibleName(tip)
        self.setFixedSize(size, size)
        self.setIconSize(QSize(18, 18) if size >= 26 else QSize(14, 14))
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        if slot:
            self.clicked.connect(lambda _=False: slot())
        theme.changed.connect(self._redraw)
        self._redraw()

    def set_icon(self, icon: str, color: str | None = None) -> None:
        self._icon, self._color = icon, color or self._color
        self._redraw()

    def _redraw(self) -> None:
        self.setIcon(theme.icon(self._icon, self._color, self.iconSize().width()))


class ElidedLabel(QLabel):
    """Einzeilige Beschriftung, die bei Platzmangel gekürzt wird."""

    def __init__(self, text: str = "", mode=Qt.TextElideMode.ElideMiddle, parent=None):
        super().__init__(text, parent)
        self._mode = mode
        self.setTextFormat(Qt.TextFormat.PlainText)
        self.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)

    def minimumSizeHint(self) -> QSize:
        return QSize(30, super().minimumSizeHint().height())

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setPen(self.palette().windowText().color())
        text = self.fontMetrics().elidedText(self.text(), self._mode, self.width())
        painter.drawText(self.rect(), self.alignment() | Qt.AlignmentFlag.AlignVCenter, text)


class Swatch(QAbstractButton):
    """Farbmarkierung als Punkt; die gesetzte trägt einen Ring."""

    def __init__(self, color: str, tip: str, parent=None):
        super().__init__(parent)
        self._color = QColor(color)
        self.setCheckable(True)
        self.setToolTip(tip)
        self.setAccessibleName(tip)
        self.setFixedSize(26, 26)

    def nextCheckState(self) -> None:
        pass  # den Zustand setzt der Infobereich aus dem Katalog

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setOpacity(1 if self.isEnabled() else 0.35)
        center = self.rect().toRectF().center()
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(self._color)
        painter.drawEllipse(center, 7, 7)
        if self.isChecked() or self.underMouse() or self.hasFocus():
            painter.setPen(QPen(theme["ink" if self.isChecked() else "border"], 1.5))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawEllipse(center, 10.5, 10.5)

    def enterEvent(self, event) -> None:
        self.update()

    def leaveEvent(self, event) -> None:
        self.update()


class FittingComboBox(QComboBox):
    """Auswahlfeld, das so breit ist, wie der gewählte Eintrag es braucht."""

    def __init__(self, parent=None, **options):
        super().__init__(parent, **options)
        self.currentTextChanged.connect(lambda _: self.updateGeometry())

    def needed_width(self, text: str) -> int:
        self.ensurePolished()
        option = QStyleOptionComboBox()
        self.initStyleOption(option)
        option.rect = QRect(0, 0, 300, self.height())
        inner = self.style().subControlRect(QStyle.ComplexControl.CC_ComboBox, option,
                                            QStyle.SubControl.SC_ComboBoxEditField, self).width()
        font = QFont(self.font())
        font.setWeight(QFont.Weight.DemiBold)  # so erscheint ein eingestellter Filter
        return QFontMetrics(font).horizontalAdvance(text) + option.rect.width() - inner + 2

    def sizeHint(self) -> QSize:
        return QSize(self.needed_width(self.currentText()), super().sizeHint().height())

    def minimumSizeHint(self) -> QSize:
        return self.sizeHint()


class Chip(QFrame):
    removed = Signal(str)

    def __init__(self, text: str, parent=None):
        super().__init__(parent, objectName="chip")
        layout = QHBoxLayout(self)
        layout.setContentsMargins(GAP, 2, 2, 2)
        layout.setSpacing(2)
        label = ElidedLabel(text, Qt.TextElideMode.ElideRight)
        label.setToolTip(text)
        layout.addWidget(label)
        layout.addWidget(IconButton("close", tr("Schlagwort „{text}“ entfernen", text=text),
                                    lambda: self.removed.emit(text), 20, "muted"))


class SuggestionChip(QFrame):
    """Vorgeschlagenes Schlagwort: links übernehmen, rechts verwerfen."""

    accepted = Signal()
    rejected = Signal()

    def __init__(self, text: str, tip: str, parent=None):
        super().__init__(parent, objectName="suggestion")
        layout = QHBoxLayout(self)
        layout.setContentsMargins(2, 2, 2, 2)
        layout.setSpacing(2)
        layout.addWidget(IconButton("plus", tr("Vorschlag „{text}“ übernehmen", text=text), self.accepted.emit, 20))
        label = ElidedLabel(text, Qt.TextElideMode.ElideRight)
        label.setToolTip(tip)
        layout.addWidget(label)
        layout.addWidget(IconButton("close", tr("Vorschlag „{text}“ verwerfen", text=text), self.rejected.emit, 20, "muted"))


class FlowLayout(QLayout):
    """Reiht Elemente auf und bricht am rechten Rand um."""

    def __init__(self, spacing: int = 5):
        super().__init__()
        self._items = []
        self.setSpacing(spacing)
        self.setContentsMargins(0, 0, 0, 0)

    def addItem(self, item) -> None:
        self._items.append(item)

    def count(self) -> int:
        return len(self._items)

    def itemAt(self, index: int):
        return self._items[index] if 0 <= index < len(self._items) else None

    def takeAt(self, index: int):
        return self._items.pop(index) if 0 <= index < len(self._items) else None

    def hasHeightForWidth(self) -> bool:
        return True

    def heightForWidth(self, width: int) -> int:
        return self._arrange(QRect(0, 0, width, 0), False)

    def sizeHint(self) -> QSize:
        return self.minimumSize()

    def minimumSize(self) -> QSize:
        size = QSize()
        for item in self._items:
            size = size.expandedTo(item.minimumSize())
        return size

    def setGeometry(self, rect: QRect) -> None:
        super().setGeometry(rect)
        self._arrange(rect, True)

    def _arrange(self, rect: QRect, place: bool) -> int:
        x, y, row = rect.x(), rect.y(), 0
        for item in self._items:
            size = item.sizeHint().boundedTo(QSize(rect.width(), 1000))
            if x > rect.x() and x + size.width() > rect.right() + 1:
                x, y, row = rect.x(), y + row + self.spacing(), 0
            if place:
                item.setGeometry(QRect(QPoint(x, y), size))
            x += size.width() + self.spacing()
            row = max(row, size.height())
        return y + row - rect.y()
