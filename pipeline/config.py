import os
import shutil
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

STORYBOARD = ROOT / "storyboard.json"
SCHEMA = ROOT / "schema" / "storyboard.schema.json"
OUTPUTS = ROOT / "outputs"
BUILD = ROOT / "build"
RUNS = ROOT / "runs.jsonl"
KAGGLE_DIR = ROOT / "kaggle"

FPS = 24
SIZES = {"horizontal": (1920, 1080), "vertical": (1080, 1920)}
KEYFRAME_SIZE = (1280, 720)
NARRATION_PAD = 0.6
NARRATION_LEAD = 0.3
WAN_SIZE = "1280*704"
WAN_FRAMES = 81

MODELS = {
    "text": os.getenv("GEMINI_TEXT_MODEL") or "gemini-3.8-flash",
    "text_lite": os.getenv("GEMINI_LITE_MODEL") or "gemini-3.5-flash-lite",
    "tts": os.getenv("GEMINI_TTS_MODEL") or "gemini-3.8-flash-tts",
    "tts_fallback": os.getenv("GEMINI_TTS_FALLBACK") or "gemini-3.8-flash-lite-tts",
    "keyframe": os.getenv("CF_KEYFRAME_MODEL") or "@cf/black-forest-labs/flux-2-klein-4b",
    "keyframe_fallback": os.getenv("CF_KEYFRAME_FALLBACK") or "@cf/black-forest-labs/flux-1-schnell",
    "video": "Wan2.2-TI2V-5B",
    "music": "ACE-Step-1.5-turbo",
}


class MissingSecret(RuntimeError):
    pass


def secret(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise MissingSecret(f"{name} is not set; copy .env.example to .env and fill it in")
    return value


def optional_int(name: str) -> int | None:
    value = os.getenv(name)
    return int(value) if value else None


def ethiopic_font() -> Path | None:
    candidates = [
        os.getenv("FONT_ETHIOPIC"),
        "C:/Windows/Fonts/nyala.ttf",
        "C:/Windows/Fonts/ebrima.ttf",
        "/usr/share/fonts/truetype/noto/NotoSansEthiopic-Regular.ttf",
        "/usr/share/fonts/noto/NotoSansEthiopic-Regular.ttf",
        "/Library/Fonts/NotoSansEthiopic-Regular.ttf",
    ]
    for c in candidates:
        if c and Path(c).exists():
            return Path(c)
    return None


def require_tool(name: str) -> str:
    path = shutil.which(name)
    if not path:
        raise RuntimeError(f"{name} not found on PATH")
    return path
