"""Tests for voice.py with a fake voice: no model, no waiting."""

import numpy as np
import pytest
from scipy.io import wavfile

from split import build_story
from voice import MODEL, SEED, page_file, save_wav, voice_story, word_times

RATE = 16000
STORY = build_story("Ẹ káàárọ̀.\n\nỌ̀pọ̀lọ́ náà fò.\n\nÓ dàbọ̀.", title="Test", source="Test")


def fake_speak(text):
    """Half a second of quiet sound per word, so longer text gives longer audio.
    Each word starts on the half second and lasts 0.4 s."""
    count = len(text.split())
    wave = np.full(count * RATE // 2, 0.1, dtype=np.float32)
    return wave, [{"start": i * 0.5, "end": i * 0.5 + 0.4} for i in range(count)]


def test_page_files_are_numbered_with_two_digits():
    assert page_file(3) == "page-03.wav"
    assert page_file(12) == "page-12.wav"


def test_every_page_gets_its_own_wav_file(tmp_path):
    voice_story(STORY, tmp_path, fake_speak, RATE, log=lambda _: None)
    assert sorted(p.name for p in tmp_path.iterdir()) == ["page-01.wav", "page-02.wav", "page-03.wav"]


def test_the_list_says_which_file_is_which_page_and_how_long(tmp_path):
    voice = voice_story(STORY, tmp_path, fake_speak, RATE, log=lambda _: None)
    page = voice["pages"][1]  # 3 words
    assert (page["pageNumber"], page["file"], page["seconds"]) == (2, "audio/page-02.wav", 1.5)
    assert (voice["model"], voice["seed"], voice["sampleRate"]) == (MODEL, SEED, RATE)


def test_each_page_is_read_from_its_own_text(tmp_path):
    heard = []
    voice_story(STORY, tmp_path, lambda text: heard.append(text) or fake_speak(text), RATE, log=lambda _: None)
    assert heard == [p["text"] for p in STORY["pages"]]


def test_saved_wav_plays_back_at_the_same_rate_and_length(tmp_path):
    wave = np.linspace(-0.5, 0.5, RATE, dtype=np.float32)  # one second
    save_wav(wave, RATE, tmp_path / "x.wav")
    rate, data = wavfile.read(tmp_path / "x.wav")
    assert rate == RATE
    assert len(data) == RATE
    assert data.dtype == np.int16  # the kind every player can open


def test_too_loud_sound_is_clipped_not_wrapped_around(tmp_path):
    save_wav(np.array([2.0, -2.0], dtype=np.float32), RATE, tmp_path / "x.wav")
    _, data = wavfile.read(tmp_path / "x.wav")
    assert list(data) == [32767, -32767]


# ---- Word timings ----


def test_each_word_gets_its_position_start_and_end(tmp_path):
    voice = voice_story(STORY, tmp_path, fake_speak, RATE, log=lambda _: None)
    assert voice["pages"][1]["words"] == [
        {"position": 0, "start": 0.0, "end": 0.4},
        {"position": 1, "start": 0.5, "end": 0.9},
        {"position": 2, "start": 1.0, "end": 1.4},
    ]


def test_a_page_where_the_voice_skipped_a_word_stops_with_its_page_number(tmp_path):
    def skips_last_word(text):
        wave, times = fake_speak(text)
        return wave, times[:-1]

    with pytest.raises(ValueError, match="page 1: the voice said 1 words, but the page has 2"):
        voice_story(STORY, tmp_path, skips_last_word, RATE, log=lambda _: None)


def test_word_times_adds_up_the_steps_of_each_letter():
    # "|o|" then a space then "|n|": o is steps 1-3, n is steps 8-10.
    tokens = ["|", "o", "|", " ", "|", "n", "|"]
    steps = [1, 2, 1, 3, 1, 2, 1]
    assert word_times(tokens, steps, 0.5) == [{"start": 0.5, "end": 1.5}, {"start": 4.0, "end": 5.0}]


def test_a_word_runs_from_its_first_letter_to_its_last():
    # Blanks inside a word are part of it; the blanks either side are not.
    tokens = ["|", "k", "|", "a", "|", "n", "|"]
    steps = [2, 1, 1, 1, 1, 1, 2]
    assert word_times(tokens, steps, 1) == [{"start": 2, "end": 7}]


def test_letters_with_tone_marks_count_as_letters():
    tokens = ["|", "w", "|", "à", "|", " ", "|", "ọ̀", "|"]
    assert len(word_times(tokens, [1] * len(tokens), 1)) == 2


def test_times_are_rounded_to_the_millisecond():
    # One step is 16 ms in the real model.
    assert word_times(["|", "a", "|"], [1, 3, 1], 0.016) == [{"start": 0.016, "end": 0.064}]


def test_steps_and_letters_must_line_up():
    with pytest.raises(ValueError):
        word_times(["|", "a", "|"], [1, 2], 1)
