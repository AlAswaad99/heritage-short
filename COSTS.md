# Costs

Everything ran on free tiers, so `cost_usd` in `runs.jsonl` is 0 throughout. This file records what the free tiers allowed, what each stage measured, and what the same work would cost at list price. Figures come from `runs.jsonl` (400 lines by 26 Nov: 121 model calls, 279 cache hits) unless marked otherwise.

## Free-tier limits found

| Provider | What I found | How |
| --- | --- | --- |
| Gemini TTS (`gemini-3.8-flash-tts`) | Stopped answering after about 12 successful calls in a day; it hung instead of returning 429 (FAILURES F5, F6) | 18 calls timed out at 90 s on 25 Nov; `gemini-3.8-flash-lite-tts` on the same key answered in 5.9 s |
| Gemini text (`gemini-3.8-flash`) | 503 "high demand" on the only call; `gemini-3.5-flash-lite` answered at once (F4) | smoke test |
| Cloudflare Workers AI | 10,000 free neurons per day (pricing page, 18 Nov 2026). My heaviest day used about 7,660 (77%) | neurons derived below |
| Kaggle | GPU notebook had no internet, so it was unusable for these jobs (F9) | two sessions |
| Google Colab (free) | T4 with 15 GB VRAM, 12 GB system RAM, no swap; enough for ACE-Step, not for Wan 2.2 (E7) | measured |

## Measured per stage

| Stage | Model / tool | Where | Successful calls | Median latency | Total time | GPU time |
| --- | --- | --- | --- | --- | --- | --- |
| narration | gemini-3.8-flash-tts | Gemini API | 11 (+1 smoke) | 6.1 s | 64 s | – |
| narration | gemini-3.8-flash-lite-tts (fallback) | Gemini API | 2 (+1 probe) | 4.9 s | 10 s | – |
| narration, failed | gemini-3.8-flash-tts | Gemini API | 18 timeouts | 90 s | 27 min waiting | – |
| keyframes | flux-2-klein-4b | Cloudflare | 81 (+2 smoke) | 9.3 s | 14.3 min | – |
| keyframes | flux-1-schnell | Cloudflare | 1 (smoke) | 3.2 s | 3 s | – |
| music | ACE-Step 1.5 turbo | Colab T4 | 3 | 8.2 s | 27 s | 0.5 GPU min generating, plus one-off setup (clone, `uv sync`, ~10 GB of weights) |
| shots | Wan 2.2 TI2V-5B | Colab T4 | 0 | – | about 17 min downloading 34 GB; jobs killed after 39 s and 62 s | none: killed before reaching the GPU (E7) |
| assemble | FFmpeg 9.1 | local CPU | – | – | about 46 s for both aspect ratios | – |

What the numbers say:
- Narration produced 75.5 s of Flash TTS audio and 14.7 s of Lite TTS audio, of which 65.5 s is in the film (the rest is auditions and the smoke test).
- The keyframe count (81) is much higher than the 12 images the film shows (10 shots and 2 portraits). Choosing between candidates and fixing hands, legs, faces and consent framing (EXPERIMENTS E3, E11–E14) is where the image budget went.
- The largest time cost was not generation but **waiting on a provider that hung**: 27 minutes of TTS timeouts against 64 s of successful TTS.

## List-price equivalent

Paid-tier list prices fetched 26 Nov 2026. Cloudflare prices and Gemini text prices were read from the pricing pages directly. The Gemini TTS prices come from a summary of the part of the pricing page that could not be read verbatim, so treat them as approximate.

| Item | Usage | List price | Equivalent |
| --- | --- | --- | --- |
| Gemini Flash TTS audio out | 75.5 s × 25 tokens/s ≈ 1,890 tokens | $9.00 / 1M audio tokens | $0.017 |
| Gemini Flash-Lite TTS audio out | 14.7 s × 25 tokens/s ≈ 370 tokens | $6.00 / 1M audio tokens | $0.002 |
| TTS text in | about 560 characters, a few hundred tokens | $0.50 / 1M tokens | < $0.001 |
| FLUX.2 klein 4B images | 83 images at 1280×720 ≈ 3.5 tiles of 512×512 each, 26.05 neurons per output tile, plus 109 reference images at 5.37 neurons per input tile ≈ 9,660 neurons | $0.011 / 1,000 neurons | $0.106 |
| FLUX.1 schnell | 1 image, about 19 neurons | $0.011 / 1,000 neurons | < $0.001 |
| T4 GPU (ACE-Step on Colab) | about 0.5 min generating; setup not separately timed | not priced: Google Cloud's GPU price page returned no content | – |
| **Total, API calls** | | | **≈ $0.13** |

At list price, the paid APIs for this film cost about thirteen cents. The real constraints were quota behaviour (a TTS tier that hangs after about a dozen calls), memory (Wan needs more host RAM than any free notebook offers) and my own time reviewing candidates, not money.

## Frontier comparison

Not done: no frontier lane (Omni Flash, Nano Banana, Lyria 3.5) was opened for this cohort.
