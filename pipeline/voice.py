"""Stage 3: read every page aloud with Meta's Yoruba voice (facebook/mms-tts-yor).

The model runs on this laptop: no key, no internet after the first download.
For each page we save one .wav file, plus a small list (voice.json) saying
which file belongs to which page, how long it is, and when each word starts
and ends (so the website can highlight words as they're read).
"""

import os
import unicodedata

import numpy as np

MODEL = "facebook/mms-tts-yor"

# The model sounds slightly different every run unless the randomness is
# fixed. A fixed seed means the same text always gives the same audio, so the
# word timings worked out from it (the next stage) stay right.
SEED = 0

# The model puts this between every two letters (see word_times).
BLANK = "|"


def page_file(page_number):
    """page_file(3) -> "page-03.wav" """
    return f"page-{page_number:02d}.wav"


def save_wav(wave, rate, path):
    """Save a sound wave (numbers between -1 and 1) as a .wav file."""
    from scipy.io import wavfile

    path.parent.mkdir(parents=True, exist_ok=True)
    # 16-bit whole numbers: the .wav kind every player can open.
    wavfile.write(path, rate, (np.clip(wave, -1, 1) * 32767).astype(np.int16))


def word_times(tokens, steps, seconds_per_step):
    """When each word starts and ends, from what the model decided while speaking.

    The model reads letter by letter ("tokens"), with a blank '|' between
    letters, and decides how many steps of sound each one gets ("steps").
    Walking along and adding up the steps tells us where every letter sits.
    A space ends a word; blanks only pass time (the little gaps between letters
    and between words aren't part of any word).

    word_times(["|","o","|"," ","|","n","|"], [1,2,1,3,1,2,1], 0.5)
      -> [{"start": 0.5, "end": 1.5}, {"start": 4.0, "end": 5.0}]
    """
    words, current, t = [], None, 0
    for token, n in zip(tokens, steps, strict=True):
        if token == " ":
            current = None
        elif token != BLANK:
            if current is None:
                current = {"start": t}
                words.append(current)
            current["end"] = t + n
        t += n
    return [{"start": round(w["start"] * seconds_per_step, 3), "end": round(w["end"] * seconds_per_step, 3)}
            for w in words]


def voice_story(story, audio_folder, speak, rate, log=print):
    """Read every page aloud and save it. Returns the list for voice.json.

    `speak(text)` gives back the sound wave and each word's start and end.
    The real one is Voice.speak_timed; tests pass a fake, so they don't need
    the model.
    """
    pages = []
    for page in story["pages"]:
        wave, times = speak(page["text"])
        # Every word on the page needs a time, or the highlighting would drift
        # onto the wrong words. A mismatch means the model skipped a word
        # (e.g. one made only of letters it doesn't know).
        if len(times) != len(page["words"]):
            raise ValueError(f"page {page['pageNumber']}: the voice said {len(times)} words, "
                             f"but the page has {len(page['words'])}")
        name = page_file(page["pageNumber"])
        save_wav(wave, rate, audio_folder / name)
        seconds = round(len(wave) / rate, 2)
        log(f"           page {page['pageNumber']}: {seconds}s")
        pages.append({
            "pageNumber": page["pageNumber"],
            "file": f"audio/{name}",
            "seconds": seconds,
            "words": [{"position": w["position"], **t} for w, t in zip(page["words"], times)],
        })
    return {"model": MODEL, "seed": SEED, "sampleRate": rate, "pages": pages}


# ---- The real model (not used in tests) ----


class Voice:
    """The loaded model. Loading takes a few seconds, so do it once."""

    def __init__(self):
        os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")  # harmless Windows notice
        import torch
        from transformers import AutoTokenizer, VitsModel
        from transformers.utils import logging

        logging.set_verbosity_error()
        self._torch = torch
        self.tokenizer = AutoTokenizer.from_pretrained(MODEL)
        self.model = VitsModel.from_pretrained(MODEL)
        self.rate = self.model.config.sampling_rate
        # Each step of the model's timing becomes this many sound samples
        # (256 here, so one step = 16 ms).
        self.samples_per_step = int(np.prod(self.model.config.upsample_rates))

    def speak(self, text):
        """Text in, sound wave out (one number per moment of sound)."""
        return self._speak(text)[0]

    def speak_timed(self, text):
        """Text in, (sound wave, each word's start and end) out."""
        wave, tokens, steps = self._speak(text)
        if sum(steps) * self.samples_per_step != len(wave):
            raise ValueError(f"word timings don't add up to the audio length for: {text[:40]}...")
        return wave, word_times(tokens, steps, self.samples_per_step / self.rate)

    def _speak(self, text):
        torch = self._torch
        inputs = self.tokenizer(unicodedata.normalize("NFC", text), return_tensors="pt")

        # Listen in on the duration predictor (the part that decides how long
        # each letter lasts) and keep a copy of its answer.
        heard = {}
        hook = self.model.duration_predictor.register_forward_hook(
            lambda module, args, output: heard.update(log_duration=output))
        try:
            torch.manual_seed(SEED)
            with torch.no_grad():
                wave = self.model(**inputs).waveform[0].numpy()
        finally:
            hook.remove()

        # The same sum the model does inside: steps = round up(e ^ log_duration).
        steps = torch.ceil(torch.exp(heard["log_duration"]))[0, 0].long().tolist()
        tokens = self.tokenizer.convert_ids_to_tokens(inputs["input_ids"][0])
        return wave, tokens, steps
