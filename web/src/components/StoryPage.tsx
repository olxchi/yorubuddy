import { useEffect, useState } from "react"
import type { Page, Word } from "../types"
import { findPhrase } from "../lib/phrases"
import { WordButton } from "./WordButton"
import { SourceBadge } from "./SourceBadge"
import { PlayButton } from "./PlayButton"

type Props = {
  page: Page
  pageCount: number
  hasPrevious: boolean
  hasNext: boolean
  onPrevious: () => void
  onNext: () => void
}

// Everything about reading one page: the page-turn zones, the text panel,
// and which word's popup is open (one number, so only one can ever be open).
// App decides WHICH page; this component decides what clicks on it mean.
export function StoryPage({ page, pageCount, hasPrevious, hasNext, onPrevious, onNext }: Props) {
  const [openPosition, setOpenPosition] = useState<number | null>(null)
  // Starts hidden on every page (the key in App gives each page a fresh StoryPage),
  // so learners try the Yoruba before peeking.
  const [showTranslation, setShowTranslation] = useState(false)
  // How far into the page audio we are, or null when it isn't playing.
  const [playTime, setPlayTime] = useState<number | null>(null)

  // While a popup is open, Esc closes it.
  useEffect(() => {
    if (openPosition === null) return

    function onKeyDown(event: KeyboardEvent) {
      if (event.key === "Escape") setOpenPosition(null)
    }

    window.addEventListener("keydown", onKeyDown)
    return () => window.removeEventListener("keydown", onKeyDown)
  }, [openPosition])

  // Same word again closes it; a different word switches to that one.
  function toggle(position: number) {
    setOpenPosition((current) => (current === position ? null : position))
  }

  // A side click with a popup open just closes the popup,
  // so dismissing it never turns the page by accident.
  function sideClick(turnPage: () => void) {
    if (openPosition !== null) {
      setOpenPosition(null)
    } else {
      turnPage()
    }
  }

  // Derived from openPosition on every draw, never stored separately.
  const openPhrase = openPosition === null ? null : findPhrase(page, openPosition)
  const spokenPosition = playTime === null ? null : wordBeingSaid(page.words, playTime)

  return (
    <div className="reader">
      <button
        type="button"
        className="nav nav-previous"
        aria-label="Previous page"
        aria-disabled={!hasPrevious}
        onClick={() => sideClick(onPrevious)}
      >
        {hasPrevious && <span className="nav-arrow" aria-hidden="true">‹</span>}
      </button>
      <button
        type="button"
        className="nav nav-next"
        aria-label="Next page"
        aria-disabled={!hasNext}
        onClick={() => sideClick(onNext)}
      >
        {hasNext && <span className="nav-arrow" aria-hidden="true">›</span>}
      </button>

      <section className="panel">
        <p className="page-text" lang="yo">
          {page.words.map((word) => {
            const isOpen = word.position === openPosition
            const inOpenPhrase =
              openPhrase !== null && word.position >= openPhrase.from && word.position <= openPhrase.to

            return (
              <WordButton
                key={word.position}
                word={word}
                isOpen={isOpen}
                inOpenPhrase={inOpenPhrase}
                isSpoken={word.position === spokenPosition}
                pageAudioUrl={page.audioUrl}
                phrase={isOpen ? openPhrase : null}
                onToggle={() => toggle(word.position)}
              />
            )
          })}
        </p>

        {showTranslation && (
          <div className="translation" lang="en">
            <div className="translation-label">
              English <SourceBadge source={page.english.source} />
            </div>
            <p className="translation-text">{page.english.text}</p>
          </div>
        )}

        <footer className="panel-footer">
          {/* Only pages that have audio get a play button. */}
          {page.audioUrl !== null && <PlayButton audioUrl={page.audioUrl} onTime={setPlayTime} />}
          <button
            type="button"
            className="translate-button"
            aria-pressed={showTranslation}
            onClick={() => setShowTranslation((shown) => !shown)}
          >
            {showTranslation ? "Hide translation" : "Translate page"}
          </button>
          <span className="panel-hint">Click the sides or press ← → to turn pages</span>
          <span className="page-count">
            Page {page.pageNumber} of {pageCount}
          </span>
        </footer>
      </section>
    </div>
  )
}

// The word to highlight at this moment: the last one that has started.
// In the short gaps between words the previous word stays lit, so the
// highlight moves from word to word without flickering off.
function wordBeingSaid(words: Word[], seconds: number): number | null {
  let latest: number | null = null
  for (const word of words) {
    if (word.start !== null && word.start <= seconds) latest = word.position
  }
  return latest
}
