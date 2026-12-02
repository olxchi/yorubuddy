import type { LibraryEntry } from "../types"

// The list of stories for the front page: public/stories/index.json, which the
// pipeline remakes every time it runs (pipeline/publish.py, build_library).
// Like loadStory, it fetches the file and finishes the file addresses.

export async function loadLibrary(): Promise<LibraryEntry[]> {
  const storiesFolder = `${import.meta.env.BASE_URL}stories/`
  const response = await fetch(storiesFolder + "index.json")
  if (!response.ok) {
    throw new Error(`Couldn't load the library (${response.status})`)
  }
  const library = (await response.json()) as { stories: LibraryEntry[] }

  // index.json says "frog-and-mouse/pictures/page-01.svg", relative to the stories folder.
  return library.stories.map((story) => ({
    ...story,
    cover: story.cover === null ? null : storiesFolder + story.cover,
  }))
}
