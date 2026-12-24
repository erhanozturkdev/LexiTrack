"""The language a definition is also shown in (Settings → Appearance).

A word list may give each definition in other languages, sense for sense:
LexiTrack Deutsch Core in English, Turkish, Russian, Spanish and French;
English Core, in part, in Turkish, German, Russian, Spanish and French. The
word's page, the card that teaches a word and the panel after an answer
show the definition in the chosen language too; a question never does,
since it would answer itself.

One choice for the whole window, set by the main window from the settings.
"""

from __future__ import annotations

from ..repositories.word_repository import StoredWord

#: The languages a translation can be shown in, by their own names.
TRANSLATION_LANGUAGES: dict[str, str] = {
    "tr": "Türkçe",
    "en": "English",
    "de": "Deutsch",
    "ru": "Русский",
    "es": "Español",
    "fr": "Français",
}

_language: str | None = None


def set_translation_language(code: str | None) -> None:
    global _language
    _language = code if code in TRANSLATION_LANGUAGES else None


def translation_language() -> str | None:
    return _language


def translation_of(word: StoredWord) -> tuple[str, str] | None:
    """The chosen language's name and ``word``'s definition in it, or None
    when none is chosen, the word does not have it, or it is the word's own."""
    code = _language
    if code is None or code == word.language:
        return None
    text = word.translation(code)
    return (TRANSLATION_LANGUAGES[code], text) if text else None
