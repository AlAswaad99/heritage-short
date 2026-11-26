import json
from pathlib import Path

from jsonschema import Draft202012Validator

from . import config


class StoryboardError(ValueError):
    pass


def load(path: Path = config.STORYBOARD, schema_path: Path = config.SCHEMA) -> dict:
    sb = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    validate(sb, json.loads(Path(schema_path).read_text(encoding="utf-8")))
    return sb


def validate(sb: dict, schema: dict) -> None:
    errors = sorted(Draft202012Validator(schema).iter_errors(sb), key=lambda e: list(e.path))
    problems = [f"{'/'.join(map(str, e.path)) or '<root>'}: {e.message}" for e in errors]
    if not problems:
        problems = semantic_problems(sb)
    if problems:
        raise StoryboardError("storyboard.json is invalid:\n  " + "\n  ".join(problems))


def semantic_problems(sb: dict) -> list[str]:
    problems = []
    ids = [s["id"] for s in sb["shots"]]
    if len(ids) != len(set(ids)):
        problems.append("shots: ids must be unique")
    chars = {c["id"] for c in sb["characters"]}
    for s in sb["shots"]:
        for c in s["keyframe"]["characters"]:
            if c not in chars:
                problems.append(f"shots/{s['id']}: unknown character '{c}'")
        ref = s["keyframe"].get("reference_shot")
        if ref and (ref not in ids or ids.index(ref) >= ids.index(s["id"])):
            problems.append(f"shots/{s['id']}: reference_shot must name an earlier shot")
        if s["motion"]["backend"] == "wan" and not s["motion"]["prompt"]:
            problems.append(f"shots/{s['id']}: wan backend needs a motion prompt")
    for cue in sb["music"]["cues"]:
        if cue["shot"] not in ids:
            problems.append(f"music/cues: unknown shot '{cue['shot']}'")
    chosen = sb["music"]["chosen_seed"]
    if chosen is not None and chosen not in sb["music"]["seeds"]:
        problems.append("music/chosen_seed must be one of music/seeds")
    return problems


def shot(sb: dict, shot_id: str) -> dict:
    for s in sb["shots"]:
        if s["id"] == shot_id:
            return s
    raise StoryboardError(f"no shot '{shot_id}'")


def select(sb: dict, shot_id: str | None) -> list[dict]:
    return [shot(sb, shot_id)] if shot_id else list(sb["shots"])


def character(sb: dict, char_id: str) -> dict:
    return next(c for c in sb["characters"] if c["id"] == char_id)
