import os

import pytest

from run import Stage, is_up_to_date, load_info, run_story


def touch(path, mtime):
    """Create a file with a chosen 'last modified' time, in seconds."""
    path.write_text("x", encoding="utf-8")
    os.utime(path, (mtime, mtime))


# ---- is_up_to_date ----


def test_missing_output_is_not_up_to_date(tmp_path):
    touch(tmp_path / "in.txt", 100)
    assert not is_up_to_date(tmp_path / "out.json", [tmp_path / "in.txt"])


def test_output_newer_than_inputs_is_up_to_date(tmp_path):
    touch(tmp_path / "in.txt", 100)
    touch(tmp_path / "out.json", 200)
    assert is_up_to_date(tmp_path / "out.json", [tmp_path / "in.txt"])


def test_input_changed_after_output_is_not_up_to_date(tmp_path):
    touch(tmp_path / "in.txt", 300)  # edited after the output was written
    touch(tmp_path / "out.json", 200)
    assert not is_up_to_date(tmp_path / "out.json", [tmp_path / "in.txt"])


def test_missing_extra_file_is_not_up_to_date(tmp_path):
    # e.g. voice.json is there but the audio isn't (a fresh copy of the repo)
    touch(tmp_path / "in.txt", 100)
    touch(tmp_path / "voice.json", 200)
    touch(tmp_path / "page-01.wav", 200)
    made = [tmp_path / "page-01.wav", tmp_path / "page-02.wav"]
    assert not is_up_to_date(tmp_path / "voice.json", [tmp_path / "in.txt"], made)
    touch(tmp_path / "page-02.wav", 200)
    assert is_up_to_date(tmp_path / "voice.json", [tmp_path / "in.txt"], made)


# ---- run_story ----


@pytest.fixture
def fake_stage(tmp_path, monkeypatch):
    """A stage that reads in.txt, writes out.json, and counts its runs."""
    # run_story prints paths relative to the pipeline folder; point it at tmp.
    monkeypatch.setattr("run.PIPELINE_DIR", tmp_path)
    calls = []

    def build(story_id):
        calls.append(story_id)
        return {"story": story_id}

    stage = Stage(
        name="fake",
        inputs=lambda sid: [tmp_path / "in.txt"],
        output=lambda sid: tmp_path / "out.json",
        build=build,
    )
    touch(tmp_path / "in.txt", 100)
    return stage, calls


def test_stage_runs_when_output_is_missing(fake_stage):
    stage, calls = fake_stage
    assert run_story("s", stages=[stage], log=lambda _: None) == ["fake"]
    assert calls == ["s"]


def test_stage_is_skipped_on_second_run(fake_stage):
    stage, calls = fake_stage
    run_story("s", stages=[stage], log=lambda _: None)
    assert run_story("s", stages=[stage], log=lambda _: None) == []
    assert calls == ["s"]  # built only once


def test_stage_reruns_after_input_changes(fake_stage, tmp_path):
    stage, calls = fake_stage
    run_story("s", stages=[stage], log=lambda _: None)
    future = (tmp_path / "out.json").stat().st_mtime + 10
    touch(tmp_path / "in.txt", future)
    assert run_story("s", stages=[stage], log=lambda _: None) == ["fake"]
    assert calls == ["s", "s"]


def test_failed_stage_leaves_no_output_file(fake_stage, tmp_path):
    stage, _ = fake_stage

    def broken(story_id):
        raise RuntimeError("failed halfway")

    stage.build = broken
    with pytest.raises(RuntimeError):
        run_story("s", stages=[stage], log=lambda _: None)
    assert not (tmp_path / "out.json").exists()


# ---- info.json ----


def test_real_story_has_title_and_source():
    info = load_info("frog-and-mouse")
    assert info["title"] and info["source"]


def test_missing_title_gives_a_clear_error(tmp_path, monkeypatch):
    folder = tmp_path / "input" / "nameless"
    folder.mkdir(parents=True)
    (folder / "info.json").write_text('{"source": "WorldStories"}', encoding="utf-8")
    monkeypatch.setattr("run.info_path", lambda sid: tmp_path / "input" / sid / "info.json")
    with pytest.raises(ValueError, match="title"):
        load_info("nameless")
