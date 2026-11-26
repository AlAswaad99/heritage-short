from . import config


def build(sb: dict, narration_durations: dict[str, float]) -> dict:
    t = 0.0
    shots = []
    for s in sb["shots"]:
        narr = narration_durations.get(s["id"], 0.0)
        dur = round(max(s["duration_hint"], narr + config.NARRATION_LEAD + config.NARRATION_PAD), 3)
        shots.append({
            "id": s["id"], "start": round(t, 3), "duration": dur,
            "narration_start": round(t + config.NARRATION_LEAD, 3), "narration_duration": narr,
        })
        t += dur
    end = {"start": round(t, 3), "duration": sb["end_card"]["duration"]}
    return {"shots": shots, "end_card": end, "total": round(t + end["duration"], 3)}


def srt(sb: dict, tl: dict) -> str:
    by_id = {s["id"]: s for s in sb["shots"]}
    blocks = []
    n = 0
    for entry in tl["shots"]:
        text = by_id[entry["id"]]["narration"]["en"].strip()
        if not text or not entry["narration_duration"]:
            continue
        n += 1
        start = entry["narration_start"]
        end = start + entry["narration_duration"]
        blocks.append(f"{n}\n{_ts(start)} --> {_ts(end)}\n{wrap(text)}\n")
    return "\n".join(blocks)


def wrap(text: str, width: int = 40, max_lines: int = 2) -> str:
    words, lines, line = text.split(), [], ""
    for w in words:
        if line and len(line) + 1 + len(w) > width:
            lines.append(line)
            line = w
        else:
            line = f"{line} {w}".strip()
    lines.append(line)
    if max_lines == 2 and len(lines) > 2:
        half = (len(words) + 1) // 2
        lines = [" ".join(words[:half]), " ".join(words[half:])]
    return "\n".join(lines)


def _ts(seconds: float) -> str:
    ms = int(round(seconds * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"
