import type { LibraryEntry } from "../types"
import { storyHref } from "../lib/route"

type Props = {
  story: LibraryEntry
}

// One story on the front page. The whole card is a link to the story's own
// address, so it opens with a click, with Enter, or in a new tab, like any link.
export function StoryCard({ story }: Props) {
  return (
    <a className="story-card" href={storyHref(story.id)}>
      <div className="story-card-cover">
        {/* The picture is decoration here: the titles below say what it is. */}
        {story.cover !== null && <img src={story.cover} alt="" />}
      </div>
      <div className="story-card-body">
        <h2 className="story-card-title" lang="yo">
          {story.yorubaTitle}
        </h2>
        <p className="story-card-english" lang="en">
          {story.title}
        </p>
        <ul className="story-card-facts" aria-label="About this story">
          <li>{story.pageCount} pages</li>
          {story.seconds !== null && <li>{readingTime(story.seconds)}, read aloud</li>}
          <li>From {story.source}</li>
        </ul>
        <p className="story-card-blurb" lang="en">
          {story.blurb}
        </p>
        <span className="story-card-go" aria-hidden="true">
          Start reading <span>›</span>
        </span>
      </div>
    </a>
  )
}

// 152 seconds -> "About 2½ minutes". Rounded to the nearest half minute: it's a
// rough guide, and the audio is read at one speed.
function readingTime(seconds: number): string {
  const halves = Math.round(seconds / 30)
  if (halves <= 1) return "Under a minute"
  const whole = Math.floor(halves / 2)
  const minutes = halves % 2 === 0 ? String(whole) : `${whole}½`
  return `About ${minutes} minute${halves === 2 ? "" : "s"}`
}
