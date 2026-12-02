import { useEffect, useState } from "react"
import type { LibraryEntry } from "../types"
import { loadLibrary } from "../data/loadLibrary"
import { StoryCard } from "./StoryCard"

// The front page: Ìtàn, what it is, and a card for each story.
// It shows even when there's only one story: it's the front door.
export function Library() {
  const [stories, setStories] = useState<LibraryEntry[] | null>(null)
  const [loadFailed, setLoadFailed] = useState(false)

  useEffect(() => {
    document.title = "Ìtàn"
    loadLibrary()
      .then(setStories)
      .catch(() => setLoadFailed(true))
  }, [])

  return (
    <div className="library">
      <header className="library-header">
        <span className="library-name" lang="yo">
          Ìtàn
        </span>
        <span className="library-tagline">Yoruba stories, read aloud. Tap any word to hear it and see what it means.</span>
      </header>

      <main className="library-main">
        <h1 className="library-heading">Choose a story</h1>
        {loadFailed && <p>Couldn't load the stories. Check your connection and refresh the page.</p>}
        {!loadFailed && stories === null && <p>Loading…</p>}
        {stories !== null && (
          <div className={stories.length === 1 ? "library-stories single" : "library-stories"}>
            {stories.map((story) => (
              <StoryCard key={story.id} story={story} />
            ))}
          </div>
        )}
        {stories !== null && <p className="library-more">More stories are on the way.</p>}
      </main>
    </div>
  )
}
