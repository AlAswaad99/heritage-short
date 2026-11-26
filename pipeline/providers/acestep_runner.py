"""Runs inside the ACE-Step-1.5 environment; prints one JSON line of results."""
import json
import sys
import time

from acestep.handler import AceStepHandler
from acestep.inference import GenerationConfig, GenerationParams, generate_music
from acestep.llm_inference import LLMHandler


def load_llm(root: str, backend: str):
    try:
        llm = LLMHandler()
        llm.initialize(checkpoint_dir=f"{root}/checkpoints", lm_model_path="acestep-5Hz-lm-0.6B",
                       backend=backend, device="cuda", offload_to_cpu=True)
        return llm, None
    except Exception as e:
        return LLMHandler(), f"{type(e).__name__}: {e}"[:300]


def main(job_path: str) -> None:
    job = json.load(open(job_path, encoding="utf-8"))
    root = job["project_root"]
    dit = AceStepHandler()
    dit.initialize_service(project_root=root, config_path="acestep-v15-turbo", device="cuda")
    llm, llm_error = load_llm(root, job.get("backend", "pt")) if job.get("thinking", True) else (LLMHandler(), "off")
    thinking = llm_error is None
    results = []
    for seed in job["seeds"]:
        params = GenerationParams(caption=job["caption"], lyrics="[Instrumental]", instrumental=True,
                                  bpm=job["bpm"], keyscale=job["key"], duration=job["duration"],
                                  seed=seed, inference_steps=8, shift=3.0, thinking=thinking)
        cfg = GenerationConfig(batch_size=1, use_random_seed=False, seeds=[seed], audio_format="wav")
        start = time.perf_counter()
        out = generate_music(dit, llm, params, cfg, save_dir=job["save_dir"])
        rec = {"seed": seed, "latency_s": round(time.perf_counter() - start, 3), "thinking": thinking,
               "llm_error": llm_error}
        if out.success:
            rec.update(status="ok", path=out.audios[0]["path"])
        else:
            rec.update(status="error", error=str(out.error)[:500])
        results.append(rec)
    print(json.dumps(results))


if __name__ == "__main__":
    main(sys.argv[1])
