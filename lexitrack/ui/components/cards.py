"""Small display components: list rows, figures, word squares, the mode switch."""

from __future__ import annotations

from PySide6.QtCore import QRectF, QSize, Qt, Signal
from PySide6.QtGui import QColor, QMouseEvent, QPainter
from PySide6.QtWidgets import (
    QButtonGroup,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from ...models.language import UNDETERMINED
from ...models.user_word_state import Progress
from ...models.vocabulary_list import VocabularyList
from ..theme import current_palette
from ..theme.palette import METRICS


def repolish(widget: QWidget) -> None:
    """Re-apply the stylesheet after a dynamic property changed."""
    widget.style().unpolish(widget)
    widget.style().polish(widget)


class SegmentedProgress(QWidget):
    """A thin bar split into known and unknown portions.

    A single "reviewed" bar makes a list of 28 words all marked unknown look
    100% done. Splitting it shows what the percentage is made of: ink for
    known, grey for still to learn, track for not yet reviewed.
    """

    def __init__(self, height: int = 6, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._progress = Progress()
        self.setFixedHeight(height)
        self.setMinimumWidth(60)

    def set_progress(self, progress: Progress) -> None:
        self._progress = progress
        self.setToolTip(
            f"{progress.known:,} known · {progress.unknown:,} unknown · "
            f"{progress.remaining:,} not reviewed"
        )
        self.setAccessibleName(self.toolTip())
        self.update()

    def sizeHint(self) -> QSize:  # noqa: N802
        return QSize(200, self.height())

    def paintEvent(self, _event) -> None:  # noqa: N802
        palette = current_palette()
        rect = QRectF(self.rect())
        painter = QPainter(self)
        painter.fillRect(rect, QColor(palette.surface_sunken))
        total = self._progress.total
        if total:
            known_width = round(rect.width() * self._progress.known / total)
            unknown_width = round(rect.width() * self._progress.unknown / total)
            painter.fillRect(QRectF(0, 0, known_width, rect.height()), QColor(palette.known))
            painter.fillRect(
                QRectF(known_width, 0, unknown_width, rect.height()), QColor(palette.unknown)
            )
        painter.end()


class ShareBar(QWidget):
    """A flat bar filled to one share: a rate, or how far a session is."""

    def __init__(self, height: int = 6, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._share = 0.0
        self.setFixedHeight(height)

    @property
    def share(self) -> float:
        return self._share

    def set_share(self, share: float) -> None:
        self._share = min(max(share, 0.0), 1.0)
        self.update()

    def paintEvent(self, _event) -> None:  # noqa: N802
        palette = current_palette()
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor(palette.surface_sunken))
        painter.fillRect(
            0, 0, round(self.width() * self._share), self.height(), QColor(palette.accent)
        )
        painter.end()


class WordSquares(QWidget):
    """The day's words, one square each: done, next, still to come.

    Filled is done, orange is the word that comes next, faint is waiting.
    Squares stand in groups of ten, so a number can be read off them. A day
    too long for the rows given ends in "+N".
    """

    SIDE = 16
    GAP = 3
    GROUP_GAP = 9
    MAX_ROWS = 4

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._done = 0
        self._total = 0
        self._next = True
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setMinimumWidth(10 * (self.SIDE + self.GAP))

    def set_words(self, done: int, total: int, show_next: bool = True) -> None:
        self._done, self._total, self._next = done, total, show_next
        self.setAccessibleName(f"{done:,} of {total:,} words done")
        self.setToolTip(self.accessibleName())
        self._fit()
        self.update()

    def _fit(self) -> None:
        """Take the height the rows need at this width, no more and no less.

        Set outright rather than offered as a height-for-width: the scroll
        area around the day does not ask again when only the count changed.
        """
        self.setFixedHeight(self.height_at(self.width()))

    def resizeEvent(self, event) -> None:  # noqa: N802
        super().resizeEvent(event)
        if event.oldSize().width() != event.size().width():
            self._fit()

    def _tens(self, width: int) -> int:
        """How many groups of ten fit beside one another."""
        group = 10 * self.SIDE + 9 * self.GAP
        return max((width + self.GROUP_GAP) // (group + self.GROUP_GAP), 1)

    def arrangement(self, width: int) -> tuple[int, int]:
        """Squares drawn, and rows used, at ``width``."""
        per_row = self._tens(width) * 10
        rows = min(-(-self._total // per_row), self.MAX_ROWS)
        return min(self._total, rows * per_row), rows

    def height_at(self, width: int) -> int:
        shown, rows = self.arrangement(width)
        height = max(rows * (self.SIDE + self.GAP) - self.GAP, 0)
        return height + (22 if shown < self._total else 0)

    def paintEvent(self, _event) -> None:  # noqa: N802
        palette = current_palette()
        shown, rows = self.arrangement(self.width())
        per_row = self._tens(self.width()) * 10
        # When not all fit, the squares shown stand for the words from here on.
        skipped = 0
        if shown < self._total:
            skipped = min(max(self._done - shown // 4, 0), self._total - shown)
        painter = QPainter(self)
        step = self.SIDE + self.GAP
        for index in range(shown):
            column = index % per_row
            x = column * step + column // 10 * (self.GROUP_GAP - self.GAP)
            word = index + skipped
            colour = (
                palette.accent if word < self._done
                else palette.signal if word == self._done and self._next
                else palette.surface_sunken
            )
            painter.fillRect(
                QRectF(x, index // per_row * step, self.SIDE, self.SIDE), QColor(colour)
            )
        if shown < self._total:
            painter.setPen(QColor(palette.text_muted))
            rest = self._total - shown - skipped
            before = f"{skipped:,} done before these" if skipped else ""
            after = f"+{rest:,} more" if rest else ""
            painter.drawText(
                QRectF(0, rows * step, self.width(), 18),
                Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft,
                "   ".join(part for part in (before, after) if part),
            )
        painter.end()


class ListCard(QFrame):
    """One list, as a row: name, language, size and progress. A click opens it."""

    clicked = Signal(int)
    activated = Signal(int)
    #: An arrow key was pressed on the card: ``(columns, rows)`` to move by.
    navigate = Signal(int, int)

    def __init__(self, vocabulary_list: VocabularyList, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("ListCard")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.list_id = vocabulary_list.id
        m = METRICS

        layout = QHBoxLayout(self)
        layout.setContentsMargins(m.space_2, m.space_3, m.space_2, m.space_3)
        layout.setSpacing(m.space_5)

        names = QVBoxLayout()
        names.setSpacing(2)
        top = QHBoxLayout()
        top.setSpacing(m.space_2)
        self.name_label = QLabel()
        self.name_label.setObjectName("ListCardName")
        top.addWidget(self.name_label)
        self.language_tag = QLabel()
        self.language_tag.setObjectName("LanguageTag")
        top.addWidget(self.language_tag, 0, Qt.AlignmentFlag.AlignVCenter)
        top.addStretch(1)
        names.addLayout(top)
        self.meta_label = QLabel()
        self.meta_label.setObjectName("ListCardMeta")
        names.addWidget(self.meta_label)
        layout.addLayout(names, 3)

        self.progress_bar = SegmentedProgress(height=8)
        layout.addWidget(self.progress_bar, 2, Qt.AlignmentFlag.AlignVCenter)
        self.percent_label = QLabel()
        self.percent_label.setObjectName("ListCardPercent")
        self.percent_label.setMinimumWidth(46)
        self.percent_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        layout.addWidget(self.percent_label)

        self.update_list(vocabulary_list)

    def update_list(self, vocabulary_list: VocabularyList) -> None:
        progress = vocabulary_list.progress
        self.name_label.setText(vocabulary_list.name)
        if vocabulary_list.language == UNDETERMINED:
            self.language_tag.setVisible(False)
        else:
            self.language_tag.setVisible(True)
            self.language_tag.setText(vocabulary_list.language.upper())
            self.language_tag.setToolTip(vocabulary_list.language_name)
        noun = "word" if progress.total == 1 else "words"
        self.meta_label.setText(
            f"{progress.total:,} {noun} · {progress.known:,} known · "
            f"{progress.unknown:,} unknown"
        )
        percent = int(progress.percent_complete)
        self.progress_bar.set_progress(progress)
        self.percent_label.setText(f"{percent}%")
        self.percent_label.setToolTip(f"{percent}% reviewed")
        self.setAccessibleName(
            f"{vocabulary_list.name}, {progress.total} words, {percent} percent reviewed"
        )
        self.setToolTip(vocabulary_list.description or "")

    def set_current(self, current: bool) -> None:
        self.setProperty("current", "true" if current else "false")
        repolish(self)

    def mousePressEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.list_id)
        super().mousePressEvent(event)

    def mouseDoubleClickEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        self.activated.emit(self.list_id)
        super().mouseDoubleClickEvent(event)

    def keyPressEvent(self, event) -> None:  # noqa: N802
        key = event.key()
        if key in (Qt.Key.Key_Return, Qt.Key.Key_Enter, Qt.Key.Key_Space):
            self.activated.emit(self.list_id)
            return
        arrows = {
            Qt.Key.Key_Left: (-1, 0),
            Qt.Key.Key_Right: (1, 0),
            Qt.Key.Key_Up: (0, -1),
            Qt.Key.Key_Down: (0, 1),
        }
        if key in arrows:
            self.navigate.emit(*arrows[key])
            return
        if key == Qt.Key.Key_F10 and event.modifiers() & Qt.KeyboardModifier.ShiftModifier:
            # Shift+F10 is the Windows keyboard equivalent of a right-click.
            self.customContextMenuRequested.emit(self.rect().center())
            return
        super().keyPressEvent(event)


class _Swatch(QWidget):
    """A small square in one of the palette's colours, by its name."""

    def __init__(self, token: str) -> None:
        super().__init__()
        self._token = token
        self.setFixedSize(10, 10)

    def paintEvent(self, _event) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor(getattr(current_palette(), self._token)))
        painter.end()


class StatTile(QFrame):
    """A figure with what it counts under it. One with somewhere to go is a button.

    ``mark`` puts the square of the overview bar beside the label, so the
    figures double as that bar's legend. A rate also has its own bar.
    """

    clicked = Signal()

    def __init__(
        self,
        label: str,
        mark: str | None = None,
        parent: QWidget | None = None,
        link: str | None = None,
        bar: bool = False,
    ):
        super().__init__(parent)
        self.setObjectName("StatTile")
        if link:
            self.setProperty("clickable", True)
            self.setCursor(Qt.CursorShape.PointingHandCursor)
            self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
            self.setToolTip(link)
            self.setAccessibleName(f"{label}: {link}")
            label = f"{label}  \u203a"
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        m = METRICS
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, m.space_1, m.space_3, m.space_1)
        layout.setSpacing(0)
        self.value_label = QLabel("0")
        self.value_label.setObjectName("StatTileValue")
        self.caption = caption = QLabel(label)
        caption.setObjectName("StatTileLabel")
        caption.setWordWrap(not mark and not link)
        layout.addWidget(self.value_label)
        self.bar: ShareBar | None = None
        if bar:
            self.bar = ShareBar()
            layout.addSpacing(m.space_1)
            layout.addWidget(self.bar)
            layout.addSpacing(m.space_1)
        if mark:
            row = QHBoxLayout()
            row.setSpacing(m.space_2)
            row.addWidget(_Swatch(mark), 0, Qt.AlignmentFlag.AlignVCenter)
            row.addWidget(caption, 1)
            layout.addLayout(row)
        else:
            layout.addWidget(caption)
        layout.addStretch(1)

    def set_value(self, value: int) -> None:
        self.value_label.setText(f"{value:,}")

    def mouseReleaseEvent(self, event) -> None:  # noqa: N802
        if self.property("clickable") and event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()
        super().mouseReleaseEvent(event)

    def keyPressEvent(self, event) -> None:  # noqa: N802
        if self.property("clickable") and event.key() in (
            Qt.Key.Key_Return, Qt.Key.Key_Enter, Qt.Key.Key_Space
        ):
            self.clicked.emit()
            return
        super().keyPressEvent(event)


class ModeSwitch(QFrame):
    """A two-segment control: Words | Know or don't know?

    The mode names stay "list" and "flashcard": they are saved settings.
    """

    FLASHCARD = "flashcard"
    LIST = "list"

    mode_changed = Signal(str)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("ModeSwitch")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(2, 2, 2, 2)
        layout.setSpacing(2)

        self._group = QButtonGroup(self)
        self._group.setExclusive(True)
        self.buttons: dict[str, QPushButton] = {}
        for mode, text, shortcut in (
            (self.LIST, "Words", "Ctrl+2"),
            (self.FLASHCARD, "Know or don't know?", "Ctrl+1"),
        ):
            button = QPushButton(text)
            button.setObjectName("ModeButton")
            button.setCheckable(True)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.setToolTip(f"{text} ({shortcut})")
            button.clicked.connect(lambda _checked=False, m=mode: self._select(m))
            self._group.addButton(button)
            self.buttons[mode] = button
            layout.addWidget(button)
        self.buttons[self.FLASHCARD].setChecked(True)

    @property
    def mode(self) -> str:
        return self.LIST if self.buttons[self.LIST].isChecked() else self.FLASHCARD

    def set_mode(self, mode: str) -> None:
        self.buttons[mode].setChecked(True)

    def _select(self, mode: str) -> None:
        self.buttons[mode].setChecked(True)
        self.mode_changed.emit(mode)
