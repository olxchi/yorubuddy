import { useEffect, useRef, useState } from "react"

type Props = {
  audioUrl: string
  // Tells the page how far into the audio we are (in seconds),
  // or null when it's not playing, so it can highlight the word being said.
  onTime: (seconds: number | null) => void
}

// Plays the whole page aloud. Press again to pause, again to carry on.
// Each page gets a fresh StoryPage (the key in App), so turning the page
// removes this button and its audio, which stops the sound.
export function PlayButton({ audioUrl, onTime }: Props) {
  // useRef: a handle on the <audio> element, so the button can tell it to
  // play or pause. Changing it doesn't redraw anything.
  const audio = useRef<HTMLAudioElement>(null)
  const [playing, setPlaying] = useState(false)

  // While playing, read the audio's clock on every screen refresh (about 60
  // times a second) and pass it up. The audio element's own "timeupdate"
  // event only fires about 4 times a second: too slow for short words.
  useEffect(() => {
    if (!playing) {
      onTime(null)
      return
    }
    let frame = 0
    function tick() {
      if (audio.current !== null) onTime(audio.current.currentTime)
      frame = requestAnimationFrame(tick)
    }
    tick()
    // Runs when playing stops or the page is turned: stop reading the clock.
    return () => cancelAnimationFrame(frame)
  }, [playing, onTime])

  function toggle() {
    const player = audio.current
    if (player === null) return
    if (player.paused) {
      void player.play()
    } else {
      player.pause()
    }
  }

  return (
    <>
      {/* No controls attribute: the element is invisible; our button drives it.
          playing follows the element's own events, so it's never out of step. */}
      <audio
        ref={audio}
        src={audioUrl}
        preload="auto"
        onPlay={() => setPlaying(true)}
        onPause={() => setPlaying(false)}
        onEnded={() => setPlaying(false)}
      />
      <button
        type="button"
        className="pill-button"
        aria-pressed={playing}
        onClick={toggle}
      >
        <span aria-hidden="true">{playing ? "❚❚" : "▶"}</span> {playing ? "Pause" : "Play page"}
      </button>
    </>
  )
}
