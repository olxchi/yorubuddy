import json
import unicodedata

import pytest

from paths import save_json, story_text_path
from split import (
    build_story,
    is_word_char,
    split_pages,
    split_token,
    split_words,
)


def nfc(s):
    """Normalize test strings the same way the pipeline does."""
    return unicodedata.normalize("NFC", s)


def rebuild(words):
    """Glue words back into the page text they came from."""
    return " ".join(w["before"] + w["text"] + w["after"] for w in words)


# ---- Small made-up inputs: one behavior per test ----


def test_pages_are_separated_by_blank_lines():
    assert split_pages("Page one.\n\nPage two.\n") == ["Page one.", "Page two."]


def test_extra_blank_lines_do_not_make_empty_pages():
    assert split_pages("\n\nPage one.\n\n\n\nPage two.\n\n\n") == ["Page one.", "Page two."]


def test_pages_are_normalized_to_nfc():
    # "e" + combining dot below, stored as two characters...
    decomposed = "ẹ"
    # ...comes out as the single character "ẹ" (U+1EB9).
    assert split_pages(decomposed) == ["ẹ"]


def test_tone_marks_count_as_part_of_a_word():
    assert is_word_char("\u0300")  # combining grave (low tone)
    assert is_word_char("\u0301")  # combining acute (high tone)
    assert not is_word_char(".")
    assert not is_word_char("’")  # ’


@pytest.mark.parametrize(
    "token, expected",
    [
        ("gidi.", ("", "gidi", ".")),
        ("‘Èyí", ("‘", "Èyí", "")),
        ("yìí,’", ("", "yìí", ",’")),
        ("Gbosa!", ("", "Gbosa", "!")),
        ("lásán:", ("", "lásán", ":")),
        ("...", ("...", "", "")),
    ],
)
def test_split_token_peels_punctuation_off_the_edges(token, expected):
    assert split_token(nfc(token)) == tuple(nfc(part) for part in expected)


def test_tone_mark_at_the_end_of_a_word_is_kept():
    # The low tone on "ẹ̀" is a separate character right before the "."
    [word] = split_words(nfc("rẹ̀.’"))
    assert word["text"] == nfc("rẹ̀")
    assert word["after"] == ".’"


def test_yoruba_word_with_stacked_marks_stays_whole():
    words = split_words(nfc("ọ̀pọ̀lọ́ kan"))
    assert [w["text"] for w in words] == [nfc("ọ̀pọ̀lọ́"), "kan"]


def test_hyphenated_word_stays_one_word():
    [word] = split_words(nfc("ṣọ̀bọ̀lọ̀-ṣọ̀bọ̀lọ̀"))
    assert word["text"] == nfc("ṣọ̀bọ̀lọ̀-ṣọ̀bọ̀lọ̀")


def test_punctuation_only_chunk_joins_the_previous_word():
    words = split_words(nfc("pé ... ‘Máṣe"))
    assert [w["text"] for w in words] == ["pé", nfc("Máṣe")]
    assert words[0]["after"] == " ..."
    assert words[1]["before"] == "‘"


def test_punctuation_only_chunk_at_page_start_joins_the_next_word():
    words = split_words("... kan")
    assert words == [{"position": 0, "text": "kan", "before": "... ", "after": ""}]


def test_positions_count_up_from_zero():
    words = split_words("a b ... c")
    assert [w["position"] for w in words] == [0, 1, 2]


# ---- The real story ----


@pytest.fixture(scope="module")
def story():
    text = story_text_path("frog-and-mouse").read_text(encoding="utf-8")
    return build_story(text, title="Test", source="WorldStories")


def test_real_story_has_18_pages_and_441_words(story):
    assert len(story["pages"]) == 18
    assert sum(len(p["words"]) for p in story["pages"]) == 441


def test_page_numbers_count_up_from_one(story):
    assert [p["pageNumber"] for p in story["pages"]] == list(range(1, 19))


def test_every_page_rebuilds_to_its_original_text(story):
    # No character is lost or invented: before + text + after covers everything.
    for page in story["pages"]:
        assert rebuild(page["words"]) == page["text"], f"page {page['pageNumber']}"


def test_no_word_starts_or_ends_with_punctuation(story):
    for page in story["pages"]:
        for word in page["words"]:
            assert is_word_char(word["text"][0]), word
            assert is_word_char(word["text"][-1]), word


def test_saved_json_reads_back_the_same_and_stays_readable(story, tmp_path):
    path = tmp_path / "nested" / "split.json"
    save_json(story, path)

    raw = path.read_text(encoding="utf-8")
    assert nfc("ọ̀pọ̀lọ́") in raw  # written as letters, not \u escapes
    assert json.loads(raw) == story
