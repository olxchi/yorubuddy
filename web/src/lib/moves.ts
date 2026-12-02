import type { Move, MoveFrame, Track } from "../types"

// Plays a picture's moves (the frog diving, the shrew being yanked by the rope).
// A move is just numbers from the pipeline: for each object, where it is at a
// few moments. On every screen refresh we work out where it is now, between
// those moments, and set it on the SVG. Doing it in code (not CSS animations)
// means the rope bending works in every browser, iPhones included.
// It works the same way as value_at() in pipeline/pictures/moves.py.

type NumberKey = "x" | "y" | "rotate" | "scale" | "opacity"

// What a frame means when it leaves a value out.
const RESTING: Record<NumberKey, number> = { x: 0, y: 0, rotate: 0, scale: 1, opacity: 1 }

// After a move ends, everything stays where it landed for a moment, then goes back.
const HOLD_SECONDS = 0.7

// One object taking part: its track, the SVG group we move, and its lines.
type Part = {
  track: Track
  group: SVGGElement
  lines: SVGPathElement[] // only for tracks that change a line's shape
  originalShapes: (string | null)[]
}

// Starts the move. Returns a function that stops it and puts everything back,
// so a new move, or turning the page, never leaves things half-moved.
export function playMove(picture: Element, move: Move): () => void {
  // Some people set their device to reduce motion (it can make them feel ill).
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return () => {}

  const parts: Part[] = []
  for (const track of move.tracks) {
    const group = picture.querySelector<SVGGElement>(`[data-object="${CSS.escape(track.object)}"] > .move`)
    if (group === null) continue
    const changesShape = track.frames.some((frame) => frame.path !== undefined)
    const lines = changesShape ? Array.from(group.querySelectorAll("path")) : []
    parts.push({ track, group, lines, originalShapes: lines.map((line) => line.getAttribute("d")) })
  }

  const longest = Math.max(0, ...move.tracks.map((track) => track.seconds))
  const startedAt = performance.now()
  let frame = 0

  function putBack() {
    for (const part of parts) {
      part.group.removeAttribute("transform")
      part.group.removeAttribute("opacity")
      part.lines.forEach((line, i) => {
        const shape = part.originalShapes[i]
        if (shape) line.setAttribute("d", shape)
      })
    }
  }

  function tick(now: number) {
    const seconds = (now - startedAt) / 1000
    for (const part of parts) draw(part, seconds)
    if (seconds < longest + HOLD_SECONDS) {
      frame = requestAnimationFrame(tick)
    } else {
      putBack()
    }
  }

  frame = requestAnimationFrame(tick)
  return () => {
    cancelAnimationFrame(frame)
    putBack()
  }
}

// Put one object where its track says it is, `seconds` after the move started.
function draw({ track, group, lines }: Part, seconds: number) {
  const [px, py] = track.pivot
  const x = valueAt(track, seconds, "x")
  const y = valueAt(track, seconds, "y")
  const turn = valueAt(track, seconds, "rotate")
  const size = valueAt(track, seconds, "scale")
  // Move it, then turn and size it around its pivot.
  group.setAttribute("transform", `translate(${x} ${y}) translate(${px} ${py}) rotate(${turn}) scale(${size}) translate(${-px} ${-py})`)
  group.setAttribute("opacity", String(valueAt(track, seconds, "opacity")))
  if (lines.length > 0) {
    const shape = shapeAt(track, seconds)
    if (shape !== null) lines.forEach((line) => line.setAttribute("d", shape))
  }
}

// The two frames we're between at this moment, and how far from the first to the second (0 to 1).
function between(track: Track, frames: MoveFrame[], seconds: number): [MoveFrame, MoveFrame, number] {
  const u = Math.min(Math.max(seconds / track.seconds, 0), 1)
  const first = frames[0]
  const last = frames[frames.length - 1]
  if (u <= first.at) return [first, first, 0]
  for (let i = 1; i < frames.length; i++) {
    const a = frames[i - 1]
    const b = frames[i]
    if (u <= b.at) return [a, b, EASE[track.easing]((u - a.at) / (b.at - a.at))]
  }
  return [last, last, 0]
}

export function valueAt(track: Track, seconds: number, key: NumberKey): number {
  const frames = track.frames.filter((frame) => frame[key] !== undefined)
  if (frames.length === 0) return RESTING[key]
  const [a, b, share] = between(track, frames, seconds)
  const from = a[key] ?? RESTING[key]
  const to = b[key] ?? RESTING[key]
  return from + (to - from) * share
}

// A line's shape at this moment. Every frame's shape has the same commands
// ("M x y Q x y x y") with different numbers, so we slide each number.
const NUMBER = /-?\d*\.?\d+/g

function shapeAt(track: Track, seconds: number): string | null {
  const frames = track.frames.filter((frame) => frame.path !== undefined)
  if (frames.length === 0) return null
  const [a, b, share] = between(track, frames, seconds)
  const from = (a.path ?? "").match(NUMBER)?.map(Number) ?? []
  const to = (b.path ?? "").match(NUMBER)?.map(Number) ?? []
  let i = 0
  return (a.path ?? "").replace(NUMBER, () => {
    const value = from[i] + ((to[i] ?? from[i]) - from[i]) * share
    i++
    return value.toFixed(1)
  })
}

// ---- Easing: how a move speeds up and slows down between two frames ----

// The same curves CSS uses for "ease-in" and friends: share of time -> share of the way.
function curve(x1: number, y1: number, x2: number, y2: number) {
  const at = (u: number, a: number, b: number) => 3 * a * u * (1 - u) ** 2 + 3 * b * u * u * (1 - u) + u ** 3
  return (t: number) => {
    let low = 0
    let high = 1
    for (let step = 0; step < 30; step++) {
      // find the point on the curve whose time is t
      const middle = (low + high) / 2
      if (at(middle, x1, x2) < t) low = middle
      else high = middle
    }
    return at((low + high) / 2, y1, y2)
  }
}

const EASE: Record<Track["easing"], (t: number) => number> = {
  linear: (t) => t,
  "ease-in": curve(0.42, 0, 1, 1),
  "ease-out": curve(0, 0, 0.58, 1),
  "ease-in-out": curve(0.42, 0, 0.58, 1),
}
