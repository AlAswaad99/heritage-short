"""Kaggle or Colab script: attach or upload build/kaggle_job, use a GPU with internet, run, download results.zip."""
import json
import os
import shutil
import subprocess
import time
from datetime import UTC, datetime

WORK = "/kaggle/working" if os.path.isdir("/kaggle/working") else "/content"
SEARCH = [d for d in ("/kaggle/input", "/content") if os.path.isdir(d)]
JOB = next(root for d in SEARCH for root, _, files in os.walk(d, followlinks=True)
           if "jobs.json" in files and "/results" not in root and "Wan2.2" not in root)
IMAGES = f"{JOB}/images" if os.path.isdir(f"{JOB}/images") else JOB
OUT = f"{WORK}/results"
WAN = f"{WORK}/Wan2.2"
CKPT = f"{WORK}/Wan2.2-TI2V-5B"
PLATFORM = "kaggle" if WORK.startswith("/kaggle") else "colab"
os.makedirs(OUT, exist_ok=True)

setup_start = time.perf_counter()
if not os.path.exists(WAN):
    subprocess.run(["git", "clone", "--depth", "1", "https://github.com/Wan-Video/Wan2.2.git", WAN], check=True)
    reqs = [line for line in open(f"{WAN}/requirements.txt") if "flash_attn" not in line and line.strip()]
    open(f"{WORK}/wan_requirements.txt", "w").writelines(reqs)
    subprocess.run(["pip", "install", "-q", "-r", f"{WORK}/wan_requirements.txt"], check=True)
init = f"{WAN}/wan/__init__.py"
lines = open(init).read().splitlines()
patched = [f"try:\n    {line}\nexcept ImportError as _e:\n    print('wan: skipped', {line!r}, _e)"
           if line.startswith("from .") and "textimage2video" not in line and "configs" not in line else line
           for line in lines]
open(init, "w").write("\n".join(patched) + "\n")
if not os.path.exists(f"{CKPT}/config.json"):
    from huggingface_hub import snapshot_download
    snapshot_download("Wan-AI/Wan2.2-TI2V-5B", local_dir=CKPT)
setup_s = round(time.perf_counter() - setup_start, 1)

gpu = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"],
                     capture_output=True, text=True).stdout.strip().replace("\n", " | ")
env = {**os.environ, "MPLBACKEND": "Agg", "PYTORCH_CUDA_ALLOC_CONF": "expandable_segments:True",
       "USE_FLAX": "0", "USE_JAX": "0", "USE_TF": "0", "USE_TORCH": "1"}
jobs = json.load(open(f"{JOB}/jobs.json"))
results = []
for job in jobs:
    out_file = f"{job['shot']}-{job['key'][:12]}.mp4"
    cmd = ["python", "generate.py", "--task", "ti2v-5B", "--size", job["size"], "--ckpt_dir", CKPT,
           "--offload_model", "True", "--convert_model_dtype", "--t5_cpu",
           "--image", f"{IMAGES}/{job['image']}", "--prompt", job["prompt"],
           "--base_seed", str(job["seed"]), "--frame_num", str(job["frame_num"]),
           "--save_file", f"{OUT}/{out_file}"]
    start = time.perf_counter()
    try:
        proc = subprocess.run(cmd, cwd=WAN, capture_output=True, text=True, env=env, timeout=3600)
        stderr = f"exit {proc.returncode}\n{proc.stdout[-1500:]}\n{proc.stderr}"
        code = proc.returncode
    except subprocess.TimeoutExpired as e:
        stderr, code = f"timeout after 3600 s\n{(e.stderr or b'')[-1500:]}", -1
    latency = round(time.perf_counter() - start, 1)
    ok = code == 0 and os.path.exists(f"{OUT}/{out_file}")
    results.append({**job, "file": out_file, "status": "ok" if ok else "error", "latency_s": latency,
                    "gpu": gpu, "platform": PLATFORM, "setup_s": setup_s,
                    "finished_at": datetime.now(UTC).isoformat(timespec="seconds"),
                    "error": None if ok else str(stderr)[-1500:]})
    json.dump(results, open(f"{OUT}/results.json", "w"), indent=2)
    print(job["shot"], results[-1]["status"], latency, "s")
    if not ok:
        print(str(stderr)[-3000:])

shutil.make_archive(f"{WORK}/results", "zip", OUT)
