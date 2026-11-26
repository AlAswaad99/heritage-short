import os
from pathlib import Path

from .. import cache, config, ffmpeg, runlog
from ..providers import gemini
from ..retry import QuotaGuard, Retryable, check_daily_budget, with_retries
from ..storyboard import select

STAGE = "narration"


def transcript(shot: dict) -> str:
    return shot["narration"].get("tts_text") or shot["narration"]["am"]


def key_for(sb: dict, shot: dict, voice: str | None = None, model: str | None = None) -> str:
    return cache.key({
        "text": transcript(shot), "voice": voice or sb["voice"]["name"],
        "style": sb["voice"]["style"], "model": model or config.MODELS["tts"],
    })


def synthesize(text: str, voice: str, style: str, out: Path, *, shot_id: str, k: str, stage: str = STAGE,
               model: str | None = None, attempts: int = 3) -> Path:
    model = model or config.MODELS["tts"]

    def attempt(n: int) -> bytes:
        check_daily_budget(model, "GEMINI_TTS_RPD")
        params = {"voice": voice, "style": style, "chars": len(text)}
        with runlog.call(stage, model, shot=shot_id, params=params, key=k, attempt=n) as rec:
            audio = gemini.tts(text, voice, style, model)
            rec["units"] = {"chars": len(text), "audio_bytes": len(audio)}
            return audio

    audio = with_retries(attempt, attempts=attempts)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(audio)
    return out


def _one(sb: dict, shot: dict) -> tuple[Path, str, str]:
    args = (transcript(shot), sb["voice"]["name"], sb["voice"]["style"])
    primary, fallback = config.MODELS["tts"], config.MODELS["tts_fallback"]
    k = key_for(sb, shot)
    out = cache.artifact(STAGE, shot["id"], k, "wav")
    if out.exists():
        runlog.hit(STAGE, primary, shot=shot["id"], key=k)
        return out, k, primary
    fk = key_for(sb, shot, model=fallback)
    fout = cache.artifact(STAGE, shot["id"], fk, "wav")
    if fout.exists() and os.getenv("HERITAGE_TTS_UPGRADE") != "1":
        runlog.hit(STAGE, fallback, shot=shot["id"], key=fk)
        return fout, fk, fallback
    try:
        return synthesize(*args, out, shot_id=shot["id"], k=k, attempts=2), k, primary
    except (Retryable, QuotaGuard):
        if fout.exists():
            runlog.hit(STAGE, fallback, shot=shot["id"], key=fk)
            return fout, fk, fallback
        return synthesize(*args, fout, shot_id=shot["id"], k=fk, model=fallback), fk, fallback


def run(sb: dict, shot_id: str | None = None) -> dict[str, Path]:
    manifest = cache.Manifest()
    done = {}
    for shot in select(sb, shot_id):
        if not transcript(shot).strip():
            continue
        out, k, model = _one(sb, shot)
        manifest.put(STAGE, shot["id"], k, out, duration=round(ffmpeg.duration(out), 3), model=model)
        done[shot["id"]] = out
    return done


def audition(sb: dict, shot_id: str, voices: list[str]) -> list[Path]:
    shot = next(s for s in sb["shots"] if s["id"] == shot_id)
    outs = []
    for voice in voices:
        k = key_for(sb, shot, voice)
        out = cache.artifact("auditions", f"{shot_id}-{voice}", k, "wav")
        if out.exists():
            runlog.hit("audition", config.MODELS["tts"], shot=shot_id, key=k)
        else:
            synthesize(transcript(shot), voice, sb["voice"]["style"], out, shot_id=shot_id, k=k, stage="audition")
        outs.append(out)
    return outs


def durations(sb: dict) -> dict[str, float]:
    manifest = cache.Manifest()
    result = {}
    for shot in sb["shots"]:
        entry = manifest.get(STAGE, shot["id"])
        valid = {key_for(sb, shot), key_for(sb, shot, model=config.MODELS["tts_fallback"])}
        if entry and entry["key"] in valid:
            result[shot["id"]] = entry["duration"]
    return result
