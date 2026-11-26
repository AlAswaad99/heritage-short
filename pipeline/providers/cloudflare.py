import base64
from pathlib import Path

import requests

from .. import config
from ..retry import Retryable

URL = "https://api.cloudflare.com/client/v4/accounts/{account}/ai/run/{model}"


def _post(model: str, **kwargs) -> bytes:
    url = URL.format(account=config.secret("CLOUDFLARE_ACCOUNT_ID"), model=model)
    headers = {"Authorization": f"Bearer {config.secret('CLOUDFLARE_API_TOKEN')}"}
    r = requests.post(url, headers=headers, timeout=180, **kwargs)
    if r.status_code == 429 or r.status_code >= 500:
        retry_after = r.headers.get("Retry-After")
        raise Retryable(f"cloudflare {r.status_code}: {r.text[:200]}", float(retry_after) if retry_after else None)
    if not r.ok:
        raise RuntimeError(f"cloudflare {r.status_code}: {r.text[:300]}")
    if r.headers.get("content-type", "").startswith("image/"):
        return r.content
    body = r.json()
    image = (body.get("result") or body).get("image")
    if not image:
        raise RuntimeError(f"cloudflare: no image in response: {str(body)[:300]}")
    return base64.b64decode(image)


def schnell(model: str, prompt: str, steps: int = 4) -> bytes:
    return _post(model, json={"prompt": prompt[:2048], "steps": steps})


def klein(model: str, prompt: str, seed: int, size: tuple[int, int], refs: list[Path]) -> bytes:
    data = {"prompt": prompt[:2048], "seed": str(seed), "width": str(size[0]), "height": str(size[1])}
    handles = [open(p, "rb") for p in refs]
    try:
        files = {f"input_image_{i}": (Path(p).name, h, "image/png")
                 for i, (p, h) in enumerate(zip(refs, handles, strict=True))}
        files["prompt"] = (None, data.pop("prompt"))
        for k, v in data.items():
            files[k] = (None, v)
        return _post(model, files=files)
    finally:
        for h in handles:
            h.close()
