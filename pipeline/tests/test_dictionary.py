import unicodedata

import pytest

from dictionary import DEFAULT_PATH, Dictionary, coverage, strip_tones


def nfc(s):
    return unicodedata.normalize("NFC", s)


def entry(word, canonical, senses, pos="noun"):
    """A tiny made-up entry in Kaikki's shape."""
    forms = [{"form": nfc(canonical), "tags": ["canonical"]}] if canonical else []
    return {
        "word": nfc(word),
        "pos": pos,
        "forms": forms,
        "senses": [{"id": f"{word}-{i}", "glosses": [g]} for i, g in enumerate(senses)],
    }


# Fake dictionary: small, fast, and doesn't need the 11 MB download.
FAKE = Dictionary([
    entry("fo", "fò", ["to jump", "to fly"], pos="verb"),
    entry("fo", "fó", ["to break"], pos="verb"),
    entry("ọpọlọ", "ọ̀pọ̀lọ́", ["frog"]),
    entry("ọpọlọ", None, ["brain"]),  # no canonical form: all mid tone
    {"word": "x", "pos": "noun", "forms": [], "senses": [{"id": "x-0"}]},  # no glosses
])


def meanings(candidates):
    return [c["meaning"] for c in candidates]


def test_exact_toned_match_ignores_other_tones():
    assert meanings(FAKE.find_candidates(nfc("fò"))) == ["to jump", "to fly"]


def test_tone_marks_separate_frog_from_brain():
    assert meanings(FAKE.find_candidates(nfc("ọ̀pọ̀lọ́"))) == ["frog"]
    assert meanings(FAKE.find_candidates(nfc("ọpọlọ"))) == ["brain"]


def test_capitalized_word_still_matches():
    # Words at the start of a sentence are capitalized in the story.
    assert meanings(FAKE.find_candidates(nfc("Ọ̀pọ̀lọ́"))) == ["frog"]


def test_decomposed_input_still_matches():
    decomposed = unicodedata.normalize("NFD", "fò")
    assert meanings(FAKE.find_candidates(decomposed)) == ["to jump", "to fly"]


def test_falls_back_to_tone_insensitive_when_no_exact_match():
    candidates = FAKE.find_candidates("fo")  # no tone marks: no exact entry
    assert meanings(candidates) == ["to jump", "to fly", "to break"]
    assert {c["match"] for c in candidates} == {"tone-insensitive"}


def test_exact_matches_are_labeled_exact():
    assert {c["match"] for c in FAKE.find_candidates(nfc("fò"))} == {"exact"}


def test_unknown_word_has_no_candidates():
    assert FAKE.find_candidates("gidi") == []


def test_candidates_carry_the_sense_id_and_toned_spelling():
    [frog] = FAKE.find_candidates(nfc("ọ̀pọ̀lọ́"))
    assert frog["id"] == nfc("ọpọlọ-0")
    assert frog["word"] == nfc("ọ̀pọ̀lọ́")
    assert frog["partOfSpeech"] == "noun"


def test_senses_without_glosses_are_skipped():
    assert FAKE.find_candidates("x") == []


def test_letter_name_senses_are_skipped():
    d = Dictionary([entry("ri", "rí", ["The name of the Latin script letter R/r.", "to see"], pos="verb")])
    assert meanings(d.find_candidates(nfc("rí"))) == ["to see"]


def test_see_table_below_is_removed_from_meanings():
    d = Dictionary([entry("ti", "ti", ["Marks the relational aspect (see table below). It may refer to..."])])
    assert meanings(d.find_candidates("ti")) == ["Marks the relational aspect. It may refer to..."]


def test_strip_tones_keeps_dotted_letters():
    assert strip_tones(nfc("ọ̀pọ̀lọ́")) == nfc("ọpọlọ")
    assert strip_tones(nfc("ṣùgbọ́n")) == nfc("ṣugbọn")


def test_coverage_counts_repeats_and_lists_missing_words():
    words = [nfc("fò"), nfc("Fò"), "fo", "gidi"]  # fò twice, one loose, one missing
    c = coverage(FAKE, words)
    assert c["words"] == 4
    assert c["wordsWithExactMatch"] == 2
    assert c["unique"] == 3
    assert (c["exact"], c["toneInsensitive"]) == (1, 1)
    assert c["missing"] == ["gidi"]


# ---- The real dictionary (skipped if it hasn't been downloaded) ----

needs_download = pytest.mark.skipif(
    not DEFAULT_PATH.exists(), reason="run `python dictionary.py` to download it"
)


@pytest.fixture(scope="module")
def kaikki():
    return Dictionary.from_file()


@needs_download
def test_real_fo_includes_to_jump(kaikki):
    assert any("to jump" in m for m in meanings(kaikki.find_candidates(nfc("fò"))))


@needs_download
def test_real_frog_is_not_brain(kaikki):
    found = " ".join(meanings(kaikki.find_candidates(nfc("ọ̀pọ̀lọ́"))))
    assert "frog" in found
    assert "brain" not in found


@needs_download
def test_real_joined_word_parts_are_in_the_dictionary(kaikki):
    # nígbà itself is missing, but its parts ní + ìgbà are there.
    assert kaikki.find_candidates(nfc("nígbà")) == []
    assert kaikki.find_candidates(nfc("ní"))
    assert kaikki.find_candidates(nfc("ìgbà"))
