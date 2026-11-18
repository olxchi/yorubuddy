import type { Page, Phrase } from "../types"

// A phrase plus its words joined up, e.g. "nígbà kan rí".
export type PhraseInfo = Phrase & { text: string }

// Which phrase (if any) the word at this position belongs to.
// Pure function: same input, same output, no React. Easy to test.
export function findPhrase(page: Page, position: number): PhraseInfo | null {
  const phrase = page.phrases.find((p) => position >= p.from && position <= p.to)
  if (phrase === undefined) return null

  const text = page.words
    .filter((w) => w.position >= phrase.from && w.position <= phrase.to)
    .map((w) => w.text)
    .join(" ")

  return { ...phrase, text }
}
