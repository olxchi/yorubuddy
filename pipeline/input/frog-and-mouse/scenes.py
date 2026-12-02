"""What is in each page's picture, for this story.

scenes() returns {page number: Scene}. Pages without a scene show text only.
Word numbers are the words' positions on the page (0 is the first word).
Everything used here is shared: the drawing pieces from pictures/sprites.py,
the moves from pictures/moves.py.
"""

from pictures.scene import Scene
from pictures.sprites import PIC_W, bank_land, far_water, frog_dive, hole, lilypad, river_c, shrew, tree

# Names shown on a tag, for things no word on their page names. Words from this story only.
OKUN = ("okùn", "rope")


def scenes():
    return {7: page_7()}


def page_7():
    # Ọ̀pọ̀lọ́ náà juwọ́ sí asín náà pé ó dàbọ̀, ó sì fò sínú omi tó jìnnà réré tó wà nísàlẹ̀ igi náà.
    # On the high bank: the frog waves goodbye and dives into the deep water below the tree.
    # The scared shrew sits by his hole with his tied tail towards the frog; the dive yanks him in.
    sc = Scene("afternoon", bg="bank")
    sc.decor(far_water(380))
    sc.obj("water", "Deep water", [13], river_c(PIC_W, 140, "#4F97BC"), 0, 380, kind="region")
    sc.decor(lilypad(), 1040, 410)
    sc.decor(bank_land(far=True))
    sc.obj("tree", "Tree", [20], tree(), 40, -60, 1.25)
    sc.decor(hole(), 197, 212, 1.5)
    sc.obj("shrew", "Shrew (scared, his tail tied)", [4], shrew("scared", "wobbly", knot=True), 250, 232, 1.1, flip=True)
    sc.obj("frog", "Frog (waving, diving)", [0, 2], frog_dive(), 540, 170, rot=30)
    sc.move(2, "frog", "pop")                                   # juwọ́: waves
    sc.rope_pull(11, "frog", (8, 58), "shrew", (4, 61),         # fò: dives, and the rope yanks the shrew
                 rope=("rope", "Rope (tied to his tail)", OKUN),
                 floor=[(545, 300, "ground"), (None, 428, "water")])
    return sc
