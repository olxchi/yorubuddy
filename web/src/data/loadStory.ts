import type { Story } from "../types"

// The one place the app gets story data from.
// Each story lives in public/stories/<storyId>/, made by the pipeline's
// publish stage (pipeline/publish.py):
//   story.json         every page, word, meaning and word timing
//   audio/page-NN.mp3  each page read aloud
//   pictures/page-NN.svg  each page's picture
// The joining of meanings, timings and pictures already happened in the
// pipeline, so this just fetches the file and finishes the file addresses.

export async function loadStory(storyId: string): Promise<Story> {
  // BASE_URL is "/" now, and "/yorubuddy/" once deployed on GitHub Pages.
  const storyFolder = `${import.meta.env.BASE_URL}stories/${storyId}/`

  // fetch: download just this story, only when it's needed.
  const response = await fetch(storyFolder + "story.json")
  if (!response.ok) {
    throw new Error(`Couldn't load ${storyId} (${response.status})`)
  }
  const story = (await response.json()) as Story

  // story.json says "audio/page-01.mp3", relative to the story's folder.
  // The audio player (and the picture) need the full address.
  const pages = story.pages.map((page) => ({
    ...page,
    audioUrl: page.audioUrl === null ? null : storyFolder + page.audioUrl,
    picture: page.picture === null ? null : { ...page.picture, file: storyFolder + page.picture.file },
  }))
  return { ...story, pages }
}
