"""Where each story's files live, and how JSON is read and written.
Every stage uses these, so the layout is decided in one place:

    input/<story-id>/story.txt        the Yoruba text, one blank line between pages
    input/<story-id>/info.json        {"title": ..., "source": ...}
    output/<story-id>/<stage>.json    what each stage produces (split, defined, voice, ...)
    output/<story-id>/audio/          one .wav per page (not in git: run.py can remake it)
"""

import json
from pathlib import Path

PIPELINE_DIR = Path(__file__).parent
INPUT_DIR = PIPELINE_DIR / "input"
OUTPUT_DIR = PIPELINE_DIR / "output"


def story_text_path(story_id):
    return INPUT_DIR / story_id / "story.txt"


def info_path(story_id):
    return INPUT_DIR / story_id / "info.json"


def stage_path(story_id, stage):
    return OUTPUT_DIR / story_id / f"{stage}.json"


def audio_dir(story_id):
    return OUTPUT_DIR / story_id / "audio"


def available_stories():
    """Every folder in input/ that has a story.txt, e.g. ["frog-and-mouse"]."""
    return sorted(p.parent.name for p in INPUT_DIR.glob("*/story.txt"))


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(data, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        # ensure_ascii=False keeps Yoruba letters readable in the file,
        # instead of turning them into \u escape codes.
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
