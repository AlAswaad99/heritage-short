import copy

from pipeline import cache
from pipeline.stages import keyframes, music, narration, shots


def test_key_ignores_dict_order():
    assert cache.key({"a": 1, "b": [1, 2]}) == cache.key({"b": [1, 2], "a": 1})


def test_key_changes_with_value():
    assert cache.key({"a": 1}) != cache.key({"a": 2})


def test_one_narration_edit_invalidates_one_shot(sb):
    before = {s["id"]: narration.key_for(sb, s) for s in sb["shots"]}
    edited = copy.deepcopy(sb)
    edited["shots"][2]["narration"]["am"] += " ዛሬ።"
    after = {s["id"]: narration.key_for(edited, s) for s in edited["shots"]}
    changed = [sid for sid in before if before[sid] != after[sid]]
    assert changed == [sb["shots"][2]["id"]]


def test_subtitle_edit_does_not_invalidate_narration(sb):
    edited = copy.deepcopy(sb)
    edited["shots"][0]["narration"]["en"] = "Different subtitle"
    assert narration.key_for(sb, sb["shots"][0]) == narration.key_for(edited, edited["shots"][0])


def test_voice_change_invalidates_every_shot(sb):
    edited = copy.deepcopy(sb)
    edited["voice"]["name"] = "Kore"
    assert all(narration.key_for(sb, a) != narration.key_for(edited, b)
               for a, b in zip(sb["shots"], edited["shots"], strict=True))


def test_one_keyframe_prompt_edit_invalidates_one_shot(sb):
    refs = ["sheet-hash"]
    before = {s["id"]: keyframes.shot_key(sb, s, refs) for s in sb["shots"]}
    edited = copy.deepcopy(sb)
    edited["shots"][4]["keyframe"]["prompt"] += ", light rain"
    after = {s["id"]: keyframes.shot_key(edited, s, refs) for s in edited["shots"]}
    assert [sid for sid in before if before[sid] != after[sid]] == [sb["shots"][4]["id"]]


def test_new_character_sheet_invalidates_keyframes_using_it(sb):
    shot = sb["shots"][1]
    assert keyframes.shot_key(sb, shot, ["old"]) != keyframes.shot_key(sb, shot, ["new"])


def test_new_keyframe_invalidates_its_clip(sb):
    shot = sb["shots"][0]
    assert shots.key_for(shot, "keyframe-a") != shots.key_for(shot, "keyframe-b")


def test_music_key_depends_on_seed_and_length(sb):
    assert music.key_for(sb, 11, 80) != music.key_for(sb, 22, 80)
    assert music.key_for(sb, 11, 80) != music.key_for(sb, 11, 90)


def test_artifact_name_contains_key(tmp_path):
    k = cache.key({"x": 1})
    p = cache.artifact("narration", "s01", k, "wav", root=tmp_path)
    assert p == tmp_path / "narration" / f"s01-{k[:12]}.wav"


def test_fallback_tts_model_gets_its_own_key(sb):
    shot = sb["shots"][0]
    assert narration.key_for(sb, shot) != narration.key_for(sb, shot, model="gemini-3.8-flash-lite-tts")


def test_music_length_survives_small_timing_edits():
    assert music.target_seconds(84.0) == music.target_seconds(86.5) == 90.0
