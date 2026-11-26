# የማያልፍ የለም — Nothing Lasts Forever

A 60–90 second film about my mother's saying «የማያልፍ የለም» ("nothing lasts forever") and the year I spent walking Addis Ababa looking for work after graduating. It is made by a pipeline, not by hand: one file, `storyboard.json`, drives every stage from narration to the final edit.

Built for the 10 Academy "Heritage Short" challenge ([brief](docs/brief.md), [plan](docs/PLAN.md)).

## Run it

```bash
uv sync                      # Python 3.12, pinned by uv
cp .env.example .env         # add GEMINI_API_KEY, CLOUDFLARE_ACCOUNT_ID, CLOUDFLARE_API_TOKEN
uv run heritage film         # or: make film
```

Outputs land in `build/heritage_short_16x9.mp4` and `build/heritage_short_9x16.mp4`. Every model call is appended to `runs.jsonl`. A re-run with an unchanged storyboard makes no model calls.

No API keys are needed to build the film from a fresh clone: every generated artifact is committed under `outputs/`, so `heritage film` makes zero model calls and takes about a minute. Keys are only needed once you change the storyboard and something has to be regenerated. `heritage last-run` shows what the latest run called and reused.

Requirements: [uv](https://docs.astral.sh/uv/), FFmpeg on `PATH`, a font with Ethiopic glyphs (Nyala on Windows, Noto Sans Ethiopic elsewhere). Optional: a Kaggle account with phone verification for the score ([ACE-Step 1.5](https://github.com/ACE-Step/ACE-Step-1.5)) and for Wan 2.2 clips; see [Kaggle jobs](#kaggle-jobs). Without them the film still builds, with placeholder music and slow pan-and-zoom shots.

## Commands

| Command                                              | What it does                                                       |
| ---------------------------------------------------- | ------------------------------------------------------------------ |
| `heritage validate`                                  | Validate `storyboard.json` against `schema/storyboard.schema.json` |
| `heritage smoke`                                     | Call each provider once and log latency                            |
| `heritage narration [-s s03] [--audition Kore,Puck]` | Gemini TTS, one file per shot                                      |
| `heritage translate`                                 | Draft English subtitles from the Amharic for review                |
| `heritage radio`                                     | Narration over placeholder music on black (first user test)        |
| `heritage keyframes [-s s03]`                        | Character sheets, then one keyframe per shot (FLUX on Cloudflare)  |
| `heritage shots-export` / `shots-import DIR`         | Bundle Wan 2.2 jobs for Kaggle, import the clips                   |
| `heritage music-export` / `music-import DIR`         | Bundle the ACE-Step job for a Kaggle GPU, import the candidates    |
| `heritage music`                                     | Same, locally, if `ACESTEP_DIR` points to an ACE-Step install      |
| `heritage assemble`                                  | Edit both aspect ratios from cached artifacts                      |
| `heritage film`                                      | All of the above, end to end                                       |
| `heritage status`                                    | What is current, stale or missing for each shot                    |
| `heritage last-run`                                  | New model calls vs cache hits in the most recent run               |

## Kaggle jobs

GPU stages run on a free Kaggle or Google Colab notebook (the scripts detect which). On Colab, choose a T4 runtime and upload the bundle's files to `/content` instead of attaching a dataset. `heritage music-export` (or `shots-export`) writes a folder under `build/`; upload it as a private Kaggle dataset, attach it to a notebook with **GPU T4** and **Internet** on, run

```python
import os
found = [os.path.join(r, f) for r, _, fs in os.walk("/kaggle/input", followlinks=True) for f in fs]
print("\n".join(found) or "nothing attached under /kaggle/input")
script = next(p for p in found if p.endswith("acestep_music.py"))  # or wan22_i2v.py
exec(open(script).read())
```

then download `results.zip`, unzip it and run `heritage music-import <folder>`. Results are matched by cache key, so a stale result can never be used for a changed storyboard.

## Regenerating one shot

Edit one narration line or keyframe prompt in `storyboard.json` and run `heritage film`. Only that shot's cache key changes, so `runs.jsonl` shows one new model call and cache hits for everything else.

## Cost

Everything runs on free tiers: Gemini API, Cloudflare Workers AI, Kaggle GPUs, a local RTX 4060. Measured latency and list-price equivalents are in [COSTS.md](COSTS.md).

## Documents

[REPORT.md](REPORT.md) ([PDF](REPORT.pdf)) · [DESIGN.md](DESIGN.md) · [ARCHITECTURE.md](ARCHITECTURE.md) · [EXPERIMENTS.md](EXPERIMENTS.md) · [FAILURES.md](FAILURES.md) · [COSTS.md](COSTS.md) · [ETHICS.md](ETHICS.md)
