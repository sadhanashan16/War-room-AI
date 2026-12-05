"""Small in-memory sliding-window limiter used to slow down credential stuffing.

For multi-process deployments swap the storage for Redis; the interface stays the same.
"""
from __future__ import annotations

import threading
import time
from collections import defaultdict, deque

from app.core.config import settings
from app.core.exceptions import TooManyRequestsError


class LoginRateLimiter:
    def __init__(self, max_attempts: int, window_seconds: int, lockout_seconds: int):
        self.max_attempts = max_attempts
        self.window = window_seconds
        self.lockout = lockout_seconds
        self._failures: dict[str, deque[float]] = defaultdict(deque)
        self._locked_until: dict[str, float] = {}
        self._lock = threading.Lock()

    def _prune(self, key: str, now: float) -> deque[float]:
        attempts = self._failures[key]
        while attempts and now - attempts[0] > self.window:
            attempts.popleft()
        return attempts

    def check(self, key: str) -> None:
        """Raise ``TooManyRequestsError`` while ``key`` is locked out."""
        now = time.monotonic()
        with self._lock:
            until = self._locked_until.get(key)
            if until is None:
                return
            if until > now:
                raise TooManyRequestsError(
                    "Too many failed login attempts. Please try again later.",
                    {"retry_after_seconds": int(until - now) + 1},
                )
            del self._locked_until[key]
            self._failures.pop(key, None)

    def record_failure(self, key: str) -> None:
        now = time.monotonic()
        with self._lock:
            attempts = self._prune(key, now)
            attempts.append(now)
            if len(attempts) >= self.max_attempts:
                self._locked_until[key] = now + self.lockout
                attempts.clear()

    def reset(self, key: str) -> None:
        with self._lock:
            self._failures.pop(key, None)
            self._locked_until.pop(key, None)

    def clear_all(self) -> None:
        with self._lock:
            self._failures.clear()
            self._locked_until.clear()


login_limiter = LoginRateLimiter(
    max_attempts=settings.LOGIN_MAX_ATTEMPTS,
    window_seconds=settings.LOGIN_WINDOW_SECONDS,
    lockout_seconds=settings.LOGIN_LOCKOUT_SECONDS,
)
