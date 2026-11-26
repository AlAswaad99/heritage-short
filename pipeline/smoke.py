import os
import shutil
from pathlib import Path

from . import config, runlog
from .providers import acestep, cloudflare, gemini

OUT = config.OUTPUTS / "smoke"


def _check(name: str, model: str, fn) -> tuple[str, str]:
    try:
        with runlog.call("smoke", model, params={"check": name}) as rec:
            detail = fn()
            rec["units"] = {"detail": detail}
        return name, f"ok  {detail}"
    except Exception as e:
        return name, f"FAIL  {type(e).__name__}: {str(e)[:160]}"


def run() -> list[tuple[str, str]]:
    OUT.mkdir(parents=True, exist_ok=True)

    def text():
        return gemini.text("Reply with the single word: ready", config.MODELS["text"]).strip()[:40]

    def tts():
        audio = gemini.tts("እናቴ ሁሌም ትል ነበር፦ የማያልፍ የለም።", "Kore", "warm and calm", config.MODELS["tts"])
        (OUT / "tts.wav").write_bytes(audio)
        return f"{len(audio)} bytes"

    def schnell():
        img = cloudflare.schnell(config.MODELS["keyframe_fallback"], "a clay coffee pot on a woven mat, gouache")
        (OUT / "schnell.png").write_bytes(img)
        return f"{len(img)} bytes"

    def klein():
        img = cloudflare.klein(config.MODELS["keyframe"], "a clay coffee pot on a woven mat, gouache", 7,
                               config.KEYFRAME_SIZE, [])
        (OUT / "klein.png").write_bytes(img)
        return f"{len(img)} bytes"

    def klein_ref():
        ref = OUT / "klein.png"
        if not ref.exists():
            raise RuntimeError("needs klein.png first")
        img = cloudflare.klein(config.MODELS["keyframe"], "the same coffee pot beside a small cup, gouache", 7,
                               config.KEYFRAME_SIZE, [ref])
        (OUT / "klein_ref.png").write_bytes(img)
        return f"{len(img)} bytes"

    results = [
        _check("gemini text", config.MODELS["text"], text),
        _check("gemini tts", config.MODELS["tts"], tts),
        _check("cloudflare schnell", config.MODELS["keyframe_fallback"], schnell),
        _check("cloudflare klein", config.MODELS["keyframe"], klein),
        _check("cloudflare klein + reference", config.MODELS["keyframe"], klein_ref),
    ]
    results.append(("ffmpeg", "ok" if shutil.which("ffmpeg") else "FAIL  not on PATH"))
    results.append(("ethiopic font", f"ok  {config.ethiopic_font()}" if config.ethiopic_font() else "FAIL  none found"))
    results.append(("ace-step", "ok" if acestep.available() else "missing  set ACESTEP_DIR"))
    kaggle = Path.home() / ".kaggle" / "kaggle.json"
    results.append(("kaggle credentials", "ok" if kaggle.exists() or os.getenv("KAGGLE_API_TOKEN") else
                    "missing  (only needed for the Kaggle CLI; bundles can be uploaded by hand)"))
    return results
