"""Colour, type and spacing tokens for the two themes.

The system is the phone's, so the two apps read as one product:

* **Ink and paper.** Text, borders, charts and the filled parts of every bar
  are steps of one grey, from paper to ink. ``accent`` is the ink itself.
* **One colour, one meaning.** ``signal`` (orange) marks where you are and
  what to press next: the next word's square, today, the go-on button. It
  never decorates and never tells one category from another.
* **Green and red only for an answer.** ``right`` and ``wrong`` belong to
  Correct and Incorrect; ``danger`` to an action that destroys something.

Known and Unknown are therefore not green and amber: a known word is a filled
square, an unknown one a lighter square, always with the word beside it.
"I don't know" is not a failure; it is how a word gets onto the study list.

Light and dark are chosen separately rather than inverted, so contrast is
comparable on both.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class ThemeName(StrEnum):
    LIGHT = "light"
    DARK = "dark"

    @property
    def label(self) -> str:
        return "Light" if self is ThemeName.LIGHT else "Dark"


@dataclass(frozen=True, slots=True)
class Palette:
    """One theme's colours."""

    name: ThemeName

    # Surfaces, from furthest back to nearest front.
    background: str
    surface: str
    surface_raised: str
    surface_sunken: str

    # Lines.
    border: str
    border_strong: str
    focus_ring: str

    # Type.
    text: str
    text_muted: str
    text_faint: str
    text_on_accent: str

    # Ink: selection, focus, ticks and the filled part of a bar.
    accent: str
    accent_hover: str
    accent_pressed: str
    accent_soft: str

    # Where you are and what comes next: the one colour.
    signal: str
    signal_hover: str
    signal_pressed: str
    on_signal: str
    #: The same orange, dark (or light) enough to be read as text.
    signal_text: str

    # The two learning statuses, as steps of the ink.
    known: str
    known_hover: str
    known_soft: str
    known_text: str

    unknown: str
    unknown_hover: str
    unknown_soft: str
    unknown_text: str

    # An answer, and only an answer.
    right: str
    right_soft: str
    right_text: str
    wrong: str
    wrong_soft: str
    wrong_text: str

    # An action that destroys something.
    danger: str

    # Inverted chrome floating over the page: the selection bar and toasts.
    inverse: str
    inverse_text: str
    inverse_muted: str
    inverse_hover: str


LIGHT = Palette(
    name=ThemeName.LIGHT,
    background="#FAFAFA",
    surface="#FFFFFF",
    surface_raised="#FFFFFF",
    surface_sunken="#EAEAEA",
    border="#DDDDDD",
    border_strong="#B8B8B8",
    focus_ring="#0A0A0A",
    text="#0A0A0A",
    text_muted="#5A5A5A",
    text_faint="#696969",
    text_on_accent="#FFFFFF",
    accent="#0A0A0A",
    accent_hover="#2E2E2E",
    accent_pressed="#000000",
    accent_soft="#EFEFEF",
    signal="#FF4F1F",
    signal_hover="#F04310",
    signal_pressed="#E5430F",
    on_signal="#0A0A0A",
    signal_text="#B93408",
    known="#1C1C1C",
    known_hover="#000000",
    known_soft="#EFEFEF",
    known_text="#0A0A0A",
    unknown="#8A8A8A",
    unknown_hover="#6E6E6E",
    unknown_soft="#F4F4F4",
    unknown_text="#555555",
    right="#0B7A4B",
    right_soft="#DFF2E8",
    right_text="#075C38",
    wrong="#C62F2F",
    wrong_soft="#FBE4E4",
    wrong_text="#8E1F1F",
    danger="#C03030",
    inverse="#0A0A0A",
    inverse_text="#FAFAFA",
    inverse_muted="#A3A3A3",
    inverse_hover="#2B2B2B",
)

DARK = Palette(
    name=ThemeName.DARK,
    background="#0A0A0A",
    surface="#141414",
    surface_raised="#1F1F1F",
    surface_sunken="#262626",
    border="#2B2B2B",
    border_strong="#454545",
    focus_ring="#FAFAFA",
    text="#FAFAFA",
    text_muted="#A3A3A3",
    text_faint="#929292",
    text_on_accent="#0A0A0A",
    accent="#FAFAFA",
    accent_hover="#DADADA",
    accent_pressed="#FFFFFF",
    accent_soft="#2B2B2B",
    signal="#FF4F1F",
    signal_hover="#FF6A3F",
    signal_pressed="#E8440F",
    on_signal="#0A0A0A",
    signal_text="#FF6A3F",
    known="#E4E4E4",
    known_hover="#FFFFFF",
    known_soft="#2B2B2B",
    known_text="#FAFAFA",
    unknown="#7E7E7E",
    unknown_hover="#9A9A9A",
    unknown_soft="#1F1F1F",
    unknown_text="#B4B4B4",
    right="#5FD39B",
    right_soft="#12291E",
    right_text="#A6EBC8",
    wrong="#E5646A",
    wrong_soft="#341718",
    wrong_text="#F5A5A9",
    danger="#E8696B",
    inverse="#FAFAFA",
    inverse_text="#0A0A0A",
    inverse_muted="#5A5A5A",
    inverse_hover="#DADADA",
)

PALETTES: dict[ThemeName, Palette] = {
    ThemeName.LIGHT: LIGHT,
    ThemeName.DARK: DARK,
}


def get_palette(name: ThemeName | str) -> Palette:
    """Return the palette for ``name``, falling back to light."""
    try:
        return PALETTES[ThemeName(name)]
    except ValueError:
        return LIGHT


# -- metrics ---------------------------------------------------------------
# One spacing scale shared by every widget, so alignment is automatic rather
# than negotiated per screen.


@dataclass(frozen=True, slots=True)
class Metrics:
    space_1: int = 4
    space_2: int = 8
    space_3: int = 12
    space_4: int = 16
    space_5: int = 24
    space_6: int = 32
    space_7: int = 48

    # Marks and bars are square; what can be pressed or typed in is eased
    # just enough to read as a control.
    radius_sm: int = 3
    radius_md: int = 4
    radius_lg: int = 4

    #: Width the review column is clamped to, so the word never drifts far
    #: from the buttons on a wide monitor.
    content_max_width: int = 720

    #: Width a page's content is kept within, centred, on a wide window, so
    #: cards and tables do not stretch into lines too long to scan.
    page_max_width: int = 1100


METRICS = Metrics()

#: Manrope is bundled (theme/fonts, SIL OFL): the phone's face, with Cyrillic
#: and Turkish. The platform faces follow for anything it cannot draw.
UI_FONT_STACK = 'Manrope, "Segoe UI Variable Text", "Segoe UI", system-ui, sans-serif'
#: Page titles, words under study and the large figures: the heaviest cut.
DISPLAY_FONT_STACK = '"Manrope ExtraBold", Manrope, "Segoe UI", system-ui, sans-serif'
