import type { Word } from "../types"
import type { PhraseInfo } from "../lib/phrases"
import { WordPopup } from "./WordPopup"

type Props = {
  word: Word
  isOpen: boolean
  inOpenPhrase: boolean // another word in my phrase is open: underline me
  isSpoken: boolean // the page audio is saying me right now: highlight me
  pageAudioUrl: string | null // my popup plays my stretch of it
  phrase: PhraseInfo | null // only set on the open word
  onToggle: () => void
}

// One tappable word, with its punctuation outside the button.
// It doesn't decide whether it's open: the page tells it (isOpen),
// and it tells the page when it's clicked (onToggle).
export function WordButton({ word, isOpen, inOpenPhrase, isSpoken, pageAudioUrl, phrase, onToggle }: Props) {
  const classes = ["word-button"]
  if (isOpen) classes.push("open")
  if (inOpenPhrase) classes.push("in-phrase")
  if (isSpoken) classes.push("spoken")

  return (
    <span className="word">
      {word.before}
      <button
        type="button"
        className={classes.join(" ")}
        aria-expanded={isOpen}
        onClick={onToggle}
      >
        {word.text}
      </button>
      {word.after}
      {isOpen && <WordPopup word={word} phrase={phrase} pageAudioUrl={pageAudioUrl} />}
    </span>
  )
}
