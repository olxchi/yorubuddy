"""The only file that talks to Gemini.

Everything else calls `ask_gemini(prompt, answer_shape)` and gets back a plain
Python dict. If we ever switch AI providers, only this file changes.
"""

import json
import os
import time

from paths import PIPELINE_DIR

# Free models to try, best first. When one is busy we move straight on to the
# next. Models get retired, so the names live here and nowhere else.
#
# Left out on purpose (trials on 2026-11-17):
# - gemini-3.8-flash: hung until Google's 2-minute deadline in 3 of 4 tries.
# - the "lite" models: fast, but their answers were too weak (wrong
#   translations and contractions), and a weak answer gets saved as finished.
MODELS = [
    "gemini-3.7-flash",
    "gemini-3.6-flash",
]

# If every model is busy, wait this long (seconds) and go round them all again:
# 30 seconds, then 2 minutes, then 5 minutes. After that the run stops; finished
# pages are saved, so just run it again later.
WAITS = [30, 120, 300]

# Give up on a request that hasn't answered after this long, and treat it as
# busy. A real answer for one page should take well under a minute.
TIMEOUT_SECONDS = 120

# How much the model thinks before answering. On longer thinking, the flash
# models kept hitting Google's 2-minute deadline on a single page.
THINKING_LEVEL = "LOW"

# 408: no answer within TIMEOUT_SECONDS.
# 429: we sent too many requests this minute (free-tier limit).
# 500, 503: Google's side is overloaded or had a hiccup.
# 504: Google's own server ran out of time before finishing.
BUSY_CODES = {408, 429, 500, 503, 504}
# 404: that model has been retired. Skip it and try the others.
GONE_CODES = {404}


class GeminiError(Exception):
    """Gemini couldn't give us an answer we can use."""


class TimedOut(Exception):
    """A request got no answer within TIMEOUT_SECONDS."""

    code = 408  # the standard HTTP code for "request timeout"


def ask_gemini(prompt, answer_shape, *, call=None, sleep=time.sleep, log=print):
    """Send a prompt and get back Gemini's answer as a dict, shaped like `answer_shape`.

    Returns (answer, model_name), so the caller can record which model answered.

    `call`, `sleep` and `log` can be swapped out in tests, so tests never
    touch the internet or actually wait.
    """
    call = call or _call_gemini
    gone = set()  # retired models, skipped for the rest of this question
    for round_number, wait in enumerate([0, *WAITS], start=1):
        if wait:
            log(f"             every model is busy, waiting {wait}s (round {round_number} of {len(WAITS) + 1})")
            sleep(wait)
        for model in MODELS:
            if model in gone:
                continue
            log(f"             asking {model} ...")
            started = time.monotonic()
            try:
                text = call(model, prompt, answer_shape)
            except Exception as error:
                code = _status_code(error)
                if isinstance(error, TimedOut):
                    log(f"             {model} didn't answer within {TIMEOUT_SECONDS}s, trying the next model")
                    continue
                if code in BUSY_CODES:
                    log(f"             {model} is busy, trying the next model")
                    continue
                if code in GONE_CODES:
                    log(f"             {model} no longer exists: remove it from MODELS in gemini.py")
                    gone.add(model)
                    continue
                # Anything else (e.g. Google rejecting our answer shape) would
                # fail the same way on every model, so stop and say why.
                raise GeminiError(f"{model} refused the request: {error}") from error
            log(f"             {model} answered in {time.monotonic() - started:.0f}s")
            return _parse(text, model), model
    raise GeminiError("Every Gemini model stayed busy. Try again in a few minutes.")


def _parse(text, model):
    try:
        return json.loads(text)
    except (TypeError, json.JSONDecodeError) as error:
        raise GeminiError(f"{model} didn't send back valid JSON: {text!r:.200}") from error


def _status_code(error):
    """The HTTP status code of a Gemini error, or None for other errors."""
    return getattr(error, "code", None)


# ---- The real call (not used in tests) ----

_client = None


def _get_client():
    """Create the Gemini client once, with the key from pipeline/.env."""
    global _client
    if _client is None:
        from dotenv import load_dotenv
        from google import genai
        from google.genai import types

        load_dotenv(PIPELINE_DIR / ".env")
        key = os.environ.get("GEMINI_API_KEY", "").strip()
        if not key:
            raise GeminiError("Put your key in pipeline/.env as GEMINI_API_KEY=...")
        _client = genai.Client(
            api_key=key,
            http_options=types.HttpOptions(
                timeout=TIMEOUT_SECONDS * 1000,  # the library counts in milliseconds
                # attempts=1 turns off the library's own silent retries; we do our own above.
                retry_options=types.HttpRetryOptions(attempts=1),
            ),
        )
    return _client


def _call_gemini(model, prompt, answer_shape):
    import httpx2  # the web library underneath google-genai
    from google.genai import types

    try:
        response = _get_client().models.generate_content(
            model=model,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_json_schema=answer_shape,  # Gemini must answer in this shape
                thinking_config=types.ThinkingConfig(thinking_level=THINKING_LEVEL),
            ),
        )
    except httpx2.TimeoutException as error:
        raise TimedOut() from error
    return response.text
