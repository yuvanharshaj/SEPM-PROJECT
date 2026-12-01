"""Application-level per-workspace token-bucket rate limiter and resource quotas."""

import time
import threading
from typing import Dict, Tuple, Callable

MAX_PROJECTS_PER_WORKSPACE = 20
MAX_RISKS_PER_PROJECT = 200
WORKSPACE_TTL_DAYS = 30

# Bucket configurations: (capacity_per_window, window_seconds)
RATE_LIMITS: Dict[str, Tuple[int, float]] = {
    "write": (30, 60.0),
    "export": (10, 60.0),
}


class RateLimitExceededError(Exception):
    """Raised when a workspace exceeds its action rate limit."""


class QuotaExceededError(Exception):
    """Raised when a workspace exceeds allowed object quotas."""


class _TokenBucketLimiter:
    """Thread-safe per-(workspace, action) token bucket rate limiter."""

    def __init__(self, time_fn: Callable[[], float] = time.monotonic):
        self._lock = threading.Lock()
        self._buckets: Dict[Tuple[str, str], Tuple[float, float]] = {}
        self._time_fn = time_fn

    def allow(self, workspace_id: str, action: str) -> bool:
        capacity, window = RATE_LIMITS.get(action, (30, 60.0))
        refill_per_sec = float(capacity) / float(window)
        now = self._time_fn()
        key = (workspace_id or "__default__", action)

        with self._lock:
            tokens, last_ts = self._buckets.get(key, (float(capacity), now))
            elapsed = max(0.0, now - last_ts)
            tokens = min(float(capacity), tokens + elapsed * refill_per_sec)
            if tokens < 1.0:
                self._buckets[key] = (tokens, now)
                return False
            self._buckets[key] = (tokens - 1.0, now)
            return True

    def reset(self) -> None:
        with self._lock:
            self._buckets.clear()


_GLOBAL_LIMITER = _TokenBucketLimiter()


def check_rate_limit(workspace_id: str, action: str) -> None:
    """Verify and consume one rate-limit token for the workspace/action pair."""
    if not _GLOBAL_LIMITER.allow(workspace_id, action):
        limit, window = RATE_LIMITS.get(action, (30, 60.0))
        raise RateLimitExceededError(
            f"Rate limit reached ({limit} {action} operations per {int(window)}s). "
            "Please wait a moment before trying again."
        )


def reset_rate_limiter() -> None:
    """Clear rate-limit buckets cleanly (used for isolated testing)."""
    _GLOBAL_LIMITER.reset()
