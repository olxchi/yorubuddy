// Where a definition or translation came from. Shown as the label in the popup.
export type Source = "dictionary" | "ai"

export type Word = {
  position: number
  text: string
  definition: string
  definitionSource: Source
  start: number | null // seconds into the page audio; null until step 6
  end: number | null
  objectId: string | null // the picture object this word lights up (Phase 2)
  before?: string // punctuation shown before the word, e.g. an opening quote
  after?: string // punctuation shown after the word, e.g. "." or ","
  parts?: WordPart[] // only for joined words, e.g. nígbà = ní + ìgbà
}

// One of the words a joined word is made from, written in its full form.
export type WordPart = {
  text: string
  definition: string
  definitionSource: Source
}

// A group of words that means more together than apart, e.g. "nígbà kan rí".
export type Phrase = {
  from: number // position of the first word
  to: number // position of the last word
  meaning: string
  source: Source
}

export type Translation = {
  text: string
  source: Source
}

export type Page = {
  pageNumber: number
  audioUrl: string | null
  english: Translation
  words: Word[]
  phrases: Phrase[]
}

export type Story = {
  title: string
  source: string
  pages: Page[]
}
