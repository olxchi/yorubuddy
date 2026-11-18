"""Stage 2: give every word a meaning, and every page a translation.

For each page:
  1. build_prompt   writes the question (no internet)
  2. ask_fuelix     sends it to the AI (fuelix.py)
  3. check_answer   applies our rules: only IDs we sent count as Dictionary
"""

import hashlib
import unicodedata

from fuelix import ask_fuelix
from paths import load_json, save_json

# The shape Gemini's answer must have (a JSON schema). Gemini's structured
# output mode guarantees the reply has exactly these fields.
ANSWER_SHAPE = {
    "type": "object",
    "properties": {
        "translation": {"type": "string"},
        "words": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "position": {"type": "integer"},
                    "dictionaryId": {"type": ["string", "null"]},
                    "meaning": {"type": ["string", "null"]},
                    "parts": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "text": {"type": "string"},
                                "meaning": {"type": "string"},
                            },
                            "required": ["text", "meaning"],
                        },
                    },
                },
                "required": ["position", "dictionaryId", "meaning", "parts"],
            },
        },
        "phrases": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "from": {"type": "integer"},
                    "to": {"type": "integer"},
                    "meaning": {"type": "string"},
                },
                "required": ["from", "to", "meaning"],
            },
        },
    },
    "required": ["translation", "words", "phrases"],
}

INSTRUCTIONS = """\
You are helping beginners of any age learn to read Yoruba.

Below is a complete Yoruba story, for context. After it is one page of that story, with each word numbered. Some words have dictionary entries listed under them.

1. Translate the page from Yoruba into English. Use natural, simple English.
2. For each numbered word, give its meaning in this sentence. If dictionary entries are listed and one fits, give that entry's ID as dictionaryId and leave meaning empty. If none fit, or none are listed, write a short, simple meaning yourself and leave dictionaryId empty. Dictionary entries can be narrower than the story's meaning: if the story makes a different meaning clear, write your own meaning instead of picking the entry.
3. Some words are contractions: two or more words joined into one (for example, lọ́jà = ní + ọjà, "at the market"). For these, list each part in its full spelling with tone marks, with its meaning. For other words, leave parts as an empty list.
4. Some groups of words mean something different together than word by word (for example, ojú ọ̀nà, literally "eye of the path", means "road"). List each such phrase by the numbers of its first and last word, with its meaning. If there are none, leave phrases as an empty list.

Answer every numbered word exactly once, using the numbers given."""


class DefineError(Exception):
    """Gemini's answer for a page can't be used as it is."""


# ---- 1. Write the question ----


def build_prompt(story, page, candidates):
    """The full prompt for one page.

    `candidates` maps each word's position to its dictionary candidates.
    """
    whole_story = "\n\n".join(p["text"] for p in story["pages"])
    lines = [
        INSTRUCTIONS,
        "",
        "=== The whole story ===",
        whole_story,
        "",
        f"=== Page {page['pageNumber']} ===",
        page["text"],
        "",
        "=== Words on this page ===",
    ]
    for word in page["words"]:
        lines.append(f"[{word['position']}] {word['text']}")
        found = candidates.get(word["position"], [])
        if not found:
            lines.append("    (no dictionary entries)")
        for c in found:
            note = "" if c["match"] == "exact" else f" [spelled {c['word']}: tones differ]"
            lines.append(f"    - {c['id']}: ({c['partOfSpeech']}) {c['meaning']}{note}")
    return "\n".join(lines)


# ---- 3. Check the answer ----


def check_answer(page, candidates, answer):
    """Turn Gemini's answer into the page we save. Returns (page, warnings).

    Raises DefineError if the answer can't be used, e.g. a word is missing.
    """
    warnings = []
    label = f"page {page['pageNumber']}"

    translation = (answer.get("translation") or "").strip()
    if not translation:
        raise DefineError(f"{label}: no translation")

    by_position = {}
    for item in answer.get("words", []):
        position = item.get("position")
        if position in by_position:
            raise DefineError(f"{label}: word {position} answered twice")
        by_position[position] = item

    positions = [w["position"] for w in page["words"]]
    missing = [p for p in positions if p not in by_position]
    extra = [p for p in by_position if p not in positions]
    if missing:
        raise DefineError(f"{label}: no answer for word(s) {missing}")
    if extra:
        raise DefineError(f"{label}: answers for words that don't exist: {extra}")

    words = []
    for word in page["words"]:
        item = by_position[word["position"]]
        words.append(_check_word(word, item, candidates.get(word["position"], []), label, warnings))

    phrases = _check_phrases(answer.get("phrases", []), set(positions), label, warnings)

    checked = {
        "pageNumber": page["pageNumber"],
        "text": page["text"],
        "english": {"text": translation, "source": "ai"},
        "words": words,
        "phrases": phrases,
    }
    return checked, warnings


def _check_word(word, item, word_candidates, label, warnings):
    where = f"{label}, word {word['position']} ({word['text']})"
    chosen_id = (item.get("dictionaryId") or "").strip()
    own_meaning = (item.get("meaning") or "").strip()
    sent = {c["id"]: c for c in word_candidates}

    if chosen_id and chosen_id not in sent:
        # Sometimes the model copies only the end of a long ID. Accept that
        # only if it's the end of exactly one ID we sent for this word.
        endings = [i for i in sent if i.endswith(chosen_id)]
        if len(endings) == 1:
            warnings.append(f"{where}: Gemini shortened the ID to {chosen_id!r}. Used {endings[0]!r}.")
            chosen_id = endings[0]

    if chosen_id and chosen_id in sent:
        definition, source, dictionary_id = sent[chosen_id]["meaning"], "dictionary", chosen_id
    elif own_meaning:
        if chosen_id:
            warnings.append(f"{where}: Gemini picked {chosen_id!r}, which we didn't send. Using its own meaning (AI).")
        definition, source, dictionary_id = own_meaning, "ai", None
    else:
        raise DefineError(f"{where}: no usable meaning (dictionaryId {chosen_id!r}, no meaning)")

    checked = {
        **word,  # position, text, before, after
        "definition": definition,
        "definitionSource": source,
        "dictionaryId": dictionary_id,
    }
    parts = _check_parts(item.get("parts", []), where, warnings)
    if parts:
        checked["parts"] = parts
    return checked


def _check_parts(parts, where, warnings):
    """Parts of a joined word. Labeled AI: their dictionary match is a later pass."""
    cleaned = [
        {
            "text": unicodedata.normalize("NFC", p["text"].strip()),
            "definition": p["meaning"].strip(),
            "definitionSource": "ai",
        }
        for p in parts
        if p.get("text", "").strip() and p.get("meaning", "").strip()
    ]
    if len(cleaned) == 1:
        warnings.append(f"{where}: only one part given, so it isn't a joined word. Dropped the part.")
        return []
    return cleaned


def _check_phrases(phrases, positions, label, warnings):
    kept = []
    for p in phrases:
        start, end, meaning = p.get("from"), p.get("to"), (p.get("meaning") or "").strip()
        if start not in positions or end not in positions or start >= end or not meaning:
            warnings.append(f"{label}: dropped phrase {start}-{end} ({meaning!r}): not a range of words on this page")
            continue
        kept.append({"from": start, "to": end, "meaning": meaning, "source": "ai"})
    return kept


# ---- All three steps for one page ----


def fingerprint(prompt):
    """A short code that changes whenever any character of the prompt changes."""
    return hashlib.sha256(prompt.encode("utf-8")).hexdigest()[:16]


def progress_bar(done, total, width=18):
    """Text bar like [██████░░░░░░░░░░░░] 6/18 pages"""
    filled = round(width * done / total) if total else width
    return f"[{'█' * filled}{'░' * (width - filled)}] {done}/{total} pages"


def define_page(story, page, dictionary, ask=ask_fuelix, saved=None):
    """Define one page. Returns a record: the checked page, warnings, model,
    the prompt's fingerprint, and whether Gemini was asked.

    If `saved` is an earlier record made from the exact same prompt, it is
    reused and Gemini isn't asked again.
    """
    candidates = {w["position"]: dictionary.find_candidates(w["text"]) for w in page["words"]}
    prompt = build_prompt(story, page, candidates)
    prompt_hash = fingerprint(prompt)
    if saved is not None and saved["promptHash"] == prompt_hash:
        return {**saved, "asked": False}

    answer, model = ask(prompt, ANSWER_SHAPE)
    checked, warnings = check_answer(page, candidates, answer)
    return {"promptHash": prompt_hash, "model": model, "warnings": warnings,
            "page": checked, "asked": True}


# ---- The whole story, saving after every page ----


def define_story(story, dictionary, progress_path, ask=ask_fuelix, log=print):
    """Define every page, saving progress after each one so nothing is lost.

    If a page fails, the error is raised after the earlier pages are saved;
    the next run starts again from the failed page.
    """
    progress = load_json(progress_path) if progress_path.exists() else {"pages": {}}

    pages = []
    total = len(story["pages"])
    for done, page in enumerate(story["pages"]):
        key = str(page["pageNumber"])
        log(f"           {progress_bar(done, total)}  page {key} next")
        record = define_page(story, page, dictionary, ask=ask, saved=progress["pages"].get(key))
        asked = record.pop("asked")
        if asked:
            progress["pages"][key] = record
            save_json(progress, progress_path)

        note = f"asked {record['model']}" if asked else "already answered"
        if record["warnings"]:
            note += f" ({len(record['warnings'])} warning{'s' if len(record['warnings']) > 1 else ''})"
        log(f"           page {key} {note}")
        for warning in record["warnings"] if asked else []:
            log(f"             ! {warning}")

        pages.append({**record["page"], "definedBy": record["model"]})

    log(f"           {progress_bar(total, total)}")
    return {"title": story["title"], "source": story["source"], "pages": pages}


def summarize(defined):
    """Counts for the end-of-stage report."""
    words = [w for p in defined["pages"] for w in p["words"]]
    return {
        "dictionary": sum(1 for w in words if w["definitionSource"] == "dictionary"),
        "ai": sum(1 for w in words if w["definitionSource"] == "ai"),
        "joined": sum(1 for w in words if "parts" in w),
        "phrases": sum(len(p["phrases"]) for p in defined["pages"]),
    }
