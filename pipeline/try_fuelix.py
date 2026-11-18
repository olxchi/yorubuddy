"""Trial run: send a few pages to the real AI (through Fuel iX) and print the results to read.

Press Run in VS Code. Answers are saved to the same progress file as run.py,
so pages you've already tried aren't asked again (unless the prompt changed).
"""

import sys
import unicodedata

import run
from define import define_page, progress_bar
from paths import available_stories, load_json, save_json, stage_path

# Change these to try a different story or other pages.
STORY_ID = available_stories()[0]
PAGES = [1, 2]


def width(text):
    """How wide text looks on screen: tone marks take no space of their own."""
    return sum(1 for ch in text if not unicodedata.combining(ch))


def pad(text, size):
    return text + " " * max(size - width(text), 1)


SOURCE_LABEL = {"dictionary": "Dictionary", "ai": "AI"}


def show(record, asked):
    page = record["page"]
    how = f"asked {record['model']}" if asked else f"saved answer from {record['model']}, not asked again"
    print(f"\nPAGE {page['pageNumber']}   ({how})")
    print(f"Yoruba:  {page['text']}")
    print(f"English: {page['english']['text']}\n")

    for word in page["words"]:
        print(f"  {pad(word['text'], 12)}{pad(word['definition'], 46)}{SOURCE_LABEL[word['definitionSource']]}")
        if "parts" in word:
            parts = " + ".join(f"{p['text']} ({p['definition']})" for p in word["parts"])
            print(f"  {pad('', 12)}= {parts}")

    words = {w["position"]: w["text"] for w in page["words"]}
    print("\nPhrases:")
    for p in page["phrases"] or []:
        text = " ".join(words[i] for i in range(p["from"], p["to"] + 1))
        print(f"  {text} = \"{p['meaning']}\"")
    if not page["phrases"]:
        print("  none")

    print("Warnings:")
    for warning in record["warnings"]:
        print(f"  ! {warning}")
    if not record["warnings"]:
        print("  none")


def main():
    sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)  # show messages live
    split_path = stage_path(STORY_ID, "split")
    story = load_json(split_path) if split_path.exists() else run.build_split(STORY_ID)
    progress_path = stage_path(STORY_ID, "define-progress")
    progress = load_json(progress_path) if progress_path.exists() else {"pages": {}}

    print(f"Trying {STORY_ID}, pages {PAGES}")
    chosen = [p for p in story["pages"] if p["pageNumber"] in PAGES]
    for done, page in enumerate(chosen):
        key = str(page["pageNumber"])
        print(f"\n{progress_bar(done, len(chosen))}  page {key} next")
        record = define_page(story, page, run.words_dictionary(), saved=progress["pages"].get(key))
        asked = record.pop("asked")
        if asked:
            progress["pages"][key] = record
            save_json(progress, progress_path)
        show(record, asked)


if __name__ == "__main__":
    main()
