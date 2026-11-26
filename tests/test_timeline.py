from pipeline import timeline


def test_short_narration_uses_duration_hint(sb):
    tl = timeline.build(sb, {s["id"]: 1.0 for s in sb["shots"]})
    assert tl["shots"][0]["duration"] == sb["shots"][0]["duration_hint"]


def test_long_narration_stretches_shot(sb):
    tl = timeline.build(sb, {sb["shots"][0]["id"]: 10.0})
    assert tl["shots"][0]["duration"] == 10.9


def test_shots_are_contiguous_and_end_card_last(sb):
    tl = timeline.build(sb, {})
    for prev, cur in zip(tl["shots"], tl["shots"][1:], strict=False):
        assert abs(prev["start"] + prev["duration"] - cur["start"]) < 1e-6
    assert tl["total"] == tl["end_card"]["start"] + sb["end_card"]["duration"]


def test_planned_length_is_within_brief(sb):
    total = timeline.build(sb, {})["total"]
    assert 60 <= total <= 90


def test_srt_times_follow_narration(sb):
    tl = timeline.build(sb, {sb["shots"][0]["id"]: 2.5})
    first = timeline.srt(sb, tl).split("\n")
    assert first[1] == "00:00:00,300 --> 00:00:02,800"


def test_wrap_limits_to_two_lines():
    text = "word " * 30
    assert len(timeline.wrap(text).split("\n")) == 2
