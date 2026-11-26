"""Kaggle or Colab script: attach or upload build/kaggle_music_job, use a T4 GPU with internet,
run, then download results.zip."""
import json
import os
import shutil
import subprocess
import time
from datetime import UTC, datetime

WORK = "/kaggle/working" if os.path.isdir("/kaggle/working") else "/content"
SEARCH = [d for d in ("/kaggle/input", "/content") if os.path.isdir(d)]
JOB_DIR = next(root for d in SEARCH for root, _, files in os.walk(d, followlinks=True)
               if "music_job.json" in files and "/results" not in root)
OUT = f"{WORK}/results"
ACE = f"{WORK}/ACE-Step-1.5"
RAW = f"{WORK}/raw"

os.makedirs(OUT, exist_ok=True)
os.makedirs(RAW, exist_ok=True)
setup_start = time.perf_counter()
if not os.path.exists(ACE):
    subprocess.run(["git", "clone", "--depth", "1", "https://github.com/ACE-Step/ACE-Step-1.5.git", ACE], check=True)
subprocess.run(["pip", "install", "-q", "uv"], check=True)
subprocess.run(["uv", "sync"], cwd=ACE, check=True)
setup_s = round(time.perf_counter() - setup_start, 1)

job = json.load(open(f"{JOB_DIR}/music_job.json"))
job.update(project_root=ACE, save_dir=RAW)
json.dump(job, open(f"{WORK}/job.json", "w"))
if os.path.abspath(JOB_DIR) != os.path.abspath(WORK):
    shutil.copy(f"{JOB_DIR}/acestep_runner.py", f"{WORK}/acestep_runner.py")

gpu = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"],
                     capture_output=True, text=True).stdout.strip().replace("\n", " | ")
env = {**os.environ, "MPLBACKEND": "Agg"}
proc = subprocess.run(["uv", "run", "--project", ACE, "python", f"{WORK}/acestep_runner.py",
                       f"{WORK}/job.json"], cwd=ACE, capture_output=True, text=True, env=env)
print(proc.stderr[-3000:])
runs = json.loads(proc.stdout.strip().splitlines()[-1]) if proc.returncode == 0 else []
keys = {item["seed"]: item["key"] for item in job["items"]}
finished = datetime.now(UTC).isoformat(timespec="seconds")
results = []
for item in job["items"]:
    r = next((x for x in runs if x["seed"] == item["seed"]), None)
    platform = "kaggle" if WORK.startswith("/kaggle") else "colab"
    rec = {**item, "gpu": gpu, "setup_s": setup_s, "finished_at": finished, "platform": platform}
    if r and r["status"] == "ok":
        name = f"seed{item['seed']}-{keys[item['seed']][:12]}.wav"
        shutil.copy(r["path"], f"{OUT}/{name}")
        rec.update(status="ok", file=name, latency_s=r["latency_s"], thinking=r["thinking"], llm_error=r["llm_error"])
    else:
        rec.update(status="error", latency_s=r["latency_s"] if r else None,
                   error=(r or {}).get("error") or proc.stderr[-1500:])
    results.append(rec)
json.dump(results, open(f"{OUT}/results.json", "w"), indent=2)
print(json.dumps(results, indent=2))
shutil.make_archive(f"{WORK}/results", "zip", OUT)
