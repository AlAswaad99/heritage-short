from pathlib import Path

import typer

from .. import cache, config, runlog, storyboard
from ..providers import cloudflare
from ..retry import Retryable, with_retries
from ..storyboard import character, select

STAGE = "keyframes"
SHEETS = "characters"


def sheet_prompt(sb: dict, char: dict) -> str:
    return f"{char['sheet_prompt']}. {char['description']}. {sb['style']['block']}. No text."


REF_RULE = "Show each person exactly once; the reference image sets their appearance only, not the layout."


def shot_prompt(sb: dict, shot: dict) -> str:
    negative = shot["keyframe"].get("negative", sb["style"]["negative"])
    if shot["keyframe"].get("reference_image"):
        return f"{shot['keyframe']['prompt']}. Avoid: {negative}."
    people = " ".join(character(sb, c)["description"] + "." for c in shot["keyframe"]["characters"])
    rule = f" {REF_RULE}" if shot["keyframe"]["characters"] else ""
    return f"{shot['keyframe']['prompt']}. {people}{rule} {sb['style']['block']}. Avoid: {negative}."


def sheet_key(sb: dict, char: dict, model: str | None = None) -> str:
    return cache.key({"prompt": sheet_prompt(sb, char), "seed": char["seed"],
                      "model": model or config.MODELS["keyframe"]})


def shot_key(sb: dict, shot: dict, ref_hashes: list[str], model: str | None = None) -> str:
    return cache.key({
        "prompt": shot_prompt(sb, shot), "seed": shot["keyframe"]["seed"], "refs": ref_hashes,
        "size": config.KEYFRAME_SIZE, "model": model or config.MODELS["keyframe"],
    })


def _models() -> tuple[str, str]:
    return config.MODELS["keyframe"], config.MODELS["keyframe_fallback"]


def _cached(stage: str, item: str, key_of) -> tuple[Path, str, str] | None:
    for model in _models():
        k = key_of(model)
        out = cache.artifact(stage, item, k, "png")
        if out.exists():
            return out, k, model
    return None


def generate(prompt: str, seed: int, refs: list[Path], *, item: str, key_of) -> tuple[bytes, str, str]:
    primary, fallback = _models()

    def attempt_primary(n: int) -> bytes:
        params = {"seed": seed, "size": config.KEYFRAME_SIZE, "refs": [p.name for p in refs]}
        with runlog.call(STAGE, primary, shot=item, params=params, seed=seed, key=key_of(primary), attempt=n) as rec:
            img = cloudflare.klein(primary, prompt, seed, config.KEYFRAME_SIZE, refs)
            rec["units"] = {"images": 1}
            return img

    def attempt_fallback(n: int) -> bytes:
        params = {"steps": 4, "fallback": True, "seeded": False, "refs_ignored": len(refs)}
        with runlog.call(STAGE, fallback, shot=item, params=params, key=key_of(fallback), attempt=n) as rec:
            img = cloudflare.schnell(fallback, prompt)
            rec["units"] = {"images": 1}
            return img

    try:
        return with_retries(attempt_primary), primary, key_of(primary)
    except (Retryable, RuntimeError) as e:
        if isinstance(e, config.MissingSecret):
            raise
        typer.secho(f"{item}: {primary} failed ({e}); falling back to {fallback}, "
                    "which takes no seed or reference images", fg="yellow", err=True)
        return with_retries(attempt_fallback), fallback, key_of(fallback)


def _ensure(stage: str, item: str, key_of, prompt: str, seed: int, refs: list[Path], manifest) -> Path:
    found = _cached(stage, item, key_of)
    if found:
        out, k, model = found
        runlog.hit(stage, model, shot=item, key=k)
    else:
        img, model, k = generate(prompt, seed, refs, item=item, key_of=key_of)
        out = cache.artifact(stage, item, k, "png")
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(img)
    manifest.put(stage, item, k, out, model=model)
    return out


def _refs(sb: dict, shot: dict, sheet_of, keyframe_of) -> list[Path] | None:
    kf = shot["keyframe"]
    if kf.get("reference_image"):
        first = [config.ROOT / kf["reference_image"]]
    elif kf.get("reference_shot"):
        first = [keyframe_of(kf["reference_shot"])]
    else:
        first = []
    refs = first + [sheet_of(c) for c in kf["characters"]]
    return None if any(p is None or not p.exists() for p in refs) else refs


def current(sb: dict, shot: dict) -> Path | None:
    """The cached keyframe that matches the storyboard as it is now, or None if it is stale or missing."""
    def sheet_of(cid):
        found = _cached(SHEETS, cid, lambda m: sheet_key(sb, character(sb, cid), m))
        return found[0] if found else None

    refs = _refs(sb, shot, sheet_of, lambda sid: current(sb, storyboard.shot(sb, sid)))
    if refs is None:
        return None
    hashes = [cache.file_hash(p) for p in refs]
    found = _cached(STAGE, shot["id"], lambda m: shot_key(sb, shot, hashes, m))
    return found[0] if found else None


def sheets(sb: dict) -> dict[str, Path]:
    manifest = cache.Manifest()
    return {
        c["id"]: _ensure(SHEETS, c["id"], lambda m, c=c: sheet_key(sb, c, m), sheet_prompt(sb, c), c["seed"], [],
                         manifest)
        for c in sb["characters"]
    }


def run(sb: dict, shot_id: str | None = None) -> dict[str, Path]:
    refs_by_char = sheets(sb)
    manifest = cache.Manifest()
    done = {}

    def keyframe_of(sid: str) -> Path:
        if sid not in done:
            done[sid] = run(sb, sid)[sid]
        return done[sid]

    for shot in select(sb, shot_id):
        refs = _refs(sb, shot, refs_by_char.get, keyframe_of)
        if refs is None:
            raise FileNotFoundError(f"{shot['id']}: a reference image is missing")
        hashes = [cache.file_hash(p) for p in refs]
        done[shot["id"]] = _ensure(STAGE, shot["id"], lambda m, s=shot, h=hashes: shot_key(sb, s, h, m),
                                   shot_prompt(sb, shot), shot["keyframe"]["seed"], refs, manifest)
    return done
