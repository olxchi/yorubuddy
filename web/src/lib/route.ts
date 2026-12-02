import { useEffect, useState } from "react"

// Which page of the site we're on, read from the web address:
//   …/#/                 the library (the front page)
//   …/#/frog-and-mouse   that story
// Everything after the # stays in the browser: GitHub Pages only ever serves the
// one page, and this decides what to show. Bookmarks, shared links, refreshing,
// and the back and forward buttons all work, because the address is the truth.

export type Route = { name: "library" } | { name: "story"; storyId: string }

export function libraryHref(): string {
  return "#/"
}

export function storyHref(storyId: string): string {
  return `#/${storyId}`
}

// "#/frog-and-mouse" -> the story; "", "#", "#/" -> the library.
export function parseRoute(hash: string): Route {
  const path = hash.replace(/^#\/?/, "").replace(/\/+$/, "")
  if (path === "") return { name: "library" }
  return { name: "story", storyId: decodeURIComponent(path) }
}

// The current route. Changes when the address changes (a link, back, forward).
export function useRoute(): Route {
  const [hash, setHash] = useState(() => window.location.hash)

  useEffect(() => {
    function onHashChange() {
      setHash(window.location.hash)
    }
    window.addEventListener("hashchange", onHashChange)
    return () => window.removeEventListener("hashchange", onHashChange)
  }, [])

  return parseRoute(hash)
}
