import hashlib
import json
from pathlib import Path

from . import config


def key(obj) -> str:
    blob = json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


def file_hash(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def artifact(stage: str, item: str, k: str, ext: str, root: Path | None = None) -> Path:
    return (root or config.OUTPUTS) / stage / f"{item}-{k[:12]}.{ext}"


class Manifest:
    def __init__(self, path: Path | None = None):
        self.path = path or config.OUTPUTS / "manifest.json"
        self.data = json.loads(self.path.read_text(encoding="utf-8")) if self.path.exists() else {}

    def put(self, stage: str, item: str, k: str, path: Path, **extra) -> None:
        rel = Path(path).resolve().relative_to(config.ROOT).as_posix()
        self.data.setdefault(stage, {})[item] = {"key": k, "path": rel, **extra}
        self.save()

    def get(self, stage: str, item: str) -> dict | None:
        entry = self.data.get(stage, {}).get(item)
        if entry and (config.ROOT / entry["path"]).exists():
            return entry
        return None

    def path_of(self, stage: str, item: str) -> Path | None:
        entry = self.get(stage, item)
        return config.ROOT / entry["path"] if entry else None

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.data, indent=2, ensure_ascii=False, sort_keys=True), encoding="utf-8")
