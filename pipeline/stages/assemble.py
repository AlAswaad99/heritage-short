import json
import shutil
from pathlib import Path

from .. import cache, config, ffmpeg, timeline
from . import keyframes, music, narration, shots

STAGE = "assemble"


def _workspace(name: str) -> Path:
    ws = config.BUILD / name
    shutil.rmtree(ws, ignore_errors=True)
    ws.mkdir(parents=True)
    font = config.ethiopic_font()
    if font:
        shutil.copy(font, ws / "font.ttf")
    return ws


def _timeline(sb: dict) -> dict:
    durs = narration.durations(sb)
    missing = [s["id"] for s in sb["shots"] if s["narration"]["am"].strip() and s["id"] not in durs]
    if missing:
        raise RuntimeError(f"narration missing for {', '.join(missing)}; run `heritage narration` first")
    return timeline.build(sb, durs)


def _mix(sb: dict, tl: dict, ws: Path, music_path: Path) -> Path:
    manifest = cache.Manifest()
    narrs = [(manifest.path_of("narration", e["id"]), e["narration_start"]) for e in tl["shots"]
             if e["narration_duration"]]
    out = ws / "mix.wav"
    ffmpeg.run(ffmpeg.mix(narrs, music_path, tl["total"], sb["music"]["ducking"], out))
    return out


def _credits(sb: dict) -> str:
    manifest = cache.Manifest()
    used = {e.get("model") for stage in ("narration", "keyframes", "shots")
            for e in manifest.data.get(stage, {}).values()}
    names = {
        config.MODELS["tts"]: "Gemini TTS", config.MODELS["tts_fallback"]: "Gemini TTS",
        config.MODELS["keyframe"]: "FLUX.2 klein",
        config.MODELS["keyframe_fallback"]: "FLUX.1 schnell", config.MODELS["video"]: "Wan 2.2",
    }
    labels = list(dict.fromkeys(names[m] for m in names if m in used))
    if sb["music"]["chosen_seed"] is not None and manifest.data.get("music"):
        labels.append("ACE-Step 1.5")
    return " · ".join(labels) or "Gemini TTS"


def sentence_break(silences: list[tuple[float, float]], duration: float, n: int) -> float | None:
    inner = [s for s in silences if s[0] > 0.2 and s[1] < duration - 0.1]
    breaks = sorted(sorted(inner, key=lambda s: s[1] - s[0], reverse=True)[:n])
    return breaks[n - 1][1] if len(breaks) >= n else None


def overlay_start(shot: dict, entry: dict) -> float:
    n = shot.get("overlay_after_sentence", 0)
    narr = cache.Manifest().path_of("narration", shot["id"])
    if not n or not narr:
        return 0.0
    dur = entry["narration_duration"]
    end = sentence_break(ffmpeg.silences(narr), dur, n)
    if end is not None:
        return config.NARRATION_LEAD + end
    sentences = [x for x in shot["narration"]["am"].split("።") if x.strip()]
    done = sum(len(x) for x in sentences[:n])
    return config.NARRATION_LEAD + dur * done / max(sum(len(x) for x in sentences), 1)


def _segment(sb: dict, shot: dict, entry: dict, ws: Path, orient: str) -> Path:
    w, h = config.SIZES[orient]
    mode = "cover" if orient == "horizontal" else shot["vertical"]["mode"]
    crop_x = 0.5 if orient == "horizontal" else shot["vertical"]["crop_x"]
    out = ws / f"{orient}_{shot['id']}.mp4"
    extra = ""
    if shot.get("overlay_text") and (ws / "font.ttf").exists():
        (ws / f"overlay_{shot['id']}.txt").write_text(shot["overlay_text"], encoding="utf-8")
        extra = ffmpeg.overlay("font.ttf", f"overlay_{shot['id']}.txt", h, overlay_start(shot, entry))
    keyframe = keyframes.current(sb, shot)
    if not keyframe:
        raise RuntimeError(f"{shot['id']}: no keyframe matches the storyboard; "
                           f"run `heritage keyframes -s {shot['id']}`")
    clip = shots.current(sb, shot)
    if clip:
        args = ffmpeg.segment_from_clip(clip, out.name, entry["duration"], w, h, mode, crop_x, extra,
                                        ffmpeg.duration(clip))
    else:
        args = ffmpeg.segment_from_still(keyframe, out.name, entry["duration"], w, h, mode, crop_x,
                                         shot["motion"]["kenburns"], extra)
    ffmpeg.run(args, cwd=ws)
    return out


def _end_card(sb: dict, ws: Path, orient: str, credits: str) -> Path:
    w, h = config.SIZES[orient]
    (ws / "end_am.txt").write_text(sb["end_card"]["am"].replace("{models}", credits), encoding="utf-8")
    en = sb["end_card"]["en"].replace("{models}", credits)
    (ws / "end_en.txt").write_text(timeline.wrap(en, 38 if w < h else 70, max_lines=4), encoding="utf-8")
    font = "font.ttf" if (ws / "font.ttf").exists() else "Arial"
    out = ws / f"{orient}_endcard.mp4"
    ffmpeg.run(ffmpeg.end_card(Path(out.name), sb["end_card"]["duration"], w, h, font, "end_am.txt", "end_en.txt"),
               cwd=ws)
    return out


def film(sb: dict, orientations=("horizontal", "vertical")) -> dict[str, Path]:
    tl = _timeline(sb)
    ws = _workspace("film")
    music_path, placeholder = music.chosen_or_placeholder(sb, tl["total"])
    _mix(sb, tl, ws, music_path)
    (ws / "subs.srt").write_text(timeline.srt(sb, tl), encoding="utf-8")
    credits = _credits(sb)
    by_id = {s["id"]: s for s in sb["shots"]}
    outputs = {}
    for orient in orientations:
        segs = [_segment(sb, by_id[e["id"]], e, ws, orient) for e in tl["shots"]]
        segs.append(_end_card(sb, ws, orient, credits))
        (ws / f"{orient}.txt").write_text("".join(f"file '{p.name}'\n" for p in segs), encoding="utf-8")
        ffmpeg.run(ffmpeg.concat(f"{orient}.txt", f"{orient}_picture.mp4"), cwd=ws)
        final = config.BUILD / f"heritage_short_{'16x9' if orient == 'horizontal' else '9x16'}.mp4"
        ffmpeg.run(ffmpeg.finalize(f"{orient}_picture.mp4", "mix.wav", "subs.srt", str(final.resolve()),
                                   orient == "vertical"), cwd=ws)
        outputs[orient] = final
    (config.BUILD / "timeline.json").write_text(
        json.dumps({**tl, "placeholder_music": placeholder, "credits": credits}, indent=2), encoding="utf-8")
    return outputs


def music_auditions(sb: dict) -> list[Path]:
    tl = _timeline(sb)
    ws = _workspace("music_auditions")
    outs = []
    for seed, path in music.candidates(sb, tl["total"]).items():
        mixed = _mix(sb, tl, ws, path)
        out = config.BUILD / f"music_seed{seed}.m4a"
        ffmpeg.run(["-i", str(mixed), "-c:a", "aac", "-b:a", "160k", str(out)])
        outs.append(out)
    return outs


def radio(sb: dict) -> Path:
    tl = _timeline(sb)
    ws = _workspace("radio")
    placeholder = ws / "placeholder.wav"
    ffmpeg.run(ffmpeg.placeholder_music(placeholder, tl["total"] + 1))
    mix = _mix(sb, tl, ws, placeholder)
    (ws / "subs.srt").write_text(timeline.srt(sb, tl), encoding="utf-8")
    w, h = 1280, 720
    ffmpeg.run(ffmpeg.segment_black("black.mp4", tl["total"], w, h), cwd=ws)
    final = config.BUILD / "radio_cut.mp4"
    ffmpeg.run(ffmpeg.finalize("black.mp4", mix.name, "subs.srt", str(final.resolve()), False), cwd=ws)
    return final
