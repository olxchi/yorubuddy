import { useEffect, useState } from "react"
import type { Page } from "../types"
import { findPhrase } from "../lib/phrases"
import { WordButton } from "./WordButton"
import { SourceBadge } from "./SourceBadge"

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
