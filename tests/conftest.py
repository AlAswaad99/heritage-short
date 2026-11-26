import json

import pytest

from pipeline import config


@pytest.fixture
def sb():
    return json.loads(config.STORYBOARD.read_text(encoding="utf-8"))


@pytest.fixture
def schema():
    return json.loads(config.SCHEMA.read_text(encoding="utf-8"))
