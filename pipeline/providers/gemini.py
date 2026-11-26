import base64
import os
import threading

from google import genai
from google.genai import errors

from .. import config
from ..retry import RateLimiter, Retryable

_client = None
_limiter = RateLimiter(int(os.getenv("GEMINI_RPM") or 10))


def client() -> genai.Client:
    global _client
    if _client is None:
        _client = genai.Client(api_key=config.secret("GEMINI_API_KEY"),
                               http_options={"api_version": "v1beta", "timeout": 90_000})
    return _client


def _guard(fn, timeout: float = 90):
    _limiter.wait()
    box = {}

    def target():
        try:
            box["value"] = fn()
        except BaseException as e:
            box["error"] = e

    worker = threading.Thread(target=target, daemon=True)
    worker.start()
    worker.join(timeout)
    if worker.is_alive():
        raise Retryable(f"gemini: no response after {timeout:.0f} s")
    e = box.get("error")
    if isinstance(e, errors.APIError) and (e.code == 429 or (e.code or 0) >= 500):
        raise Retryable(f"gemini {e.code}: {e.message}") from e
    if e:
        raise e
    return box["value"]


def text(prompt: str, model: str, json_mode: bool = False) -> str:
    cfg = {"response_mime_type": "application/json"} if json_mode else None
    return _guard(lambda: client().models.generate_content(model=model, contents=prompt, config=cfg)).text


def tts(transcript: str, voice: str, style: str, model: str) -> bytes:
    content = {"type": "text", "text": transcript}
    if style:
        content["annotations"] = [{"type": "speech_metadata", "style": style}]
    itx = _guard(lambda: client().interactions.create(
        model=model,
        input=[{"type": "user_input", "content": [content]}],
        response_format={"type": "audio", "mime_type": "audio/wav"},
        generation_config={"speech_config": [{"voice": voice}]},
    ))
    return base64.b64decode(itx.output_audio.data)
