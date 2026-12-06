import math
import threading
import time
from collections import defaultdict, deque

from fastapi import Request

from app.core.config import settings


class RateLimitExceeded(Exception):
    def __init__(self, retry_after: int):
        super().__init__("Too many requests")
        self.retry_after = retry_after


class SlidingWindowRateLimiter:
    """
    프로세스 메모리 기반 슬라이딩 윈도우 제한기.

    주의: gunicorn 워커가 여러 개면 워커마다 카운트가 따로 잡힌다.
    (예: 워커 4개 → 실질 한도가 최대 4배) 정확한 전역 제한이 필요하면 Redis 로 교체할 것.
    """

    def __init__(self, limit: int, window_seconds: float = 60.0):
        self.limit = limit
        self.window = window_seconds
        self._hits: dict[str, deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()
        self._last_cleanup = time.monotonic()

    def hit(self, key: str) -> None:
        now = time.monotonic()
        with self._lock:
            self._cleanup(now)
            hits = self._hits[key]
            while hits and hits[0] <= now - self.window:
                hits.popleft()
            if len(hits) >= self.limit:
                raise RateLimitExceeded(max(1, math.ceil(hits[0] + self.window - now)))
            hits.append(now)

    def _cleanup(self, now: float) -> None:
        # 오래된 IP 키 정리 (메모리 누수 방지)
        if now - self._last_cleanup < self.window:
            return
        self._last_cleanup = now
        stale = [k for k, v in self._hits.items() if not v or v[-1] <= now - self.window]
        for k in stale:
            del self._hits[k]


def client_ip(request: Request) -> str:
    # 프록시(nginx 등) 뒤에서는 uvicorn --proxy-headers / gunicorn forwarded_allow_ips 설정 필요
    return request.client.host if request.client else "unknown"


def rate_limit(limit_per_minute: int):
    limiter = SlidingWindowRateLimiter(limit_per_minute)

    def dependency(request: Request) -> None:
        if not settings.RATE_LIMIT_ENABLED:
            return
        limiter.hit(client_ip(request))

    return dependency


limit_session_issue = rate_limit(settings.SESSION_RATE_LIMIT_PER_MINUTE)
limit_score_submit = rate_limit(settings.SCORE_RATE_LIMIT_PER_MINUTE)
