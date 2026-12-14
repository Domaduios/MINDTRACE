import os
from concurrent.futures import ThreadPoolExecutor

import pytest
import redis
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import text

from backend.core.config import get_settings
from backend.core.rate_limit import RateLimitMiddleware
from backend.database.models import DomainRecord
from backend.database.session import engine


def test_live_postgresql_16_transactions_rollback_and_concurrency(db_session):
    db_url = os.environ.get("TEST_DATABASE_URL", "")
    if not db_url.startswith("postgresql"):
        pytest.skip("Set TEST_DATABASE_URL to PostgreSQL 16 to run live PostgreSQL checks.")

    # 1. Verify PostgreSQL 16 version
    version_str = db_session.execute(text("SELECT version()")).scalar()
    assert "PostgreSQL 16" in version_str

    # 2. Verify rollback behavior on constraint/explicit rollback
    bad_domain = DomainRecord(
        id="rollback_test_dom",
        name="Rollback Test",
        category="test",
        description="Should roll back cleanly",
    )
    db_session.add(bad_domain)
    db_session.rollback()
    assert db_session.get(DomainRecord, "rollback_test_dom") is None

    # 3. Verify concurrent read queries across threads
    def _query_count(_):
        with engine.connect() as conn:
            return conn.execute(text("SELECT COUNT(*) FROM domains")).scalar()

    with ThreadPoolExecutor(max_workers=4) as pool:
        counts = list(pool.map(_query_count, range(8)))
    assert all(c == 10 for c in counts)


def test_live_redis_7_multi_worker_rate_limiting(monkeypatch):
    redis_url = os.environ.get("TEST_REDIS_URL", "")
    if not redis_url:
        pytest.skip("Set TEST_REDIS_URL=redis://localhost:6379/0 to run live Redis 7 checks.")

    r_client = redis.Redis.from_url(redis_url, decode_responses=True)
    assert r_client.ping() is True
    # Clean any prior test keys
    for k in r_client.keys("mindtrace:rl:*"):
        r_client.delete(k)

    monkeypatch.setenv("RATE_LIMIT_REQUESTS_PER_MINUTE", "3")
    monkeypatch.setenv("REDIS_URL", redis_url)
    get_settings.cache_clear()
    try:
        app_w1 = FastAPI()
        app_w1.add_middleware(RateLimitMiddleware)

        @app_w1.get("/api/v1/live-ping")
        def p1():
            return {"worker": 1}

        app_w2 = FastAPI()
        app_w2.add_middleware(RateLimitMiddleware)

        @app_w2.get("/api/v1/live-ping")
        def p2():
            return {"worker": 2}

        c1 = TestClient(app_w1)
        c2 = TestClient(app_w2)

        assert c1.get("/api/v1/live-ping").status_code == 200
        assert c1.get("/api/v1/live-ping").status_code == 200
        assert c2.get("/api/v1/live-ping").status_code == 200
        # 4th request hits Worker 2 -> blocked by shared live Redis 7 state
        blocked = c2.get("/api/v1/live-ping")
        assert blocked.status_code == 429
        assert "Retry-After" in blocked.headers
    finally:
        for k in r_client.keys("mindtrace:rl:*"):
            r_client.delete(k)
        monkeypatch.delenv("RATE_LIMIT_REQUESTS_PER_MINUTE", raising=False)
        monkeypatch.delenv("REDIS_URL", raising=False)
        get_settings.cache_clear()
