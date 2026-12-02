import { useEffect, useState } from "react"
import type { Page, Word } from "../types"
import { findPhrase } from "../lib/phrases"
import { WordButton } from "./WordButton"
import { SourceBadge } from "./SourceBadge"
import { PlayButton } from "./PlayButton"
import { PagePicture, type MoveRequest } from "./PagePicture"
import { libraryHref } from "../lib/route"

type Props = {
  storyTitle: string // shown at the top left, next to the way back to the library
  page: Page
  pageCount: number
  hasPrevious: boolean
  hasNext: boolean
  onPrevious: () => void
  onNext: () => void
}

// Everything about reading one page: the page-turn zones, the picture, the
// text panel, and which word's popup is open (one number, so only one can ever
// be open). App decides WHICH page; this component decides what clicks on it mean.
export function StoryPage({ storyTitle, page, pageCount, hasPrevious, hasNext, onPrevious, onNext }: Props) {
  const [openPosition, setOpenPosition] = useState<number | null>(null)
  // A picture object that no word on the page names (like the rope), tapped to show its name tag.
  const [namedObject, setNamedObject] = useState<string | null>(null)
  // The last word tapped, so the picture can play its move.
  const [tapped, setTapped] = useState<MoveRequest | null>(null)
  // Starts hidden on every page (the key in App gives each page a fresh StoryPage),
  // so learners try the Yoruba before peeking.
  const [showTranslation, setShowTranslation] = useState(false)
  // How far into the page audio we are, or null when it isn't playing.
  const [playTime, setPlayTime] = useState<number | null>(null)

  const somethingOpen = openPosition !== null || namedObject !== null

  function closeAll() {
    setOpenPosition(null)
    setNamedObject(null)
  }

  // While a popup (or a name tag) is open, Esc closes it.
  useEffect(() => {
    if (!somethingOpen) return

    function onKeyDown(event: KeyboardEvent) {
      if (event.key === "Escape") {
        setOpenPosition(null)
        setNamedObject(null)
      }
    }

    window.addEventListener("keydown", onKeyDown)
    return () => window.removeEventListener("keydown", onKeyDown)
  }, [somethingOpen])

  // Same word again closes it; a different word switches to that one.
  // Opening a word also plays its move in the picture, if it has one.
  function toggle(position: number) {
    const opening = openPosition !== position
    setOpenPosition(opening ? position : null)
    setNamedObject(null)
    if (opening) setTapped((last) => ({ word: position, count: (last?.count ?? 0) + 1 }))
  }

  // Tapping an object in the picture does the same as tapping its word.
  // An object no word names just shows (or hides) its name tag.
  function pickObject(objectId: string) {
    const word = page.words.find((w) => w.objectId === objectId)
    if (word !== undefined) {
      toggle(word.position)
    } else {
      setOpenPosition(null)
      setNamedObject((current) => (current === objectId ? null : objectId))
    }
  }

  // A side click with a popup open just closes the popup,
  // so dismissing it never turns the page by accident.
  function sideClick(turnPage: () => void) {
    if (somethingOpen) {
      closeAll()
    } else {
      turnPage()
    }
  }

  // Derived on every draw, never stored separately.
  const openPhrase = openPosition === null ? null : findPhrase(page, openPosition)
  const spokenPosition = playTime === null ? null : wordBeingSaid(page.words, playTime)
  // The lit object: the open word's, or the name-tag object.
  const openWord = page.words.find((w) => w.position === openPosition)
  const litObject = openWord?.objectId ?? namedObject

  return (
    // The picture's sky colour fills the whole screen, behind everything.
    <div className="reader" style={page.picture ? { background: page.picture.background } : undefined}>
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

      {/* The way back to the library, and which story this is. */}
      <div className="story-bar">
        <a className="pill-button back-link" href={libraryHref()}>
          <span aria-hidden="true">‹</span> All stories
        </a>
        <span className="story-bar-title" lang="yo">
          {storyTitle}
        </span>
      </div>

      {/* Pages without a picture keep the space, so the text panel stays at the bottom. */}
      {page.picture ? (
        <PagePicture
          picture={page.picture}
          litObject={litObject}
          tapped={tapped}
          spokenWord={spokenPosition}
          onPick={pickObject}
        />
      ) : (
        <div className="picture" />
      )}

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
