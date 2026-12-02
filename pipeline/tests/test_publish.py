"""Tests for publish.py. The joining needs nothing; the audio tests use the
real MP3 encoder on a short made-up sound (no voice model)."""

import numpy as np
import soundfile

import json

import pytest

from publish import build_library, library_entry, mp3_name, publish_story, site_story
from voice import save_wav

RATE = 16000

DEFINED = {
    "title": "Test",
    "source": "Test",
    "pages": [
        {
            "pageNumber": 1,
            "text": "Ọ̀pọ̀lọ́ fò.",
            "english": {"text": "The frog jumped.", "source": "ai"},
            "words": [
                {"position": 0, "text": "Ọ̀pọ̀lọ́", "definition": "frog", "definitionSource": "dictionary"},
                {"position": 1, "text": "fò", "after": ".", "definition": "jumped", "definitionSource": "ai",
                 "parts": [{"text": "fò", "definition": "jump", "definitionSource": "ai"}]},
            ],
            "phrases": [{"from": 0, "to": 1, "meaning": "the frog jumped", "source": "ai"}],
        },
        {
            "pageNumber": 2,
            "text": "Ó dàbọ̀.",
            "english": {"text": "Goodbye.", "source": "ai"},
            "words": [{"position": 0, "text": "Ó", "definition": "he", "definitionSource": "dictionary"}],
            "phrases": [],
        },
    ],
}

# Page 1 has a voice; page 2 doesn't yet.
VOICE = {
    "model": "test",
    "seed": 0,
    "sampleRate": RATE,
    "pages": [
        {"pageNumber": 1, "file": "audio/page-01.wav", "seconds": 1.0,
         "words": [{"position": 0, "start": 0.1, "end": 0.5}, {"position": 1, "start": 0.6, "end": 0.9}]},
    ],
}


def quiet(_):
    pass


def speech_like_sound(seconds=1.0):
    """A wobbling tone with pauses: something with clear starts and stops,
    so a shift in time would show."""
    t = np.arange(int(seconds * RATE)) / RATE
    tone = 0.5 * np.sin(2 * np.pi * 220 * t) * np.sin(2 * np.pi * 3 * t)
    tone[(t > 0.3) & (t < 0.45)] = 0  # a pause
    return tone.astype(np.float32)


# ---- Joining the meanings and the voice ----


def test_mp3_name_swaps_the_ending():
    assert mp3_name("audio/page-01.wav") == "audio/page-01.mp3"


def test_each_word_gets_its_own_start_and_end():
    words = site_story(DEFINED, VOICE)["pages"][0]["words"]
    assert [(w["start"], w["end"]) for w in words] == [(0.1, 0.5), (0.6, 0.9)]


def test_each_page_with_a_voice_gets_its_mp3():
    assert site_story(DEFINED, VOICE)["pages"][0]["audioUrl"] == "audio/page-01.mp3"


def test_a_page_without_a_voice_gets_no_audio_and_no_times():
    page = site_story(DEFINED, VOICE)["pages"][1]
    assert page["audioUrl"] is None
    assert (page["words"][0]["start"], page["words"][0]["end"]) == (None, None)


def test_a_story_with_no_voice_at_all_still_publishes():
    story = site_story(DEFINED, None)
    assert [p["audioUrl"] for p in story["pages"]] == [None, None]


def test_meanings_parts_and_phrases_come_through_unchanged():
    story = site_story(DEFINED, VOICE)
    assert (story["title"], story["source"]) == ("Test", "Test")
    page, original = story["pages"][0], DEFINED["pages"][0]
    assert page["english"] == original["english"]
    assert page["phrases"] == original["phrases"]
    word = page["words"][1]
    assert (word["text"], word["after"], word["definition"], word["definitionSource"]) == ("fò", ".", "jumped", "ai")
    assert word["parts"] == original["words"][1]["parts"]


# Page 1 has a picture: the frog, lit by word 0 and word 1 (fò, which also makes it jump).
PICTURES = {
    "pages": [
        {"pageNumber": 1, "file": "pictures/page-01.svg", "background": "#BFE0EF",
         "objects": [{"id": "frog", "label": "Frog", "kind": "obj", "name": None, "words": [0, 1]}],
         "moves": [{"word": 1, "tracks": [{"object": "frog", "seconds": 0.6, "easing": "ease-out",
                                           "pivot": [48, 36], "frames": [{"at": 0, "scale": 1}]}]}]},
    ],
}


def test_without_pictures_no_word_lights_anything():
    story = site_story(DEFINED, VOICE)
    assert all(w["objectId"] is None for page in story["pages"] for w in page["words"])
    assert [p["picture"] for p in story["pages"]] == [None, None]


def test_each_word_gets_the_object_it_lights_up():
    words = site_story(DEFINED, VOICE, PICTURES)["pages"][0]["words"]
    assert [w["objectId"] for w in words] == ["frog", "frog"]


def test_a_page_with_a_picture_gets_its_file_objects_and_moves():
    picture = site_story(DEFINED, VOICE, PICTURES)["pages"][0]["picture"]
    assert picture["file"] == "pictures/page-01.svg"
    assert picture["background"] == "#BFE0EF"
    assert picture["moves"] == PICTURES["pages"][0]["moves"]
    # The words are on each word now (objectId), so the objects don't repeat them.
    assert picture["objects"] == [{"id": "frog", "label": "Frog", "kind": "obj", "name": None}]


def test_a_page_without_a_picture_gets_none():
    page = site_story(DEFINED, VOICE, PICTURES)["pages"][1]
    assert page["picture"] is None
    assert page["words"][0]["objectId"] is None


def test_the_picture_file_is_copied_to_the_site(tmp_path):
    output, site = tmp_path / "output", tmp_path / "site"
    (output / "pictures").mkdir(parents=True)
    (output / "pictures" / "page-01.svg").write_text("<svg></svg>", encoding="utf-8")
    publish_story(DEFINED, None, output, site, PICTURES, log=quiet)
    assert (site / "pictures" / "page-01.svg").read_text(encoding="utf-8") == "<svg></svg>"


def test_joining_does_not_change_what_it_was_given():
    site_story(DEFINED, VOICE)
    assert "start" not in DEFINED["pages"][0]["words"][0]


# ---- The audio ----


def publish_one_page(tmp_path, wave):
    output, site = tmp_path / "output", tmp_path / "site"
    save_wav(wave, RATE, output / "audio" / "page-01.wav")
    publish_story(DEFINED, VOICE, output, site, log=quiet)
    return output / "audio" / "page-01.wav", site / "audio" / "page-01.mp3"


def test_one_mp3_per_page_with_a_voice(tmp_path):
    publish_one_page(tmp_path, speech_like_sound())
    assert [p.name for p in (tmp_path / "site" / "audio").iterdir()] == ["page-01.mp3"]


def test_the_mp3_is_much_smaller_than_the_wav(tmp_path):
    wav, mp3 = publish_one_page(tmp_path, speech_like_sound(3.0))
    assert mp3.stat().st_size < wav.stat().st_size / 4


def test_the_mp3_keeps_the_rate_and_length(tmp_path):
    wave = speech_like_sound()
    _, mp3 = publish_one_page(tmp_path, wave)
    back, rate = soundfile.read(mp3, dtype="float32")
    assert rate == RATE
    assert abs(len(back) - len(wave)) <= RATE // 100  # within 10 ms


def test_the_mp3_is_not_shifted_in_time(tmp_path):
    # MP3 encoders add a little silence at the start. If it weren't skipped
    # on playback, the highlighting and word clips would run late.
    wave = speech_like_sound()
    _, mp3 = publish_one_page(tmp_path, wave)
    back, _ = soundfile.read(mp3, dtype="float32")
    n = min(len(wave), len(back))

    def match(shift):  # how well the two line up if one is moved by `shift` samples
        a, b = (wave[:n - shift], back[shift:n]) if shift >= 0 else (wave[-shift:n], back[:n + shift])
        return float(np.dot(a, b))

    best = max(range(-800, 801, 2), key=match)
    assert abs(best) <= RATE // 100  # within 10 ms


# ---- The library ----

INFO = {"title": "Test", "yorubaTitle": "Àwọn Ọ̀rẹ́", "source": "Test", "blurb": "Two friends."}


def test_the_story_gets_its_yoruba_title_blurb_and_length():
    story = site_story(DEFINED, VOICE, PICTURES, INFO)
    assert (story["yorubaTitle"], story["blurb"], story["seconds"]) == ("Àwọn Ọ̀rẹ́", "Two friends.", 1.0)


def test_a_story_without_a_voice_has_no_length():
    assert site_story(DEFINED, None)["seconds"] is None


def test_a_library_card_has_what_the_front_page_shows():
    card = library_entry("frogs", site_story(DEFINED, VOICE, PICTURES, INFO))
    assert card == {"id": "frogs", "title": "Test", "yorubaTitle": "Àwọn Ọ̀rẹ́", "source": "Test",
                    "blurb": "Two friends.", "pageCount": 2, "seconds": 1.0,
                    "cover": "frogs/pictures/page-01.svg"}


def test_a_story_with_no_pictures_has_no_cover():
    assert library_entry("frogs", site_story(DEFINED, VOICE, None, INFO))["cover"] is None


def test_a_card_without_a_yoruba_title_or_blurb_says_what_to_add():
    with pytest.raises(ValueError, match="frogs: add yorubaTitle, blurb to input/frogs/info.json"):
        library_entry("frogs", site_story(DEFINED, VOICE))


def test_the_library_lists_every_published_story_in_order(tmp_path):
    for story_id in ("zebra", "ant"):
        (tmp_path / story_id).mkdir()
        story = site_story(DEFINED, VOICE, None, INFO)
        (tmp_path / story_id / "story.json").write_text(json.dumps(story), encoding="utf-8")
    (tmp_path / "not-a-story").mkdir()                      # a folder with no story.json is skipped
    assert [card["id"] for card in build_library(tmp_path)["stories"]] == ["ant", "zebra"]
