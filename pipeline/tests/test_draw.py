"""Tests for draw.py: turning a story's scenes into picture files and pictures.json."""

import pytest

from draw import check_words, draw_story, load_scenes, picture_file
from paths import load_json, scenes_path, stage_path
from pictures.scene import Scene
from pictures.sprites import frog

SPLIT = {"pages": [{"pageNumber": 1, "words": [{"position": 0, "text": "Ọ̀pọ̀lọ́"}, {"position": 1, "text": "fò"}]}]}


def frog_scene(words=(0,)):
    return Scene().obj("frog", "Frog", list(words), frog(), 100, 200)


def test_picture_files_are_named_by_page():
    assert picture_file(7) == "pictures/page-07.svg"


def test_each_scene_becomes_an_svg_and_an_entry(tmp_path):
    data = draw_story(SPLIT, {1: frog_scene().move(1, "frog", "pop")}, tmp_path)
    page = data["pages"][0]
    assert (page["pageNumber"], page["file"]) == (1, "pictures/page-01.svg")
    assert page["objects"][0]["words"] == [0, 1]
    assert (tmp_path / "pictures" / "page-01.svg").read_text(encoding="utf-8").startswith("<svg")


def test_no_scenes_means_no_pictures(tmp_path):
    assert draw_story(SPLIT, {}, tmp_path) == {"pages": []}


def test_a_scene_for_a_page_the_story_does_not_have(tmp_path):
    with pytest.raises(ValueError, match="draws page 9"):
        draw_story(SPLIT, {9: frog_scene()}, tmp_path)


def test_a_word_that_is_not_on_the_page():
    with pytest.raises(ValueError, match="word 5 should light 'frog'"):
        check_words(SPLIT["pages"][0], frog_scene(words=[5]).data())


def test_a_moving_word_that_is_not_on_the_page():
    # A word that moves something also lights it, so that check is the one that catches it.
    with pytest.raises(ValueError, match="word 4 should light 'frog'"):
        check_words(SPLIT["pages"][0], frog_scene().move(4, "frog", "pop").data())


def test_scenes_py_needs_a_scenes_function(tmp_path):
    path = tmp_path / "scenes.py"
    path.write_text("x = 1\n", encoding="utf-8")
    with pytest.raises(ValueError, match="scenes\\(\\)"):
        load_scenes(path)


def test_the_real_story_draws_without_errors(tmp_path):
    split = load_json(stage_path("frog-and-mouse", "split"))
    data = draw_story(split, load_scenes(scenes_path("frog-and-mouse")), tmp_path)
    assert [p["pageNumber"] for p in data["pages"]] == list(range(1, 19))
    page_7 = data["pages"][6]
    assert {o["id"] for o in page_7["objects"]} == {"water", "tree", "rope", "shrew", "frog"}
