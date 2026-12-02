"""What is in each page's picture, for this story.

scenes() returns {page number: Scene}. Pages without a scene show text only.
Word numbers are the words' positions on the page (0 is the first word).
Everything used here is shared: the drawing pieces from pictures/sprites.py,
the moves from pictures/moves.py. These scenes were planned on the picture map
(the sketch canvas) first and copied here number for number.
"""

from pictures.scene import Scene, placed_point
from pictures.sprites import (
    FROG_REAR_FOOT, HAWK_HOLD, PIC_H, PIC_W, SHREW_REAR_KNOT, UPRIGHT_KNOT, alert, arrows_up,
    bank_land, branch, bubbles, cloud, cord, crack_v, doorway, far_ground, far_water, footprints,
    frog, frog_dive, frog_rear, hammock, hawk_perched, hawk_side, heart, hole, leafbed, leg_spot,
    lift_lines, line, lilypad, mound, pit, pit_front, plate, ripple, river, river_c, room,
    see_through_water, seesaw, shovel, shrew, shrew_head, shrew_rear, shrew_tail, shrew_upright,
    sky_region, splash, sun, tail_piece, talons_grip, tall_tree, thought, tree, underwater, water_cut, zzz,
)

# Names shown on a tag, for things no word on their page names. Words from this story only.
OMI = ("omi", "water")
IGI = ("igi", "tree")
ASIN = ("asín", "shrew")
OKUN = ("okùn", "rope")
OPOLO = ("ọ̀pọ̀lọ́", "toad")
ODO = ("odò", "river")
EKA = ("ẹ̀ka", "branch")
ASA = ("àṣá", "hawk")

DEEP_WATER = "#4F97BC"       # the deep water below the bank (pages 2, 5, 7, 8)
RIVER = "#6FB3D2"            # the river seen from above (pages 12-14)
RIVER_CLOSE = "#5DA6C8"      # the river up close and under the surface (pages 9-11)
LIGHT_WATER = "#A9D6EA"      # the light line along the surface, and the waves
SAND = "#D9C9A0"             # the riverbed

SHREW_KNOT = (4, 61)         # in shrew(knot=True) and shrew_tail(): the knot on the tail tip
FROG_LEG = (8, 60)           # in frog(): the tip of his back leg, where he tied the rope


def scenes():
    return {n: page() for n, page in enumerate(PAGES, start=1)}


# ---- The places that come back on several pages ----


# The bank pages (2, 5, 7, 8) draw far_water() and bank_land(far=True), and the pages inside
# the hole (3, 4, 6) draw room(far=True): those go on past the picture's edges, so the
# background fills the whole screen.


def hammock_with_cords(sc):
    """The shrew's hammock, hung from the roof on two cords (pages 4 and 6)."""
    for x1, x2 in ((100, 118), (432, 414)):
        cx, cy, c = cord(x1, 0, x2, 243)
        sc.decor(c, cx, cy)
    sc.decor(hammock(), 110, 230, 1.3)


# ---- The pages ----


def page_1():
    # Asín àti ọ̀pọ̀lọ́ ...: the two friends, close up.
    sc = Scene("day", ground=360)
    sc.decor(cloud(), 140, 50).decor(cloud(), 960, 90, 0.8)
    sc.obj("shrew", "Shrew", [1], shrew(), 250, 250, 2.3)
    sc.obj("friends", "Friendship (heart)", [12], heart(), 600, 170, 1.4)
    sc.obj("toad", "Toad", [3], frog(), 760, 236, 2.4)
    sc.move(12, "friends", "pop")
    return sc


def page_2():
    # Every morning the toad leaves the water to visit the shrew's tree.
    sc = Scene("morning", bg="bank")
    sc.obj("sun", "Morning sun", [2], sun("#FFC46B"), 1060, 40, 1.1)
    sc.decor(cloud(), 760, 60, 0.7)
    sc.decor(far_water(380, DEEP_WATER))
    sc.obj("water", "Water (the toad's home)", [], river_c(PIC_W, 140, DEEP_WATER), 0, 380, kind="region", name=OMI)
    sc.decor(lilypad(), 1040, 410)
    sc.decor(bank_land(640, far=True))
    sc.obj("tree", "Tree", [17], tree(), 40, -60, 1.25)
    sc.obj("hole", "Hole", [14], hole(), 197, 212, 1.5)
    sc.obj("shrew", "Shrew (peeking out)", [8], shrew_head(), 212, 230, 1.1)
    sc.decor(footprints(3, 48), 570, 286)
    sc.obj("toad", "Toad (on his way)", [3], frog(), 460, 226, 1.1)
    sc.move(6, "toad", "hop-left")
    return sc


def page_3():
    # Inside the hole: the shrew loves the visits, the toad is getting tired of them.
    sc = Scene("day", bg="inside")
    sc.decor(room(far=True))
    sc.obj("door", "Doorway (where the toad comes in)", [10, 11, 32, 33], doorway(), 1040, 90)
    sc.decor(leafbed(), 90, 380)
    sc.obj("shrew", "Shrew (enjoying the visit)", [0, 13, 34, 41], shrew(), 150, 300, 1.5)
    # The toad's thought: the shrew's tree, crossed out ("no more going there").
    # Its small puffs end just above the toad's head.
    sc.obj("tired", "Toad's tired thought (the tree, crossed out)", [21], thought(250, 150,
        '<rect x="66" y="50" width="22" height="54" rx="4" fill="#8A5A3B"></rect>'
        '<circle cx="77" cy="42" r="36" fill="#5A9C52"></circle><circle cx="48" cy="56" r="20" fill="#4E8F4A"></circle>'
        '<circle cx="106" cy="56" r="20" fill="#4E8F4A"></circle>'
        '<path d="M28 6 L126 100 M126 6 L28 100" stroke="#B3261E" stroke-width="10" stroke-linecap="round"></path>'), 744, 140)
    sc.obj("toad", "Toad (tired)", [6, 22], frog("tired", "flat"), 720, 330, 1.5)
    sc.move(21, "tired", "pop")
    return sc


def page_4():
    # In his hole the lazy shrew lounges, not knowing he is turning his friend into an enemy.
    sc = Scene("day", bg="inside")
    sc.decor(room(far=True))
    sc.decor(doorway(), 1040, 90)
    hammock_with_cords(sc)
    sc.obj("shrew", "Lazy little shrew (in his hammock)", [0, 1, 2], shrew("closed"), 160, 190, 1.6, rot=-10)
    # The crack runs down the whole picture, splitting the friends apart.
    sc.obj("crack", "Crack splitting them apart (gradually)", [10], crack_v(), 560, 0, kind="thin")
    sc.obj("toad", "Toad (angry: his friend is becoming an enemy)", [17, 18, 21], frog("angry", "frown"), 730, 285, 1.8)
    sc.move(10, "crack", "pop").move(17, "toad", "pop")
    return sc


def page_5():
    # One afternoon, going home, the toad decides this one-sided friendship has worn him out.
    sc = Scene("afternoon", bg="bank")
    sc.obj("sun", "Afternoon sun", [1], sun("#FFE08A"), 600, 24)
    sc.decor(far_water(380, DEEP_WATER))
    sc.obj("water", "Water", [], river_c(PIC_W, 140, DEEP_WATER), 0, 380, kind="region", name=OMI)
    sc.obj("home", "Home (lily pad)", [14], lilypad(), 1040, 410)
    sc.decor(bank_land(760, far=True))
    sc.obj("tree", "The shrew's tree", [], tree(), 40, -60, 1.25, name=IGI)
    sc.decor(hole(), 197, 212, 1.5)
    sc.obj("shrew", "Shrew (staying home)", [], shrew_head(), 212, 230, 1.1, name=ASIN)
    sc.obj("seesaw", "One-sided friendship (seesaw)", [18, 22], seesaw(), 330, 205, 0.9)
    sc.obj("toad", "Toad (going home)", [9, 16], frog("open", "flat"), 620, 226, 1.1)
    sc.move(13, "toad", "hop-right")
    return sc


def page_6():
    # In the hole, while the shrew sleeps, the frog ties the rope to his own leg and the shrew's tail.
    sc = Scene("afternoon", bg="inside")
    sc.decor(room(far=True))
    sc.decor(doorway(), 1040, 90)
    # The same hammock as page 4; the shrew is turned so his tail points at the frog.
    hammock_with_cords(sc)
    rx, ry, rope = line(369, 299, 732, 410, 540, 480)
    sc.obj("rope", "Rope", [5, 15], rope, rx, ry, kind="thin")
    sc.obj("shrew", "Shrew (asleep in his hammock)", [19], shrew("closed", "flat", tail=False), 160, 190, 1.6, flip=True, rot=-10)
    sc.obj("tail", "Shrew's tail", [18], tail_piece(), 311, 251, 1.6, flip=True)
    sc.decor(zzz(), 120, 110)
    sc.obj("toad", "Frog", [2], frog("open", "smirk"), 700, 300, 1.8)
    sc.obj("leg", "Frog's leg", [8], leg_spot(), 704, 394, 1.8)
    sc.move(4, "rope", "pop").move(13, "rope", "pop")
    return sc


def page_7():
    # Ọ̀pọ̀lọ́ náà juwọ́ sí asín náà pé ó dàbọ̀, ó sì fò sínú omi tó jìnnà réré tó wà nísàlẹ̀ igi náà.
    # On the high bank: the frog waves goodbye and dives into the deep water below the tree.
    # The scared shrew sits by his hole with his tied tail towards the frog; the dive yanks him in.
    sc = Scene("afternoon", bg="bank")
    sc.decor(far_water(380, DEEP_WATER))
    sc.obj("water", "Deep water", [13], river_c(PIC_W, 140, DEEP_WATER), 0, 380, kind="region")
    sc.decor(lilypad(), 1040, 410)
    sc.decor(bank_land(far=True))
    sc.obj("tree", "Tree", [20], tree(), 40, -60, 1.25)
    sc.decor(hole(), 197, 212, 1.5)
    sc.obj("shrew", "Shrew (scared, his tail tied)", [4], shrew("scared", "wobbly", knot=True), 250, 232, 1.1, flip=True)
    sc.obj("frog", "Frog (waving, diving)", [0, 2], frog_dive(), 540, 170, rot=30)
    sc.move(2, "frog", "pop")                                   # juwọ́: waves
    sc.rope_pull(11, "frog", (8, 58), "shrew", SHREW_KNOT,         # fò: dives, and the rope yanks the shrew
                 rope=("rope", "Rope (tied to his tail)", OKUN),
                 floor=[(545, 300, "ground"), (None, 428, "water")])
    return sc


def page_8():
    # The rope yanks the shrew's tail: out from under his tree, through the air, into the river.
    # Mid-air over the river, pulled tail first: the rope runs tight from the knot on his tail
    # down into the splash, where the frog went under.
    sc = Scene("afternoon", bg="bank")
    sc.decor(far_water(380, DEEP_WATER))
    sc.obj("river", "River", [30], river_c(PIC_W, 140, DEEP_WATER), 0, 380, kind="region")
    sc.decor(lilypad(), 1040, 410)
    sc.decor(bank_land(far=True))
    sc.obj("tree", "Tree (his shelter)", [22], tree(), 40, -60, 1.25)
    sc.decor(hole(), 197, 212, 1.5)
    at = dict(x=620, y=150, s=1.1, flip=True, rot=-22)
    splash_at = (860, 300)
    sc.obj("shrew", "Shrew (flying!)", [4], shrew("scared", "o", tail=False), **at)
    sc.obj("tail", "His tail (tied)", [9], shrew_tail(), **at)
    knot, into_splash = sc.point("tail", *SHREW_KNOT), (splash_at[0] + 80, splash_at[1] + 96)
    sc.rope("rope", "Rope (pulling his tail)", [6], ("tail", SHREW_KNOT), into_splash,
            bend=((knot[0] + into_splash[0]) / 2, (knot[1] + into_splash[1]) / 2), below="shrew")
    sc.obj("splash", "Splash! (Gbosa)", [35], splash(DEEP_WATER, LIGHT_WATER), *splash_at)
    sc.move(8, "shrew", "pop").move(8, "tail", "pop").move(35, "splash", "pop")
    return sc


def page_9():
    # In the river, the foolish little shrew can't swim, and can't untie the rope from his tail.
    # Close up at the surface: the shrew upright, splashing, half under the water. His tail hangs
    # down with the knot, and the rope runs from it down out of the picture, to the frog below.
    surface = 250
    sc = Scene("afternoon", bg="bank")
    sc.decor(far_water(surface, RIVER_CLOSE, band=LIGHT_WATER))
    sc.obj("water", "Water (he can't swim)", [6], water_cut(PIC_W, PIC_H - surface), 0, surface, kind="region")
    at = dict(x=544, y=88, s=1.6)
    sc.obj("shrew", "Little foolish shrew (splashing)", [0, 1, 2], shrew_upright(), **at)
    sc.obj("tail", "His tail (he tries to untie it)", [15], shrew_upright("tail"), **at)
    knot = sc.point("tail", *UPRIGHT_KNOT)
    sc.rope("rope", "Rope (he can't untie it)", [21], ("tail", UPRIGHT_KNOT), (820, 560),
            bend=(knot[0] + 60, 470), below="shrew")
    sc.decor(see_through_water(surface))
    sc.decor(splash(RIVER_CLOSE), 400, surface - 96, 0.9).decor(splash(RIVER_CLOSE), 760, surface - 84, 0.8, flip=True)
    sc.move(14, "tail", "tug").move(23, "tail", "tug")         # tú (untie): the rope tugs with his tail
    return sc


def under_the_river(sc, surface, height, clickable_words=None):
    """The river from the surface down to the sandy riverbed, going on past the picture's edges.
    clickable_words: if given, the water is a tappable area lit by those words."""
    sc.decor(far_water(surface, RIVER_CLOSE, band=LIGHT_WATER))
    sc.decor(far_ground(surface + height - 40, SAND))
    if clickable_words:
        sc.obj("water", "River water", clickable_words, underwater(PIC_W, height), 0, surface, kind="region")
    else:
        sc.decor(underwater(PIC_W, height), 0, surface)


def page_10():
    # After swimming and struggling for a long time, the shrew sinks into the river.
    # Head down, his knotted tail towards the frog; the rope runs from the knot to the frog's leg.
    sc = Scene("afternoon", bg="bank")
    under_the_river(sc, 120, 400, clickable_words=[13, 14])
    sc.obj("bubbles", "Bubbles (sinking)", [11], bubbles(), 500, 130)
    sc.obj("shrew", "Shrew (sinking)", [9], shrew("closed", "flat", knot=True), 470, 270, 1.1, flip=True, rot=24)
    sc.obj("toad", "Toad (on the riverbed)", [], frog("open", "smile"), 760, 430, 1.0, name=OPOLO)
    knot, leg = sc.point("shrew", *SHREW_KNOT), sc.point("toad", *FROG_LEG)
    sc.rope("rope", "Rope (tied to his tail)", [], ("shrew", SHREW_KNOT), ("toad", FROG_LEG),
            bend=((knot[0] + leg[0]) / 2, max(knot[1], leg[1]) + 6), name=OKUN, below="shrew")
    sc.move(11, "shrew", "sink")                                # rì: he sinks, his end of the rope with him
    return sc


def page_11():
    # On the riverbed, the toad thinks: 'This will teach you, you lazy shrew.'
    # The shrew floats dead, belly up, at the surface; the rope runs from his tail down to the
    # smug frog on the riverbed. Still tied together.
    sc = Scene("afternoon", bg="bank")
    under_the_river(sc, 80, 440)
    sc.obj("shrew", "Lazy shrew (floating, dead)", [13, 14], shrew("dead", "flat", knot=True), 330, 62, 1.2, rot=180)
    sc.obj("toad", "Toad (thinking, smug)", [17, 20], frog("smug", "smirk"), 640, 380, 1.4)
    knot, leg = sc.point("shrew", *SHREW_KNOT), sc.point("toad", *FROG_LEG)
    sc.rope("rope", "Rope (still tied)", [], ("shrew", SHREW_KNOT), ("toad", FROG_LEG),
            bend=((knot[0] + leg[0]) / 2 + 20, (knot[1] + leg[1]) / 2 + 30), name=OKUN, below="shrew")
    sc.move(20, "toad", "pop")
    return sc


def floating_shrew(sc, x, shrew_words, water_words):
    """The dead shrew floating on the river (pages 12, 13), seen from above, with the rope from
    his tail going down into the water and out of the picture, to the frog below."""
    sc.decor(far_water(330, RIVER))
    sc.obj("water", "Water below", water_words, river(PIC_W, 190), 0, 330, kind="region")
    sc.obj("shrew", "Little shrew (floating, dead)", shrew_words, shrew("dead", "flat", knot=True), x, 298, 0.9, rot=180)
    knot = sc.point("shrew", *SHREW_KNOT)
    sc.rope("rope", "Rope (down to the frog)", [], ("shrew", SHREW_KNOT), (knot[0] + 150, 560),
            bend=(knot[0] + 70, 470), name=OKUN, below="shrew")
    sc.decor(see_through_water(342, RIVER, 0.5), below="shrew")   # the rope is under the water


def page_12():
    # High in the sky, far away, a hawk sees the little shrew floating on the water below.
    sc = Scene("high", bg="bank")
    sc.obj("sky", "Sky", [9], sky_region(), 0, 0, kind="region")
    sc.decor(cloud(), 120, 60, 0.9).decor(cloud(), 560, 30, 0.7)
    floating_shrew(sc, 380, shrew_words=[16, 17, 20], water_words=[22])
    sc.obj("hawk", "Hawk (spots him)", [12, 13, 15], hawk_side(), 760, 50, 1.1, rot=-10)
    sc.move(15, "hawk", "pop")
    return sc


def page_13():
    # The hungry hawk swoops down to the water to take the little shrew for dinner.
    # The hawk (side view, as on page 12) swoops down from the upper right towards the dead
    # shrew, thinking of dinner.
    sc = Scene("evening", bg="bank")
    sc.obj("sun", "Evening sun (dinner time)", [20], sun("#FF9E5E"), 1080, 250, 1.3)
    floating_shrew(sc, 330, shrew_words=[14, 15], water_words=[9])
    sc.obj("hawk", "Hungry hawk (swooping down)", [0, 2], hawk_side(), 560, 110, 1.1, rot=-28)
    # The thought's puffs trail down to the right, to the hawk's head just below.
    sc.obj("food", "Hawk's dinner thought", [17, 19], thought(200, 110, plate()), 380, 10, flip=True)
    sc.move(6, "hawk", "swoop-from-right")                     # fò wálẹ̀: he flies down
    return sc


def page_14():
    # The hawk grabs the shrew in his long talons, and only then does the toad remember the rope.
    # The river sits low, so the hawk fits fully in the picture above a long rope. The frog is
    # yanked up out of the river by his tied leg: upside down, hanging from the rope.
    surface = 384
    sc = Scene("evening", bg="bank")
    sc.decor(far_water(surface, RIVER))
    sc.obj("river", "River", [], river(PIC_W, PIC_H - surface), 0, surface, kind="region", name=ODO)
    shrew_at = dict(x=520, y=210, s=1.0, rot=180)
    knot = placed_point(shrew(knot=True), **shrew_at, px=SHREW_KNOT[0], py=SHREW_KNOT[1])
    # His leg right under the shrew's tail, his head still in the water.
    frog_turn, frog_y = 160, surface - 28
    lx, _ = placed_point(frog(), 0, frog_y, 1.2, rot=frog_turn, px=FROG_LEG[0], py=FROG_LEG[1])
    frog_at = (round(knot[0] - lx), frog_y)
    sc.obj("toad", "Toad (yanked up by his leg)", [14], frog("wide", "o"), *frog_at, 1.2, rot=frog_turn)
    sc.obj("shrew", "Shrew (caught, dead)", [4, 25], shrew("dead", "flat", knot=True), **shrew_at)
    sc.obj("hawk", "Hawk", [1], hawk_side(legs=False), 420, 34, 1.2, rot=-4)
    sc.obj("talons", "Long talons (grabbing)", [3, 9, 10, 11], talons_grip(), 536, 136)
    sc.obj("remember", "He remembers! (!)", [17], alert(), frog_at[0] + 140, surface - 20)
    leg = sc.point("toad", *FROG_LEG)                           # the rope hangs straight
    sc.rope("rope", "Rope (tied to both)", [28], ("shrew", SHREW_KNOT), ("toad", FROG_LEG),
            bend=((knot[0] + leg[0]) / 2, (knot[1] + leg[1]) / 2), below="toad")
    sc.decor(ripple(), frog_at[0] - 42, surface - 12, below="toad")       # the water he's just left
    sc.decor(lift_lines(), frog_at[0] - 30, surface - 84, below="toad")
    sc.move(3, "talons", "pop").move(17, "remember", "pop")
    return sc


def sky_tree(sc, frog_sprite, words, hawk_head="up"):
    """Pages 15 and 16: high in the sky, the hawk perched on the tree's highest branch, the dead
    shrew in his talons, the rope from the shrew's tail over the branch down to the frog dangling
    upside down. No ground: the clouds float around them, the trunk goes on down past the picture.
    words: which page words light each thing (an empty list shows its name tag instead)."""
    sc.decor(cloud(), 150, 70, 0.9).decor(cloud(), 380, 300, 1.1).decor(cloud(), 40, 450, 0.8).decor(cloud(), 640, 440, 0.7)
    sc.obj("tree", "Tall tree nearby", words["tree"], tall_tree(far=True), 980, 0, name=None if words["tree"] else IGI)
    sc.obj("branch", "Highest branch", words["branch"], branch(), 790, 200, name=None if words["branch"] else EKA)
    shrew_at = dict(x=830, y=184, s=0.8, rot=180)                  # lying on the branch
    knot = placed_point(shrew(knot=True), **shrew_at, px=SHREW_KNOT[0], py=SHREW_KNOT[1])
    turn, frog_y = 160, 340
    lx, _ = placed_point(frog(), 0, frog_y, 1.1, rot=turn, px=FROG_LEG[0], py=FROG_LEG[1])
    frog_at = (round(knot[0] - lx), frog_y)
    sc.obj("shrew", "The shrew (dead, in the hawk's talons)", words["shrew"], shrew("dead", "flat", knot=True), **shrew_at,
           name=None if words["shrew"] else ASIN)
    sc.obj("hawk", words.get("hawk_label", "Hawk (perched)"), words["hawk"], hawk_perched(hawk_head), 800, 22, 1.0,
           name=None if words["hawk"] else ASA)
    sc.obj("toad", words["frog_label"], words["frog"], frog_sprite, *frog_at, 1.1, rot=turn)
    leg = sc.point("toad", *FROG_LEG)
    sc.rope("rope", words["rope_label"], words["rope"], ("shrew", SHREW_KNOT), ("toad", FROG_LEG),
            bend=(knot[0] + 6, (knot[1] + leg[1]) / 2), name=None if words["rope"] else OKUN, below="toad")


def page_15():
    # Up, up into the sky goes the frog, until the hawk perches on the highest branch of a tree.
    sc = Scene("evening", bg="bank")
    sc.obj("sky", "Sky", [3], sky_region(), 0, 0, kind="region")
    sc.obj("up", "Up, up!", [0, 1], arrows_up(), 24, 150)
    sky_tree(sc, frog("wide", "o"), {"tree": [21], "branch": [16], "shrew": [], "hawk": [11],
                                     "rope": [], "rope_label": "Rope", "frog": [5], "frog_label": "Frog (dangling)"})
    # Òkè, òkè (up, up): everything on the rope rises together (the rope follows by itself).
    for word in (0, 1):
        sc.move(word, "up", "pop").move(word, "hawk", "rise").move(word, "shrew", "rise").move(word, "toad", "rise")
    sc.move(14, "hawk", "pop")                                  # bà: perches
    return sc


def page_16():
    # Dangling high in the tree, the toad sees his mistake: the trap he set has caught him too.
    # The frog's face is drawn the right way up for him (a frown, worried brows), so it reads as
    # sad even hanging upside down. The hawk bends down to eat the shrew in his talons.
    sc = Scene("evening", bg="bank")
    sky_tree(sc, frog("sad", "frown"), {"tree": [], "branch": [], "shrew": [17], "hawk": [],
                                        "hawk_label": "Hawk (about to eat the shrew)",
                                        "rope": [14, 15, 21, 22], "rope_label": "The rope (the trap he set)",
                                        "frog": [3, 7, 19], "frog_label": "Toad (sad: he sees his mistake)"},
             hawk_head="eat")
    sc.move(6, "toad", "pop")                                   # rí: he sees it
    return sc


def page_17():
    # Now the hawk will eat him too, because of his wicked plan.
    # The same sky as 15 and 16, zoomed in. The shrew has been eaten: only the tip of his tail,
    # with the knot, hangs from the hawk's shut beak, and the rope hangs from it down to the
    # frog. The hawk stands on the branch, eyeing the frog. Only a bit of tree shows.
    sc = Scene("evening", bg="bank")
    sc.decor(cloud(), 60, 60, 1.0).decor(cloud(), 120, 380, 0.9).decor(cloud(), 900, 440, 0.8)
    sc.obj("tree", "Tall tree", [], tall_tree(far=True), 900, -260, 1.6, name=IGI)   # the branch reaches its trunk
    sc.obj("branch", "Branch", [], branch(), 560, 228, 1.8, name=EKA)
    hawk_at, hawk_s = (690, 12), 1.5                            # his feet on the top of the branch
    knot = placed_point(hawk_perched("holding"), *hawk_at, hawk_s, px=HAWK_HOLD[0], py=HAWK_HOLD[1])
    turn, frog_y = 160, 362
    lx, _ = placed_point(frog(), 0, frog_y, 1.4, rot=turn, px=FROG_LEG[0], py=FROG_LEG[1])
    frog_at = (round(knot[0] - lx), frog_y)
    sc.obj("hawk", "Hawk (the shrew eaten; eyeing the frog)", [1, 4], hawk_perched("holding"), *hawk_at, hawk_s)
    sc.obj("toad", "Toad (him too)", [5], frog("wide", "o"), *frog_at, 1.4, rot=turn)
    leg = sc.point("toad", *FROG_LEG)
    sc.rope("rope", "His wicked plan (the rope)", [8, 9], ("hawk", HAWK_HOLD), ("toad", FROG_LEG),
            bend=(knot[0] - 6, (knot[1] + leg[1]) / 2), below="hawk")
    sc.move(4, "hawk", "pop")                                   # jẹ: eat
    return sc


def page_18():
    # Proverb: don't dig too deep a pit for your enemy, you yourself might fall into it.
    # Zoomed in on the pit: the shovel in the dug-out dirt, and the shrew and the toad going
    # head first into the pit, only their back ends showing, his tail tied to the toad's foot.
    sc = Scene("day", ground=250, ground_color="#C9B27A")
    pit_at, pit_s = (330, 236), 2.0
    sc.decor(mound(), 20, 196, 1.6)
    sc.obj("shovel", "Shovel (to dig)", [7], shovel(), 130, 40, 1.5, rot=-12)
    sc.obj("pit", "Deep pit", [8, 10], pit(), *pit_at, pit_s)
    sc.obj("enemy", "Your enemy (the shrew)", [13], shrew_rear(), 520, 196, 1.5)
    sc.obj("you", "You yourself (the toad)", [16, 17], frog_rear(), 676, 176, 1.5)
    knot, foot = sc.point("enemy", *SHREW_REAR_KNOT), sc.point("you", *FROG_REAR_FOOT)
    sc.rope("rope", "The rope tying them together", [], ("enemy", SHREW_REAR_KNOT), ("you", FROG_REAR_FOOT),
            bend=((knot[0] + foot[0]) / 2, max(knot[1], foot[1]) + 28), name=OKUN)
    sc.decor(pit_front(), *pit_at, pit_s)
    sc.move(7, "shovel", "tug")
    sc.move(20, "you", "sink").move(20, "enemy", "sink")          # bọ́: both fall in, still tied
    return sc


PAGES = [page_1, page_2, page_3, page_4, page_5, page_6, page_7, page_8, page_9,
         page_10, page_11, page_12, page_13, page_14, page_15, page_16, page_17, page_18]
