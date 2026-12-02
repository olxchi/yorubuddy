"""One page's picture: which drawing pieces go where, what can be tapped, and what moves.

A story's scenes.py makes one Scene per page with obj(), decor(), move() and
rope_pull(). The draw stage then asks each Scene for:

    svg()     the picture, as an SVG file the website shows
    data()    what the website needs to know about it: the tappable objects,
              which words light them up, and the moves to play

The SVG marks each tappable object with data-object="<id>", and inside it a
<g class="move"> that the website moves around. Nothing here knows about any
story: every page of every story is built from these same few methods.
"""

import html
import math
import unicodedata
from dataclasses import dataclass, field

from . import moves
from .sprites import FAR, GROUND, GROUND_EDGE, PIC_H, PIC_W, SKY, line

INSIDE = "#5C3D26"   # the dark earth around the room inside a hole
KINDS = {
    "obj": "a thing you tap anywhere on",
    "thin": "a line (a rope): you tap the line itself",
    "region": "a big area (water, sky): shows a dashed outline when lit",
}


def placed_point(sprite, x, y, s=1.0, flip=False, rot=0, px=0, py=0):
    """Where point (px, py) of a sprite's drawing lands in the picture, if the sprite is placed
    at (x, y) with this size, mirroring and turn. For working out where to put something
    (e.g. a frog so his leg hangs right under a knot) before it's added to the scene."""
    lx, ly = Item(sprite, x, y, s, flip, rot).to_local(px, py)
    return x + lx, y + ly


def num(value):
    """A number as short text for the SVG: 12.0 -> "12", 3.14159 -> "3.14"."""
    text = f"{value:.2f}".rstrip("0").rstrip(".")
    return "0" if text == "-0" else text


@dataclass
class Item:
    """A drawing piece placed in the picture: decoration, or a tappable object if it has an id."""
    sprite: tuple            # (width, height, inner svg) from sprites.py
    x: float
    y: float
    s: float = 1.0           # size
    flip: bool = False       # mirrored left to right
    rot: float = 0           # turned clockwise, in degrees
    id: str | None = None
    label: str = ""          # what it is, in English, for screen readers
    words: list = field(default_factory=list)
    kind: str = "obj"
    name: tuple | None = None   # (Yoruba, English) shown on a tag when no word on the page names it

    @property
    def size(self):
        w, h, _ = self.sprite
        return w * self.s, h * self.s

    # Order matters when a piece is both turned and mirrored: it is sized, then turned around its
    # middle, then mirrored. (Same as the picture map, so its numbers can be copied as they are.)

    def to_local(self, px, py):
        """A point in the sprite's own drawing -> the same point in the placed object's box."""
        w, h, _ = self.sprite
        big_w, big_h = self.size
        dx, dy = moves.turn((px - w / 2) * self.s, (py - h / 2) * self.s, self.rot)
        if self.flip:
            dx = -dx
        return big_w / 2 + dx, big_h / 2 + dy

    def placement(self):
        """The SVG transform that sizes, turns and mirrors the sprite inside its box.
        (SVG applies the steps right to left: size, then turn, then mirror.)"""
        w, h, _ = self.sprite
        big_w, big_h = self.size
        mirror = " scale(-1 1)" if self.flip else ""
        turn = f" rotate({num(self.rot)})" if self.rot else ""
        return (f"translate({num(big_w / 2)} {num(big_h / 2)}){mirror}{turn} "
                f"scale({num(self.s)}) translate({num(-w / 2)} {num(-h / 2)})")


class Scene:
    def __init__(self, sky="day", bg="outdoor", ground=330, ground_color=GROUND):
        """sky: a time of day from sprites.SKY. bg: "outdoor" (sky over flat ground),
        "bank" (sky only; the scene adds its own land and water) or "inside" (in a hole)."""
        if bg not in ("outdoor", "bank", "inside"):
            raise ValueError(f"bg must be outdoor, bank or inside, not {bg!r}")
        self.sky, self.bg, self.ground, self.ground_color = sky, bg, ground, ground_color
        self.items = []          # back to front
        self.moves = {}          # word position -> [tracks]
        self.lights = {}         # word position -> the object that word lights up when it moves things
        self.ropes = []          # ropes made with rope(): their ends follow the objects they're tied to

    # ---- building the scene ----

    def decor(self, sprite, x=0, y=0, s=1.0, flip=False, rot=0, below=None):
        """Something to look at that isn't tappable. below: draw it just under that object."""
        item = Item(sprite, x, y, s, flip, rot)
        place = self.items.index(self._find(below)) if below else len(self.items)
        self.items.insert(place, item)
        return self

    def obj(self, oid, label, words, sprite, x, y, s=1.0, flip=False, rot=0, kind="obj", name=None):
        """A tappable object. words: the positions of the page's words that light it up.
        An object no word names gets a name=(Yoruba, English) tag instead."""
        if any(item.id == oid for item in self.items):
            raise ValueError(f"two objects are called {oid!r}")
        if kind not in KINDS:
            raise ValueError(f"{oid}: kind must be one of {', '.join(KINDS)}")
        if not words and not name:
            raise ValueError(f"{oid}: needs words that light it up, or a name to show")
        self.items.append(Item(sprite, x, y, s, flip, rot, oid, label, list(words), kind, name))
        return self

    def move(self, word, oid, name):
        """When `word` is read (or tapped), object `oid` plays the standard move `name`.
        The first object a word moves is also the one it lights up."""
        item = self._find(oid)
        self.moves.setdefault(word, []).append(moves.track(oid, name, *item.size))
        self.lights.setdefault(word, oid)
        return self

    def rope_pull(self, word, puller, puller_tie, pulled, pulled_tie, rope, floor,
                  lead="jump", seconds=1.9):
        """A rope from `puller` to `pulled`. When `word` is read, the puller plays `lead` and the
        rope drags the pulled object after it.

        puller_tie / pulled_tie: where the rope is tied, in each sprite's own drawing.
        rope: (id, label, name) for the rope, which becomes a tappable line drawn under `pulled`.
        floor: how low the pulled object can fall, left to right (see moves.pull).
        """
        p_item, q_item = self._find(puller), self._find(pulled)
        lead_track = moves.track(puller, lead, *p_item.size)
        p_tie, q_tie = p_item.to_local(*puller_tie), q_item.to_local(*pulled_tie)
        pivot_x, pivot_y = lead_track["pivot"]

        def end_at(t):
            """Where the puller's end of the rope is, t seconds in, as it plays its move."""
            k = moves.value_at(lead_track, t, "scale")
            ox, oy = moves.turn((p_tie[0] - pivot_x) * k, (p_tie[1] - pivot_y) * k,
                                moves.value_at(lead_track, t, "rotate"))
            return (p_item.x + pivot_x + ox + moves.value_at(lead_track, t, "x"),
                    p_item.y + pivot_y + oy + moves.value_at(lead_track, t, "y"))

        q_w, q_h = q_item.size
        start = (q_item.x + q_tie[0], q_item.y + q_tie[1])
        rest_angle = math.degrees(math.atan2(q_tie[1] - q_h / 2, q_tie[0] - q_w / 2))
        length, moments = moves.pull(end_at, start, rest_angle, floor, seconds)

        bend = moves.rope_bend(start, end_at(0), length)
        rx, ry, sprite = line(*start, *end_at(0), *bend)
        rope_id, rope_label, rope_name = rope
        rope_item = Item(sprite, rx, ry, id=rope_id, label=rope_label, kind="thin", name=rope_name)
        self.items.insert(self.items.index(q_item), rope_item)

        pulled_frames, rope_frames = [], []
        for share, (px, py), angle, (ex, ey) in moments:
            ox, oy = moves.turn(q_tie[0] - q_w / 2, q_tie[1] - q_h / 2, angle)
            pulled_frames.append({"at": round(share, 4),
                                  "x": round(px - q_item.x - q_w / 2 - ox, 1),
                                  "y": round(py - q_item.y - q_h / 2 - oy, 1),
                                  "rotate": round(angle, 1)})
            cx, cy = moves.rope_bend((px, py), (ex, ey), length)
            rope_frames.append({"at": round(share, 4), "path": (
                f"M{num(px - rx)} {num(py - ry)} Q{num(cx - rx)} {num(cy - ry)} {num(ex - rx)} {num(ey - ry)}")})
        self.moves.setdefault(word, []).extend([
            lead_track,
            {"object": pulled, "seconds": seconds, "easing": "linear",
             "pivot": [round(q_w / 2, 1), round(q_h / 2, 1)], "frames": pulled_frames},
            {"object": rope_id, "seconds": seconds, "easing": "linear", "pivot": [0, 0], "frames": rope_frames},
        ])
        self.lights.setdefault(word, puller)
        return self

    def point(self, oid, px, py):
        """Where point (px, py) of object `oid`'s drawing is in the picture, as placed."""
        item = self._find(oid)
        lx, ly = item.to_local(px, py)
        return item.x + lx, item.y + ly

    def rope(self, oid, label, words, start, end, bend=None, name=None, below=None):
        """A rope (a tappable line) between two ends. Each end is either a point (x, y) or tied
        to an object: (object id, (px, py)), a point in that object's own drawing (a knot).

        Whenever a word moves an object the rope is tied to, the rope moves with it, so it
        stays tied: data() works out its shape for the whole move. bend is the rope's middle
        control point (where it sags to); below draws the rope just under that object."""
        ends = [self._end(e) for e in (start, end)]
        (ax, ay), (bx, by) = (self._end_at(e, None, 0) for e in ends)
        bend = bend or ((ax + bx) / 2, max(ay, by) + 30)
        rx, ry, sprite = line(ax, ay, bx, by, *bend)
        item = Item(sprite, rx, ry, id=oid, label=label, words=list(words), kind="thin", name=name)
        if not words and not name:
            raise ValueError(f"{oid}: needs words that light it up, or a name to show")
        if any(i.id == oid for i in self.items):
            raise ValueError(f"two objects are called {oid!r}")
        place = self.items.index(self._find(below)) if below else len(self.items)
        self.items.insert(place, item)
        # The bend keeps its place relative to the middle of the two ends as they move.
        self.ropes.append({"item": item, "ends": ends, "sag": (bend[0] - (ax + bx) / 2, bend[1] - (ay + by) / 2)})
        return self

    def _end(self, end):
        """A rope end as ("point", (x, y)) or ("tied", object id, (x, y) in the object's box)."""
        if isinstance(end[0], str):
            oid, (px, py) = end
            return ("tied", oid, self._find(oid).to_local(px, py))
        return ("point", tuple(end))

    def _end_at(self, end, track, t):
        """Where a rope end is, t seconds into `track` (the move of the object it's tied to, or None)."""
        if end[0] == "point":
            return end[1]
        _, oid, (lx, ly) = end
        item = self._find(oid)
        if track is None:
            return item.x + lx, item.y + ly
        px, py = track["pivot"]
        k = moves.value_at(track, t, "scale")
        ox, oy = moves.turn((lx - px) * k, (ly - py) * k, moves.value_at(track, t, "rotate"))
        return (item.x + px + ox + moves.value_at(track, t, "x"),
                item.y + py + oy + moves.value_at(track, t, "y"))

    def _rope_tracks(self, tracks, steps=30):
        """For one word's move: a track for each rope tied to something that moves (unless the
        rope has a move of its own), so its ends stay where they're tied."""
        moving = {t["object"]: t for t in tracks}
        extra = []
        for rope in self.ropes:
            item = rope["item"]
            tied = [e for e in rope["ends"] if e[0] == "tied" and e[1] in moving]
            if item.id in moving or not tied:
                continue
            seconds = max(moving[e[1]]["seconds"] for e in tied)
            frames = []
            for i in range(steps + 1):
                t = seconds * i / steps
                (ax, ay), (bx, by) = (self._end_at(e, moving.get(e[1]) if e[0] == "tied" else None, t)
                                      for e in rope["ends"])
                cx, cy = (ax + bx) / 2 + rope["sag"][0], (ay + by) / 2 + rope["sag"][1]
                frames.append({"at": round(i / steps, 4), "path": (
                    f"M{num(ax - item.x)} {num(ay - item.y)} Q{num(cx - item.x)} {num(cy - item.y)} "
                    f"{num(bx - item.x)} {num(by - item.y)}")})
            extra.append({"object": item.id, "seconds": seconds, "easing": "linear", "pivot": [0, 0], "frames": frames})
        return extra

    def _find(self, oid):
        for item in self.items:
            if item.id == oid:
                return item
        raise ValueError(f"no object called {oid!r} (add it with obj() first)")

    # ---- what the website gets ----

    @property
    def background(self):
        """The colour behind everything: the sky, or the earth when inside a hole."""
        return INSIDE if self.bg == "inside" else SKY[self.sky]

    def links(self):
        """word position -> the object it lights up. A word can light only one object."""
        links = {}
        for item in self.items:
            for word in item.words:
                if word in links and links[word] != item.id:
                    raise ValueError(f"word {word} lights both {links[word]!r} and {item.id!r}")
                links[word] = item.id
        for word, oid in self.lights.items():
            links.setdefault(word, oid)
        return dict(sorted(links.items()))

    def data(self):
        links = self.links()
        objects = []
        for item in self.items:
            if item.id is None:
                continue
            objects.append({
                "id": item.id,
                "label": item.label,
                "kind": item.kind,
                "name": {"text": item.name[0], "meaning": item.name[1]} if item.name else None,
                "words": [w for w, oid in links.items() if oid == item.id],
            })
        return {
            "background": self.background,
            "objects": objects,
            "moves": [{"word": w, "tracks": tracks + self._rope_tracks(tracks)} for w, tracks in sorted(self.moves.items())],
        }

    def svg(self):
        parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {PIC_W} {PIC_H}">', GLOW,
                 _rect(-FAR, -FAR, PIC_W + 2 * FAR, PIC_H + 2 * FAR, self.background)]
        if self.bg == "outdoor":
            edge = GROUND_EDGE if self.ground_color == GROUND else "#B39A62"
            parts.append(_rect(-FAR, self.ground, PIC_W + 2 * FAR, PIC_H - self.ground + FAR, self.ground_color))
            parts.append(_rect(-FAR, self.ground, PIC_W + 2 * FAR, 12, edge))
        tags = []
        for item in self.items:
            inner = f'<g transform="{item.placement()}">{item.sprite[2]}</g>'
            where = f'transform="translate({num(item.x)} {num(item.y)})"'
            if item.id is None:
                parts.append(f'<g class="deco" {where}>{inner}</g>')
                continue
            outline = ""
            if item.kind == "region":
                w, h = item.size
                outline = (f'<rect class="outline" x="6" y="6" width="{num(w - 12)}" height="{num(h - 12)}" rx="10" '
                           'fill="none" stroke="#E8B400" stroke-width="5" stroke-dasharray="14 9" visibility="hidden"></rect>')
            parts.append(f'<g class="obj {item.kind}" data-object="{_esc(item.id)}" role="button" tabindex="0" '
                         f'aria-label="{_esc(item.label)}" {where}><g class="move">{inner}</g>{outline}</g>')
            if item.name:
                tags.append(_tag(item))
        parts += tags
        parts.append("</svg>")
        return "\n".join(parts) + "\n"


# A soft yellow glow around a lit object (the website switches it on).
GLOW = ('<defs><filter id="lit-glow" x="-40%" y="-40%" width="180%" height="180%">'
        '<feMorphology in="SourceAlpha" operator="dilate" radius="2" result="thick"></feMorphology>'
        '<feGaussianBlur in="thick" stdDeviation="5" result="blur"></feGaussianBlur>'
        '<feFlood flood-color="#FFD447"></feFlood>'
        '<feComposite in2="blur" operator="in" result="glow"></feComposite>'
        '<feMerge><feMergeNode in="glow"></feMergeNode><feMergeNode in="glow"></feMergeNode>'
        '<feMergeNode in="SourceGraphic"></feMergeNode></feMerge></filter></defs>')


def _esc(text):
    return html.escape(text, quote=True)


def _rect(x, y, w, h, color):
    return f'<rect x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}" fill="{color}"></rect>'


def _letters(text):
    """How many letters wide a text looks (tone marks sit on a letter, so they don't count)."""
    return sum(1 for ch in unicodedata.normalize("NFD", text) if not unicodedata.combining(ch))


def _tag(item):
    """A dark name tag (Yoruba · English) over the object, hidden until the object is lit."""
    yoruba, english = item.name
    w, h = item.size
    width = 28 + 9 * _letters(f"{yoruba} · {english}")
    middle = min(max(item.x + w / 2, width / 2 + 10), PIC_W - width / 2 - 10)
    if item.kind == "region":
        top = item.y + 20                      # inside the top of a big area
    elif item.y > 50:
        top = item.y - 8 - 32                  # above the object
    else:
        top = item.y + h + 8                   # below it, when it's at the top of the picture
    return (f'<g class="tag" data-tag="{_esc(item.id)}" visibility="hidden" transform="translate({num(middle)} {num(top)})">'
            f'<rect x="{num(-width / 2)}" y="0" width="{num(width)}" height="32" rx="16" fill="#1F2A2E"></rect>'
            '<text x="0" y="21.5" text-anchor="middle" font-family="Inter, sans-serif" font-size="16" fill="#FFFFFF">'
            f'<tspan font-family="\'Noto Serif\', serif" font-weight="700">{_esc(yoruba)}</tspan> · {_esc(english)}</text></g>')
