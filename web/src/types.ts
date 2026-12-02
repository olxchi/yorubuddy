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
  picture: Picture | null // null: this page has no picture yet
  english: Translation
  words: Word[]
  phrases: Phrase[]
}

// A page's picture: an SVG file drawn by the pipeline, plus what's tappable in it
// and what moves. Which word lights which object is on the word (Word.objectId).
export type Picture = {
  file: string // the SVG; each tappable object in it is marked data-object="<id>"
  background: string // the colour behind everything (the sky), for the edges of the screen
  objects: PictureObject[]
  moves: Move[]
}

export type PictureObject = {
  id: string
  label: string // what it is, in English, for screen readers
  kind: "obj" | "thin" | "region" // a thing / a line like a rope / a big area like water
  name: { text: string; meaning: string } | null // its tag, for things no word on the page names
}

// When the word at `word` is read aloud or tapped, these objects move together.
export type Move = {
  word: number
  tracks: Track[]
}

// One object's part of a move: where it is at moments from the start (at 0) to the end (at 1).
export type Track = {
  object: string
  seconds: number
  easing: "linear" | "ease-in" | "ease-out" | "ease-in-out" // how it speeds up and slows down
  pivot: [number, number] // the point it turns and grows around, in its own box
  frames: MoveFrame[]
}

export type MoveFrame = {
  at: number // 0 = the start of the move, 1 = the end
  x?: number // how far it has moved, in picture units
  y?: number
  rotate?: number // degrees, clockwise
  scale?: number // 1 = normal size
  opacity?: number // 1 = solid
  path?: string // a line's new shape (a rope being pulled)
}

export type Story = {
  title: string // in English, from the source
  yorubaTitle: string
  source: string
  blurb: string // what the story is about, in English, for its library card
  seconds: number | null // how long it takes to read aloud; null if it has no voice yet
  pages: Page[]
}

// One story's card in the library (stories/index.json, made by the pipeline).
export type LibraryEntry = {
  id: string // also its web address: #/<id>
  title: string
  yorubaTitle: string
  source: string
  blurb: string
  pageCount: number
  seconds: number | null
  cover: string | null // its first picture, made a full address by loadLibrary
}
