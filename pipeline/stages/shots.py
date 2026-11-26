import json
import shutil
from pathlib import Path

from .. import cache, config, runlog
from . import keyframes

STAGE = "shots"
JOB_DIR = config.BUILD / "kaggle_job"


def key_for(shot: dict, keyframe_hash: str) -> str:
    return cache.key({
        "keyframe": keyframe_hash, "prompt": shot["motion"]["prompt"], "seed": shot["motion"].get("seed", 0),
        "size": config.WAN_SIZE, "frames": config.WAN_FRAMES, "model": config.MODELS["video"],
    })


def pending(sb: dict, shot_ids: list[str] | None = None) -> list[dict]:
    manifest = cache.Manifest()
    jobs = []
    for shot in [s for s in sb["shots"] if not shot_ids or s["id"] in shot_ids]:
        if shot["motion"]["backend"] != "wan":
            continue
        keyframe = keyframes.current(sb, shot)
        if not keyframe:
            continue
        k = key_for(shot, cache.file_hash(keyframe))
        out = cache.artifact(STAGE, shot["id"], k, "mp4")
        if out.exists():
            runlog.hit(STAGE, config.MODELS["video"], shot=shot["id"], key=k)
            manifest.put(STAGE, shot["id"], k, out, model=config.MODELS["video"])
            continue
        jobs.append({
            "shot": shot["id"], "key": k, "image": f"{shot['id']}.png", "prompt": shot["motion"]["prompt"],
            "seed": shot["motion"].get("seed", 0), "size": config.WAN_SIZE, "frame_num": config.WAN_FRAMES,
            "keyframe": keyframe,
        })
    return jobs


def export(sb: dict, shot_ids: list[str] | None = None) -> Path | None:
    jobs = pending(sb, shot_ids)
    if not jobs:
        return None
    shutil.rmtree(JOB_DIR, ignore_errors=True)
    (JOB_DIR / "images").mkdir(parents=True)
    for job in jobs:
        shutil.copy(job.pop("keyframe"), JOB_DIR / "images" / job["image"])
    (JOB_DIR / "jobs.json").write_text(json.dumps(jobs, indent=2), encoding="utf-8")
    shutil.copy(config.KAGGLE_DIR / "wan22_i2v.py", JOB_DIR / "wan22_i2v.py")
    return JOB_DIR


def import_results(results_dir: Path) -> list[str]:
    manifest = cache.Manifest()
    results = json.loads((results_dir / "results.json").read_text(encoding="utf-8"))
    imported = []
    for r in results:
        params = {"size": r.get("size"), "frame_num": r.get("frame_num"), "gpu": r.get("gpu"),
                  "source": r.get("platform", "remote"), "setup_s": r.get("setup_s")}
        rec = {
            "ts": r.get("finished_at"), "run_id": runlog.RUN_ID, "stage": STAGE, "shot": r["shot"],
            "model": config.MODELS["video"], "params": params, "seed": r.get("seed"), "cache_key": r["key"],
            "cache_hit": False, "attempt": 1, "status": r["status"], "latency_s": r.get("latency_s"),
            "units": {"gpu_seconds": r.get("latency_s")}, "cost_usd": 0.0,
        }
        if r["status"] != "ok":
            rec["error"] = r.get("error")
        runlog.write(rec)
        if r["status"] == "ok":
            out = cache.artifact(STAGE, r["shot"], r["key"], "mp4")
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(results_dir / r["file"], out)
            manifest.put(STAGE, r["shot"], r["key"], out, model=config.MODELS["video"])
            imported.append(r["shot"])
    return imported


def current(sb: dict, shot: dict) -> Path | None:
    keyframe = keyframes.current(sb, shot)
    if shot["motion"]["backend"] != "wan" or not keyframe:
        return None
    out = cache.artifact(STAGE, shot["id"], key_for(shot, cache.file_hash(keyframe)), "mp4")
    return out if out.exists() else None
