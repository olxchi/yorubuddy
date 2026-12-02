import { useEffect, useState } from "react"
import type { Story } from "../types"
import { loadStory } from "../data/loadStory"
import { libraryHref } from "../lib/route"
import { StoryPage } from "./StoryPage"

type Props = {
  storyId: string
}

// One story, page by page. App gives each story its own Reader (key={storyId}),
// so opening a different story starts fresh at page 1.
export function Reader({ storyId }: Props) {
  const [story, setStory] = useState<Story | null>(null)
  const [loadFailed, setLoadFailed] = useState(false)
  const [pageIndex, setPageIndex] = useState(0)

  // Load the story once, when the reader first appears.
  useEffect(() => {
    loadStory(storyId)
      .then((loaded) => {
        setStory(loaded)
        document.title = `${loaded.yorubaTitle} · Ìtàn`
      })
      .catch(() => {
        setLoadFailed(true)
        document.title = "Ìtàn"
      })
  }, [storyId])

  // ← → turn pages while reading.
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

  if (loadFailed) {
    // A mistyped or old address, or the connection dropped.
    return (
      <div className="reader-message">
        <p>We couldn't open this story. Check the address, or your connection, and try again.</p>
        <a className="pill-button back-link" href={libraryHref()}>
          <span aria-hidden="true">‹</span> All stories
        </a>
      </div>
    )
  }

  if (story === null) {
    return <p className="reader-message">Loading…</p>
  }

  const lastIndex = story.pages.length - 1
  const page = story.pages[pageIndex]

  return (
    <main>
      {/* key: a new page number means a brand-new StoryPage, so its
          state (the open popup, the translation) starts fresh. */}
      <StoryPage
        key={page.pageNumber}
        storyTitle={story.yorubaTitle}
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
