# Heritage Short — Implementation Plan

Brief: [CHALLENGE.md](CHALLENGE.md) (moves to `docs/brief.md` in the repo).
**Deadline: Thu 26 Nov 2026, 23:59 EAT. Target submission: 20:00.**

Status: all decisions settled (grilling Q1–Q43). Scaffolded 25 Nov.

Changes after API research (25 Nov):

- ACE-Step 1.5 runs in its own uv project (`ACESTEP_DIR`) via a subprocess runner, instead of a `gpu` extra in this project.
- Wan 2.2 TI2V-5B needs ≥ 24 GB VRAM even with offload, so the local 4060 run (experiment 7) is expected to fail and Kaggle T4 (16 GB) is at risk; Ken Burns fallback covers every Wan shot (FAILURES.md F2).
- Gemini TTS uses the Interactions API (`gemini-3.8-flash-tts`); Flash-Lite is `gemini-3.5-flash-lite`.

---

## 1. Story, consent, audience

| Decision | Choice                                                                                                                                                                         |
| -------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Subject  | Mom's saying «የማያልፍ የለም» ("nothing lasts forever") and the author's job search of almost a year after graduating                                                               |
| Mom      | Hands and silhouettes only, never a face, never voiced; her saying is quoted by the narrator                                                                                   |
| Author   | Stylised young graduate, loose resemblance, one signature item (worn backpack) in every shot; no photo reference sent to any endpoint                                          |
| Voice    | First-person narration ("My mother always said…") by one generic Gemini TTS voice. No voice cloning                                                                            |
| Consent  | Mom, 25 Nov 2026, Telegram: «ችግር የለውም ልጄ። መብትህ።» ("No problem, my child. It's your right."). Covers her story, her saying, her hands. Author self-consent. Both in `ETHICS.md` |
| Privacy  | City named (Addis Ababa); company not named, no logos; transport hardship kept                                                                                                 |
| Audience | Family on Telegram (primary); public YouTube viewers (secondary)                                                                                                               |
| Intent   | Family feel the hard months were seen and hear Mom's saying as what carried the author through. For strangers: anyone stuck job-hunting hears that it passes                   |
| Language | Amharic narration, English subtitles                                                                                                                                           |

## 2. Scope

- Floor-first: Ken Burns over keyframes for every shot. Wan 2.2 motion only on the 3–4 key shots.
- Ceiling (one item): TTS stress test of 3 lines in Afaan Oromo, Tigrinya and Somali, scored 1–5 by native speakers, failures documented. Fallback: `heritage new <name>` scaffolding command.

## 3. Stack and environment

| Item        | Choice                                                                                                                          |
| ----------- | ------------------------------------------------------------------------------------------------------------------------------- |
| Runtime     | Python 3.12 pinned with uv (system Python 3.15 lacks torch wheels)                                                              |
| Entry point | Typer CLI: `uv run heritage film`, plus a thin `Makefile` so `make film` works on Linux/macOS                                   |
| Heavy deps  | Optional extra: `uv sync --extra gpu` (torch, ACE-Step)                                                                         |
| Secrets     | `.env` (git-ignored), `.env.example` committed: `GEMINI_API_KEY`, `CLOUDFLARE_ACCOUNT_ID`, `CLOUDFLARE_API_TOKEN`, Kaggle token |
| Local tools | FFmpeg 9.1 (winget), RTX 4060 Laptop 8 GB                                                                                       |

## 4. Repository layout

```
README.md  Makefile  pyproject.toml  .env.example  storyboard.json  runs.jsonl
schema/storyboard.schema.json
pipeline/
  cli.py  storyboard.py  cache.py  runlog.py
  providers/  gemini.py  cloudflare.py  kaggle_bundle.py  acestep.py
  stages/     script.py  keyframes.py  shots.py  music.py  narration.py  assemble.py
kaggle/        wan22_i2v.ipynb
tests/         schema, cache-key stability, single-shot invalidation, ffmpeg command building
outputs/       keyframes, narration, music, manifest.json (videos git-ignored)
docs/brief.md
DESIGN.md  ARCHITECTURE.md  EXPERIMENTS.md  FAILURES.md  COSTS.md  ETHICS.md  REPORT.md
```

Code comments: minimal, one short line only where the why is non-obvious.

## 5. The contract: `storyboard.json`

- Top level: `meta` (title, language, audience, intent), `style` (style block, negative prompt), `characters[]` (description, reference image, seed), `voice` (name, style instruction), `music` (caption, bpm, key, cues with timestamps, chosen candidate).
- `shots[]`: `id`, `reason`, `beat`, `shot_size`, `duration_hint`, `keyframe` (prompt, characters, seed), `motion` (prompt, backend, Ken Burns direction), `narration` (`am`, `en`, optional `pronunciation_hint`), `crop_x`, `vertical` (`crop` | `blurfill`).
- JSON Schema with `additionalProperties: false`, validated before every run.
- Shot length = max(narration audio + 0.6 s, `duration_hint`).
- 8–12 shots, 60–90 s total.

## 6. Caching, retries, logging

- Cache key: sha256 of only the inputs that affect an output (relevant storyboard fields, model id, params, seed, upstream artifact hashes).
- Path: `outputs/<stage>/<shot>-<hash8>.<ext>`; `outputs/manifest.json` maps shot to current artifact.
- Retries: 3 with exponential backoff on 429/5xx, then per-shot fallback (Ken Burns for clips, placeholder for keyframes), logged.
- `runs.jsonl`: one line per model call: timestamp, stage, shot, model, params, seed, latency, est. cost, cache_hit, status, error.

## 7. Stages

| Stage     | Model / tool                               | Where                                                                                                  | Notes                                                                                                                                    |
| --------- | ------------------------------------------ | ------------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------- |
| script    | Gemini Flash                               | API                                                                                                    | Drafts storyboard and English translation; human reviews and locks                                                                       |
| narration | Gemini TTS                                 | API                                                                                                    | One call per shot; 3 voices auditioned; style instruction                                                                                |
| keyframes | FLUX.2 klein (ref image), schnell fallback | Cloudflare Workers AI                                                                                  | Character/style sheet first; subject centred                                                                                             |
| shots     | Wan 2.2 TI2V-5B                            | Kaggle 2×T4 via job bundle (export → run notebook → import by hash); one local 4060 run for comparison | Motion-only prompts; 480p drafts; Ken Burns fallback                                                                                     |
| music     | ACE-Step 1.5                               | Local 4060                                                                                             | 3 candidates, choice justified in EXPERIMENTS.md                                                                                         |
| assemble  | FFmpeg                                     | Local                                                                                                  | Cut to narration, sidechain ducking, burned subtitles per ratio, loudnorm −14 LUFS / −1 dBTP, end card, 16:9 master + 9:16 crop/blurfill |

Kaggle automation (`kernels push/status/output`) only if time remains after the bundle flow works.

### Free-tier quota strategy

- One Gemini key. No multiple accounts or projects to multiply quota (against Google's terms).
- Hash cache: every narration line, translation and keyframe generated once; full re-run costs zero calls.
- Smoke test records the key's real RPM/RPD in `COSTS.md`; client-side rate limiter honours RPM and `Retry-After`, and stops before exhausting the daily quota.
- Storyboard and translation drafted in one Gemini Flash call; Flash-Lite for small repeated calls.
- Daily quotas reset at midnight Pacific (≈11:00 EAT): narration generated on 25 Nov, re-takes on 26 Nov.
- Fallbacks: Cloudflare Workers AI LLM for text; Meta MMS-TTS Amharic (`facebook/mms-tts-amh`, CC-BY-NC) locally for TTS, also an experiment against Gemini TTS.

## 8. End card and labelling

- Final 2.5 s, Amharic and English: "Made with AI: <models from run log>" plus "Inspired by my mother's words, shared with her permission".
- Avoid steps that strip SynthID/C2PA metadata where possible.
- YouTube upload with "Altered or synthetic content" on.

## 9. Experiments (EXPERIMENTS.md)

1. TTS voice A / B / C on the same line
2. Amharic vs English words per second
3. klein with reference vs schnell text-only (consistency)
4. Painterly style vs Ethiopian manuscript-inspired style
5. Fixed vs varied seed, same prompt
6. Wan 480p vs 720p (time, quality)
7. Wan on local 4060 vs Kaggle T4 (time, VRAM) — also feeds COSTS.md
8. Motion-only vs full-description I2V prompt
9. Three ACE-Step candidates under the narration
10. Ducking settings: default vs stronger

## 10. User tests (DESIGN.md)

- Radio cut and near-final cut, each sent on Telegram to 3+ testers (T1–T3, pseudonymous).
- Questions: What is the story about? Which moment stayed with you? What was confusing or too long? (final cut adds: Would you forward it?)
- Each resulting change recorded as "T2 said X → shot 4 narration shortened" with the commit hash.

## 11. Release and submission

- Visual style: warm painterly illustration (gouache/watercolour texture, earthy palette, golden-hour light).
- Committed: images, audio, logs. Not committed: clips and final MP4s (linked from README).
- Post: YouTube Shorts (9:16) and YouTube (16:9), AI label on; shared to family Telegram.
- Report: `REPORT.md`, exported to PDF, every claim linked to log lines or commits.
- Walkthrough ≤ 5 min: architecture, one hard decision, one narration line edited live with `runs.jsonl` showing a single new call.
- Commits: per milestone, one-line subject, no body, no co-author trailer. Push once the remote exists.

## 12. Schedule

| When              | Work                                                                            |
| ----------------- | ------------------------------------------------------------------------------- |
| 25 Nov, morning   | Story chosen, consent captured; scaffold, schema, smoke test of all providers   |
| 25 Nov, afternoon | Storyboard, TTS, radio cut → **user test 1 sent**                               |
| 25 Nov, evening   | Character sheet, keyframes, ACE-Step candidates; Wan bundle to Kaggle overnight |
| 26 Nov, morning   | Assembly in both ratios → **user test 2 sent**; apply feedback                  |
| 26 Nov, afternoon | Docs, report, YouTube post, walkthrough recording                               |
| 26 Nov, 20:00     | Submit both assignments (4 h buffer)                                            |

## 13. The story

**Logline:** After graduating, I spent almost a year walking Addis from one unpaid internship to the next, until my mother's saying «የማያልፍ የለም» came true.

- **Motifs:** verbal, the proverb in the first and last shots; visual, walking feet and worn shoes; framing, the job-search desk mirrored by the office desk.
- **Places:** Mom's coffee corner (Addis), daytime job-search desk, Addis streets, office desk.
- **Coffee setting:** clay jebena, small sini cups, incense smoke, white netela with coloured border, woven mat; identical in shots 1 and 10.
- **Music:** krar melody over a soft string pad, Tizita feel; sparse, builds at shot 8, resolves on shot 10. Fallback: piano and strings.

| #   | Shot                                                                       | Reason                             | Motion    |
| --- | -------------------------------------------------------------------------- | ---------------------------------- | --------- |
| 1   | Close-up: Mom's hands pouring coffee; narration quotes «የማያልፍ የለም»         | Opens the proverb and her presence | Wan       |
| 2   | Wide: graduate in gown, family as silhouettes                              | Hope, the starting point           | Ken Burns |
| 3   | Daytime job-search desk: CVs, laptop, rejection email                      | The struggle begins                | Ken Burns |
| 4   | Medium: unpaid internship / giving free help                               | Doing everything possible          | Ken Burns |
| 5   | Wide: walking a long Addis road in harsh midday sun                        | No money for transport             | Wan       |
| 6   | Extreme close-up: worn shoes on pavement                                   | Motif: endurance                   | Wan       |
| 7   | Dusk: walking home past minibuses                                          | Months passing                     | Ken Burns |
| 8   | Close-up: phone lights up with an offer (text added in code)               | The turn                           | Wan       |
| 9   | Office desk, same framing as shot 3                                        | The mirror: things changed         | Ken Burns |
| 10  | Mom's hands pouring coffee; the author hands her a cup; "now I understand" | Proverb closes the circle          | Wan      
| 10 | Mom's hands pouring coffee; the author hands her a cup; "now I understand" | Proverb closes the circle | Wan |

Shot list, character descriptions and narration are drafted into `storyboard.json` and can change after user test 1.
