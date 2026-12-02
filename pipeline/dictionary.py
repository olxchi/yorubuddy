"""Adapter for the Kaikki Yoruba dictionary.

Kaikki stores each headword without tone marks ("fo") and puts the toned
spelling ("fò") in a `forms` list. This module hides that: the rest of the
pipeline asks `find_candidates("fò")` and gets back simple dicts in our own
shape, without ever seeing Kaikki's format.
"""

import json
import unicodedata
import urllib.request

from paths import PIPELINE_DIR

KAIKKI_URL = "https://kaikki.org/dictionary/Yoruba/kaikki.org-dictionary-Yoruba.jsonl"
DEFAULT_PATH = PIPELINE_DIR / "data" / "kaikki-yoruba.jsonl"

# Entries like "rí: The name of the Latin script letter R/r." are about the
# alphabet, so they are left out.
LETTER_NAME = "The name of the Latin script letter"

# Wiktionary points to a table on its own page that our popup doesn't have.
SEE_TABLE = " (see table below)"

# Tone marks, as separate combining characters: low (grave), high (acute),
# and mid (macron, which some sources write). The dot below in ẹ, ọ, ṣ is a
# different letter, not a tone, so it is kept.
TONE_MARKS = {"\u0300", "\u0301", "\u0304"}


def normalize(word):
    """The form we compare words in: NFC and lowercase."""
    return unicodedata.normalize("NFC", word).lower()


def strip_tones(word):
    """Remove tone marks but keep dotted letters: "ọ̀pọ̀lọ́" -> "ọpọlọ"."""
    decomposed = unicodedata.normalize("NFD", word.lower())
    without_tones = "".join(ch for ch in decomposed if ch not in TONE_MARKS)
    return unicodedata.normalize("NFC", without_tones)


def toned_spellings(entry):
    """The spelling(s) of a Kaikki entry with tone marks.

    Kaikki lists the toned spelling as a form tagged "canonical". An entry
    with no canonical form is all mid tone, which Yoruba writes with no
    marks, so the headword itself is already the full spelling.
    """
    canonical = [
        f["form"] for f in entry.get("forms", []) if f.get("tags") == ["canonical"]
    ]
    return canonical or [entry["word"]]


def to_candidates(entry, spelling):
    """Turn one Kaikki entry into one candidate per meaning (sense)."""
    candidates = []
    for sense in entry.get("senses", []):
        glosses = sense.get("glosses")
        if not glosses:
            continue  # a few senses have no English meaning at all
        if glosses[-1].startswith(LETTER_NAME):
            continue  # describes a letter of the alphabet, never a word's meaning
        candidates.append({
            "id": sense["id"],  # stable Wiktionary ID, so Gemini can name its pick
            "word": unicodedata.normalize("NFC", spelling),
            "partOfSpeech": entry.get("pos"),
            "meaning": glosses[-1].replace(SEE_TABLE, ""),  # the most specific gloss
        })
    return candidates


class Dictionary:
    """Word lookup, built once from the Kaikki entries.

    It keeps two indexes:
    - exact: the toned spelling -> candidates
    - loose: the spelling without tones -> candidates (a fallback)
    """

    def __init__(self, entries):
        self._exact = {}
        self._loose = {}
        for entry in entries:
            for spelling in toned_spellings(entry):
                candidates = to_candidates(entry, spelling)
                self._exact.setdefault(normalize(spelling), []).extend(candidates)
                self._loose.setdefault(strip_tones(spelling), []).extend(candidates)

    @classmethod
    def from_file(cls, path=DEFAULT_PATH):
        with open(path, encoding="utf-8") as f:
            entries = [json.loads(line) for line in f if line.strip()]
        return cls(entries)

    def find_candidates(self, word):
        """Possible meanings for a word, best matches first.

        Exact toned matches win. Only if there are none do we fall back to
        words that match when tones are ignored. Those may be a different
        word, so they're labeled for Gemini to judge.
        """
        exact = self._exact.get(normalize(word), [])
        if exact:
            return [{**c, "match": "exact"} for c in exact]

        loose = self._loose.get(strip_tones(word), [])
        return [{**c, "match": "tone-insensitive"} for c in loose]


def load(path=DEFAULT_PATH):
    """The dictionary, downloading it first if this laptop doesn't have it yet."""
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        print(f"Downloading the Kaikki Yoruba dictionary to {path.relative_to(PIPELINE_DIR)} ...")
        urllib.request.urlretrieve(KAIKKI_URL, path)
    return Dictionary.from_file(path)


def coverage(dictionary, words):
    """How many of a story's words the dictionary knows (piece 2: measure).

    `words` is every word in the story, repeats included.
    """
    def match_type(word):
        candidates = dictionary.find_candidates(word)
        return candidates[0]["match"] if candidates else "missing"

    unique = sorted({normalize(w) for w in words})
    kinds = {w: match_type(w) for w in unique}
    return {
        "words": len(words),
        "wordsWithExactMatch": sum(1 for w in words if kinds[normalize(w)] == "exact"),
        "unique": len(unique),
        "exact": sum(1 for k in kinds.values() if k == "exact"),
        "toneInsensitive": sum(1 for k in kinds.values() if k == "tone-insensitive"),
        "missing": [w for w, k in kinds.items() if k == "missing"],
    }
