import json
import math
import shutil
from pathlib import Path

from .. import cache, config, ffmpeg, runlog
from ..providers import acestep

STAGE = "music"
JOB_DIR = config.BUILD / "kaggle_music_job"


def key_for(sb: dict, seed: int, seconds: float) -> str:
    m = sb["music"]
    return cache.key({"caption": m["caption"], "bpm": m["bpm"], "key": m["key"], "seed": seed,
                      "duration": seconds, "model": config.MODELS["music"]})


def target_seconds(total: float) -> float:
    return float(min(max(math.ceil((total + 2) / 10) * 10, 10), 600))


def _params(sb: dict, seconds: float) -> dict:
    m = sb["music"]
    return {"caption": m["caption"], "bpm": m["bpm"], "key": m["key"], "duration": seconds}


def _record(sb: dict, seconds: float, seed: int, k: str, r: dict, source: str) -> None:
    params = {**_params(sb, seconds), "source": source, "gpu": r.get("gpu"), "thinking": r.get("thinking"),
              "setup_s": r.get("setup_s")}
    rec = {"ts": r.get("finished_at") or runlog._now(), "run_id": runlog.RUN_ID, "stage": STAGE,
           "shot": f"seed{seed}", "model": config.MODELS["music"], "params": params, "seed": seed,
           "cache_key": k, "cache_hit": False, "attempt": 1, "status": r["status"], "latency_s": r.get("latency_s"),
           "units": {"gpu_seconds": r.get("latency_s"), "audio_seconds": seconds}, "cost_usd": 0.0}
    if r["status"] != "ok":
        rec["error"] = r.get("error")
    elif r.get("llm_error"):
        rec["error"] = f"planner skipped: {r['llm_error']}"
    runlog.write(rec)


def pending(sb: dict, total: float) -> list[dict]:
    seconds = target_seconds(total)
    manifest = cache.Manifest()
    missing = []
    for seed in sb["music"]["seeds"]:
        k = key_for(sb, seed, seconds)
        out = cache.artifact(STAGE, f"seed{seed}", k, "wav")
        if out.exists():
            runlog.hit(STAGE, config.MODELS["music"], shot=f"seed{seed}", key=k)
            manifest.put(STAGE, f"seed{seed}", k, out, model=config.MODELS["music"])
        else:
            missing.append({"seed": seed, "key": k})
    return missing


def run(sb: dict, total: float) -> dict[int, Path]:
    seconds = target_seconds(total)
    missing = pending(sb, total)
    if missing:
        if not acestep.available():
            raise RuntimeError("ACESTEP_DIR is not set; use `heritage music-export` to run on Kaggle")
        m = sb["music"]
        generated = acestep.generate(m["caption"], m["bpm"], m["key"], seconds, [x["seed"] for x in missing],
                                     config.BUILD / "acestep")
        by_seed = {g["seed"]: g for g in generated}
        manifest = cache.Manifest()
        for item in missing:
            g = by_seed.get(item["seed"], {"status": "error", "error": "no result"})
            _record(sb, seconds, item["seed"], item["key"], g, "local")
            if g["status"] == "ok":
                out = cache.artifact(STAGE, f"seed{item['seed']}", item["key"], "wav")
                out.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(g["path"], out)
                manifest.put(STAGE, f"seed{item['seed']}", item["key"], out, model=config.MODELS["music"])
    return candidates(sb, total)


def export(sb: dict, total: float) -> Path | None:
    missing = pending(sb, total)
    if not missing:
        return None
    shutil.rmtree(JOB_DIR, ignore_errors=True)
    JOB_DIR.mkdir(parents=True)
    job = {**_params(sb, target_seconds(total)), "seeds": [x["seed"] for x in missing], "items": missing,
           "thinking": True, "backend": "pt"}
    (JOB_DIR / "music_job.json").write_text(json.dumps(job, indent=2, ensure_ascii=False), encoding="utf-8")
    shutil.copy(Path(acestep.RUNNER), JOB_DIR / "acestep_runner.py")
    shutil.copy(config.KAGGLE_DIR / "acestep_music.py", JOB_DIR / "acestep_music.py")
    return JOB_DIR


def import_results(sb: dict, total: float, results_dir: Path) -> list[int]:
    seconds = target_seconds(total)
    expected = {x["seed"]: x["key"] for x in pending(sb, total)}
    manifest = cache.Manifest()
    imported = []
    for r in json.loads((results_dir / "results.json").read_text(encoding="utf-8")):
        if expected.get(r["seed"]) != r["key"]:
            continue
        _record(sb, seconds, r["seed"], r["key"], r, r.get("platform", "remote"))
        if r["status"] == "ok":
            out = cache.artifact(STAGE, f"seed{r['seed']}", r["key"], "wav")
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(results_dir / r["file"], out)
            manifest.put(STAGE, f"seed{r['seed']}", r["key"], out, model=config.MODELS["music"])
            imported.append(r["seed"])
    return imported


def candidates(sb: dict, total: float) -> dict[int, Path]:
    seconds = target_seconds(total)
    found = {}
    for seed in sb["music"]["seeds"]:
        out = cache.artifact(STAGE, f"seed{seed}", key_for(sb, seed, seconds), "wav")
        if out.exists():
            found[seed] = out
    return found


def chosen_or_placeholder(sb: dict, total: float) -> tuple[Path, bool]:
    seed = sb["music"]["chosen_seed"]
    if seed is not None:
        out = cache.artifact(STAGE, f"seed{seed}", key_for(sb, seed, target_seconds(total)), "wav")
        if out.exists():
            return out, False
    out = config.BUILD / "placeholder_music.wav"
    out.parent.mkdir(parents=True, exist_ok=True)
    ffmpeg.run(ffmpeg.placeholder_music(out, total + 1))
    return out, True
