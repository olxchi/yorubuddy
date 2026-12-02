"""Tests for pictures/scene.py: building a page's picture and what the website gets."""

import re

import pytest

from pictures.scene import Item, Scene, num
from pictures.sprites import frog, frog_dive, river_c, shrew, tree

FLOOR = [(545, 300, "ground"), (None, 428, "water")]


def small_scene():
    sc = Scene("day")
    sc.decor(tree(), 0, 0)
    sc.obj("frog", "Frog", [0], frog(), 100, 200)
    sc.obj("water", "Water", [3], river_c(1280, 140, "#4F97BC"), 0, 380, kind="region")
    return sc


def test_num_writes_short_numbers():
    assert (num(12.0), num(3.14159), num(-0.001), num(-2.5)) == ("12", "3.14", "0", "-2.5")


def test_an_object_needs_words_or_a_name():
    with pytest.raises(ValueError, match="needs words"):
        Scene().obj("rope", "Rope", [], frog(), 0, 0)


def test_two_objects_cannot_share_an_id():
    sc = small_scene()
    with pytest.raises(ValueError, match="two objects"):
        sc.obj("frog", "Another frog", [1], frog(), 0, 0)


def test_a_word_can_light_only_one_object():
    sc = small_scene()
    sc.obj("tree", "Tree", [0], tree(), 0, 0)
    with pytest.raises(ValueError, match="lights both"):
        sc.links()


def test_moving_something_needs_it_to_exist():
    with pytest.raises(ValueError, match="no object called"):
        small_scene().move(1, "hawk", "pop")


def test_a_word_that_moves_something_also_lights_it():
    sc = small_scene().move(5, "frog", "pop")
    assert sc.links() == {0: "frog", 3: "water", 5: "frog"}
    assert [o["words"] for o in sc.data()["objects"]] == [[0, 5], [3]]


def test_the_website_data_lists_only_tappable_things():
    data = small_scene().move(5, "frog", "pop").data()
    assert [o["id"] for o in data["objects"]] == ["frog", "water"]
    assert data["moves"][0]["word"] == 5
    assert data["moves"][0]["tracks"][0]["object"] == "frog"


def test_the_svg_marks_each_tappable_object_and_not_the_decoration():
    svg = small_scene().svg()
    assert re.findall(r'data-object="(\w+)"', svg) == ["frog", "water"]
    assert svg.count('class="deco"') == 1
    assert svg.count('<g class="move">') == 2
    assert 'class="outline"' in svg            # the region's dashed outline, hidden until lit


def test_a_named_object_gets_a_hidden_tag():
    sc = Scene().obj("rope", "Rope", [], frog(), 300, 200, name=("okùn", "rope"))
    svg = sc.svg()
    assert 'data-tag="rope" visibility="hidden"' in svg
    assert "okùn" in svg
    assert sc.data()["objects"][0]["name"] == {"text": "okùn", "meaning": "rope"}


def test_labels_are_made_safe_for_the_svg():
    svg = Scene().obj("a", 'The "big" <frog>', [0], frog(), 0, 0).svg()
    assert 'aria-label="The &quot;big&quot; &lt;frog&gt;"' in svg


def test_inside_a_hole_the_background_is_earth():
    assert Scene(bg="inside").background != Scene("day").background


def test_a_point_on_a_mirrored_sprite_moves_to_the_other_side():
    w, h, _ = shrew()
    plain, mirrored = Item(shrew(), 0, 0), Item(shrew(), 0, 0, flip=True)
    assert plain.to_local(0, 10)[0] == pytest.approx(0)
    assert mirrored.to_local(0, 10)[0] == pytest.approx(w)


def test_a_turned_and_mirrored_sprite_is_turned_first_then_mirrored():
    # A point to the right of the middle, turned 90 degrees clockwise, ends up below the middle;
    # mirroring then leaves it there. (Mirroring first would make no difference here, so also
    # check one above the middle: turned it goes right, then mirrored it goes left.)
    w, h, _ = frog()
    item = Item(frog(), 0, 0, flip=True, rot=90)
    below = item.to_local(w / 2 + 10, h / 2)
    left = item.to_local(w / 2, h / 2 - 10)
    assert below == pytest.approx((w / 2, h / 2 + 10))
    assert left == pytest.approx((w / 2 - 10, h / 2))
    assert "scale(-1 1) rotate(90)" in item.placement()


# ---- The rope pull ----


def pull_scene():
    sc = Scene("afternoon", bg="bank")
    sc.obj("shrew", "Shrew", [4], shrew(knot=True), 250, 232, 1.1, flip=True)
    sc.obj("frog", "Frog", [0], frog_dive(), 540, 170, rot=30)
    sc.rope_pull(11, "frog", (8, 58), "shrew", (4, 61), rope=("rope", "Rope", ("okùn", "rope")), floor=FLOOR)
    return sc


def test_the_rope_is_drawn_just_under_the_thing_it_pulls():
    sc = pull_scene()
    assert [item.id for item in sc.items] == ["rope", "shrew", "frog"]
    assert sc._find("rope").kind == "thin"


def test_the_pull_moves_the_puller_the_pulled_thing_and_the_rope_together():
    move = pull_scene().data()["moves"][0]
    assert move["word"] == 11
    assert [t["object"] for t in move["tracks"]] == ["frog", "shrew", "rope"]


def test_the_pulled_thing_starts_where_it_is_drawn():
    shrew_track = pull_scene().data()["moves"][0]["tracks"][1]
    first = shrew_track["frames"][0]
    assert (abs(first["x"]) < 0.5, abs(first["y"]) < 0.5, first["rotate"]) == (True, True, 0)


def test_every_rope_frame_has_the_same_shape_of_path_so_it_can_slide_between_them():
    rope_track = pull_scene().data()["moves"][0]["tracks"][2]
    shapes = {re.sub(r"-?[\d.]+", "n", f["path"]) for f in rope_track["frames"]}
    assert shapes == {"Mn n Qn n n n"}


def test_the_word_that_pulls_lights_the_puller():
    assert pull_scene().links()[11] == "frog"


# ---- A rope tied to things ----


def tied_scene():
    sc = Scene()
    sc.obj("shrew", "Shrew", [0], shrew(knot=True), 100, 100)
    sc.obj("frog", "Frog", [1], frog(), 400, 300)
    sc.rope("rope", "Rope", [2], ("shrew", (4, 61)), ("frog", (8, 60)), below="shrew")
    return sc


def test_a_tied_rope_starts_and_ends_at_its_knots():
    sc = tied_scene()
    rope = sc._find("rope")
    first = rope.sprite[2].split('d="M')[1].split(" Q")[0].split()
    assert (rope.x + float(first[0]), rope.y + float(first[1])) == pytest.approx(sc.point("shrew", 4, 61))
    assert [item.id for item in sc.items] == ["rope", "shrew", "frog"]      # drawn under the shrew


def test_a_rope_follows_the_thing_it_is_tied_to():
    sc = tied_scene().move(1, "frog", "jump")
    tracks = sc.data()["moves"][0]["tracks"]
    assert [t["object"] for t in tracks] == ["frog", "rope"]
    rope, frog_track = sc._find("rope"), tracks[0]
    last = [float(n) for n in re.findall(r"-?[\d.]+", tracks[1]["frames"][-1]["path"])]
    # Its frog end lands where the frog's leg lands (the jump ends 320 right, 170 down, turned 30).
    end = sc._end_at(sc.ropes[0]["ends"][1], frog_track, frog_track["seconds"])
    assert (rope.x + last[4], rope.y + last[5]) == pytest.approx(end, abs=0.1)
    assert end[0] > sc.point("frog", 8, 60)[0] + 250


def test_a_rope_with_its_own_move_is_left_alone():
    sc = tied_scene().move(1, "frog", "pop").move(1, "rope", "pop")
    assert [t["object"] for t in sc.data()["moves"][0]["tracks"]] == ["frog", "rope"]


def test_nothing_moving_means_no_rope_track():
    sc = tied_scene().move(0, "shrew", "pop")   # the rope IS tied to the shrew, so it follows
    sc2 = Scene()
    sc2.obj("shrew", "Shrew", [0], shrew(knot=True), 100, 100)
    sc2.obj("frog", "Frog", [1], frog(), 400, 300)
    sc2.rope("rope", "Rope", [2], ("shrew", (4, 61)), (600, 500)).move(1, "frog", "pop")
    assert [t["object"] for t in sc.data()["moves"][0]["tracks"]] == ["shrew", "rope"]
    assert [t["object"] for t in sc2.data()["moves"][0]["tracks"]] == ["frog"]
