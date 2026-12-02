import { useEffect, useRef, useState } from "react"
import type { Move, Picture } from "../types"
import { playMove } from "../lib/moves"

// Asks the picture to play the move for one word. `count` goes up on every
// tap, so tapping the same word twice plays its move twice.
export type MoveRequest = { word: number; count: number }

type Props = {
  picture: Picture
  litObject: string | null // the object to glow (and show its name tag, if it has one)
  tapped: MoveRequest | null // a word the learner tapped
  spokenWord: number | null // the word the page audio is saying right now
  onPick: (objectId: string) => void // an object in the picture was tapped
}

// Shows one page's picture. It doesn't decide what a tap means or what's lit:
// the page tells it (litObject), and it tells the page what was tapped (onPick).
// The same split as WordButton.
export function PagePicture({ picture, litObject, tapped, spokenWord, onPick }: Props) {
  // A handle on the box the SVG goes into, so we can find its objects.
  const box = useRef<HTMLDivElement>(null)
  const [svg, setSvg] = useState<string | null>(null)
  // Stops whatever move is playing (see play() below).
  const stopMove = useRef<() => void>(() => {})

  // Download the picture. `current` stops a slow download from an earlier
  // picture arriving late and replacing this one.
  useEffect(() => {
    let current = true
    fetch(picture.file)
      .then((response) => (response.ok ? response.text() : Promise.reject(new Error(String(response.status)))))
      .then((text) => {
        if (current) setSvg(text)
      })
      // No picture: the page still works, it just shows the background colour.
      .catch(() => {})
    return () => {
      current = false
    }
  }, [picture.file])

  // Glow the lit object and show its tag. These are SVG elements React doesn't
  // draw itself (they came in the file), so we switch their classes directly.
  useEffect(() => {
    const root = box.current
    if (root === null || svg === null) return
    for (const element of root.querySelectorAll("[data-object]")) {
      element.classList.toggle("lit", element.getAttribute("data-object") === litObject)
    }
    for (const element of root.querySelectorAll("[data-tag]")) {
      element.classList.toggle("shown", element.getAttribute("data-tag") === litObject)
    }
  }, [svg, litObject])

  // A tapped word, or the word the audio has reached, plays its move. These
  // are effects because they start an animation in the SVG, something outside
  // React. picture.moves never changes while the page is open, so only a new
  // tap or a new spoken word makes them run again.
  useEffect(() => {
    if (svg !== null && tapped !== null) play(box.current, picture.moves, tapped.word, stopMove)
  }, [svg, tapped, picture.moves])

  useEffect(() => {
    if (svg !== null && spokenWord !== null) play(box.current, picture.moves, spokenWord, stopMove)
  }, [svg, spokenWord, picture.moves])

  // Turning the page removes the picture: stop any move first.
  useEffect(() => () => stopMove.current(), [])

  // Which object (if any) a tap or key press landed on.
  function objectAt(target: EventTarget): string | null {
    if (!(target instanceof Element)) return null
    return target.closest("[data-object]")?.getAttribute("data-object") ?? null
  }

  return (
    <div
      ref={box}
      className="picture"
      role="group"
      aria-label="Picture of the page"
      onClick={(event) => {
        const id = objectAt(event.target)
        if (id !== null) onPick(id)
      }}
      onKeyDown={(event) => {
        // Objects can be reached with Tab; Enter or Space taps them.
        if (event.key !== "Enter" && event.key !== " ") return
        const id = objectAt(event.target)
        if (id === null) return
        event.preventDefault()
        onPick(id)
      }}
      // The SVG is our own file, made by our pipeline and served with the site
      // (never anything a user typed), so it's safe to put in the page as it is.
      dangerouslySetInnerHTML={svg === null ? undefined : { __html: svg }}
    />
  )
}

// Play the move for `word`, if it has one. One move at a time: starting one stops the last.
function play(root: Element | null, moves: Move[], word: number, stopMove: { current: () => void }) {
  const move = moves.find((m) => m.word === word)
  if (move === undefined || root === null) return
  stopMove.current()
  stopMove.current = playMove(root, move)
}
