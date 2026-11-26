import json
import os
import subprocess
import tempfile
from pathlib import Path

RUNNER = Path(__file__).with_name("acestep_runner.py")


def available() -> bool:
    d = os.getenv("ACESTEP_DIR")
    return bool(d) and Path(d).exists()


def generate(caption: str, bpm: int, key: str, duration: float, seeds: list[int], out_dir: Path) -> list[dict]:
    ace_dir = Path(os.environ["ACESTEP_DIR"]).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    job = {
        "project_root": str(ace_dir), "caption": caption, "bpm": bpm, "key": key,
        "duration": duration, "seeds": seeds, "save_dir": str(out_dir.resolve()),
    }
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump(job, f)
    try:
        proc = subprocess.run(
            ["uv", "run", "--project", str(ace_dir), "python", str(RUNNER), f.name],
            cwd=ace_dir, capture_output=True, text=True, encoding="utf-8",
        )
    finally:
        os.unlink(f.name)
    if proc.returncode != 0:
        raise RuntimeError(f"ACE-Step failed: {proc.stderr[-800:]}")
    return json.loads(proc.stdout.strip().splitlines()[-1])
