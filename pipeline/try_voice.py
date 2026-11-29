"""Trial: read pages aloud with Meta's Yoruba voice, to hear whether the tones are right.

Press Run in VS Code. The first run downloads the model (about 150 MB) into
Hugging Face's cache in your user folder. Audio files are saved to
output/<story>/audio-trial/. Nothing else changes.
"""

import sys
import time
import unicodedata

import numpy as np

from paths import OUTPUT_DIR, available_stories, load_json, stage_path
from voice import MODEL, Voice, page_file, save_wav

# Change these to try a different story or other pages.
STORY_ID = available_stories()[0]
PAGES = [1, 2]

# Three words spelled the same apart from their tones. If the model handles
# tones, they should sound different.
TONE_TEST = [("ọkọ̀", "vehicle"), ("ọkọ", "husband"), ("ọkọ́", "hoe")]
GAP_SECONDS = 0.7  # silence between the test words


def unknown_characters(text, tokenizer):
    """Characters in the text that the model's alphabet doesn't have."""
    alphabet = tokenizer.get_vocab()
    text = unicodedata.normalize("NFC", text.lower())  # the model reads lowercase
    return sorted({ch for ch in text if ch not in alphabet and not ch.isspace()})


def main():
    sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)  # show messages live
    story = load_json(stage_path(STORY_ID, "split"))
    # A separate folder, so trials never mix with run.py's audio.
    audio_dir = OUTPUT_DIR / STORY_ID / "audio-trial"

    print(f"Loading {MODEL} ...")
    voice = Voice()
    rate = voice.rate

    # 1. Alphabet check, over the whole story.
    whole_story = " ".join(p["text"] for p in story["pages"])
    missing = unknown_characters(whole_story, voice.tokenizer)
    letters = [ch for ch in missing if unicodedata.category(ch)[0] in "LM"]
    print("\n1. ALPHABET CHECK")
    print(f"   skipped (punctuation, fine): {' '.join(ch for ch in missing if ch not in letters) or 'none'}")
    print(f"   LETTERS OR TONE MARKS IT DOESN'T KNOW: {' '.join(letters) or 'none, every letter and tone is known'}")

    # 2. Read pages aloud.
    print("\n2. PAGES")
    for page in story["pages"]:
        if page["pageNumber"] not in PAGES:
            continue
        started = time.monotonic()
        wave = voice.speak(page["text"])
        path = audio_dir / page_file(page["pageNumber"])
        save_wav(wave, rate, path)
        print(f"   page {page['pageNumber']}: {len(wave) / rate:.1f}s of audio, made in "
              f"{time.monotonic() - started:.1f}s -> {path.relative_to(OUTPUT_DIR.parent)}")

    # 3. Tone test: each word on its own, with a short silence between.
    gap = np.zeros(int(GAP_SECONDS * rate), dtype=np.float32)
    pieces = []
    for word, _ in TONE_TEST:
        pieces += [voice.speak(word), gap]
    path = audio_dir / "tones.wav"
    save_wav(np.concatenate(pieces), rate, path)
    print("\n3. TONE TEST: " + ", then ".join(f"{w} ({m})" for w, m in TONE_TEST))
    print(f"   -> {path.relative_to(OUTPUT_DIR.parent)}")

    print("\nOpen the .wav files in VS Code or any media player and listen.")


if __name__ == "__main__":
    main()
