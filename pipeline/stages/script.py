import json

from .. import cache, config, runlog
from ..providers import gemini
from ..retry import Retryable, check_daily_budget, with_retries

STAGE = "script"

PROMPT = """Translate each Amharic narration line into natural, short English suitable for subtitles
(at most 80 characters). Keep proper nouns. Return JSON: {{"lines": [{{"id": "...", "en": "..."}}]}}.

{lines}"""


def translate(sb: dict) -> dict[str, str]:
    lines = [{"id": s["id"], "am": s["narration"]["am"]} for s in sb["shots"] if s["narration"]["am"].strip()]
    model = config.MODELS["text"]
    prompt = PROMPT.format(lines=json.dumps(lines, ensure_ascii=False, indent=1))
    k = cache.key({"prompt": prompt, "model": model})
    out = cache.artifact(STAGE, "translation", k, "json", root=config.BUILD)
    if out.exists():
        runlog.hit(STAGE, model, key=k)
        return json.loads(out.read_text(encoding="utf-8"))

    def attempt_with(m: str):
        def attempt(n: int) -> str:
            check_daily_budget(m, "GEMINI_TEXT_RPD")
            with runlog.call(STAGE, m, params={"task": "translate", "lines": len(lines)}, key=k, attempt=n) as rec:
                raw = gemini.text(prompt, m, json_mode=True)
                rec["units"] = {"chars_in": len(prompt), "chars_out": len(raw)}
                return raw
        return attempt

    try:
        raw = with_retries(attempt_with(model))
    except Retryable:
        raw = with_retries(attempt_with(config.MODELS["text_lite"]))
    result = {line["id"]: line["en"] for line in json.loads(raw)["lines"]}
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return result
