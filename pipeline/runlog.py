import json
import time
import uuid
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta, timezone

from . import config

RUN_ID = uuid.uuid4().hex[:8]


def _now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def write(rec: dict) -> None:
    with open(config.RUNS, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")


@contextmanager
def call(stage: str, model: str, *, shot=None, params=None, seed=None, key=None, attempt=1):
    rec = {
        "ts": _now(), "run_id": RUN_ID, "stage": stage, "shot": shot, "model": model,
        "params": params or {}, "seed": seed, "cache_key": key, "cache_hit": False,
        "attempt": attempt, "status": "ok", "units": {}, "cost_usd": 0.0,
    }
    start = time.perf_counter()
    try:
        yield rec
    except Exception as e:
        rec["status"] = "error"
        rec["error"] = f"{type(e).__name__}: {e}"[:500]
        raise
    finally:
        rec["latency_s"] = round(time.perf_counter() - start, 3)
        write(rec)


def hit(stage: str, model: str, *, shot=None, key=None) -> None:
    write({
        "ts": _now(), "run_id": RUN_ID, "stage": stage, "shot": shot, "model": model,
        "cache_key": key, "cache_hit": True, "status": "ok", "latency_s": 0.0, "cost_usd": 0.0,
    })


def calls_today(model: str) -> int:
    if not config.RUNS.exists():
        return 0
    pacific = timezone(timedelta(hours=-8))
    day_start = datetime.now(pacific).replace(hour=0, minute=0, second=0, microsecond=0)
    n = 0
    for line in config.RUNS.read_text(encoding="utf-8").splitlines():
        rec = json.loads(line)
        if rec.get("model") != model or rec.get("cache_hit"):
            continue
        if datetime.fromisoformat(rec["ts"]) >= day_start:
            n += 1
    return n
