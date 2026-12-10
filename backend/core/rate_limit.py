import time
from collections import defaultdict, deque
from threading import Lock
from typing import Deque, Dict

from fastapi import Request, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from backend.core.config import get_settings


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Sliding-window in-memory rate limiter with trusted-proxy IP extraction."""

    def __init__(self, app):
        super().__init__(app)
        self._buckets: Dict[str, Deque[float]] = defaultdict(deque)
        self._lock = Lock()

    def _client_ip(self, request: Request) -> str:
        settings = get_settings()
        peer_host = request.client.host if request.client else "127.0.0.1"
        if peer_host in settings.trusted_proxies_list:
            forwarded = request.headers.get("x-forwarded-for")
            if forwarded:
                return forwarded.split(",")[0].strip()
        return peer_host

    async def dispatch(self, request: Request, call_next):
        settings = get_settings()
        if not settings.RATE_LIMIT_ENABLED:
            return await call_next(request)

        path = request.url.path
        if path == "/api/v1/health":
            return await call_next(request)

        is_auth = path.startswith("/api/v1/auth")
        limit = settings.AUTH_RATE_LIMIT_PER_MINUTE if is_auth else settings.RATE_LIMIT_REQUESTS_PER_MINUTE
        ip = self._client_ip(request)
        bucket_key = f"{ip}:{'auth' if is_auth else 'api'}"
        now = time.monotonic()
        window = 60.0

        with self._lock:
            q = self._buckets[bucket_key]
            while q and (now - q[0]) > window:
                q.popleft()
            if len(q) >= limit:
                retry_after = max(1, int(window - (now - q[0])))
                return JSONResponse(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    headers={"Retry-After": str(retry_after)},
                    content={
                        "error": {
                            "code": "RATE_LIMIT_EXCEEDED",
                            "message": "Too many requests. Please retry later.",
                            "path": path,
                        }
                    },
                )
            q.append(now)

        return await call_next(request)
