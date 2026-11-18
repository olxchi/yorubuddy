import type { Story } from "../types"
import sample from "./story.json"

// The one place the app gets story data from.
// Today: the hand-written sample. Step 7: Supabase. Only this file changes.
export async function loadStory(): Promise<Story> {
  return sample as Story
}
