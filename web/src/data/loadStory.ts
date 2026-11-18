import type { Story } from "../types"
import story from "./frog-and-mouse.json"

// The one place the app gets story data from.
// Today: a copy of the pipeline's output (pipeline/output/frog-and-mouse/defined.json).
// The hand-written sample is still in story.json. Step 7: Supabase. Only this file changes.
export async function loadStory(): Promise<Story> {
  // The pipeline doesn't make audio timings or picture objects yet (steps 6 and
  // Phase 2), so those fields are missing. Nothing on screen uses them yet.
  return story as unknown as Story
}
