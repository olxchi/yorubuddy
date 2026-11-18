import type { Word } from "../types"
import type { PhraseInfo } from "../lib/phrases"
import { SourceBadge } from "./SourceBadge"

type Props = {
  word: Word
  phrase: PhraseInfo | null
}

// The meaning bubble attached above a word. Uses <span>s, not <div>s,
// because it sits inside the page's <p>, and a <p> can't contain block elements.
export function WordPopup({ word, phrase }: Props) {
  return (
    <span className="popup">
      <span className="popup-header">
        <span className="popup-word">{word.text}</span>
        <button
          type="button"
          className="popup-say"
          aria-label={`Say ${word.text}`}
          title="Audio arrives in step 6"
          disabled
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
