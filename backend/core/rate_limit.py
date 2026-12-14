import time
from collections import defaultdict, deque
from threading import Lock
from typing import Deque, Dict, Optional

import redis
from fastapi import Request, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from backend.core.config import get_settings


_REDIS_SLIDING_WINDOW_LUA = """
local key = KEYS[1]
local now = tonumber(ARGV[1])
local window = tonumber(ARGV[2])
local limit = tonumber(ARGV[3])
local member = ARGV[4]

redis.call('ZREMRANGEBYSCORE', key, 0, now - window)
local current = redis.call('ZCARD', key)
if current >= limit then
    local oldest = redis.call('ZRANGE', key, 0, 0, 'WITHSCORES')
    local retry = 1
    if oldest[2] then
        retry = math.max(1, math.ceil(window - (now - tonumber(oldest[2]))))
    end
    return {0, retry}
end
redis.call('ZADD', key, now, member)
redis.call('EXPIRE', key, math.ceil(window) + 1)
return {1, 0}
"""


class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    Sliding-window rate limiter supporting:
      - Shared atomic Redis ZSET backend (multi-worker safe when REDIS_URL is set)
      - Automatic safe fallback to in-memory sliding window when REDIS_URL is empty or Redis is unreachable
    """

    def __init__(self, app, redis_client: Optional[redis.Redis] = None):
        super().__init__(app)
        self._buckets: Dict[str, Deque[float]] = defaultdict(deque)
        self._lock = Lock()
        self._redis_client = redis_client
        self._redis_url_cached: Optional[str] = None
        self._lua = None

    def _get_redis(self) -> Optional[redis.Redis]:
        if self._redis_client is not None:
            return self._redis_client
        url = get_settings().REDIS_URL.strip()
        if not url:
            return None
        if self._redis_url_cached != url:
            self._redis_url_cached = url
            self._redis_client = redis.Redis.from_url(
                url,
                socket_connect_timeout=1.0,
                socket_timeout=1.0,
                decode_responses=True,
            )
            self._lua = None
        return self._redis_client

    def _client_ip(self, request: Request) -> str:
        settings = get_settings()
        peer_host = request.client.host if request.client else "127.0.0.1"
        if peer_host in settings.trusted_proxies_list:
            forwarded = request.headers.get("x-forwarded-for")
            if forwarded:
                return forwarded.split(",")[0].strip()
        return peer_host

    def _check_redis(self, client: redis.Redis, bucket_key: str, limit: int, window: float) -> Optional[int]:
        try:
            if self._lua is None:
                self._lua = client.register_script(_REDIS_SLIDING_WINDOW_LUA)
            now = time.time()
            member = f"{now}:{time.perf_counter_ns()}"
            res = self._lua(keys=[f"mindtrace:rl:{bucket_key}"], args=[now, window, limit, member])
            allowed = int(res[0])
            retry_after = int(res[1])
            return None if allowed == 1 else max(1, retry_after)
        except Exception:
            return -1  # Signal caller to fall back to in-memory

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
        window = 60.0

        r_client = self._get_redis()
        if r_client is not None:
            retry_or_ok = self._check_redis(r_client, bucket_key, limit, window)
            if retry_or_ok is None:
                return await call_next(request)
            if retry_or_ok > 0:
                return JSONResponse(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    headers={"Retry-After": str(retry_or_ok)},
                    content={
                        "error": {
                            "code": "RATE_LIMIT_EXCEEDED",
                            "message": "Too many requests. Please retry later.",
                            "path": path,
                        }
                    },
                )
            # retry_or_ok == -1 -> Redis unreachable, fall through to in-memory fallback

        now = time.monotonic()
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
