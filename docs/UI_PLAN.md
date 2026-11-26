# UI plan

A local web UI so a grader can inspect the pipeline, edit a shot and watch only that shot regenerate, without learning the CLI. Planned in a grilling session on 26 Nov; built after the challenge submission.

## Decisions

| Decision | Choice | Why |
| --- | --- | --- |
| Audience | Graders checking the system first; a non-coding relative later | Graders need to see the contract and the cache work; a family tool needs templates and onboarding |
| Framework | Gradio | Image, audio and video components out of the box; the same app can later run as a Hugging Face Space |
| Where it runs | Locally, `heritage ui`, bound to `127.0.0.1`, no share link | Same code path as the CLI; nothing exposes a grader's quota or file system |
| How it runs the pipeline | Each action runs the real `heritage …` command as a subprocess and streams its output | The UI shows exactly what the CLI does, a crashed job cannot take the UI down, and logs come for free |
| Concurrency | Gradio queue with `concurrency_limit=1` | One job at a time, so `outputs/manifest.json` is never written by two jobs at once |
| Keys | Password fields held in session state, passed to each job as environment variables, never written to disk | Nothing secret touches disk; with no keys the UI runs cache-only, and an existing `.env` still works |
| Pipeline state | `heritage status --json` and `heritage last-run --json` | The CLI stays the single source of truth; stale detection is not written twice |
| Code location | `pipeline/ui.py`, Gradio in an optional `ui` dependency group (`uv sync --group ui`) | One package and one command; the core install stays small for CLI users and tests |
| Refactor first | No | The stage registry and manifest lock wait until a new stage or language is added |

## Version 1

Tabs:

1. **Shots**: thumbnail grid with current, stale or missing status per shot. Clicking a shot opens a form for the Amharic narration, English subtitle, keyframe prompt, seed and Ken Burns direction.
2. **Storyboard JSON**: a raw editor. Both editors run schema and semantic validation on save and show the error instead of saving an invalid file.
3. **Build**: **Regenerate** saves the edit and runs `heritage film`; caching makes sure only the edited shot calls a model. Both cuts play side by side when it finishes.
4. **Logs**: the `last-run` summary (new calls vs cache hits) and a table of `runs.jsonl` with latency and cost.
5. **Keys**: Gemini and Cloudflare keys, with a cache-only notice when they are empty.

Not in version 1: adding or removing shots, and starting a new story from scratch.

## Pipeline changes it needs

- `--json` output for `heritage status` and `heritage last-run`.

## Tests

Every handler is a plain function (save a shot, validate, run a job, parse status), tested with the CLI replaced by a fake:

- an invalid edit is rejected with the schema error and the file is unchanged;
- keys never appear in returned output or logs;
- editing one shot's prompt shows that shot, and only that shot, as stale.

The Gradio layout stays thin and is not tested.

## Later

A read-only Hugging Face Space: browse shots, play the film, read the logs. No generation there, because a shared Space would spend one person's quota and its disk is wiped on restart, which breaks the cache.
