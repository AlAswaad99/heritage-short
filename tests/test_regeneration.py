import copy
import hashlib
import json

import pytest

from pipeline import cache, config
from pipeline.stages import keyframes


@pytest.fixture
def workspace(tmp_path, monkeypatch, sb):
    monkeypatch.setattr(config, "ROOT", tmp_path)
    monkeypatch.setattr(config, "OUTPUTS", tmp_path / "outputs")
    monkeypatch.setattr(config, "RUNS", tmp_path / "runs.jsonl")
    calls = []

    def fake_klein(model, prompt, seed, size, refs):
        calls.append(("klein", prompt))
        return hashlib.sha256(f"{prompt}{seed}".encode()).digest()

    def fake_schnell(model, prompt, steps=4):
        calls.append(("schnell", prompt))
        return hashlib.sha256(f"schnell{prompt}".encode()).digest()

    monkeypatch.setattr(keyframes.cloudflare, "klein", fake_klein)
    monkeypatch.setattr(keyframes.cloudflare, "schnell", fake_schnell)
    board = copy.deepcopy(sb)
    for shot in board["shots"]:
        shot["keyframe"].pop("reference_image", None)
    return board, calls


def new_calls(path) -> list[dict]:
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    return [r for r in rows if not r["cache_hit"]]


def test_rerun_with_unchanged_storyboard_makes_no_calls(workspace):
    board, calls = workspace
    keyframes.run(board)
    first = len(calls)
    keyframes.run(board)
    assert first == len(board["characters"]) + len(board["shots"])
    assert len(calls) == first


def test_one_prompt_edit_regenerates_only_that_shot(workspace):
    board, calls = workspace
    keyframes.run(board)
    referenced = {s["keyframe"].get("reference_shot") for s in board["shots"]}
    target = next(s for s in board["shots"] if s["id"] not in referenced)
    target["keyframe"]["prompt"] += ", rain on the window"

    assert keyframes.current(board, target) is None
    assert all(keyframes.current(board, s) for s in board["shots"] if s is not target)

    calls.clear()
    keyframes.run(board)
    assert len(calls) == 1 and "rain on the window" in calls[0][1]
    assert keyframes.current(board, target) is not None


def test_fallback_image_is_cached_under_its_own_key(workspace, monkeypatch):
    board, calls = workspace

    def broken_klein(*args):
        raise RuntimeError("cloudflare 400")

    keyframes.run(board)
    target = board["shots"][-1]
    target["keyframe"]["prompt"] += ", at dusk"
    monkeypatch.setattr(keyframes.cloudflare, "klein", broken_klein)
    calls.clear()
    keyframes.run(board, target["id"])
    assert [c[0] for c in calls] == ["schnell"]
    logged = new_calls(config.RUNS)[-1]
    assert logged["model"] == config.MODELS["keyframe_fallback"]

    entry = cache.Manifest().get("keyframes", target["id"])
    assert entry["model"] == config.MODELS["keyframe_fallback"]
    assert keyframes.current(board, target) == config.ROOT / entry["path"]
    assert entry["key"] == logged["cache_key"]

    calls.clear()
    keyframes.run(board, target["id"])
    assert calls == []
