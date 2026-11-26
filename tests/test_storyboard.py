import copy

import pytest

from pipeline.storyboard import StoryboardError, validate


def test_storyboard_is_valid(sb, schema):
    validate(sb, schema)


def test_unknown_field_rejected(sb, schema):
    bad = copy.deepcopy(sb)
    bad["shots"][0]["colour"] = "red"
    with pytest.raises(StoryboardError, match="colour"):
        validate(bad, schema)


def test_missing_narration_rejected(sb, schema):
    bad = copy.deepcopy(sb)
    del bad["shots"][0]["narration"]
    with pytest.raises(StoryboardError, match="narration"):
        validate(bad, schema)


def test_unknown_character_rejected(sb, schema):
    bad = copy.deepcopy(sb)
    bad["shots"][0]["keyframe"]["characters"] = ["uncle"]
    with pytest.raises(StoryboardError, match="uncle"):
        validate(bad, schema)


def test_duplicate_shot_ids_rejected(sb, schema):
    bad = copy.deepcopy(sb)
    bad["shots"][1]["id"] = bad["shots"][0]["id"]
    with pytest.raises(StoryboardError, match="unique"):
        validate(bad, schema)


def test_shot_count_bounds(sb, schema):
    bad = copy.deepcopy(sb)
    bad["shots"] = bad["shots"][:7]
    with pytest.raises(StoryboardError):
        validate(bad, schema)


def test_reference_shot_must_be_earlier(sb, schema):
    bad = copy.deepcopy(sb)
    bad["shots"][0]["keyframe"]["reference_shot"] = bad["shots"][5]["id"]
    with pytest.raises(StoryboardError, match="earlier shot"):
        validate(bad, schema)
