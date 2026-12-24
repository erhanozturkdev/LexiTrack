"""German as a language to learn (mobile D-46): a word's case is part of it,
its forms are found in a sentence by German rules, and a word list's
grammar and translations come with its words."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from lexitrack.database.connection import Database
from lexitrack.database.migrations import _migrate_8_to_9
from lexitrack.exporters.json_exporter import build_json_document
from lexitrack.models.context import contains_word, find_word
from lexitrack.models.grammar import WordGrammar, with_article
from lexitrack.normalization.word_normalizer import normalize_word
from lexitrack.services.vocabulary_service import VocabularyService

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"

ANRUFEN = WordGrammar(parts=("ruft an", "rief an", "hat angerufen"))


@pytest.fixture
def german_list(tmp_path: Path) -> Path:
    path = tmp_path / "deutsch.json"
    path.write_text(
        json.dumps(
            {
                "name": "Deutsch",
                "language": "de",
                "words": [
                    {
                        "word": "Essen", "part_of_speech": "Nomen", "gender": "n",
                        "genitive": "Essens", "plural": "-",
                        "definition": "das, was man isst",
                        "translations": {"en": "food", "tr": "yemek", "xx!": "?"},
                        "contexts": ["Das Essen ist kalt."],
                    },
                    {
                        "word": "essen", "part_of_speech": "Verb",
                        "principal_parts": ["isst", "aß", "hat gegessen"],
                        "definition": "Nahrung zu sich nehmen",
                        "translations": {"en": "to eat", "tr": "yemek yemek"},
                        "contexts": ["Wir haben schon gegessen."],
                    },
                    {
                        "word": "anrufen", "part_of_speech": "trennbares Verb",
                        "principal_parts": list(ANRUFEN.parts),
                        "definition": "mit jemandem telefonieren",
                        "contexts": ["Ich rufe dich morgen an."],
                    },
                ],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    return path


def test_in_german_the_case_tells_two_words_apart() -> None:
    assert normalize_word("Essen", "de") == "Essen"
    assert normalize_word("essen", "de") == "essen"
    assert normalize_word("Essen") == normalize_word("essen") == "essen"
    assert normalize_word("Maße", "de") != normalize_word("Masse", "de")


def test_a_german_list_keeps_its_nouns_and_verbs_apart(
    service: VocabularyService, german_list: Path
) -> None:
    result = service.import_document(german_list)

    assert result.new_words == 3
    words = {w.word: w for w in service.list_words(service.lists()[0].id)}
    assert set(words) == {"Essen", "essen", "anrufen"}
    noun, verb = words["Essen"], words["essen"]
    assert noun.grammar == WordGrammar(gender="n", genitive="Essens", plural="-")
    assert with_article(noun.word, noun.grammar) == "das Essen"
    assert noun.grammar.summary == "des Essens, (kein Plural)"
    assert verb.grammar.parts == ("isst", "aß", "hat gegessen")
    assert noun.translation("tr") == "yemek"
    assert verb.translation("en") == "to eat"
    assert verb.translation("xx") is None


def test_importing_the_list_again_adds_nothing(
    service: VocabularyService, german_list: Path
) -> None:
    service.import_document(german_list)
    again = service.import_document(german_list)
    assert (again.new_words, again.existing_words) == (0, 3)


def test_a_german_word_is_found_in_its_forms() -> None:
    sentence = "Ich rufe dich morgen an."
    start, end = find_word(sentence, "anrufen", "de", ANRUFEN)
    assert sentence[start:end] == "rufe dich morgen an"
    for text, form in (
        ("Er hat mich gestern angerufen.", "angerufen"),
        ("Vergiss nicht, sie anzurufen.", "anzurufen"),
    ):
        start, end = find_word(text, "anrufen", "de", ANRUFEN)
        assert text[start:end] == form
    arm = WordGrammar(gender="m", genitive="Arms", plural="Arme")
    assert contains_word("Er hat sich beide Arme gebrochen.", "Arm", "de", arm)
    # English is found as before.
    assert find_word("She acquired it.", "acquire") == (4, 12)


def test_the_grammar_and_translations_are_exported_again(
    service: VocabularyService, german_list: Path
) -> None:
    service.import_document(german_list)
    words = service.list_words(service.lists()[0].id)
    document = build_json_document(words, "Deutsch", "de")
    by_word = {item["word"]: item for item in document["words"]}
    assert by_word["Essen"]["gender"] == "n"
    assert by_word["Essen"]["translations"] == {"en": "food", "tr": "yemek"}
    assert by_word["anrufen"]["principal_parts"] == list(ANRUFEN.parts)


def test_upgrading_gives_german_words_their_case(database: Database) -> None:
    conn = database.connection
    conn.execute(
        "INSERT INTO words (language, normalized_word, display_word) VALUES "
        "('de', 'haus', 'Haus'), ('de', 'gehen', 'gehen'), ('en', 'gift', 'Gift')"
    )
    _migrate_8_to_9(conn)
    rows = dict(conn.execute("SELECT display_word, normalized_word FROM words").fetchall())
    assert rows == {"Haus": "Haus", "gehen": "gehen", "Gift": "gift"}


@pytest.mark.parametrize(
    ("name", "language", "count"),
    [("lexitrack_english_core.json", "en", 17_391), ("lexitrack_deutsch_core.json", "de", 19_244)],
)
def test_the_lists_that_come_with_lexitrack_import_whole(
    service: VocabularyService, name: str, language: str, count: int
) -> None:
    preview = service.prepare_import(EXAMPLES / name)
    assert len(preview.entries) == count
    assert preview.warnings == []
    assert {entry.language for entry in preview.entries} == {language}
