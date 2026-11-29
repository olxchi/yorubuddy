import { useEffect, useState } from "react"
import type { Story } from "./types"
import { loadStory } from "./data/loadStory"
import { StoryPage } from "./components/StoryPage"
import { oneSoundAtATime } from "./lib/oneSound"

function App() {
  const [story, setStory] = useState<Story | null>(null)
  const [pageIndex, setPageIndex] = useState(0)

  // Set up once: starting any sound pauses the others.
  useEffect(() => oneSoundAtATime(), [])

  // Load the story once, when the app first appears.
  useEffect(() => {
    loadStory().then(setStory)
  }, [])

  // ← → turn pages anywhere in the app.
  useEffect(() => {
    if (story === null) return
    const lastIndex = story.pages.length - 1

    function onKeyDown(event: KeyboardEvent) {
      if (event.key === "ArrowRight") setPageIndex((i) => Math.min(i + 1, lastIndex))
      if (event.key === "ArrowLeft") setPageIndex((i) => Math.max(i - 1, 0))
    }

    window.addEventListener("keydown", onKeyDown)
    return () => window.removeEventListener("keydown", onKeyDown)
  }, [story])

  if (story === null) {
    return <p>Loading…</p>
  }

  const lastIndex = story.pages.length - 1
  const page = story.pages[pageIndex]

  return (
    <main>
      {/* key: a new page number means a brand-new StoryPage, so its
          state (the open popup, later the translation) starts fresh. */}
      <StoryPage
        key={page.pageNumber}
        page={page}
        pageCount={story.pages.length}
        hasPrevious={pageIndex > 0}
        hasNext={pageIndex < lastIndex}
        onPrevious={() => setPageIndex((i) => Math.max(i - 1, 0))}
        onNext={() => setPageIndex((i) => Math.min(i + 1, lastIndex))}
      />
    </main>
  )
}

export default App
