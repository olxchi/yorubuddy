"""Stage 5: make the website's copy of a story, in web/public/stories/<story-id>/.

    story.json            the words and meanings (defined.json) joined with the
                          voice (voice.json) and the pictures (pictures.json), in
                          exactly the shape the website reads (web/src/types.ts)
    audio/page-NN.mp3     each page's audio, compressed
    pictures/page-NN.svg  each page's picture, copied as it is

and, after every story is done, web/public/stories/index.json: the library,
a card for each published story (build_library).

This folder is in git, so GitHub Pages can serve it. The original .wav files
stay in output/ (not in git): they're about 10x bigger, and git keeps every
version of a file forever.
"""

import json
import shutil
from pathlib import PurePosixPath

# MP3 plays in every browser. Variable bitrate at this level comes to about
# 34 kbps for this voice: plenty for speech, about 8x smaller than the .wav.
MP3_SETTINGS = {
    "format": "MP3",
    "subtype": "MPEG_LAYER_III",
    "bitrate_mode": "VARIABLE",
    "compression_level": 0.5,
}


def mp3_name(wav_file):
    """mp3_name("audio/page-01.wav") -> "audio/page-01.mp3" """
    return str(PurePosixPath(wav_file).with_suffix(".mp3"))


def site_picture(picture):
    """A page's picture as the website reads it, or None if the page has none.

    pictures.json lists, for each object, the words that light it up. The
    website gets that the other way round instead, on each word (its objectId),
    so here the objects keep only what the picture itself needs.
    """
    if picture is None:
        return None
    return {
        "file": picture["file"],
        "background": picture["background"],
        "objects": [{key: obj[key] for key in ("id", "label", "kind", "name")} for obj in picture["objects"]],
        "moves": picture["moves"],
    }


def site_story(defined, voice, pictures=None, info=None):
    """Join the meanings, the voice and the pictures into the story the website reads.

    Each page gets its audio file (relative to the story's folder), and each
    word its start and end in that audio. A page with no voice yet gets no
    audio and its words get no times: the website shows it without a play button.
    A page with a picture gets it, and each word the id of the object it lights up.
    info (the story's info.json) adds its Yoruba title and blurb, for the library.
    """
    voice_for = {page["pageNumber"]: page for page in voice["pages"]} if voice else {}
    picture_for = {page["pageNumber"]: page for page in pictures["pages"]} if pictures else {}

    pages = []
    for page in defined["pages"]:
        page_voice = voice_for.get(page["pageNumber"])
        time_for = {w["position"]: w for w in page_voice["words"]} if page_voice else {}
        picture = picture_for.get(page["pageNumber"])
        object_for = {w: obj["id"] for obj in picture["objects"] for w in obj["words"]} if picture else {}
        words = []
        for word in page["words"]:
            time = time_for.get(word["position"], {})
            words.append({
                **word,
                "start": time.get("start"),
                "end": time.get("end"),
                "objectId": object_for.get(word["position"]),  # the picture object this word lights up
            })
        pages.append({
            **page,
            "audioUrl": mp3_name(page_voice["file"]) if page_voice else None,
            "picture": site_picture(picture),
            "words": words,
        })
    about = {key: info[key] for key in ("yorubaTitle", "blurb") if info and info.get(key)}
    seconds = round(sum(page["seconds"] for page in voice["pages"]), 1) if voice else None
    return {**defined, **about, "seconds": seconds, "pages": pages}


# ---- The library: the list of stories on the website's front page ----

LIBRARY_FIELDS = ("title", "yorubaTitle", "source", "blurb")


def library_entry(story_id, story):
    """One story's card in the library, from its published story.json.
    The cover is its first picture (usually page 1's)."""
    missing = [key for key in LIBRARY_FIELDS if not story.get(key)]
    if missing:
        raise ValueError(f"{story_id}: add {', '.join(missing)} to input/{story_id}/info.json, "
                         "so its card in the library has something to show")
    cover = next((page["picture"]["file"] for page in story["pages"] if page.get("picture")), None)
    return {
        "id": story_id,
        **{key: story[key] for key in LIBRARY_FIELDS},
        "pageCount": len(story["pages"]),
        "seconds": story.get("seconds"),
        "cover": f"{story_id}/{cover}" if cover else None,   # relative to the stories folder
    }


def build_library(stories_folder):
    """The library (stories/index.json): a card for every story published in stories_folder.
    A new story shows up here just by being published: no code to change."""
    stories = []
    for path in sorted(stories_folder.glob("*/story.json")):
        story = json.loads(path.read_text(encoding="utf-8"))
        stories.append(library_entry(path.parent.name, story))
    return {"stories": stories}


def compress(wav_path, mp3_path):
    """Save a .wav as an .mp3 (same sound, much smaller file)."""
    import soundfile

    wave, rate = soundfile.read(wav_path, dtype="float32")
    mp3_path.parent.mkdir(parents=True, exist_ok=True)
    soundfile.write(mp3_path, wave, rate, **MP3_SETTINGS)


def publish_story(defined, voice, output_folder, site_folder, pictures=None, info=None, log=print):
    """Put every page's audio and picture in the site folder and return story.json's data.

    output_folder is the story's pipeline folder (output/<id>/), where the
    "audio/page-01.wav" and "pictures/page-01.svg" paths start from.
    """
    story = site_story(defined, voice, pictures, info)
    before = after = 0
    for page in voice["pages"] if voice else []:
        wav, mp3 = output_folder / page["file"], site_folder / mp3_name(page["file"])
        compress(wav, mp3)
        before += wav.stat().st_size
        after += mp3.stat().st_size
    if before:
        log(f"           audio: {before / 1e6:.1f} MB of .wav -> {after / 1e6:.2f} MB of .mp3")
    for page in pictures["pages"] if pictures else []:
        copy = site_folder / page["file"]
        copy.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(output_folder / page["file"], copy)
    if pictures and pictures["pages"]:
        count = len(pictures["pages"])
        log(f"           pictures: {count} page{'' if count == 1 else 's'}")
    return story
