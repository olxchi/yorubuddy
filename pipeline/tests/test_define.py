"""Tests for define.py with hand-written Gemini answers: no internet."""

import unicodedata

import pytest

from define import (
    DefineError,
    build_prompt,
    check_answer,
    define_page,
    define_story,
    progress_bar,
    summarize,
)
from fuelix import FuelixError
from split import build_story


def nfc(s):
    return unicodedata.normalize("NFC", s)


STORY = build_story(
    nfc("Ẹranko asín àti ọ̀pọ̀lọ́ wà nígbà kan rí.\n\nỌ̀pọ̀lọ́ náà fò."),
    title="Test", source="Test",
)
PAGE = STORY["pages"][0]  # 0 Ẹranko 1 asín 2 àti 3 ọ̀pọ̀lọ́ 4 wà 5 nígbà 6 kan 7 rí

FROG = {"id": "frog-1", "word": nfc("ọ̀pọ̀lọ́"), "partOfSpeech": "noun",
        "meaning": "toad, frog", "match": "exact"}
KAN = {"id": "kan-1", "word": "kan", "partOfSpeech": "num",
       "meaning": "one", "match": "exact"}
CANDIDATES = {3: [FROG], 6: [KAN]}


def answer_for(page, overrides=None):
    """A valid answer: every word gets its own meaning, unless overridden by position."""
    words = []
    for w in page["words"]:
        item = {"position": w["position"], "dictionaryId": None,
                "meaning": f"meaning of {w['text']}", "parts": []}
        item.update((overrides or {}).get(w["position"], {}))
        words.append(item)
    return {"translation": "Once upon a time...", "words": words, "phrases": []}


def word_at(checked, position):
    return next(w for w in checked["words"] if w["position"] == position)


# ---- build_prompt ----


def test_prompt_names_the_languages_and_the_audience():
    prompt = build_prompt(STORY, PAGE, CANDIDATES)
    assert "Translate the page from Yoruba into English" in prompt
    assert "beginners of any age" in prompt


def test_prompt_includes_the_whole_story_for_context():
    prompt = build_prompt(STORY, PAGE, CANDIDATES)
    assert STORY["pages"][1]["text"] in prompt  # another page, not just this one


def test_prompt_numbers_words_and_lists_their_entries():
    prompt = build_prompt(STORY, PAGE, CANDIDATES)
    assert nfc("[3] ọ̀pọ̀lọ́\n    - frog-1: (noun) toad, frog") in prompt
    assert nfc("[5] nígbà\n    (no dictionary entries)") in prompt


def test_prompt_flags_entries_whose_tones_differ():
    loose = {**FROG, "match": "tone-insensitive", "word": nfc("ọpọlọ")}
    prompt = build_prompt(STORY, PAGE, {3: [loose]})
    assert nfc("[spelled ọpọlọ: tones differ]") in prompt


# ---- check_answer: one test per rule ----


def test_valid_id_uses_the_dictionary_wording():
    answer = answer_for(PAGE, {3: {"dictionaryId": "frog-1", "meaning": "a frog!"}})
    checked, warnings = check_answer(PAGE, CANDIDATES, answer)
    frog = word_at(checked, 3)
    assert (frog["definition"], frog["definitionSource"], frog["dictionaryId"]) == \
        ("toad, frog", "dictionary", "frog-1")
    assert warnings == []


def test_id_sent_for_a_different_word_does_not_count():
    # kan-1 is real, but we sent it for word 6, not word 3.
    answer = answer_for(PAGE, {3: {"dictionaryId": "kan-1", "meaning": "frog"}})
    checked, warnings = check_answer(PAGE, CANDIDATES, answer)
    assert word_at(checked, 3)["definitionSource"] == "ai"
    assert "kan-1" in warnings[0]


def test_made_up_id_falls_back_to_ai_with_a_warning():
    answer = answer_for(PAGE, {3: {"dictionaryId": "invented-99", "meaning": "frog"}})
    checked, warnings = check_answer(PAGE, CANDIDATES, answer)
    frog = word_at(checked, 3)
    assert (frog["definition"], frog["definitionSource"], frog["dictionaryId"]) == ("frog", "ai", None)
    assert len(warnings) == 1


def test_shortened_id_is_accepted_if_it_ends_exactly_one_id_we_sent():
    # Seen on page 8: we sent "en-afẹfẹ-yo-noun-~3ZHPhiY", the model wrote back "~3ZHPhiY".
    answer = answer_for(PAGE, {3: {"dictionaryId": "-1", "meaning": None}})
    checked, warnings = check_answer(PAGE, CANDIDATES, answer)
    frog = word_at(checked, 3)
    assert (frog["definition"], frog["definitionSource"], frog["dictionaryId"]) == \
        ("toad, frog", "dictionary", "frog-1")
    assert "shortened" in warnings[0]


def test_shortened_id_that_could_be_two_ids_is_not_guessed():
    toad = {**FROG, "id": "toad-1", "meaning": "toad"}
    answer = answer_for(PAGE, {3: {"dictionaryId": "-1", "meaning": "frog"}})
    checked, warnings = check_answer(PAGE, {3: [FROG, toad]}, answer)
    assert word_at(checked, 3)["definitionSource"] == "ai"  # falls back to its own meaning
    assert "didn't send" in warnings[0]


def test_own_meaning_without_id_is_ai():
    checked, warnings = check_answer(PAGE, CANDIDATES, answer_for(PAGE))
    assert word_at(checked, 7)["definitionSource"] == "ai"
    assert warnings == []


def test_no_id_and_no_meaning_is_an_error():
    answer = answer_for(PAGE, {7: {"meaning": None}})
    with pytest.raises(DefineError, match="word 7"):
        check_answer(PAGE, CANDIDATES, answer)


def test_missing_word_is_an_error():
    answer = answer_for(PAGE)
    answer["words"] = [w for w in answer["words"] if w["position"] != 4]
    with pytest.raises(DefineError, match=r"\[4\]"):
        check_answer(PAGE, CANDIDATES, answer)


def test_word_answered_twice_is_an_error():
    answer = answer_for(PAGE)
    answer["words"].append(dict(answer["words"][0]))
    with pytest.raises(DefineError, match="twice"):
        check_answer(PAGE, CANDIDATES, answer)


def test_answer_for_a_word_that_does_not_exist_is_an_error():
    answer = answer_for(PAGE)
    answer["words"].append({"position": 99, "dictionaryId": None, "meaning": "x", "parts": []})
    with pytest.raises(DefineError, match="99"):
        check_answer(PAGE, CANDIDATES, answer)


def test_missing_translation_is_an_error():
    answer = answer_for(PAGE)
    answer["translation"] = " "
    with pytest.raises(DefineError, match="translation"):
        check_answer(PAGE, CANDIDATES, answer)


def test_translation_is_saved_and_labeled_ai():
    checked, _ = check_answer(PAGE, CANDIDATES, answer_for(PAGE))
    assert checked["english"] == {"text": "Once upon a time...", "source": "ai"}


def test_parts_of_a_joined_word_are_kept_and_labeled_ai():
    parts = [{"text": "ní", "meaning": "at, in"}, {"text": nfc("ìgbà"), "meaning": "time"}]
    answer = answer_for(PAGE, {5: {"meaning": "when", "parts": parts}})
    checked, _ = check_answer(PAGE, CANDIDATES, answer)
    assert word_at(checked, 5)["parts"] == [
        {"text": "ní", "definition": "at, in", "definitionSource": "ai"},
        {"text": nfc("ìgbà"), "definition": "time", "definitionSource": "ai"},
    ]


def test_ordinary_words_have_no_parts_field():
    checked, _ = check_answer(PAGE, CANDIDATES, answer_for(PAGE))
    assert "parts" not in word_at(checked, 4)


def test_a_single_part_is_dropped_with_a_warning():
    answer = answer_for(PAGE, {4: {"parts": [{"text": "wà", "meaning": "be"}]}})
    checked, warnings = check_answer(PAGE, CANDIDATES, answer)
    assert "parts" not in word_at(checked, 4)
    assert "one part" in warnings[0]


def test_valid_phrase_is_kept_and_labeled_ai():
    answer = answer_for(PAGE)
    answer["phrases"] = [{"from": 5, "to": 7, "meaning": "once upon a time"}]
    checked, warnings = check_answer(PAGE, CANDIDATES, answer)
    assert checked["phrases"] == [{"from": 5, "to": 7, "meaning": "once upon a time", "source": "ai"}]
    assert warnings == []


@pytest.mark.parametrize("start, end", [(5, 42), (7, 5), (5, 5)])
def test_phrase_outside_the_page_or_backwards_is_dropped(start, end):
    answer = answer_for(PAGE)
    answer["phrases"] = [{"from": start, "to": end, "meaning": "something"}]
    checked, warnings = check_answer(PAGE, CANDIDATES, answer)
    assert checked["phrases"] == []
    assert "dropped phrase" in warnings[0]


def test_punctuation_fields_are_kept():
    checked, _ = check_answer(PAGE, CANDIDATES, answer_for(PAGE))
    assert word_at(checked, 7)["after"] == "."


# ---- define_page: the three steps together ----


class FakeDictionary:
    def find_candidates(self, word):
        return [FROG] if nfc(word) == nfc("ọ̀pọ̀lọ́") else []


def test_define_page_sends_the_prompt_and_checks_the_reply():
    sent = []

    def fake_ask(prompt, shape):
        sent.append(prompt)
        return answer_for(PAGE, {3: {"dictionaryId": "frog-1"}}), "fake-model"

    record = define_page(STORY, PAGE, FakeDictionary(), ask=fake_ask)
    assert record["model"] == "fake-model"
    assert record["asked"] is True
    assert "frog-1" in sent[0]  # the candidates went into the prompt
    assert word_at(record["page"], 3)["definitionSource"] == "dictionary"
    assert record["warnings"] == []


# ---- define_story: progress is saved and reused ----


class CountingGemini:
    """A fake Gemini that answers any page, counts calls, and can fail on cue."""

    def __init__(self, fail_on_call=None):
        self.calls = 0
        self.fail_on_call = fail_on_call

    def __call__(self, prompt, shape):
        self.calls += 1
        if self.calls == self.fail_on_call:
            raise FuelixError("both models busy")
        page = next(p for p in STORY["pages"] if f"=== Page {p['pageNumber']} ===" in prompt)
        return answer_for(page), "fake-model"


def define(ask, progress, dictionary=None):
    return define_story(STORY, dictionary or FakeDictionary(), progress, ask=ask, log=lambda _: None)


def test_every_page_is_asked_the_first_time(tmp_path):
    gemini = CountingGemini()
    defined = define(gemini, tmp_path / "progress.json")
    assert gemini.calls == 2
    assert [p["pageNumber"] for p in defined["pages"]] == [1, 2]
    assert defined["pages"][0]["definedBy"] == "fake-model"


def test_second_run_asks_nothing(tmp_path):
    progress = tmp_path / "progress.json"
    define(CountingGemini(), progress)
    gemini = CountingGemini()
    again = define(gemini, progress)
    assert gemini.calls == 0
    assert again["pages"][1]["english"]["text"] == "Once upon a time..."


def test_only_the_page_whose_prompt_changed_is_asked_again(tmp_path):
    progress = tmp_path / "progress.json"
    define(CountingGemini(), progress)

    class ChangedDictionary(FakeDictionary):
        def find_candidates(self, word):  # new entries for "fò", which is only on page 2
            return [{**KAN, "id": "fo-1"}] if word == nfc("fò") else super().find_candidates(word)

    gemini = CountingGemini()
    define(gemini, progress, ChangedDictionary())
    assert gemini.calls == 1


def test_changing_the_instructions_asks_every_page_again(tmp_path, monkeypatch):
    progress = tmp_path / "progress.json"
    define(CountingGemini(), progress)
    monkeypatch.setattr("define.INSTRUCTIONS", "New wording.")
    gemini = CountingGemini()
    define(gemini, progress)
    assert gemini.calls == 2


def test_a_failure_keeps_the_pages_already_done(tmp_path):
    progress = tmp_path / "progress.json"
    with pytest.raises(FuelixError):
        define(CountingGemini(fail_on_call=2), progress)  # page 2 fails

    gemini = CountingGemini()
    define(gemini, progress)
    assert gemini.calls == 1  # only page 2 is asked again


def test_progress_bar_fills_as_pages_are_done():
    assert progress_bar(0, 18, width=6) == "[░░░░░░] 0/18 pages"
    assert progress_bar(9, 18, width=6) == "[███░░░] 9/18 pages"
    assert progress_bar(18, 18, width=6) == "[██████] 18/18 pages"


def test_summary_counts_sources_joined_words_and_phrases():
    defined = {"pages": [{
        "words": [{"definitionSource": "dictionary"}, {"definitionSource": "ai", "parts": []},
                  {"definitionSource": "ai"}],
        "phrases": [{"from": 0, "to": 1}],
    }]}
    assert summarize(defined) == {"dictionary": 1, "ai": 2, "joined": 1, "phrases": 1}
