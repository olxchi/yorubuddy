"""Prepare every story in input/. Press Run in VS Code, or: python run.py

For each story, the stages run in order. Each one reads files and writes one
JSON file in output/<story-id>/. A stage is skipped when its output is newer
than everything it reads (and any extra files it makes still exist), so
running this again only redoes what changed.
"""

import sys
from dataclasses import dataclass
from functools import cache
from typing import Callable

import dictionary
import draw
import publish
import voice
from define import DefineError, define_story, summarize
from fuelix import FuelixError
from paths import (
    PIPELINE_DIR,
    REPO_DIR,
    SITE_STORIES_DIR,
    audio_dir,
    available_stories,
    info_path,
    load_json,
    save_json,
    scenes_path,
    site_dir,
    stage_path,
    story_text_path,
)
from split import build_story


@dataclass
class Stage:
    name: str
    inputs: Callable  # story_id -> the files this stage reads
    output: Callable  # story_id -> the file this stage writes
    build: Callable   # story_id -> the data to write
    # story_id -> other files the stage makes (e.g. audio). If any is missing,
    # the stage runs again, even if its output file is newer than its inputs.
    also_makes: Callable = lambda story_id: []


def is_up_to_date(output, inputs, also_makes=()):
    """True if the output exists, is newer than every input, and nothing it made is missing."""
    if not output.exists() or not all(path.exists() for path in also_makes):
        return False
    written = output.stat().st_mtime
    return all(path.stat().st_mtime <= written for path in inputs)


def load_info(story_id):
    """The story's title and source, from input/<story-id>/info.json."""
    path = info_path(story_id)
    if not path.exists():
        raise ValueError(f"{story_id}: add an info.json next to story.txt with a title and source")
    info = load_json(path)
    for key in ("title", "source"):
        if not info.get(key):
            raise ValueError(f"{story_id}: info.json needs a \"{key}\"")
    return info


@cache
def words_dictionary():
    """Loaded the first time it's needed, then reused for every story."""
    return dictionary.load()


@cache
def story_voice():
    """The voice model: loaded the first time it's needed, then reused."""
    return voice.Voice()


# ---- Stages ----


def build_split(story_id):
    info = load_info(story_id)
    text = story_text_path(story_id).read_text(encoding="utf-8")
    return build_story(text, title=info["title"], source=info["source"])


def build_define(story_id):
    split = load_json(stage_path(story_id, "split"))
    words = [w["text"] for page in split["pages"] for w in page["words"]]
    c = dictionary.coverage(words_dictionary(), words)
    print(f"           dictionary has {c['wordsWithExactMatch']} of {c['words']} words")

    defined = define_story(split, words_dictionary(), stage_path(story_id, "define-progress"))

    s = summarize(defined)
    print(f"           words: {s['dictionary']} dictionary, {s['ai']} AI · "
          f"{s['joined']} joined words · {s['phrases']} phrases")
    return defined


def build_voice(story_id):
    split = load_json(stage_path(story_id, "split"))
    v = story_voice()
    return voice.voice_story(split, audio_dir(story_id), v.speak_timed, v.rate)


def voice_files(story_id):
    """The .wav files the voice stage made last time (none if it never ran)."""
    path = stage_path(story_id, "voice")
    if not path.exists():
        return []
    return [path.parent / p["file"] for p in load_json(path)["pages"]]


def build_draw(story_id):
    split = load_json(stage_path(story_id, "split"))
    path = scenes_path(story_id)
    scenes = draw.load_scenes(path) if path.exists() else {}
    return draw.draw_story(split, scenes, stage_path(story_id, "pictures").parent)


def draw_inputs(story_id):
    """The story's scenes.py (if it has one), and all the shared drawing code."""
    scenes = [scenes_path(story_id)] if scenes_path(story_id).exists() else []
    return [stage_path(story_id, "split"), PIPELINE_DIR / "draw.py",
            *sorted((PIPELINE_DIR / "pictures").glob("*.py")), *scenes]


def drawn_pictures(story_id):
    """The .svg files the draw stage made last time (none if it never ran)."""
    path = stage_path(story_id, "pictures")
    if not path.exists():
        return []
    return [path.parent / p["file"] for p in load_json(path)["pages"]]


def build_publish(story_id):
    defined = load_json(stage_path(story_id, "defined"))
    voice_path = stage_path(story_id, "voice")
    voice_list = load_json(voice_path) if voice_path.exists() else None
    pictures_path = stage_path(story_id, "pictures")
    pictures = load_json(pictures_path) if pictures_path.exists() else None
    return publish.publish_story(defined, voice_list, voice_path.parent, site_dir(story_id), pictures,
                                 load_info(story_id))


def published_files(story_id):
    """The .mp3 and .svg files the publish stage made last time (none if it never ran)."""
    path = site_dir(story_id) / "story.json"
    if not path.exists():
        return []
    pages = load_json(path)["pages"]
    audio = [path.parent / p["audioUrl"] for p in pages if p["audioUrl"]]
    pictures = [path.parent / p["picture"]["file"] for p in pages if p.get("picture")]
    return audio + pictures


STAGES = [
    Stage(
        name="split",
        inputs=lambda sid: [story_text_path(sid), info_path(sid), PIPELINE_DIR / "split.py"],
        output=lambda sid: stage_path(sid, "split"),
        build=build_split,
    ),
    Stage(
        name="define",
        # define.py is an input so that editing the prompt makes this stage rerun.
        # Only pages whose prompt actually changed are sent to Gemini again.
        inputs=lambda sid: [stage_path(sid, "split"), dictionary.DEFAULT_PATH,
                            PIPELINE_DIR / "define.py", PIPELINE_DIR / "dictionary.py"],
        output=lambda sid: stage_path(sid, "defined"),
        build=build_define,
    ),
    Stage(
        name="voice",
        inputs=lambda sid: [stage_path(sid, "split"), PIPELINE_DIR / "voice.py"],
        output=lambda sid: stage_path(sid, "voice"),
        build=build_voice,
        also_makes=voice_files,  # the audio isn't in git, so a fresh copy remakes it
    ),
    Stage(
        name="draw",
        inputs=draw_inputs,
        output=lambda sid: stage_path(sid, "pictures"),
        build=build_draw,
        also_makes=drawn_pictures,
    ),
    Stage(
        name="publish",
        inputs=lambda sid: [stage_path(sid, "defined"), stage_path(sid, "voice"),
                            stage_path(sid, "pictures"), info_path(sid), PIPELINE_DIR / "publish.py"],
        output=lambda sid: site_dir(sid) / "story.json",
        build=build_publish,
        also_makes=published_files,
    ),
    # Tap-to-hear needs no stage of its own: the website plays the word's
    # stretch of the page audio, using the word timings in story.json.
]


# ---- Running ----


def run_story(story_id, stages=STAGES, log=print):
    """Run each stage that isn't up to date. Returns the names of stages that ran.

    A stage's output is written only after it finishes, so a stage that fails
    halfway never leaves a half-finished file behind.
    """
    ran = []
    for stage in stages:
        output = stage.output(story_id)
        if is_up_to_date(output, stage.inputs(story_id), stage.also_makes(story_id)):
            log(f"  {stage.name:<8} up to date, skipped")
            continue
        log(f"  {stage.name:<8} running")
        save_json(stage.build(story_id), output)
        ran.append(stage.name)
        log(f"  {stage.name:<8} wrote {output.relative_to(REPO_DIR)}")
    return ran


def main():
    # utf-8: so Yoruba prints on any console. line_buffering: show each
    # message the moment it's printed, not all at the end.
    sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
    stories = available_stories()
    if not stories:
        print("No stories yet. Add input/<story-id>/story.txt and info.json.")
        return

    for story_id in stories:
        print(f"{story_id}:")
        try:
            run_story(story_id)
        except (DefineError, FuelixError, ValueError) as error:
            print(f"  stopped: {error}")
            print("  Pages already done are saved. Run again to continue.")

    # The website's front page: a card for every published story. It's quick, so it's
    # simply remade every time.
    try:
        library = publish.build_library(SITE_STORIES_DIR)
    except ValueError as error:
        print(f"library: stopped: {error}")
        return
    save_json(library, SITE_STORIES_DIR / "index.json")
    count = len(library["stories"])
    print(f"library: {count} {'story' if count == 1 else 'stories'} in "
          f"{(SITE_STORIES_DIR / 'index.json').relative_to(REPO_DIR)}")


if __name__ == "__main__":
    main()
