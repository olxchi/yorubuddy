"""Tests for fuelix.py with a fake Fuel iX: no internet, no key, no waiting."""

import pytest

import fuelix
from fuelix import MODELS, WAITS, FuelixError, ask_fuelix


class ApiError(Exception):
    """Looks like an openai library error: it has a status code."""

    def __init__(self, status_code):
        super().__init__(f"error {status_code}")
        self.status_code = status_code


def fake_fuelix(*replies):
    """A fake call that returns (or raises) each reply in turn, and records calls."""
    replies = list(replies)
    calls = []

    def call(model, prompt, answer_shape):
        calls.append(model)
        reply = replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return reply

    return call, calls


def ask(call, waits):
    return ask_fuelix("prompt", {}, call=call, sleep=waits.append, log=lambda _: None)


BUSY = ApiError(503)
ONE_ROUND = len(MODELS)


def test_returns_the_parsed_answer_and_the_model():
    call, calls = fake_fuelix('{"translation": "Good morning."}')
    answer, model = ask(call, [])
    assert answer == {"translation": "Good morning."}
    assert model == MODELS[0]
    assert calls == [MODELS[0]]


@pytest.mark.parametrize("code", [429, 500, 502, 503, 504])
def test_busy_model_moves_straight_on_to_the_next_without_waiting(code):
    call, calls = fake_fuelix(ApiError(code), '{"ok": true}')
    waits = []
    answer, model = ask(call, waits)
    assert model == MODELS[1]
    assert calls == MODELS[:2]
    assert waits == []  # no waiting while untried models remain


def test_waits_only_after_every_model_is_busy_then_tries_them_again():
    call, calls = fake_fuelix(*[BUSY] * ONE_ROUND, '{"ok": true}')
    waits = []
    answer, model = ask(call, waits)
    assert waits == [WAITS[0]]
    assert model == MODELS[0]  # the second round starts again from the best model
    assert calls == MODELS + [MODELS[0]]


def test_gives_up_when_every_model_stays_busy_every_round():
    call, _ = fake_fuelix(*[BUSY] * (ONE_ROUND * (len(WAITS) + 1)))
    waits = []
    with pytest.raises(FuelixError, match="busy"):
        ask(call, waits)
    assert waits == WAITS


def test_a_request_that_times_out_moves_on_to_the_next_model():
    call, calls = fake_fuelix(fuelix.TimedOut(), '{"ok": true}')
    waits = []
    answer, model = ask(call, waits)
    assert model == MODELS[1]
    assert waits == []


def test_model_no_longer_offered_is_skipped_and_not_asked_again():
    call, calls = fake_fuelix(ApiError(404), *[BUSY] * (ONE_ROUND - 1), '{"ok": true}')
    answer, model = ask(call, [])
    assert model == MODELS[1]
    assert calls == MODELS + [MODELS[1]]  # round two skips the missing one


@pytest.mark.parametrize("code", [400, 401])
def test_other_errors_stop_immediately(code):
    call, calls = fake_fuelix(ApiError(code))  # e.g. a bad key, or our answer shape rejected
    with pytest.raises(FuelixError, match="refused"):
        ask(call, [])
    assert calls == [MODELS[0]]


def test_invalid_json_is_a_clear_error():
    call, _ = fake_fuelix("Sorry, I can't help with that.")
    with pytest.raises(FuelixError, match="valid JSON"):
        ask(call, [])


def test_missing_key_is_a_clear_error(monkeypatch, tmp_path):
    monkeypatch.setattr(fuelix, "_client", None)
    monkeypatch.setattr(fuelix, "PIPELINE_DIR", tmp_path)  # a folder with no .env
    monkeypatch.delenv("FUELIX_API_KEY", raising=False)
    with pytest.raises(FuelixError, match="pipeline/.env"):
        fuelix._get_client()
