from datetime import datetime, timedelta, timezone
import os
import subprocess
import sys

from backend.core.config import get_settings
from backend.core.security import create_access_token
from backend.orchestration.coordinator import CognitiveOrchestrator


def test_cross_user_idor_blocked_across_simulations_experiments_reports(client):
    tok_a = client.post(
        "/api/v1/auth/register",
        json={"email": "idor_a@mindtrace.lab", "full_name": "User A", "password": "password-a-123"},
    ).json()["access_token"]
    tok_b = client.post(
        "/api/v1/auth/register",
        json={"email": "idor_b@mindtrace.lab", "full_name": "User B", "password": "password-b-123"},
    ).json()["access_token"]

    sc_id = client.post(
        "/api/v1/scenarios",
        headers={"Authorization": f"Bearer {tok_a}"},
        json={
            "domain_id": "human_safety",
            "name": "User A Private Safety",
            "observations": [{"id": "o1", "label": "Vapor", "category": "chemical", "value": 300, "severity": 0.8, "urgency": 0.8, "reliability": 0.9}],
            "goals": [{"id": "G1", "name": "Safety", "importance": 0.9}],
            "constraints": {"budget": 0.85},
        },
    ).json()["id"]

    sim_id = client.post(
        "/api/v1/simulations/run",
        headers={"Authorization": f"Bearer {tok_a}"},
        json={"scenario_id": sc_id, "random_seed": 42},
    ).json()["id"]

    # User B must be blocked (403) on all User A simulation/experiment/report endpoints
    hdr_b = {"Authorization": f"Bearer {tok_b}"}
    assert client.post("/api/v1/simulations/run", headers=hdr_b, json={"scenario_id": sc_id}).status_code == 403
    assert client.get(f"/api/v1/simulations/{sim_id}", headers=hdr_b).status_code == 403
    assert client.get(f"/api/v1/simulations/{sim_id}/events", headers=hdr_b).status_code == 403
    assert client.post(f"/api/v1/simulations/{sim_id}/replay", headers=hdr_b).status_code == 403
    assert client.post("/api/v1/simulations/what-if", headers=hdr_b, json={"base_simulation_id": sim_id}).status_code == 403
    assert client.get(f"/api/v1/simulations/compare?run_a={sim_id}&run_b={sim_id}", headers=hdr_b).status_code == 403
    assert client.post(
        "/api/v1/experiments",
        headers=hdr_b,
        json={"name": "Stolen", "domain_id": "human_safety", "scenario_id": sc_id, "ablation_type": "baseline_vs_core"},
    ).status_code == 403
    assert client.post(
        "/api/v1/reports/generate",
        headers=hdr_b,
        json={"report_type": "cognitive_trace", "title": "Stolen", "format": "csv", "simulation_id": sim_id},
    ).status_code == 403


def test_expired_jwt_rejected_in_strict_mode(client, monkeypatch):
    monkeypatch.setenv("AUTH_MODE", "strict")
    get_settings.cache_clear()
    try:
        expired = create_access_token("some-user-id", expires_delta=timedelta(minutes=-5))
        res = client.get("/api/v1/scenarios", headers={"Authorization": f"Bearer {expired}"})
        assert res.status_code == 401
    finally:
        monkeypatch.delenv("AUTH_MODE", raising=False)
        get_settings.cache_clear()


def test_attention_ground_truth_distractor_precision():
    orch = CognitiveOrchestrator()
    obs = [
        {"id": f"haz_{i}", "source": "sensor", "label": f"Hazard {i}", "category": "chemical", "value": 400, "severity": 0.9, "urgency": 0.9, "reliability": 0.95}
        for i in range(4)
    ] + [
        {"id": f"dist_{i}", "source": "noise", "label": f"Noise {i}", "category": "noise", "value": 1, "severity": 0.1, "urgency": 0.1, "reliability": 0.85}
        for i in range(4)
    ]
    res_on = orch.run("gt_on", "gt", "human_safety", obs, [{"id": "G1", "name": "safety", "category": "chemical", "importance": 0.95}], {"budget": 0.85}, {"attention_enabled": True, "attention_capacity": 4}, random_seed=42)
    res_off = orch.run("gt_off", "gt", "human_safety", obs, [{"id": "G1", "name": "safety", "category": "chemical", "importance": 0.95}], {"budget": 0.85}, {"attention_enabled": False, "attention_capacity": 4}, random_seed=42)
    prec_on = sum(1 for o in res_on.final_state.attention.selected_observations if o.id.startswith("haz_")) / 4
    prec_off = sum(1 for o in res_off.final_state.attention.selected_observations if o.id.startswith("haz_")) / 8
    assert prec_on == 1.0
    assert prec_off == 0.5


def test_clean_alembic_migration_on_fresh_db():
    fresh_db = "test_alembic_clean.db"
    if os.path.exists(fresh_db):
        os.remove(fresh_db)
    env = {**os.environ, "DATABASE_URL": f"sqlite:///./{fresh_db}"}
    try:
        proc = subprocess.run(
            [sys.executable, "-m", "alembic", "-c", "backend/alembic.ini", "upgrade", "head"],
            env=env,
            capture_output=True,
            text=True,
            check=True,
        )
        assert "Running upgrade" in proc.stderr or "Running upgrade" in proc.stdout or proc.returncode == 0
    finally:
        if os.path.exists(fresh_db):
            os.remove(fresh_db)
