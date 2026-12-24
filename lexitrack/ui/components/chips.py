"""Chips and the week ahead: the Study page's parts.

A chip is a word that can be read, and often opened, without a row of its own.
The week is seven columns standing on their names, so the busiest day is seen
before any number is read; today is the orange one.
"""

from __future__ import annotations

from collections.abc import Iterable
from datetime import date

from PySide6.QtCore import QPoint, QRect, QSize, Qt
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLayout,
    QLayoutItem,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from ..theme import current_palette
from .cards import repolish


class FlowLayout(QLayout):
    """Lays widgets out left to right and wraps onto new lines.

    Qt has no built-in flow layout; this is the standard one from the Qt
    examples, with ``heightForWidth`` so a scroll area gives it the height it
    actually needs.
    """

    def __init__(self, parent: QWidget | None = None, spacing: int = 6) -> None:
        super().__init__(parent)
        self._items: list[QLayoutItem] = []
        self._spacing = spacing
        self.setContentsMargins(0, 0, 0, 0)

    def addItem(self, item: QLayoutItem) -> None:  # noqa: N802
        self._items.append(item)

    def count(self) -> int:
        return len(self._items)

    def itemAt(self, index: int) -> QLayoutItem | None:  # noqa: N802
        return self._items[index] if 0 <= index < len(self._items) else None

    def takeAt(self, index: int) -> QLayoutItem | None:  # noqa: N802
        return self._items.pop(index) if 0 <= index < len(self._items) else None

    def expandingDirections(self) -> Qt.Orientation:  # noqa: N802
        return Qt.Orientation(0)

    def hasHeightForWidth(self) -> bool:  # noqa: N802
        return True

    def heightForWidth(self, width: int) -> int:  # noqa: N802
        return self._arrange(QRect(0, 0, width, 0), apply=False)

    def setGeometry(self, rect: QRect) -> None:  # noqa: N802
        super().setGeometry(rect)
        self._arrange(rect, apply=True)

    def sizeHint(self) -> QSize:  # noqa: N802
        return self.minimumSize()

    def minimumSize(self) -> QSize:  # noqa: N802
        size = QSize()
        for item in self._items:
            size = size.expandedTo(item.minimumSize())
        return size

    def clear(self) -> None:
        while self._items:
            item = self._items.pop()
            widget = item.widget()
            if widget is not None:
                # Hidden at once: until it is deleted it would still be painted.
                widget.hide()
                widget.deleteLater()

    def _arrange(self, rect: QRect, apply: bool) -> int:
        x, y, line = rect.x(), rect.y(), 0
        for item in self._items:
            hint = item.sizeHint()
            if x + hint.width() > rect.right() + 1 and line:
                x = rect.x()
                y += line + self._spacing
                line = 0
            if apply:
                item.setGeometry(QRect(QPoint(x, y), hint))
            x += hint.width() + self._spacing
            line = max(line, hint.height())
        return y + line - rect.y()


class _ClickableChip(QLabel):
    """A chip that opens something: a word's history, on the Study page."""

    def __init__(self, text: str, on_click) -> None:
        super().__init__(text)
        self._on_click = on_click
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setProperty("clickable", "true")

    def mouseReleaseEvent(self, event) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton:
            self._on_click()
        super().mouseReleaseEvent(event)


def chip(
    text: str,
    tone: str | None = None,
    tooltip: str | None = None,
    on_click=None,
) -> QLabel:
    label = _ClickableChip(text, on_click) if on_click is not None else QLabel(text)
    label.setObjectName("Chip")
    if tone:
        label.setProperty("tone", tone)
    if tooltip:
        label.setToolTip(tooltip)
    return label


class ChipFlow(QWidget):
    """A wrapping row of chips that can be refilled."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.flow = FlowLayout(self)
        policy = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
        policy.setHeightForWidth(True)
        self.setSizePolicy(policy)

    def set_chips(self, chips: Iterable[QLabel]) -> None:
        self.flow.clear()
        for item in chips:
            self.flow.addWidget(item)
        self.updateGeometry()

    def texts(self) -> list[str]:
        return [
            item.widget().text()
            for item in (self.flow.itemAt(i) for i in range(self.flow.count()))
            if item is not None and item.widget() is not None
        ]


class _DayBar(QWidget):
    """The column over a day's name, as tall as its share of the busiest day."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._share = 0.0
        self._today = False
        self._over = False
        self.setFixedHeight(56)

    def set_share(self, share: float, today: bool, over: bool) -> None:
        self._share = min(max(share, 0.0), 1.0)
        self._today, self._over = today, over
        self.update()

    def paintEvent(self, _event) -> None:  # noqa: N802
        palette = current_palette()
        painter = QPainter(self)
        height = round((self.height() - 3) * self._share)
        if height:
            colour = (
                palette.signal if self._today
                else palette.accent if self._over
                else palette.unknown
            )
            painter.fillRect(
                0, self.height() - 3 - height, self.width(), height, QColor(colour)
            )
        # The ground every day stands on; an empty day is only that.
        painter.fillRect(
            0, self.height() - 3, self.width(), 3,
            QColor(palette.signal if self._today else palette.border_strong),
        )
        painter.end()


class DayTile(QFrame):
    """One day of the week ahead: its count, its column, its name."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("DayTile")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)
        self.name = QLabel()
        self.name.setObjectName("DayName")
        self.count = QLabel()
        self.count.setObjectName("DayCount")
        self.bar = _DayBar()
        layout.addWidget(self.count)
        layout.addWidget(self.bar)
        layout.addWidget(self.name)

    def set_day(self, name: str, count: int, share: float, today: bool, over: bool) -> None:
        self.name.setText(name)
        self.count.setText(str(count))
        self.count.setProperty("empty", "true" if not count else "false")
        self.setProperty("today", "true" if today else "false")
        self.setProperty("over", "true" if over and not today else "false")
        self.bar.set_share(share, today, over)
        repolish(self)
        repolish(self.count)
        repolish(self.name)
        self.setAccessibleName(f"{name}: {count} reviews")


class WeekStrip(QWidget):
    """The seven days from today, side by side."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        self.tiles = [DayTile() for _ in range(7)]
        for tile in self.tiles:
            layout.addWidget(tile, 1)

    def set_forecast(self, days: tuple[tuple[str, int], ...], capacity: int = 0) -> None:
        peak = max((count for _, count in days), default=0) or 1
        for index, tile in enumerate(self.tiles):
            if index >= len(days):
                tile.setVisible(False)
                continue
            tile.setVisible(True)
            day, count = days[index]
            name = "Today" if index == 0 else _weekday(day)
            tile.set_day(
                name,
                count,
                count / peak,
                today=index == 0,
                over=bool(capacity) and count > capacity,
            )


def _weekday(local_date: str) -> str:
    try:
        return date.fromisoformat(local_date).strftime("%a")
    except ValueError:
        return local_date[5:]
