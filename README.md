# Ìtàn

**Ìtàn** (Yoruba for "story") is a website for learning Yoruba by reading short illustrated stories. Each page is read aloud and each word lights up as it's spoken. Tap a word to hear it on its own and see what it means. Tap something in the picture to see its Yoruba word.

The stories are real published Yoruba stories, not written by AI. The first one is *Àwọn Ọ̀rẹ́ Títí Ayé* ("The Frog and the Mouse"), 18 pages.

## What it does

- **Library:** a front page with a card for each story. Each story has its own web address, such as `#/frog-and-mouse`.
- **Read aloud:** a play button reads the page, highlighting each word as it's said.
- **Tap a word:** a popup shows its English meaning and plays that word from the page's audio. Each meaning is labelled with where it came from: the dictionary, or AI when the dictionary had nothing that fit. Words that belong together, like *nígbà kan rí* ("once upon a time"), show the meaning of the whole phrase.
- **Translate page:** shows the whole page in English, hidden again on every page turn, so you try the Yoruba first.
- **Pictures:** every page has a picture of what's happening. Tapping a word lights up its object in the picture, and tapping an object opens its word. Some words make things move as they're read: the frog dives on *fò* and drags the shrew in after him on the rope.

The site is made for a computer screen for now; phones are on the list in [docs/later.md](docs/later.md).

## How it works

All the slow work happens once, on a laptop, in a Python **pipeline**. The **website** only reads the files the pipeline makes. It never calls an AI, has no server and no database, and runs on GitHub Pages for free.

```mermaid
flowchart LR
  subgraph Pipeline["Pipeline (Python, run on a laptop)"]
    A["story.txt + info.json"] --> S[split<br>pages, sentences, words]
    S --> D[define<br>dictionary + LLM]
    S --> V[voice<br>audio + word timings]
    S --> P[draw<br>scenes.py → pictures]
    D --> U[publish]
    V --> U
    P --> U
  end
  U --> F["web/public/stories/<br>story.json · audio/*.mp3 · pictures/*.svg<br>index.json (the library)"]
  F --> W[React website<br>on GitHub Pages]
```

| Stage | What it does |
| --- | --- |
| **split** | Splits the story into pages, sentences and words, keeping tone marks and punctuation. |
| **define** | Looks each word up in the [Kaikki](https://kaikki.org/dictionary/Yoruba/) Yoruba dictionary (from Wiktionary). An LLM then picks the meaning that fits the sentence, finds the parts of joined words (*sínú* = *sí* + *inú*) and phrases, and translates each page. Its answers are checked in code, and only pages whose question changed are asked again. |
| **voice** | Reads each page aloud with Meta's Yoruba voice model ([facebook/mms-tts-yor](https://huggingface.co/facebook/mms-tts-yor)). The model's own timing gives the start and end of every word, which drives the highlighting and the tap-to-hear clips. |
| **draw** | Draws each page's picture from the story's `scenes.py`, built from shared drawing pieces: which things go where, which words light them up, and how they move (including a rope that stays tied when either end moves). |
| **publish** | Joins everything into the website's `story.json`, compresses the audio to MP3 (4.9 MB of WAV → 0.6 MB), copies the pictures, and remakes the library's `index.json`. |

Each stage is skipped when nothing it reads has changed, so running it again only redoes what's needed.

## Run it

### The website

```bash
cd web
npm install
npm run dev        # http://localhost:5173
npm run lint
npm run build      # the finished site, in web/dist/
```

The stories are already published in `web/public/stories/`, so the website runs without the pipeline.

### The pipeline

Needs Python 3.12 or newer. The libraries it uses, and what each is for, are listed in `pipeline/pyproject.toml`.

```bash
cd pipeline
python -m venv .venv
.venv/Scripts/activate            # Windows; on macOS/Linux: source .venv/bin/activate
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install transformers scipy soundfile openai python-dotenv google-genai pytest

python run.py                     # runs every story in input/
python -m pytest                  # the tests
```

The **define** stage calls an LLM through an OpenAI-compatible API (`pipeline/fuelix.py`). Put its key in `pipeline/.env` as `FUELIX_API_KEY=...`. That file is ignored by git, and the key is only ever used on the laptop. The dictionary (about 11 MB) and the voice model download themselves the first time they're needed.

## Add a story

1. Make a folder `pipeline/input/<story-id>/` with:
   - `story.txt`: the Yoruba text, with a blank line between pages.
   - `info.json`: `{"title": ..., "yorubaTitle": ..., "source": ..., "blurb": ...}`. The title is in English and the blurb is a sentence or two about the story, both for its card in the library.
   - `scenes.py` (optional): the pictures, one scene per page. See `pipeline/input/frog-and-mouse/scenes.py`. A story without one shows text only.
2. Run `python run.py`.

It appears in the library with no code changes.

## Project layout

```
pipeline/            the prep pipeline (Python)
  run.py             runs the stages for every story
  split.py  define.py  voice.py  draw.py  publish.py
  pictures/          shared drawing code: sprites, scenes, moves
  input/<story>/     each story's text, info and scenes
  output/<story>/    what each stage made (audio and pictures not in git)
  tests/
web/                 the website (React + TypeScript + Vite)
  src/components/    Library, Reader, StoryPage, PagePicture, WordPopup, ...
  src/lib/           route (web addresses), moves (picture animation), phrases, one sound at a time
  public/stories/    the published stories: story.json, audio, pictures, index.json
docs/
  PLAN.md            requirements and the build plan
  later.md           ideas and fixes for later
  story-pages.md     how the story was split into pages
```

## Credits

- **Story:** from [WorldStories](https://worldstories.org.uk/).
- **Dictionary:** Yoruba entries from [Wiktionary](https://www.wiktionary.org/), via [Kaikki](https://kaikki.org/dictionary/Yoruba/), under [CC BY-SA](https://creativecommons.org/licenses/by-sa/4.0/).
- **Voice:** Meta's Massively Multilingual Speech model [facebook/mms-tts-yor](https://huggingface.co/facebook/mms-tts-yor), released for non-commercial use ([CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)).
- **Fonts:** [Noto Serif](https://fonts.google.com/noto/specimen/Noto+Serif), which shows Yoruba's tone marks and underdots clearly.
