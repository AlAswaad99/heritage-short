import time

from . import config, runlog


class Retryable(Exception):
    def __init__(self, message: str, retry_after: float | None = None):
        super().__init__(message)
        self.retry_after = retry_after


class QuotaGuard(RuntimeError):
    pass


def with_retries(fn, attempts: int = 3, base: float = 4.0):
    for attempt in range(1, attempts + 1):
        try:
            return fn(attempt)
        except Retryable as e:
            if attempt == attempts:
                raise
            time.sleep(e.retry_after if e.retry_after else base * 2 ** (attempt - 1))


class RateLimiter:
    def __init__(self, rpm: int):
        self.interval = 60.0 / rpm if rpm else 0.0
        self.last = 0.0

    def wait(self) -> None:
        delay = self.last + self.interval - time.monotonic()
        if delay > 0:
            time.sleep(delay)
        self.last = time.monotonic()


def check_daily_budget(model: str, env_name: str) -> None:
    cap = config.optional_int(env_name)
    if cap is not None and runlog.calls_today(model) >= cap:
        raise QuotaGuard(f"{model}: {cap} calls already made today ({env_name}); resumes after midnight Pacific")
