# Ideas for later

Things we decided not to do yet, so they don't get lost.

## Voice

- **Slower speech.** Page reading sounds fine at normal speed, but a slower option would help beginners. Two ways, possibly both:
  - In the pipeline: the voice model's `speaking_rate` setting (1.0 now; 0.8 is about 25% slower). Cleanest sound; means regenerating the audio.
  - In the browser: a speed button (e.g. 1× / 0.75×) using the audio player's playback speed. No regenerating; learners choose; can sound a bit stretched.
- **Tap a word to hear it, a bit slower than the page.** Tried 2026-11-18/19: the voice saying a word on its own sounds odd at any speed (at 0.7, 0.8 and 0.9 the tones went; asín sounded like "ayin"), so 🔊 plays the word's stretch of the page audio instead, at normal speed. Slowing it down is left for later, probably with the browser's playback speed (`playbackRate`).
- **Cleaner word clips (words blend into the next one).** Yoruba runs words together, so 🔊 on a short word like "kan" (before "rí") can include the start of the next word. Our 0.03s margin after the word and a stop that can be about 16ms late make it worse. Ideas:
  - First check how much is the browser: cut the word in Python with no margin and compare.
  - Play the clip with the Web Audio API instead of `<audio>`: load the page audio once, play exactly the word's slice, and fade out over the last 30–50ms (plus about 5ms fade-in). It stops exactly on time and works on iPhone, where `<audio>` volume can't be changed. One function in `lib/wordClip.ts`; `lib/oneSound.ts` would need to know about it.
  - Phrase playback: a 🔊 next to "Part of nígbà kan rí" in the popup that plays the whole phrase (first word's start to last word's end).
- **A woman's voice.** `facebook/mms-tts-yor` has one male voice. Tried `Shinzmann/soro-tts-yor` (2026-11-18): worse, and also male. Untested: `abiodun-longe/asa-tts-yor` (8 speakers, author says it sounds unnatural), or raising the pitch of the current voice.

- **Compress the audio before upload (step 7).** WAV is uncompressed: the story's page audio is 4.8 MB. MP3 or Opus is about 10× smaller.

## Definitions

- **Wiktionary link in the word popup**, next to the Dictionary badge. It also gives Wiktionary the credit its licence (CC BY-SA) asks for.
- **Short dictionary IDs in the prompt** (e.g. `25a`, `25b` instead of the long Wiktionary IDs), so the model can't miscopy them. Means re-asking every page.
- **Dictionary badges for the parts of joined words** (a second pass: look up ní, ìgbà, ... in the dictionary).
- **A fluent Yoruba reader to check the answers**, e.g. whether Lọ́gán = ní + ọ̀gán is right.

## Story

- **The real Yoruba title** in `pipeline/input/frog-and-mouse/info.json` (it has an English placeholder).
