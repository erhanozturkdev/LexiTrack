"""How a learning status is shown.

Status is never communicated by colour alone. Every presentation pairs a
symbol with a word — ✓ Known, ? Unknown, – Not reviewed — so it survives
colour blindness, greyscale printing and a glance from across the room.

On screen the symbol is a square, the shape a word has everywhere in the app:
filled and ticked when known, outlined with a question mark when unknown,
outlined and empty when it has not been sorted yet.
"""

from __future__ import annotations

from PySide6.QtCore import QModelIndex, QPointF, QRectF, QSize, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import QLabel, QStyle, QStyledItemDelegate, QStyleOptionViewItem, QWidget

from ...models.user_word_state import ReviewStatus
from ..theme import current_palette

STATUS_SYMBOLS: dict[ReviewStatus, str] = {
    ReviewStatus.KNOWN: "✓",
    ReviewStatus.UNKNOWN: "?",
    ReviewStatus.NOT_REVIEWED: "–",
}

STATUS_NAMES: dict[ReviewStatus, str] = {
    ReviewStatus.KNOWN: "Known",
    ReviewStatus.UNKNOWN: "Unknown",
    ReviewStatus.NOT_REVIEWED: "Not reviewed",
}

#: Sort order used by tables: what still needs attention first.
STATUS_SORT_ORDER: dict[ReviewStatus, int] = {
    ReviewStatus.UNKNOWN: 0,
    ReviewStatus.NOT_REVIEWED: 1,
    ReviewStatus.KNOWN: 2,
}


def status_text(status: ReviewStatus) -> str:
    return f"{STATUS_SYMBOLS[status]}  {STATUS_NAMES[status]}"


#: Side of the square mark, and the gap between it and its word.
MARK = 14
_GAP = 8


def paint_status_mark(painter: QPainter, x: float, y: float, status: ReviewStatus) -> None:
    """The square of ``status``, its top left corner at ``x``, ``y``."""
    palette = current_palette()
    painter.save()
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    box = QRectF(x + 0.75, y + 0.75, MARK - 1.5, MARK - 1.5)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    if status is ReviewStatus.KNOWN:
        painter.fillRect(QRectF(x, y, MARK, MARK), QColor(palette.known))
        painter.setPen(QPen(QColor(palette.surface), 2))
        painter.drawPolyline(
            [QPointF(x + 3.2, y + 7.2), QPointF(x + 6, y + 10), QPointF(x + 11, y + 4.4)]
        )
    elif status is ReviewStatus.UNKNOWN:
        colour = QColor(palette.unknown_text)
        painter.setPen(QPen(colour, 1.5))
        painter.drawRect(box)
        font = QFont(painter.font())
        font.setPixelSize(10)
        font.setWeight(QFont.Weight.ExtraBold)
        painter.setFont(font)
        painter.drawText(QRectF(x, y, MARK, MARK), Qt.AlignmentFlag.AlignCenter, "?")
    else:
        painter.setPen(QPen(QColor(palette.border_strong), 1.5))
        painter.drawRect(box)
    painter.restore()


class StatusBadge(QLabel):
    """One status: its square and its name."""

    def __init__(
        self, status: ReviewStatus = ReviewStatus.NOT_REVIEWED, parent: QWidget | None = None
    ) -> None:
        super().__init__(parent)
        self.setObjectName("StatusBadge")
        self.setContentsMargins(MARK + _GAP, 0, 0, 0)
        self.setMinimumHeight(MARK + 4)
        self.set_status(status)

    def set_status(self, status: ReviewStatus) -> None:
        self.status = status
        self.setText(STATUS_NAMES[status])
        self.setProperty("status", status.value)
        self.setAccessibleName(f"Status: {STATUS_NAMES[status]}")
        self.style().unpolish(self)
        self.style().polish(self)
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802
        super().paintEvent(event)
        painter = QPainter(self)
        paint_status_mark(painter, 0, (self.height() - MARK) / 2, self.status)
        painter.end()


#: Item-data role carrying a :class:`ReviewStatus` value for :class:`StatusDelegate`.
STATUS_ROLE = Qt.ItemDataRole.UserRole + 20


class StatusDelegate(QStyledItemDelegate):
    """Paints a status inside a table cell, in the current theme's colours."""

    def paint(self, painter: QPainter, option: QStyleOptionViewItem, index: QModelIndex) -> None:
        # Qt hands a StrEnum back as a plain str, so the role carries the value.
        value = index.data(STATUS_ROLE)
        try:
            status = ReviewStatus(value)
        except ValueError:
            super().paint(painter, option, index)
            return

        # Let the style draw selection and hover backgrounds first.
        opt = QStyleOptionViewItem(option)
        self.initStyleOption(opt, index)
        opt.text = ""
        widget = option.widget
        style = widget.style() if widget is not None else None
        if style is not None:
            style.drawControl(QStyle.ControlElement.CE_ItemViewItem, opt, painter, widget)

        palette = current_palette()
        rect = option.rect
        left = rect.left() + 10
        paint_status_mark(painter, left, rect.top() + (rect.height() - MARK) / 2, status)
        painter.save()
        font = QFont(option.font)
        font.setWeight(QFont.Weight.DemiBold)
        painter.setFont(font)
        painter.setPen(
            QColor(
                {
                    ReviewStatus.KNOWN: palette.text,
                    ReviewStatus.UNKNOWN: palette.unknown_text,
                    ReviewStatus.NOT_REVIEWED: palette.text_muted,
                }[status]
            )
        )
        words = QRectF(
            left + MARK + _GAP, rect.top(), rect.width() - MARK - _GAP - 14, rect.height()
        )
        painter.drawText(
            words,
            Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft,
            painter.fontMetrics().elidedText(
                STATUS_NAMES[status], Qt.TextElideMode.ElideRight, int(words.width())
            ),
        )
        painter.restore()

    def sizeHint(self, option: QStyleOptionViewItem, index: QModelIndex) -> QSize:  # noqa: N802
        hint = super().sizeHint(option, index)
        return QSize(max(hint.width(), 130), max(hint.height(), 34))
