import pytest
from starlette.websockets import WebSocketDisconnect

from backend.core.config import get_settings


def _register(client, email: str, name: str) -> str:
    r = client.post(
        "/api/v1/auth/register",
        json={"email": email, "full_name": name, "password": "strong-password-999"},
    )
    assert r.status_code == 200
    return r.json()["access_token"]


def test_complete_e2e_human_safety_education_and_complex_decision_workflows(client):
    tok = _register(client, "e2e_researcher@mindtrace.lab", "Dr. E2E")
    hdr = {"Authorization": f"Bearer {tok}"}

    # A. Human Safety with relevant + irrelevant signals
    hs_sc = client.post(
        "/api/v1/scenarios",
        headers=hdr,
        json={
            "domain_id": "human_safety",
            "name": "Phase C Human Safety Distractor Test",
            "observations": [
                {"id": "haz1", "source": "gas", "label": "Solvent Vapor Leak", "category": "chemical", "value": 450, "severity": 0.92, "urgency": 0.90, "reliability": 0.95},
                {"id": "haz2", "source": "elec", "label": "Arc Fault Alert", "category": "electrical", "value": 1, "severity": 0.85, "urgency": 0.85, "reliability": 0.90},
                {"id": "noise1", "source": "hvac", "label": "Routine HVAC Hum", "category": "noise", "value": 5, "severity": 0.08, "urgency": 0.05, "reliability": 0.90},
                {"id": "noise2", "source": "door", "label": "Lobby Door Open", "category": "noise", "value": 1, "severity": 0.05, "urgency": 0.05, "reliability": 0.90},
            ],
            "goals": [{"id": "G1", "name": "Minimize exposure", "category": "chemical", "importance": 0.95}],
            "constraints": {"budget": 0.85, "max_risk": 0.55},
            "parameters": {"attention_capacity": 2, "affective_enabled": True},
        },
    ).json()
    hs_run = client.post("/api/v1/simulations/run", headers=hdr, json={"scenario_id": hs_sc["id"], "random_seed": 42}).json()
    attended_ids = [o["id"] for o in hs_run["final_state"]["attention"]["selected_observations"]]
    assert set(attended_ids) == {"haz1", "haz2"}
    assert set(hs_run["final_state"]["attention"]["suppressed_ids"]) == {"noise1", "noise2"}
    hs_rep = client.post(
        "/api/v1/reports/generate",
        headers=hdr,
        json={"report_type": "simulation", "title": "HS Audit", "format": "json", "simulation_id": hs_run["id"]},
    ).json()
    assert hs_run["id"] in hs_rep["content"]

    # B. Education & Learning
    edu_sc = client.post(
        "/api/v1/scenarios",
        headers=hdr,
        json={
            "domain_id": "education_learning",
            "name": "Phase C Education Adaptive Mastery",
            "observations": [
                {"id": "e1", "source": "tracker", "label": "Chain Rule Error Rate 65%", "category": "pedagogy", "value": 0.65, "severity": 0.80, "urgency": 0.75, "reliability": 0.92},
                {"id": "e2", "source": "quiz", "label": "Multi-Step Latency Spike", "category": "cognitive_load", "value": 95, "severity": 0.68, "urgency": 0.62, "reliability": 0.88},
            ],
            "goals": [{"id": "G_edu", "name": "Mastery without overload", "category": "pedagogy", "importance": 0.90}],
            "constraints": {"budget": 0.80, "max_risk": 0.55},
        },
    ).json()
    edu_run = client.post("/api/v1/simulations/run", headers=hdr, json={"scenario_id": edu_sc["id"], "random_seed": 42}).json()
    assert len(edu_run["final_state"]["memory"]["retrieved_semantic"]) >= 1
    assert len(edu_run["final_state"]["planning"]["candidate_plans"]) >= 2
    assert "mastery_gain_estimate" in edu_run["outcome_summary"]["evaluation_metrics"]

    # C. Complex Decision Making + What-if Comparison
    cd_sc = client.post(
        "/api/v1/scenarios",
        headers=hdr,
        json={
            "domain_id": "complex_decision",
            "name": "Phase C Grid Resilience MCDA",
            "observations": [
                {"id": "c1", "source": "grid", "label": "Peak Load Deficit", "category": "demand", "value": 18, "severity": 0.82, "urgency": 0.75, "reliability": 0.88},
                {"id": "c2", "source": "reg", "label": "Reserve Mandate", "category": "compliance", "value": "Q4", "severity": 0.75, "urgency": 0.70, "reliability": 0.95},
            ],
            "goals": [{"id": "G_cd", "name": "Grid resilience", "importance": 0.92}],
            "constraints": {"budget": 0.80, "max_risk": 0.60},
        },
    ).json()
    cd_run = client.post("/api/v1/simulations/run", headers=hdr, json={"scenario_id": cd_sc["id"], "random_seed": 42}).json()
    decs = client.get(f"/api/v1/decisions?simulation_id={cd_run['id']}", headers=hdr).json()
    assert len(decs) == 1 and len(decs[0]["alternatives"]) >= 2

    wi = client.post(
        "/api/v1/simulations/what-if",
        headers=hdr,
        json={
            "base_simulation_id": cd_run["id"],
            "parameter_overrides": {"affective_enabled": False},
            "constraint_overrides": {"budget": 0.50},
        },
    ).json()
    assert wi["diff"]["utility_delta"] != 0.0


def test_complete_cross_user_isolation_subresources_memory_reports_decisions_and_ws(client, monkeypatch):
    tok_a = _register(client, "iso_a@mindtrace.lab", "Iso A")
    tok_b = _register(client, "iso_b@mindtrace.lab", "Iso B")
    hdr_a = {"Authorization": f"Bearer {tok_a}"}
    hdr_b = {"Authorization": f"Bearer {tok_b}"}

    # User A creates private scenario, runs simulation, creates manual memory, and generates report
    sc_id = client.post(
        "/api/v1/scenarios",
        headers=hdr_a,
        json={
            "domain_id": "human_safety",
            "name": "Private Iso A Scenario",
            "observations": [{"id": "o1", "label": "Leak", "category": "chemical", "value": 200, "severity": 0.8, "urgency": 0.8, "reliability": 0.9}],
            "goals": [{"id": "G1", "name": "Safety", "importance": 0.9}],
            "constraints": {"budget": 0.85},
        },
    ).json()["id"]
    sim_id = client.post("/api/v1/simulations/run", headers=hdr_a, json={"scenario_id": sc_id, "random_seed": 42}).json()["id"]
    mem_id = client.post(
        "/api/v1/memory",
        headers=hdr_a,
        json={"domain_id": "human_safety", "memory_type": "semantic", "title": "Iso A Secret Rule", "tags": ["secret"], "importance": 0.9},
    ).json()["id"]
    rep_id = client.post(
        "/api/v1/reports/generate",
        headers=hdr_a,
        json={"report_type": "cognitive_trace", "title": "Iso A Report", "format": "csv", "simulation_id": sim_id},
    ).json()["id"]
    dec_id = client.get(f"/api/v1/decisions?simulation_id={sim_id}", headers=hdr_a).json()[0]["id"]

    # User B must NOT see User A's private records in list endpoints
    assert all(r["id"] != sim_id for r in client.get("/api/v1/simulations", headers=hdr_b).json())
    assert all(m["id"] != mem_id for m in client.get("/api/v1/memory", headers=hdr_b).json())
    assert all(r["id"] != rep_id for r in client.get("/api/v1/reports", headers=hdr_b).json())
    assert all(d["id"] != dec_id for d in client.get("/api/v1/decisions", headers=hdr_b).json())

    # User B must receive 403 Forbidden on direct IDOR reads/writes
    assert client.get(f"/api/v1/simulations/{sim_id}/snapshots", headers=hdr_b).status_code == 403
    assert client.get(f"/api/v1/simulations/{sim_id}/messages", headers=hdr_b).status_code == 403
    assert client.get(f"/api/v1/simulations/{sim_id}/executions", headers=hdr_b).status_code == 403
    assert client.get(f"/api/v1/memory/{mem_id}", headers=hdr_b).status_code == 403
    assert client.delete(f"/api/v1/memory/{mem_id}", headers=hdr_b).status_code == 403
    assert client.get(f"/api/v1/reports/{rep_id}/download", headers=hdr_b).status_code == 403
    assert client.get(f"/api/v1/decisions/{dec_id}", headers=hdr_b).status_code == 403

    # WebSocket Authorization checks
    # 1. Authorized User A connects via ?token=... and receives real events + complete
    with client.websocket_connect(f"/api/v1/simulations/ws/{sim_id}?token={tok_a}") as ws:
        received = []
        while True:
            msg = ws.receive_json()
            received.append(msg)
            if msg.get("type") == "complete":
                break
        assert len(received) >= 10

    # 2. User B is rejected (policy violation 1008) on User A's private simulation WebSocket
    with pytest.raises(WebSocketDisconnect):
        with client.websocket_connect(f"/api/v1/simulations/ws/{sim_id}?token={tok_b}") as ws:
            ws.receive_json()

    # 3. Unauthenticated WS rejected in strict mode
    monkeypatch.setenv("AUTH_MODE", "strict")
    get_settings.cache_clear()
    try:
        with pytest.raises(WebSocketDisconnect):
            with client.websocket_connect(f"/api/v1/simulations/ws/{sim_id}") as ws:
                ws.receive_json()
    finally:
        monkeypatch.delenv("AUTH_MODE", raising=False)
        get_settings.cache_clear()
