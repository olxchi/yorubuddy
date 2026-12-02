"""How things in a picture move, as plain numbers the website can play.

A move is a list of frames: where an object is at moments between the start
(at=0) and the end (at=1). Between two frames the website slides from one to
the other. Each frame can set:

    x, y      how far the object has moved, in picture units
    rotate    how far it has turned, in degrees (clockwise)
    scale     how big it is (1 = normal)
    opacity   how see-through it is (1 = solid)
    path      for a line (a rope): its new shape, same commands, new numbers

Nothing here knows about any story. The same "pop" or "jump" works for any
object on any page; `pull` works out a rope pulling one object after another.
"""

import math

def _jump_frames(steps=16):
    """A real jump: up and over in an arc, landing 320 right and 170 down, tipping forward.
    Sampled finely so it can be played back with plain straight-line sliding."""
    frames = []
    for i in range(steps + 1):
        e = i / steps
        frames.append({"at": round(e, 4),
                       "x": round(2 * e * (1 - e) * 180 + e * e * 320, 1),
                       "y": round(2 * e * (1 - e) * -345 + e * e * 170, 1),
                       "rotate": round(30 * e, 1)})
    return frames


# The standard moves: name -> (seconds, easing, pivot, frames). The pivot is the
# point the object turns and grows around, as shares of its width and height.
# Easing is how the object speeds up and slows down between two frames.
STANDARD = {
    "jump": (0.9, "linear", (0.5, 0.5), _jump_frames()),
    "hop-left": (0.8, "ease-in-out", (0.5, 0.5), [
        {"at": 0, "x": 0, "y": 0}, {"at": 0.25, "x": -50, "y": -40}, {"at": 0.5, "x": -100, "y": 0},
        {"at": 0.75, "x": -150, "y": -40}, {"at": 1, "x": -200, "y": 0}]),
    "hop-right": (0.8, "ease-in-out", (0.5, 0.5), [
        {"at": 0, "x": 0, "y": 0}, {"at": 0.25, "x": 50, "y": -40}, {"at": 0.5, "x": 100, "y": 0},
        {"at": 0.75, "x": 150, "y": -40}, {"at": 1, "x": 200, "y": 0}]),
    "pop": (0.6, "ease-out", (0.5, 0.5), [
        {"at": 0, "scale": 1}, {"at": 0.4, "scale": 1.3}, {"at": 1, "scale": 1}]),
    "wave": (0.8, "ease-in-out", (0.2, 1.0), [
        {"at": 0, "rotate": 0}, {"at": 0.25, "rotate": -25}, {"at": 0.5, "rotate": 20},
        {"at": 0.75, "rotate": -25}, {"at": 1, "rotate": 0}]),
    "tug": (0.6, "ease-in-out", (0.5, 0.5), [
        {"at": 0, "x": 0}, {"at": 0.2, "x": -12}, {"at": 0.4, "x": 12},
        {"at": 0.6, "x": -10}, {"at": 0.8, "x": 10}, {"at": 1, "x": 0}]),
    "sink": (1.2, "ease-in", (0.5, 0.5), [
        {"at": 0, "y": 0, "opacity": 1}, {"at": 1, "y": 120, "opacity": 0.4}]),
    "swoop": (1.0, "ease-out", (0.5, 0.5), [                     # comes in from the upper left
        {"at": 0, "x": -220, "y": -140}, {"at": 1, "x": 0, "y": 0}]),
    "swoop-from-right": (1.0, "ease-out", (0.5, 0.5), [          # comes in from the upper right
        {"at": 0, "x": 260, "y": -170}, {"at": 1, "x": 0, "y": 0}]),
    "rise": (1.0, "ease-in-out", (0.5, 0.5), [
        {"at": 0, "y": 80}, {"at": 1, "y": 0}]),
    "fall": (1.0, "ease-in", (0.5, 0.5), [
        {"at": 0, "y": 0, "rotate": 0, "opacity": 1}, {"at": 1, "y": 90, "rotate": 40, "opacity": 0.2}]),
}

# What a frame means when it leaves a value out.
RESTING = {"x": 0, "y": 0, "rotate": 0, "scale": 1, "opacity": 1}


def track(object_id, name, width, height):
    """The standard move `name` for an object of this size, ready for the website."""
    if name not in STANDARD:
        raise ValueError(f"no move called {name!r}; the moves are: {', '.join(STANDARD)}")
    seconds, easing, (px, py), frames = STANDARD[name]
    return {"object": object_id, "seconds": seconds, "easing": easing,
            "pivot": [round(px * width, 1), round(py * height, 1)], "frames": frames}


# ---- Playing a move back (the website does the same thing in lib/moves.ts) ----


def _bezier(x1, y1, x2, y2):
    """A CSS-style easing curve: share of time -> share of the way."""
    def at(u, a, b):
        return 3 * a * u * (1 - u) ** 2 + 3 * b * u * u * (1 - u) + u ** 3

    def ease(t):
        lo, hi = 0.0, 1.0
        for _ in range(40):           # find u where the curve's x is t
            mid = (lo + hi) / 2
            if at(mid, x1, x2) < t:
                lo = mid
            else:
                hi = mid
        return at((lo + hi) / 2, y1, y2)
    return ease


EASE = {"linear": lambda t: t, "ease-in": _bezier(0.42, 0, 1, 1),
        "ease-out": _bezier(0, 0, 0.58, 1), "ease-in-out": _bezier(0.42, 0, 0.58, 1)}


def value_at(track, seconds, key):
    """One value (x, y, rotate, scale or opacity) of a track, `seconds` after it starts.
    Before the start it is at its first frame; after the end it stays on its last frame."""
    u = min(max(seconds / track["seconds"], 0.0), 1.0)
    frames = [f for f in track["frames"] if key in f] or [{"at": 0, key: RESTING[key]}]
    if u <= frames[0]["at"]:
        return frames[0][key]
    for a, b in zip(frames, frames[1:]):
        if u <= b["at"]:
            share = (u - a["at"]) / (b["at"] - a["at"])
            return a[key] + (b[key] - a[key]) * EASE[track["easing"]](share)
    return frames[-1][key]


def turn(x, y, degrees):
    """Turn the point (x, y) around (0, 0), clockwise on screen."""
    a = math.radians(degrees)
    return x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)


# ---- A rope pulling one thing after another ----


def rope_bend(p, q, length):
    """The rope's middle control point between ends p and q: it hangs down when slack, straight when tight."""
    sag = 0.6 * math.sqrt(max(0.0, length ** 2 - math.dist(p, q) ** 2))
    return (p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + sag


def pull(puller_end_at, start, rest_angle, floor, seconds=1.9, slack=1.12, steps=1900, frames=60):
    """Work out how a rope pulls an object along behind a moving end.

    puller_end_at(seconds) -> (x, y)   where the moving end of the rope is at each moment
    start                              where the pulled end is to begin with (tied to the object)
    rest_angle                         the rope's direction from the object's middle when it rests
    floor                              [(up_to_x, y, "ground" | "water"), ..., (None, y, kind)]:
                                       how low the pulled end can go, from left to right

    The rope can't stretch: once it's tight, the pulled end is dragged after the moving end.
    Gravity pulls it down, the ground stops it and rubs it slower, water slows it a lot.
    While flying, the object turns to point along the rope. Returns the rope's length and a
    list of moments: (share of the time, pulled end (x, y), object's turn, moving end (x, y)).
    """
    def floor_at(x):
        for up_to, y, kind in floor:
            if up_to is None or x < up_to:
                return y, kind
        raise ValueError("the last floor entry must be (None, y, kind)")

    length = slack * math.dist(start, puller_end_at(0))
    dt = seconds / steps
    gravity = 2400 * dt * dt
    px, py = start
    qx, qy = start            # where the end was one step ago: the difference is its speed
    angle = 0.0
    every = steps // frames
    moments = []
    for i in range(steps + 1):
        lx, ly = puller_end_at(i * dt)
        low, kind = floor_at(px)
        drag = 0.985 if kind == "water" and py >= low - 30 else 0.9975
        vx, vy = (px - qx) * drag, (py - qy) * drag
        qx, qy = px, py
        px, py = px + vx, py + vy + gravity
        d = math.dist((px, py), (lx, ly))
        if d > length:                                  # the rope is tight: drag the end along
            px, py = lx + (px - lx) * length / d, ly + (py - ly) * length / d
        low, kind = floor_at(px)
        if py > low:                                    # resting on the ground (or in the water)
            py = low
            qx = px - (px - qx) * 0.8
            qy = py
        tight = math.dist((px, py), (lx, ly)) > 0.97 * length
        flying = py < low - 3
        aim = math.degrees(math.atan2(ly - py, lx - px)) - rest_angle if (tight and flying) else 0.0
        angle += (max(-70.0, min(70.0, aim)) - angle) * 0.015
        if i % every == 0:
            moments.append((i / steps, (px, py), angle, (lx, ly)))
    return length, moments
