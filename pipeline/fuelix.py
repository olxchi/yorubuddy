"""The only file that talks to the AI, through Fuel iX.

Fuel iX is a gateway: it speaks one format (OpenAI's) for many models, and
passes each request on to the model's maker. So asking for "gemini-3.7-flash"
here reaches Google's Gemini, without the free tier's busy errors.

Everything else calls `ask_fuelix(prompt, answer_shape)` and gets back a plain
Python dict. (gemini.py, the direct free-tier route, is kept but not used.)
"""

import json
import os
import time

from paths import PIPELINE_DIR

BASE_URL = "https://api.fuelix.ai/v1"

# Models to try, best first. The second is a backup for when the first is
# busy or down. Names must match Fuel iX's list (GET /v1/models).
MODELS = [
    "gemini-3.7-flash",
    "gemini-3.6-flash",
]

# If every model is busy, wait this long (seconds) and go round them all again:
# 30 seconds, then 2 minutes, then 5 minutes. After that the run stops; finished
# pages are saved, so just run it again later.
WAITS = [30, 120, 300]

# Give up on a request that hasn't answered after this long, and treat it as busy.
TIMEOUT_SECONDS = 120

# 408: no answer within TIMEOUT_SECONDS.
# 429: too many requests at once.
# 500, 502, 503, 504: the gateway or the model's server is overloaded or had a hiccup.
BUSY_CODES = {408, 429, 500, 502, 503, 504}
# 404: that model isn't offered any more. Skip it and try the others.
GONE_CODES = {404}


class FuelixError(Exception):
    """Fuel iX couldn't give us an answer we can use."""


class TimedOut(Exception):
    """A request got no answer within TIMEOUT_SECONDS."""

    status_code = 408  # the standard HTTP code for "request timeout"


def ask_fuelix(prompt, answer_shape, *, call=None, sleep=time.sleep, log=print):
    """Send a prompt and get back the answer as a dict, shaped like `answer_shape`.

    Returns (answer, model_name), so the caller can record which model answered.

    `call`, `sleep` and `log` can be swapped out in tests, so tests never
    touch the internet or actually wait.
    """
    call = call or _call_fuelix
    gone = set()  # models Fuel iX no longer offers, skipped for the rest of this question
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
                    log(f"             {model} is busy ({code}), trying the next model")
                    continue
                if code in GONE_CODES:
                    log(f"             {model} isn't offered by Fuel iX: remove it from MODELS in fuelix.py")
                    gone.add(model)
                    continue
                # Anything else (e.g. a bad key, or our answer shape rejected)
                # would fail the same way on every model, so stop and say why.
                raise FuelixError(f"{model} refused the request: {error}") from error
            log(f"             {model} answered in {time.monotonic() - started:.0f}s")
            return _parse(text, model), model
    raise FuelixError("Every model stayed busy. Try again in a few minutes.")


def _parse(text, model):
    try:
        return json.loads(text)
    except (TypeError, json.JSONDecodeError) as error:
        raise FuelixError(f"{model} didn't send back valid JSON: {text!r:.200}") from error


def _status_code(error):
    """The HTTP status code of an error from the openai library, or None for other errors."""
    return getattr(error, "status_code", None)


# ---- The real call (not used in tests) ----

_client = None


def _get_client():
    """Create the client once, with the key from pipeline/.env."""
    global _client
    if _client is None:
        from dotenv import load_dotenv
        from openai import OpenAI

        load_dotenv(PIPELINE_DIR / ".env")
        key = os.environ.get("FUELIX_API_KEY", "").strip()
        if not key:
            raise FuelixError("Put your key in pipeline/.env as FUELIX_API_KEY=...")
        _client = OpenAI(
            base_url=BASE_URL,
            api_key=key,
            timeout=TIMEOUT_SECONDS,
            max_retries=0,  # turns off the library's own silent retries; we do our own above
        )
    return _client


def _call_fuelix(model, prompt, answer_shape):
    import openai

    try:
        response = _get_client().chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            # The model must answer in this shape.
            response_format={
                "type": "json_schema",
                "json_schema": {"name": "answer", "schema": answer_shape},
            },
        )
    except openai.APITimeoutError as error:
        raise TimedOut() from error
    return response.choices[0].message.content
