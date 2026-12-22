"""Finding a German word in a sentence (mobile lib/domain/text/german_forms.dart).

Only a word's principal parts are stored — a noun's genitive and plural, a
verb's *ruft an, rief an, hat angerufen*, an adjective's comparative and
superlative. The forms a sentence uses are worked out from them here: a
verb's persons and tenses, the two parts of a separable verb wherever the
sentence puts them (*Ich **rufe** dich morgen **an***), *zu* inside an
infinitive (*anzurufen*), a noun's cases, an adjective's endings. A phrase's
verb may come first, as German puts it (*stellt … zur Verfügung*). Generous
on purpose: a sentence is written for its word, so a form matched by too
broad a rule does no harm, and one missed does.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from .grammar import WordGrammar

#: Words in an entry that stand for anyone or anything: *jdn. anrufen*.
_PLACEHOLDERS = {
    "jemand", "jemanden", "jemandem", "jemandes", "jd.", "jdn.", "jdm.", "jds.",
    "etwas", "etw.", "sich",
}

#: Verbs whose present tense no rule gives.
_IRREGULAR_PRESENT = {
    "sein": ["bin", "bist", "ist", "sind", "seid", "sei", "seien", "seist", "seiest", "wäre",
             "wären", "wärst", "wärest", "wärt", "wäret"],
    "haben": ["habe", "hast", "hat", "haben", "habt", "hätte", "hätten", "hättest", "hättet"],
    "werden": ["werde", "wirst", "wird", "werden", "werdet", "würde", "würden", "würdest",
               "würdet", "worden"],
    "wissen": ["weiß", "weißt", "wisst", "wissen", "wüsste", "wüssten"],
    "können": ["kann", "kannst", "könnt", "könnte", "könnten", "könntest", "könntet"],
    "müssen": ["muss", "musst", "müsst", "müsste", "müssten", "müsstest"],
    "dürfen": ["darf", "darfst", "dürft", "dürfte", "dürften", "dürftest"],
    "wollen": ["will", "willst", "wollt"],
    "sollen": ["soll", "sollst", "sollt", "sollte", "sollten"],
    "mögen": ["mag", "magst", "mögt", "möchte", "möchten", "möchtest", "möchtet"],
    "tun": ["tue", "tust", "tut", "tun", "tat", "taten", "tätest", "täte"],
}

_UMLAUT = {"a": "ä", "o": "ö", "u": "ü", "A": "Ä", "O": "Ö", "U": "Ü"}


def _with_umlaut(stem: str) -> str:
    """``stem`` with its first *a*, *o*, *u* (or *au*) umlauted: *kam* → *käm*."""
    match = re.search("[aouAOU]", stem)
    if not match:
        return stem
    i = match.start()
    return stem[:i] + _UMLAUT[stem[i]] + stem[i + 1:]


def _stem(infinitive: str) -> str:
    """The present stem of an infinitive: *machen* → *mach*, *sammeln* →
    *sammel*, *tun* → *tu*."""
    if infinitive.endswith(("eln", "ern")):
        return infinitive[:-1]
    if infinitive.endswith("en"):
        return infinitive[:-2]
    if infinitive.endswith("n"):
        return infinitive[:-1]
    return infinitive


@dataclass(frozen=True, slots=True)
class GermanVerb:
    """A verb, taken apart: its separable prefix (if any) and its forms."""

    #: *an* of *anrufen*; None for a verb that does not split.
    prefix: str | None
    #: The verb's forms without the prefix: *rufe, rufst, rief, …*.
    forms: frozenset[str]
    #: The forms written as one word: *anrufen, anrufe, angerufen, anzurufen*.
    prefixed: frozenset[str]

    @classmethod
    def of(cls, infinitive: str, parts: tuple[str, ...] | list[str]) -> GermanVerb:
        lower = infinitive.lower()
        prefix: str | None = None
        present3 = ""
        if parts:
            p = parts[0].strip().split()
            present3 = p[0].lower() if p else ""
            # "ruft an": the second word begins the infinitive.
            if len(p) > 1 and p[-1] != "sich" and lower.startswith(p[-1].lower()):
                prefix = p[-1].lower()
        base = lower if prefix is None else lower[len(prefix):]
        stem = _stem(base)
        forms = {
            base, stem, f"{stem}e", f"{stem}st", f"{stem}t", f"{stem}en", f"{stem}et",
            f"{stem}est", f"{stem}end", f"{stem}te", f"{stem}test", f"{stem}ten", f"{stem}tet",
            f"{stem}ete", f"{stem}eten", f"{stem}etest", f"ge{stem}t", f"ge{stem}et",
            *_IRREGULAR_PRESENT.get(base, ()),
        }
        # -eln, -ern: "ich sammle".
        if base.endswith("eln"):
            forms.add(f"{base[:-3]}le")
        if present3:
            forms.add(present3)
            # fährt → fährst, fähr (du, the imperative: lies, gib); a stem that
            # ends in t keeps it: hält → hältst, rät → rätst.
            if present3.endswith("t"):
                s = present3[:-1]
                forms |= {s, f"{s}st", f"{present3}st"}
        if len(parts) > 1:
            past_words = parts[1].strip().split()
            past = past_words[0].lower() if past_words else ""
            if past:
                forms |= {past, f"{past}st", f"{past}t", f"{past}n", f"{past}en", f"{past}e",
                          f"{past}est", f"{past}et"}
                if not past.endswith("te"):
                    # Strong: the subjunctive with its umlaut (kam → käme).
                    u = _with_umlaut(past)
                    forms |= {f"{u}e", f"{u}en", f"{u}est", f"{u}et", f"{u}st"}
        participle = None
        if len(parts) > 2 and parts[2].strip():
            participle = parts[2].strip().split()[-1].lower()
        prefixed: set[str] = set()
        if prefix is not None:
            prefixed |= {f"{prefix}{f}" for f in forms}
            prefixed |= {f"{prefix}zu{base}", f"{prefix}ge{stem}t"}
            if participle:
                prefixed.add(participle)
        else:
            if participle:
                forms.add(participle)
            forms.add(f"zu{base}")
        return cls(prefix, frozenset(forms), frozenset(prefixed))


#: The endings an adjective takes before a noun.
_ADJECTIVE_ENDINGS = ("", "e", "en", "er", "es", "em")


def german_word_forms(
    token: str, grammar: WordGrammar | None = None, head: bool = False
) -> set[str]:
    """The forms of one word of an entry: its own, with its grammar when it is
    the word the grammar describes."""
    g = grammar if head else None
    extra = {f.lower() for f in (g.forms if g else ())}
    if g and g.feminine:
        f = g.feminine.lower()
        extra |= {f, f"{f}nen", f"{f}en"}
    return _rule_forms(token, g) | extra


def _rule_forms(token: str, g: WordGrammar | None) -> set[str]:
    lower = token.lower()
    forms = {lower}
    if (g is not None and g.gender) or (g is None and token != lower):
        # A noun: its genitive and plural, the dative plural, the old dative.
        for f in (lower, g.genitive if g else None, g.plural if g else None):
            if f:
                forms.add(f.lower())
        forms |= {f"{lower}s", f"{lower}es", f"{lower}e", f"{lower}n", f"{lower}en"}
        plural = g.plural.lower() if g and g.plural else None
        if plural and plural != "-" and not plural.endswith(("n", "s")):
            forms.add(f"{plural}n")
        # A noun made from an adjective (der Deutsche, die Angestellten).
        if lower.endswith("e"):
            forms |= {f"{lower}n", f"{lower}r", f"{lower}s", f"{lower}m"}
        return forms
    if g is not None and g.parts:
        verb = GermanVerb.of(token, g.parts)
        # A separable verb on its own is written whole; apart, it is found by
        # its two parts (german_pattern).
        return set(verb.forms if verb.prefix is None else verb.prefixed)
    # An adjective (or an adverb, a word that does not change: the endings do
    # no harm), with its comparative and superlative.
    stems = {lower}
    # A word given with its -e (andere, alle): the endings go on the stem.
    if lower.endswith("e") and len(lower) > 2:
        stems.add(lower[:-1])
    if lower.endswith(("el", "er")):
        stems.add(lower[:-2] + lower[-1])
    comparative = g.comparative.lower() if g and g.comparative else f"{lower}er"
    stems.add(comparative)
    superlative = (
        re.sub(r"^am\s+", "", g.superlative.lower()) if g and g.superlative else None
    )
    if superlative and superlative.endswith("en"):
        stems.add(superlative[:-2])
    else:
        stems |= {f"{lower}st", f"{lower}est"}
    for s in stems:
        for ending in _ADJECTIVE_ENDINGS:
            forms.add(s + ending)
    # A verb with no principal parts given: its regular forms.
    if lower.endswith(("en", "ern", "eln")):
        forms |= GermanVerb.of(lower, ()).forms
    return forms


_WORD_CHAR = r"[\w'’\-]"


def _gap(n: int) -> str:
    """Up to ``n`` words between two parts of an entry."""
    return rf"(?:[\s,'’\-]+{_WORD_CHAR}+){{0,{n}}}?[\s,'’\-]+"


def _alternation(forms) -> str:
    ordered = sorted((f for f in forms if f), key=len, reverse=True)
    return "(?:" + "|".join(re.escape(f) for f in ordered) + ")"


def german_entry_tokens(word: str) -> list[str]:
    """The words of a German entry to look for: "sich (etw.) vornehmen" →
    [sich, etw., vornehmen], with brackets dropped."""
    return [t for t in re.sub(r"[()]", " ", word).split() if t]


def german_pattern(word: str, grammar: WordGrammar | None) -> re.Pattern[str] | None:
    """The pattern that finds ``word`` in a German sentence, or None."""
    every = german_entry_tokens(word)
    # "sich" and the placeholders may stand anywhere, or not at all.
    words = [t for t in every if t.lower() not in _PLACEHOLDERS]
    # A placeholder on its own is the word itself: "etwas".
    tokens = words or every
    if not tokens:
        return None
    # The verb (or the noun) is the entry's last word: "Rad fahren", "zur
    # Verfügung stellen", "Bescheid sagen".
    head = len(tokens) - 1
    verb = GermanVerb.of(tokens[head], grammar.parts) if grammar and grammar.parts else None

    def part(i: int) -> str:
        if i == head:
            return _alternation(german_word_forms(tokens[i], grammar, head=True))
        return _alternation(german_word_forms(tokens[i]))

    alternatives: list[str] = []
    if len(tokens) == 1:
        alternatives.append(part(0))
    else:
        rest = [part(i) for i in range(head)]
        # As written, and with the verb first (V2: "stellt … zur Verfügung").
        alternatives.append(_gap(6).join([*rest, part(head)]))
        alternatives.append(_gap(8).join([part(head), *rest]))
    if verb is not None and verb.prefix is not None:
        # The verb and its prefix apart: "rufe … an", "fuhr … ab".
        others = [part(i) for i in range(head)]
        middle = f"{_gap(6).join(others)}{_gap(10)}" if others else ""
        alternatives.append(
            f"{_alternation(verb.forms)}{_gap(10)}{middle}{re.escape(verb.prefix)}"
        )
    return re.compile(
        rf"(?<![\w])(?:{'|'.join(alternatives)})(?![\w])", flags=re.IGNORECASE
    )
