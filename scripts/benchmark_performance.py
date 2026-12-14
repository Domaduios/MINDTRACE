"""Measure real API response times and cognitive engine latencies."""

import json
import os
import statistics
import sys
import time

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
os.environ["DATABASE_URL"] = "sqlite:///./bench_perf.db"

from fastapi.testclient import TestClient
from backend.database.base import Base
from backend.database.seed import seed_database
from backend.database.session import SessionLocal, engine
from backend.main import create_app


def _timed_calls(fn, n: int = 10):
    times = []
    last = None
    for _ in range(n):
        t0 = time.perf_counter()
        last = fn()
        times.append((time.perf_counter() - t0) * 1000.0)
    return {
        "n": n,
        "mean_ms": round(statistics.mean(times), 3),
        "p95_ms": round(sorted(times)[int(0.95 * (n - 1))], 3),
        "min_ms": round(min(times), 3),
        "max_ms": round(max(times), 3),
    }, last


def main() -> None:
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    seed_database(db)
    db.close()

    app = create_app()
    results = {}
    with TestClient(app) as client:
        results["GET /api/v1/health"], _ = _timed_calls(lambda: client.get("/api/v1/health"), 20)
        results["GET /api/v1/domains"], _ = _timed_calls(lambda: client.get("/api/v1/domains"), 10)

        sc_payload = {
            "domain_id": "human_safety",
            "name": "Perf Benchmark Scenario",
            "observations": [
                {"id": "o1", "label": "Vapor Spike", "category": "chemical", "value": 410, "severity": 0.88, "urgency": 0.85, "reliability": 0.92}
            ],
            "goals": [{"id": "G1", "name": "Safety", "importance": 0.95}],
            "constraints": {"budget": 0.85, "max_risk": 0.55},
        }
        results["POST /api/v1/scenarios"], sc_resp = _timed_calls(
            lambda: client.post("/api/v1/scenarios", json=sc_payload), 10
        )
        sc_id = sc_resp.json()["id"]

        results["POST /api/v1/simulations/run"], sim_resp = _timed_calls(
            lambda: client.post("/api/v1/simulations/run", json={"scenario_id": sc_id, "random_seed": 42}), 10
        )
        sim_id = sim_resp.json()["id"]

        results["GET /api/v1/analytics/overview"], _ = _timed_calls(
            lambda: client.get("/api/v1/analytics/overview"), 10
        )
        results["POST /api/v1/reports/generate"], _ = _timed_calls(
            lambda: client.post(
                "/api/v1/reports/generate",
                json={"report_type": "cognitive_trace", "title": "Perf", "format": "csv", "simulation_id": sim_id},
            ),
            10,
        )

    engine.dispose()
    if os.path.exists("bench_perf.db"):
        os.remove("bench_perf.db")

    out_path = os.path.join(os.path.dirname(__file__), "..", "research", "results", "performance_benchmark.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
