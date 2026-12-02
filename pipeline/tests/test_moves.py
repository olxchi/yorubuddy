"""Tests for pictures/moves.py: the standard moves, playing them back, and the rope pull."""

import math

import pytest

from pictures.moves import STANDARD, pull, rope_bend, track, turn, value_at


def test_a_standard_move_gets_its_pivot_from_the_objects_size():
    t = track("frog", "wave", 100, 50)
    assert t["object"] == "frog"
    assert t["pivot"] == [20, 50]          # wave turns around the bottom left (20%, 100%)
    assert t["seconds"] == STANDARD["wave"][0]


def test_an_unknown_move_names_the_ones_that_exist():
    with pytest.raises(ValueError, match="pop"):
        track("frog", "moonwalk", 10, 10)


def test_every_standard_move_starts_at_zero_and_ends_at_one():
    for name, (seconds, easing, pivot, frames) in STANDARD.items():
        assert frames[0]["at"] == 0 and frames[-1]["at"] == 1, name
        assert [f["at"] for f in frames] == sorted(f["at"] for f in frames), name


def test_the_jump_lands_down_and_to_the_right():
    t = track("frog", "jump", 100, 50)
    assert (value_at(t, 99, "x"), value_at(t, 99, "y")) == (320, 170)
    assert min(f["y"] for f in t["frames"]) < -100   # it goes up first


def test_playback_rests_before_the_start_and_holds_the_end():
    t = {"seconds": 2, "easing": "linear", "frames": [{"at": 0, "x": 0}, {"at": 1, "x": 100}]}
    assert value_at(t, -1, "x") == 0
    assert value_at(t, 1, "x") == 50
    assert value_at(t, 5, "x") == 100


def test_a_value_the_frames_leave_out_rests():
    t = {"seconds": 1, "easing": "linear", "frames": [{"at": 0, "x": 0}, {"at": 1, "x": 10}]}
    assert value_at(t, 0.5, "scale") == 1
    assert value_at(t, 0.5, "rotate") == 0


def test_easing_starts_and_ends_in_the_same_place_but_moves_differently():
    for easing in ("ease-in", "ease-out", "ease-in-out"):
        t = {"seconds": 1, "easing": easing, "frames": [{"at": 0, "x": 0}, {"at": 1, "x": 100}]}
        assert value_at(t, 0, "x") == pytest.approx(0, abs=1e-6)
        assert value_at(t, 1, "x") == pytest.approx(100)
    slow_start = {"seconds": 1, "easing": "ease-in", "frames": [{"at": 0, "x": 0}, {"at": 1, "x": 100}]}
    assert value_at(slow_start, 0.25, "x") < 25


def test_turning_a_point_a_quarter_turn_clockwise():
    x, y = turn(10, 0, 90)
    assert (round(x, 6), round(y, 6)) == (0, 10)    # on screen, y points down


def test_a_slack_rope_hangs_and_a_tight_one_is_straight():
    assert rope_bend((0, 0), (100, 0), 100) == (50, 0)
    assert rope_bend((0, 0), (100, 0), 120)[1] > 0


# ---- The rope pull ----

FLOOR = [(500, 300, "ground"), (None, 430, "water")]


def test_a_rope_never_stretches():
    def end_at(t):           # the end flies off to the right and down
        return 400 + 300 * t, 200 + 100 * t

    length, moments = pull(end_at, (300, 300), 0, FLOOR, seconds=1.0)
    for share, pulled, _, end in moments:
        assert math.dist(pulled, end) <= length + 1e-6


def test_with_the_end_standing_still_the_pulled_thing_stays_put():
    length, moments = pull(lambda t: (400, 250), (300, 300), 0, FLOOR, seconds=1.0)
    assert all(math.dist(pulled, (300, 300)) < 0.5 for _, pulled, _, _ in moments)


def test_the_pulled_thing_is_dragged_after_the_end_and_never_falls_through_the_floor():
    def end_at(t):
        return 400 + 500 * min(t, 0.5), 250 + 300 * min(t, 0.5)

    _, moments = pull(end_at, (300, 300), 0, FLOOR, seconds=1.5)
    first, last = moments[0][1], moments[-1][1]
    assert last[0] > first[0] + 200                     # it went a long way right
    for _, (x, y), _, _ in moments:
        assert y <= (300 if x < 500 else 430) + 1e-6
