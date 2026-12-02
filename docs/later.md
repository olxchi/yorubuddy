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

## Phones

For now Ìtàn is made for a computer screen (decided 2026-12-02); the site doesn't mention it. The page 7 test on a phone-sized screen (390 × 844) showed:

- **The pictures are small.** The picture keeps its wide shape, so on a phone it's only about 160px tall, and the shrew is about 30px wide: hard to tap with a finger. Ideas:
  - Each scene names its "important area"; on phones the picture zooms into it.
  - Make tap areas bigger than the drawings themselves.
- **The text panel takes up most of the screen.** The large text and wide margins were there before the pictures. A phone layout for the panel (smaller text, narrower margins) would give the picture more room.

This is the plan's FR8 ("work on both a phone and a computer"): still wanted, just not yet.

## Definitions

- **Wiktionary link in the word popup**, next to the Dictionary badge. It also gives Wiktionary the credit its licence (CC BY-SA) asks for.
- **Short dictionary IDs in the prompt** (e.g. `25a`, `25b` instead of the long Wiktionary IDs), so the model can't miscopy them. Means re-asking every page.
- **Dictionary badges for the parts of joined words** (a second pass: look up ní, ìgbà, ... in the dictionary).
- **A fluent Yoruba reader to check the answers**, e.g. whether Lọ́gán = ní + ọ̀gán is right.

## Story

- **The English line under the title.** The library shows the Yoruba title, *Àwọn Ọ̀rẹ́ Títí Ayé* (added 2026-12-02), with the source's English title, "The Frog and the Mouse", under it. It could say "Friends for Life" instead, to match the Yoruba.

## Library

- **Remember where you stopped** ("You stopped on page 7 · Continue"), sketched on the canvas's Library page. Not wanted for now (2026-12-02). It would be saved in the reader's own browser: no accounts, nothing to pay for.

## Pipeline

- **Editing a story's info.json reruns every stage**, because the split stage reads its title too; with the voice model that takes a few minutes. (The results come out the same: nothing is re-asked, and the voice is fixed-seed.) The split stage could stop reading info.json, so a new title or blurb only reruns publish.
