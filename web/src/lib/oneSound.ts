// Only one sound at a time: when any <audio> on the page starts playing,
// every other one pauses. So pressing 🔊 on a word while the page is being
// read pauses the page (press ▶ to carry on from the same spot).
//
// "play" events don't bubble up like clicks do, so we listen in the
// "capture" phase (the `true`), where the document hears every one of them.
// Neither PlayButton nor WordPopup needs to know about the other.
export function oneSoundAtATime(): () => void {
  function onPlay(event: Event) {
    for (const audio of document.querySelectorAll("audio")) {
      if (audio !== event.target) audio.pause()
    }
  }
  document.addEventListener("play", onPlay, true)
  // Returned so React can remove the listener again (see App).
  return () => document.removeEventListener("play", onPlay, true)
}
