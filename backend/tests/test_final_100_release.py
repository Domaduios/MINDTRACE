import os
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy.dialects import postgresql
from sqlalchemy.schema import CreateTable

from backend.cognitive.llm_adapter import OptionalGeminiAdapter
from backend.core.config import get_settings
from backend.core.rate_limit import RateLimitMiddleware
from backend.database.base import Base
from backend.domains.registry import get_domain
from backend.orchestration.coordinator import CognitiveOrchestrator


class _SharedZSetRedisMock:
    """Thread-safe shared ZSET store simulating a Redis server across multiple FastAPI workers."""

    def __init__(self):
        self.zsets = {}

    def register_script(self, _script: str):
        store = self.zsets

        def _exec(keys, args):
            key = keys[0]
            now = float(args[0])
            window = float(args[1])
            limit = int(args[2])
            member = str(args[3])
            z = store.setdefault(key, {})
            # ZREMRANGEBYSCORE
            for m, sc in list(z.items()):
                if sc <= now - window:
                    del z[m]
            if len(z) >= limit:
                oldest = min(z.values()) if z else now
                retry = max(1, int(window - (now - oldest)))
                return [0, retry]
            z[member] = now
            return [1, 0]

        return _exec


def test_multi_worker_shared_rate_limiting(monkeypatch):
    monkeypatch.setenv("RATE_LIMIT_REQUESTS_PER_MINUTE", "3")
    get_settings.cache_clear()
    shared_redis = _SharedZSetRedisMock()
    try:
        app_worker_1 = FastAPI()
        app_worker_1.add_middleware(RateLimitMiddleware, redis_client=shared_redis)

        @app_worker_1.get("/api/v1/ping")
        def ping1():
            return {"worker": 1}

        app_worker_2 = FastAPI()
        app_worker_2.add_middleware(RateLimitMiddleware, redis_client=shared_redis)

        @app_worker_2.get("/api/v1/ping")
        def ping2():
            return {"worker": 2}

        c1 = TestClient(app_worker_1)
        c2 = TestClient(app_worker_2)

        assert c1.get("/api/v1/ping").status_code == 200
        assert c1.get("/api/v1/ping").status_code == 200
        assert c2.get("/api/v1/ping").status_code == 200
        # 4th request hits Worker 2, must be blocked because Worker 1 + Worker 2 share state
        blocked = c2.get("/api/v1/ping")
        assert blocked.status_code == 429
        assert "Retry-After" in blocked.headers
    finally:
        monkeypatch.delenv("RATE_LIMIT_REQUESTS_PER_MINUTE", raising=False)
        get_settings.cache_clear()


def test_unreachable_redis_falls_back_safely(client, monkeypatch):
    monkeypatch.setenv("REDIS_URL", "redis://127.0.0.1:59999/0")
    get_settings.cache_clear()
    try:
        r = client.get("/api/v1/domains")
        assert r.status_code == 200
    finally:
        monkeypatch.delenv("REDIS_URL", raising=False)
        get_settings.cache_clear()


def test_utility_determinism_and_input_sensitivity():
    orch = CognitiveOrchestrator()
    tpl = get_domain("human_safety").get_templates()[0]

    # Across seeds, deterministic engine produces identical utility (std = 0.0)
    utilities_by_seed = [
        orch.run(f"s_{s}", tpl.id, "human_safety", tpl.observations, tpl.goals, tpl.constraints, tpl.parameters, random_seed=s)
        .final_state.decision.expected_utility
        for s in (42, 43, 44)
    ]
    assert len(set(utilities_by_seed)) == 1

    # Across varying severity inputs, utility changes measurably
    low_obs = [{**tpl.observations[0], "severity": 0.20, "urgency": 0.20}] + tpl.observations[1:]
    high_obs = [{**tpl.observations[0], "severity": 0.95, "urgency": 0.95}] + tpl.observations[1:]
    u_low = orch.run("u_low", tpl.id, "human_safety", low_obs, tpl.goals, tpl.constraints, tpl.parameters, random_seed=42).final_state.decision.expected_utility
    u_high = orch.run("u_high", tpl.id, "human_safety", high_obs, tpl.goals, tpl.constraints, tpl.parameters, random_seed=42).final_state.decision.expected_utility
    assert u_low != u_high


def test_postgresql_dialect_ddl_compiles_all_23_tables():
    dialect = postgresql.dialect()
    tables = list(Base.metadata.sorted_tables)
    assert len(tables) == 23
    for tbl in tables:
        ddl = str(CreateTable(tbl).compile(dialect=dialect))
        assert "CREATE TABLE" in ddl


def test_gemini_live_integration_and_fallbacks(client, monkeypatch):
    load_dotenv(".env")
    # 1. Live Gemini API test (only if GEMINI_API_KEY is configured in .env)
    if os.getenv("GEMINI_API_KEY", "").strip():
        monkeypatch.setenv("ENABLE_EXTERNAL_LLM", "true")
        ad = OptionalGeminiAdapter()
        res = ad.explain({"domain": "human_safety", "selected_decision": "Enhanced Sensor Monitoring", "expected_utility": 0.81, "confidence": 0.85})
        assert res["used_external_llm"] is True
        assert res["provider"] == "gemini"
        assert res["model"] == "gemini-3.5-flash-lite"
        assert len(res["summary"]) > 0
        # Ensure key never appears in summary
        assert os.getenv("GEMINI_API_KEY") not in res["summary"]

        # Test /simulations/{id}/explain endpoint
        sc_id = client.post(
            "/api/v1/scenarios",
            json={
                "domain_id": "human_safety",
                "name": "Gemini Explain Test",
                "observations": [{"id": "o1", "label": "Vapor", "category": "chemical", "value": 300, "severity": 0.8, "urgency": 0.8, "reliability": 0.9}],
                "goals": [{"id": "G1", "name": "Safety", "importance": 0.9}],
                "constraints": {"budget": 0.85},
            },
        ).json()["id"]
        sim_id = client.post("/api/v1/simulations/run", json={"scenario_id": sc_id, "random_seed": 42}).json()["id"]
        exp_resp = client.post(f"/api/v1/simulations/{sim_id}/explain")
        assert exp_resp.status_code == 200
        body = exp_resp.json()
        assert body["used_external_llm"] is True
        assert os.getenv("GEMINI_API_KEY") not in str(body)

    # 2. Invalid key safely falls back
    monkeypatch.setenv("ENABLE_EXTERNAL_LLM", "true")
    monkeypatch.setenv("GEMINI_API_KEY", "invalid-key-000")
    inv_res = OptionalGeminiAdapter(max_retries=0).explain({"selected_decision": "Plan A"})
    assert inv_res["used_external_llm"] is False
    assert inv_res["provider"] == "deterministic_local_fallback"

    # 3. Quota / usage limit safely falls back
    quota_res = OptionalGeminiAdapter(max_calls_per_session=0).explain({"selected_decision": "Plan A"})
    assert quota_res["used_external_llm"] is False

    # 4. Disabled mode safely falls back
    monkeypatch.setenv("ENABLE_EXTERNAL_LLM", "false")
    dis_res = OptionalGeminiAdapter().explain({"selected_decision": "Plan A"})
    assert dis_res["used_external_llm"] is False
