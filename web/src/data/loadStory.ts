import type { Story } from "../types"
import story from "./frog-and-mouse.json"
import voice from "./frog-and-mouse.voice.json"

// The one place the app gets story data from.
// Today: copies of the pipeline's output:
//   frog-and-mouse.json        <- pipeline/output/frog-and-mouse/defined.json
//   frog-and-mouse.voice.json  <- pipeline/output/frog-and-mouse/voice.json
//   public/stories/frog-and-mouse/audio/  <- pipeline/output/frog-and-mouse/audio/
// The hand-written sample is still in story.json. Step 7: Supabase. Only this file changes.

// Where the audio is served from. BASE_URL is "/" now, and "/yorubuddy/" once deployed.
const storyFolder = `${import.meta.env.BASE_URL}stories/frog-and-mouse/`

export async function loadStory(): Promise<Story> {
  // voice.json says which audio file belongs to which page,
  // and when each word starts and ends in it.
  const voiceFor = new Map(voice.pages.map((p) => [p.pageNumber, p]))

  const pages = story.pages.map((page) => {
    const pageVoice = voiceFor.get(page.pageNumber)
    const timeFor = new Map(pageVoice?.words.map((w) => [w.position, w]))

    return {
      ...page,
      audioUrl: pageVoice ? storyFolder + pageVoice.file : null,
      words: page.words.map((word) => ({
        ...word,
        start: timeFor.get(word.position)?.start ?? null,
        end: timeFor.get(word.position)?.end ?? null,
        objectId: null, // picture objects come in Phase 2
      })),
    }
  })
  return { ...story, pages } as unknown as Story
}
