# Architecture

## The contract

`storyboard.json` is the only input every stage reads. It is validated against `schema/storyboard.schema.json` (JSON Schema 2020-12, `additionalProperties: false` throughout) plus a few cross-field checks in `pipeline/storyboard.py` (unique shot ids, known characters, music cues pointing at real shots). An invalid storyboard stops the run before any model is called.

## Stages

```
storyboard.json ──► narration  (Gemini TTS)           outputs/narration/<shot>-<key>.wav
                ├─► keyframes  (FLUX.2 klein / schnell) outputs/characters/, outputs/keyframes/
                │      └─► shots (Wan 2.2 on Kaggle)    outputs/shots/<shot>-<key>.mp4   (git-ignored)
                ├─► music      (ACE-Step 1.5, local)    outputs/music/seed<N>-<key>.wav
                └─► assemble   (FFmpeg)                 build/heritage_short_{16x9,9x16}.mp4
```

| Stage | Reads | Writes | Fallback |
| --- | --- | --- | --- |
| narration | `narration.am` / `tts_text`, `voice` | one WAV per shot | none; quota guard stops cleanly |
| keyframes | `characters`, `style`, `keyframe` | character sheets, one PNG per shot | klein → schnell (no reference image) |
| shots | keyframe file, `motion` | job bundle, then imported clips | Ken Burns over the keyframe |
| music | `music` | one WAV per seed (Kaggle or local) | synthesised placeholder drone |
| assemble | timeline + all of the above | both aspect ratios | black frame if a keyframe is missing |

Shot length is driven by narration: `max(duration_hint, narration + 0.3 s lead + 0.6 s pad)`. Subtitles are timed to each shot's narration file, so no speech alignment model is needed.

## Caching

Every artifact's file name contains a SHA-256 of exactly the inputs that affect it:

- narration: transcript, voice, style, model
- character sheet: prompt, seed, model
- keyframe: prompt (including style block and character descriptions), seed, size, model, **hashes of the character sheet files**
- clip: **hash of the keyframe file**, motion prompt, seed, size, frame count, model
- music: caption, bpm, key, seed, duration, model

If the file exists, the stage logs a cache hit and moves on. Changing one shot's narration changes only that shot's narration key; changing a character description changes the character sheet, which cascades to the keyframes and clips that use it. `outputs/manifest.json` records the latest artifact and the model that produced it (used for the end-card credits), but assembly never trusts it blindly: it recomputes each shot's key from the storyboard and refuses to cut a keyframe that no longer matches, and `heritage status` shows such a shot as `stale`. `tests/test_cache.py` checks the invalidation rules and `tests/test_regeneration.py` runs the keyframe stage against a fake provider to check that one prompt edit makes exactly one new call.

## Failure handling

- `pipeline/retry.py`: three attempts with exponential backoff on HTTP 429/5xx, honouring `Retry-After`; each attempt is its own `runs.jsonl` line.
- A client-side rate limiter keeps Gemini under `GEMINI_RPM`; `GEMINI_TTS_RPD` / `GEMINI_TEXT_RPD` stop the run before the free daily quota is exhausted (counted from `runs.jsonl`, reset at midnight Pacific).
- Keyframes fall back from FLUX.2 klein to FLUX.1 schnell on any non-retryable error, with a warning. Schnell takes no seed or reference images, so its output is cached under its own key (the model is part of the key) and is never mistaken for a klein image on a later run.
- Missing clips, music or keyframes degrade to Ken Burns, placeholder music or black, so a stranger without GPU access still gets a film.

## Logging

`runs.jsonl`: one line per model call or cache hit with `ts, run_id, stage, shot, model, params, seed, cache_key, cache_hit, attempt, status, latency_s, units, cost_usd, error`. Kaggle jobs are logged on import from the notebook's `results.json` with GPU name and wall-clock seconds.

## Remote GPU jobs

Wan 2.2 needs more VRAM than the local GPU has. `heritage shots-export` writes `build/kaggle_job/` (jobs, keyframes, `wan22_i2v.py`); it is uploaded as a Kaggle dataset and run on GPU T4 ×2; the downloaded `results/` folder is imported with `heritage shots-import`. Clips are matched to shots by cache key, so a stale clip can never be used for a changed keyframe.

## ACE-Step

ACE-Step 1.5 pins its own dependencies (torch, nano-vLLM), so it never enters this project's environment. `pipeline/providers/acestep_runner.py` runs inside ACE-Step's own uv environment and prints JSON. It normally runs on Kaggle (`heritage music-export` → `kaggle/acestep_music.py` → `heritage music-import`) because the models (~10 GB) and PyTorch (~5 GB) did not fit on the local disks; `heritage music` runs the same runner locally when `ACESTEP_DIR` is set. The runner loads the LM planner with the plain PyTorch backend and falls back to DiT-only generation if the planner cannot load, recording which mode was used. Score length is rounded up to the next 10 s so small timing edits do not invalidate the candidates; assembly trims and fades it to the film.
