"""Per-user rate limiting and access control."""

from __future__ import annotations

import time
from collections import defaultdict, deque


class RateLimiter:
    """Simple sliding-window rate limiter: max N events per 60 seconds per key."""

    def __init__(self, per_minute: int) -> None:
        self._per_minute = per_minute
        self._events: dict[int, deque[float]] = defaultdict(deque)

    def allow(self, key: int) -> bool:
        if self._per_minute <= 0:
            return True
        now = time.monotonic()
        window_start = now - 60.0
        events = self._events[key]
        while events and events[0] < window_start:
            events.popleft()
        if len(events) >= self._per_minute:
            return False
        events.append(now)
        return True
