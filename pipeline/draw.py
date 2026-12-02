"""Stage 4: draw each page's picture, from the story's input/<story-id>/scenes.py.

    output/<story-id>/pictures/page-NN.svg   the picture, for each page that has a scene
    output/<story-id>/pictures.json          for those pages: what can be tapped, which
                                             words light it up, and the moves to play

A story without a scenes.py just has no pictures yet; its pages show text only.
"""

import importlib.util


def load_scenes(path):
    """Run a story's scenes.py and return its pictures: {page number: Scene}."""
    spec = importlib.util.spec_from_file_location(f"scenes_{path.parent.name}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    if not hasattr(module, "scenes"):
        raise ValueError(f"{path.name} needs a scenes() function that returns {{page number: Scene}}")
    return module.scenes()


def picture_file(page_number):
    """picture_file(7) -> "pictures/page-07.svg" (relative to the story's folder)"""
    return f"pictures/page-{page_number:02d}.svg"


def check_words(page, data):
    """Every word that lights or moves something must really be on the page."""
    positions = {w["position"] for w in page["words"]}
    number = page["pageNumber"]
    for obj in data["objects"]:
        for word in obj["words"]:
            if word not in positions:
                raise ValueError(f"page {number}: word {word} should light {obj['id']!r}, "
                                 f"but the page's words go from 0 to {max(positions)}")
    for move in data["moves"]:
        if move["word"] not in positions:
            raise ValueError(f"page {number}: word {move['word']} should move something, "
                             f"but the page's words go from 0 to {max(positions)}")


def draw_story(split, scenes, story_folder):
    """Save each scene's SVG under story_folder/pictures/ and return pictures.json's data."""
    pages = {page["pageNumber"]: page for page in split["pages"]}
    drawn = []
    for number, scene in sorted(scenes.items()):
        if number not in pages:
            raise ValueError(f"scenes.py draws page {number}, but the story has {len(pages)} pages")
        data = scene.data()
        check_words(pages[number], data)
        file = picture_file(number)
        path = story_folder / file
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(scene.svg(), encoding="utf-8")
        drawn.append({"pageNumber": number, "file": file, **data})
    return {"pages": drawn}
