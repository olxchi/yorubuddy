import { useEffect } from "react"
import { useRoute } from "./lib/route"
import { oneSoundAtATime } from "./lib/oneSound"
import { Library } from "./components/Library"
import { Reader } from "./components/Reader"

// The whole site: the web address says which page to show (lib/route.ts).
//   #/          the library, a card for each story
//   #/<story>   that story, in the reader
function App() {
  const route = useRoute()

  // Set up once: starting any sound pauses the others.
  useEffect(() => oneSoundAtATime(), [])

  // The page starts at the top when you switch between the library and a story.
  // (Braces on purpose: an effect may only hand back a clean-up function, nothing else.)
  const where = route.name === "story" ? route.storyId : ""
  useEffect(() => {
    window.scrollTo(0, 0)
  }, [where])

  if (route.name === "story") {
    // key: each story gets a fresh reader, starting at page 1.
    return <Reader key={route.storyId} storyId={route.storyId} />
  }
  return <Library />
}

export default App
