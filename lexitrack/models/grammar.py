"""What a German word carries beyond its definition (mobile
lib/domain/text/languages.dart, LANGUAGES.md): a noun's gender, genitive and
plural; a verb's principal parts; an adjective's comparative and
superlative. Every part is optional; a word list gives them as fields of a
word, and a word keeps them with its source as JSON.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any

#: The fields a word list gives them in, in the order they are written.
GRAMMAR_FIELDS = (
    "gender",
    "genitive",
    "plural",
    "principal_parts",
    "comparative",
    "superlative",
    "feminine",
    "forms",
)

_ARTICLES = {"m": "der", "f": "die", "n": "das", "pl": "die"}


@dataclass(frozen=True, slots=True)
class WordGrammar:
    #: "m", "f", "n", or more than one ("m,n": *der* or *das Joghurt*); "pl"
    #: for a noun used only in the plural (*die Eltern*).
    gender: str | None = None
    genitive: str | None = None
    plural: str | None = None
    #: A verb's principal parts: the third person present, the past and the
    #: perfect with its auxiliary — *ruft an, rief an, hat angerufen*.
    parts: tuple[str, ...] = ()
    comparative: str | None = None
    superlative: str | None = None
    #: A noun's feminine form: *Ärztin* beside *Arzt*.
    feminine: str | None = None
    #: Forms no rule gives, to find the word by: a pronoun's *jede, jeden*.
    forms: tuple[str, ...] = ()

    @classmethod
    def from_map(cls, values: dict[str, Any] | None) -> WordGrammar | None:
        """The grammar a word list's fields give, or None when they give none."""
        if not isinstance(values, dict):
            return None

        def text(key: str) -> str | None:
            value = values.get(key)
            return value.strip() if isinstance(value, str) and value.strip() else None

        def texts(key: str) -> tuple[str, ...]:
            value = values.get(key)
            if not isinstance(value, list):
                return ()
            return tuple(str(item).strip() for item in value if str(item).strip())

        grammar = cls(
            gender=text("gender"),
            genitive=text("genitive"),
            plural=text("plural"),
            parts=texts("principal_parts"),
            comparative=text("comparative"),
            superlative=text("superlative"),
            feminine=text("feminine"),
            forms=texts("forms"),
        )
        return None if grammar.is_empty else grammar

    @classmethod
    def parse(cls, text: str | None) -> WordGrammar | None:
        if not text or not text.strip():
            return None
        try:
            return cls.from_map(json.loads(text))
        except ValueError:
            return None

    @property
    def is_empty(self) -> bool:
        return not any(
            (self.gender, self.genitive, self.plural, self.parts, self.comparative,
             self.superlative, self.feminine, self.forms)
        )

    def to_map(self) -> dict[str, Any]:
        """The fields as a word list writes them."""
        values: dict[str, Any] = {
            "gender": self.gender,
            "genitive": self.genitive,
            "plural": self.plural,
            "principal_parts": list(self.parts) or None,
            "comparative": self.comparative,
            "superlative": self.superlative,
            "feminine": self.feminine,
            "forms": list(self.forms) or None,
        }
        return {key: value for key, value in values.items() if value}

    @property
    def article(self) -> str | None:
        """The article: "der", "die", "das", or "der/das"."""
        if not self.gender:
            return None
        found = [_ARTICLES[p] for p in re.split(r"[,/ ]+", self.gender) if p in _ARTICLES]
        return "/".join(found) or None

    @property
    def summary(self) -> str | None:
        """The forms worth showing, one line: "des Hundes, die Hunde"; "ruft
        an, rief an, hat angerufen"; "größer, am größten"."""
        bits = []
        if self.gender == "pl":
            bits.append("(nur Plural)")
        if self.genitive:
            bits.append(f"des {self.genitive}")
        if self.plural:
            bits.append("(kein Plural)" if self.plural == "-" else f"die {self.plural}")
        if self.feminine:
            bits.append(f"die {self.feminine}")
        bits += list(self.parts)
        bits += [b for b in (self.comparative, self.superlative) if b]
        return ", ".join(bits) or None


def with_article(word: str, grammar: WordGrammar | None) -> str:
    """``word`` with its article in front when it is a German noun: "der Hund"."""
    article = grammar.article if grammar else None
    return f"{article} {word}" if article else word
