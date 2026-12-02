import { useEffect, useRef } from "react"
import type { Word } from "../types"
import type { PhraseInfo } from "../lib/phrases"
import { SourceBadge } from "./SourceBadge"

type Props = {
  word: Word
  phrase: PhraseInfo | null
  pageAudioUrl: string | null
}

// A little extra either side of the word, so its first and last sounds
// aren't clipped (the same as the clips we listened to).
const MARGIN_SECONDS = 0.03

// The meaning bubble attached above a word. Uses <span>s, not <div>s,
// because it sits inside the page's <p>, and a <p> can't contain block elements.
export function WordPopup({ word, phrase, pageAudioUrl }: Props) {
  // Its own copy of the page audio (not PlayButton's), so hearing a word
  // never moves the page reading's place.
  const audio = useRef<HTMLAudioElement>(null)
  const frame = useRef(0)
  const canSay = pageAudioUrl !== null && word.start !== null && word.end !== null

  // Stop watching the clock if the popup closes mid-word.
  useEffect(() => () => cancelAnimationFrame(frame.current), [])

  // Play just this word's stretch of the page audio: jump to its start,
  // then check the clock on every screen refresh and stop at its end.
  // Pressing again mid-word says it again from the start.
  function say() {
    const player = audio.current
    if (player === null || word.start === null || word.end === null) return
    const stopAt = word.end + MARGIN_SECONDS

    cancelAnimationFrame(frame.current)
    player.currentTime = Math.max(0, word.start - MARGIN_SECONDS)
    void player.play()

    function tick() {
      if (player === null || player.paused) return // paused by another sound
      if (player.currentTime >= stopAt) {
        player.pause()
        return
      }
      frame.current = requestAnimationFrame(tick)
    }
    frame.current = requestAnimationFrame(tick)
  }

  return (
    <span className="popup">
      <span className="popup-header">
        <span className="popup-word">{word.text}</span>
        {pageAudioUrl !== null && <audio ref={audio} src={pageAudioUrl} preload="auto" />}
        <button
          type="button"
          className="popup-say"
          aria-label={`Say ${word.text}`}
          title={canSay ? "Hear it" : "No sound for this word yet"}
          disabled={!canSay}
          onClick={say}
        >
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
            <path d="M11 5 6 9H2v6h4l5 4V5z" />
            <path d="M15.5 8.5a5 5 0 0 1 0 7" />
            <path d="M19 5a10 10 0 0 1 0 14" />
          </svg>
        </button>
      </span>
      <span className="popup-meaning" lang="en">
        {word.definition}
      </span>
      <SourceBadge source={word.definitionSource} />
      {word.parts !== undefined && word.parts.length > 0 && (
        <span className="popup-parts" lang="en">
          <span>Made of {word.parts.length} words:</span>
          {/* Keyed by index: a part can repeat, e.g. díẹ̀díẹ̀ = díẹ̀ + díẹ̀ */}
          {word.parts.map((part, index) => (
            <span className="popup-part" key={index}>
              <span className="popup-part-text" lang="yo">
                {part.text}
              </span>
              <span className="popup-part-meaning">{part.definition}</span>
              <SourceBadge source={part.definitionSource} />
            </span>
          ))}
        </span>
      )}
      {phrase !== null && (
        <span className="popup-phrase" lang="en">
          <span>
            Part of <i lang="yo">{phrase.text}</i>
          </span>
          <span className="popup-phrase-meaning">{phrase.meaning}</span>
          <SourceBadge source={phrase.source} />
        </span>
      )}
    </span>
  )
}
