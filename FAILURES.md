# Failures

What broke, what I tried, what fixed it. Newest last.

## F1. Gemini TTS moved to the Interactions API (25 Nov)

- **What broke:** the TTS examples I knew used `models.generate_content` with `speech_config`. The current docs for `gemini-3.8-flash-tts` use `client.interactions.create` on API version `v1beta` and need `google-genai >= 2.25.0`.
- **Fix:** `pipeline/providers/gemini.py` uses the Interactions API; the dependency is pinned in `pyproject.toml`.
- **Result:** smoke test 25 Nov, Amharic line synthesised in 10.4 s (`runs.jsonl`, stage `smoke`).

## F2. Wan 2.2 TI2V-5B needs at least 24 GB VRAM (25 Nov)

- **What broke:** the plan ran one Wan clip on my RTX 4060 Laptop (8 GB) as a comparison. The Wan 2.2 README lists at least 24 GB even with `--offload_model --convert_model_dtype --t5_cpu`. A Kaggle T4 has 16 GB.
- **Tried:** the Kaggle bundle (no internet, F9), then Colab's T4 (F10): after fixing three import errors, the process was killed by the OS (exit −9) at 10.9 GB of host RAM out of 12 GB while loading the 11.4 GB T5 encoder for CPU offload. See EXPERIMENTS E7.
- **Outcome:** not resolved on free hardware. Every Wan shot falls back to Ken Burns over its keyframe, so the film never depended on the clip stage, and that fallback is what ships.

## F3. FLUX.2 klein request fields are undocumented on Workers AI (25 Nov)

- **What broke:** the model page shows `multipart/form-data` input but does not name the fields for prompt, seed, size or reference images. FLUX.1 schnell's schema accepts only `prompt` and `steps`, so it is not seedable.
- **Tried:** guessed the multipart fields from the FLUX.2 API (`prompt`, `seed`, `width`, `height`, `input_image_0…`) and probed them in `heritage smoke`.
- **Result:** both calls succeeded (7.6 s without a reference, 11.3 s with one). With the reference, the same clay jebena came back unchanged and only the new cup was added, so reference conditioning works.
- **Fallback:** keyframes still fall back to schnell automatically, with a warning. Schnell images are cached under their own key (see F12), so non-determinism only matters on regeneration.

## F4. `gemini-3.8-flash` returned 503 "high demand" (25 Nov)

- **What broke:** the first smoke-test text call failed with 503, and three more attempts with backoff failed the same way. TTS on the same key worked.
- **Tried:** retries with exponential backoff (4 s, 8 s).
- **Fix:** text calls fall back to `gemini-3.5-flash-lite`, which answered immediately. Both models are logged, so `runs.jsonl` shows which one produced each translation.

## F5. A Gemini TTS call hung for over 10 minutes (25 Nov)

- **What broke:** while narrating all shots, s01–s05 returned in 4–7 s each, then the call for s06 never returned. The client had no request timeout, so the whole stage blocked.
- **Fix:** the Gemini client now uses a 90 s request timeout, and a timeout counts as retryable, so a stuck call is retried with backoff like a 503. Shots already narrated were cache hits on the re-run, so only the missing shots cost quota.
- **Note:** the four voice auditions from experiment 1 are logged under stage `narration` (11:08 UTC) because auditions shared the narration stage label at the time; they now log as `audition`.

## F6. Gemini Flash TTS stopped answering after about 12 calls in a day (25 Nov)

- **What broke:** after the 90 s timeout fix, s09 failed nine times in a row and s10 failed too, while the same lines had worked minutes earlier for other shots. Every failure was a hang, not a 429, so the client could not tell quota from a slow server. About 12 successful `gemini-3.8-flash-tts` calls had been made that day (smoke 1, auditions 4, shots 7).
- **Tried:** waiting and retrying (each retry burnt 90 s); testing one line on `gemini-3.8-flash-lite-tts`, which answered in 5.9 s (logged as stage `probe`).
- **Fix:** narration now falls back to `gemini-3.8-flash-lite-tts` when Flash TTS fails twice or the daily cap `GEMINI_TTS_RPD` is reached. A fallback clip is cached under its own key (model is part of the key), so a later run with Flash quota available regenerates those shots with the main model automatically. s09 and s10 in the radio cut use the Lite model; setting `GEMINI_TTS_RPD=12` made the guard skip straight to the fallback instead of waiting on timeouts.
- **Lesson:** the free tier's daily TTS quota is far smaller than the brief's quota tables suggest, and the API signals it by hanging. A client-side daily cap is the only reliable guard.

## F7. The first keyframes broke the consent boundary and duplicated the author (25 Nov)

- **What broke:** reviewing the first contact sheet, the mother's chin and mouth were visible in her reference sheet, s01 and s10, although her consent covers her hands only; and the author appeared three times in five shots, copied from the turnaround reference sheet.
- **Tried / fixed:** see EXPERIMENTS E3. Reframed the mother as "from the chest down, no face" in her description, sheet and shot prompts, and added "face of the mother" to the negative; replaced the turnaround with a single portrait. Regenerating the two sheets changed their file hashes, which are part of every keyframe's cache key, so all 10 keyframes regenerated automatically.
- **Check:** every keyframe was reviewed by eye on a contact sheet before moving to video. No image showing the mother's face was used in any cut.

## F8. Not enough disk for a local ACE-Step install (25 Nov)

- **What broke:** the plan ran ACE-Step 1.5 on the local RTX 4060. Its core models are about 10 GB and its PyTorch 2.7 CUDA environment about 5 GB, but E: had 12 GB free and C: 11 GB. A split install would have left about 2 GB on E:, enough for one failed render to fill the disk the day before the deadline.
- **Fix:** moved the music stage to Kaggle like the Wan stage: `heritage music-export` writes a job bundle (job, runner, Kaggle script), the notebook installs ACE-Step in its own environment and generates the candidates on a T4, and `heritage music-import` brings them back by cache key and logs each one with GPU name, setup time and generation time.
- **Side benefit:** on Windows the LM planner's default vLLM backend would likely not have worked; on Kaggle the runner uses the plain PyTorch backend and falls back to DiT-only generation if the planner fails, and records which happened.

## F9. Kaggle notebook had no internet (25 Nov)

- **What broke:** the music job reached Kaggle but `git clone https://github.com/ACE-Step/ACE-Step-1.5.git` failed with "Could not resolve host: github.com", although the notebook's Internet toggle was on. The first attempt failed earlier with `StopIteration`: the attached dataset was not found by a recursive `glob`, which I replaced with `os.walk(..., followlinks=True)` and a printout of everything attached.
- **Tried:** restarting the session after enabling Internet; checking the account's phone verification. Neither gave the session DNS. A VPN on my machine cannot help, since the notebook's network is Kaggle's.
- **Fix:** made `kaggle/acestep_music.py` run on either Kaggle or Google Colab (first Colab run then stopped with `SameFileError`, because files uploaded to `/content` are already in the working folder; the copy is now skipped in that case). The next run installed ACE-Step but every seed failed on import: Colab exports `MPLBACKEND=module://matplotlib_inline.backend_inline`, which ACE-Step's own matplotlib rejects. The runner subprocess now gets `MPLBACKEND=Agg` (it picks `/kaggle/working` or `/content` and searches both input locations), and ran the music job on a Colab T4, which has internet by default.
- **Also noticed:** Kaggle's image now runs Python 3.13, outside ACE-Step's supported 3.11–3.12; `uv sync` provisions its own Python 3.12, so the job does not depend on the notebook's Python.

## F10. Wan 2.2 on Colab: NumPy pin breaks JAX at import (25 Nov)

- **What broke:** setup succeeded on a Colab T4 (Wan cloned, requirements installed without flash-attn, about 34 GB of weights downloaded in about 17 minutes), but both jobs failed within seconds: `diffusers` probes for Flax at import, Flax imports Colab's preinstalled JAX, and JAX needs NumPy 2 while Wan's requirements had installed an older NumPy (`AttributeError: module 'numpy.dtypes' has no attribute 'StringDType'`).
- **Fix:** Wan uses neither JAX nor Flax, so the job subprocess now runs with `USE_FLAX=0 USE_JAX=0 USE_TF=0 USE_TORCH=1`, which makes `diffusers` and `transformers` skip those backends instead of downgrading or uninstalling packages.
- **Next failure:** with JAX out of the way, `import wan` failed on `ModuleNotFoundError: No module named 'decord'`. Wan's package imports every pipeline at startup, including speech-to-video, whose `decord` dependency has no build for Colab's Python 3.13. Image-to-video never uses it, so the job script now wraps Wan's optional pipeline imports in `try/except ImportError` (printing what it skipped) and only the text-image-to-video pipeline is required.
- **Final failure:** the process was then killed silently after 39–62 s. With exit codes recorded and peak memory measured, it was `exit -9` at 10.9 GB peak RAM on a 12 GB, swap-less Colab host: an out-of-memory kill during weight loading, not a GPU limit. Stopped here; see EXPERIMENTS E7.

## F11. Hands could not be fixed in close-up, so the bookends were redesigned (26 Nov)

- **What broke:** user test 2 testers saw wrong finger counts on my mother's and my hands in the coffee close-ups (s01, s10).
- **Tried:**
  1. Explicit anatomy in the prompt, with three seeds per shot (E13): two of six candidates broke the mother's consent framing, and the kept ones still had wrong fingers by my own check after re-render ("they got even worse").
  2. Edit-only redraws of the tested images with `keyframe.reference_image`, "keep everything the same, only correct the hands", three seeds per shot: the images barely changed and none had correct hands.
- **Fix:** changed the shot design instead of fighting the model. Both bookends became wide two-person shots in the same home coffee corner, where hands are small: in s01 my mother pours for me while I sit hunched; in s10 I, in a navy suit, pour for her and we both smile. Showing her full-figure needed new consent and a generic non-likeness character (ETHICS.md, 26 Nov). See EXPERIMENTS E14.
- **Lesson:** after three failed rounds on a known weak spot of image models, redesigning the shot was faster and better for the story than more prompting.

## F12. A code review found two silent cache bugs (26 Nov)

- **What broke:** nothing visible, which is why it mattered. Reviewing the code before submission found two ways the cache could hand the editor the wrong image without saying so:
  1. When FLUX.2 klein failed, the schnell fallback image was saved under klein's cache key. A later run would reuse it as if klein had made it, even though schnell takes no seed and no reference images, so the character could drift with nothing in the log to show why. (No shipped keyframe was affected: `runs.jsonl` shows schnell only ever ran in the smoke test.)
  2. `heritage assemble` and `heritage status` read the newest keyframe from `outputs/manifest.json` without checking that its key still matched the storyboard. After editing a prompt, `assemble` would cut the old image and `status` would still say `ok`. (`heritage film` was safe, because it regenerates first.)
- **Fix:** the model is now part of each keyframe key, so a fallback image lives under its own key and the hit log names the model that made it. A new `keyframes.current()` recomputes a shot's key from the storyboard; `assemble` refuses a keyframe that does not match, and `status` shows it as `stale`.
- **Proof:** `tests/test_regeneration.py` runs the keyframe stage against a fake image model and checks that an unchanged re-run makes no calls, one prompt edit makes exactly one, and a fallback image is cached and reused under its own key. Two of its three tests fail on the old code. A manual check in a clean clone showed s03 as `stale` after a seed change, with `assemble` refusing to cut it.
- **Lesson:** a cache that is right on the happy path can still be wrong on the fallback path. Bugs there stay silent until a test exercises the fallback on purpose.
