import csv
import io
import os
import subprocess
import sys

from backend.orchestration.coordinator import CognitiveOrchestrator


def test_csv_export_utf8_bom_arabic_english_and_escaping(client):
    sc_id = client.post(
        "/api/v1/scenarios",
        json={
            "domain_id": "human_safety",
            "name": "تقييم مخاطر السلامة, High-Risk \"Lab\"",
            "observations": [
                {"id": "o1", "label": "تسرب بخار, Level 2", "category": "chemical", "value": 300, "severity": 0.85, "urgency": 0.85, "reliability": 0.92}
            ],
            "goals": [{"id": "G1", "name": "Safety", "importance": 0.9}],
            "constraints": {"budget": 0.85},
        },
    ).json()["id"]

    sim_id = client.post("/api/v1/simulations/run", json={"scenario_id": sc_id, "random_seed": 42}).json()["id"]

    # Generate single-simulation trace CSV with Arabic + commas + quotes in title
    rep = client.post(
        "/api/v1/reports/generate",
        json={
            "report_type": "cognitive_trace",
            "title": "تقرير محاكاة, \"MINDTRACE\"\nTrace",
            "format": "csv",
            "simulation_id": sim_id,
        },
    ).json()
    dl = client.get(f"/api/v1/reports/{rep['id']}/download")
    assert dl.status_code == 200
    assert dl.headers["content-type"].startswith("text/csv")
    assert dl.content.startswith(b"\xef\xbb\xbf")

    rows = list(csv.DictReader(io.StringIO(dl.content.decode("utf-8-sig"))))
    assert len(rows) >= 5
    assert rows[0]["Record Type"] == "simulation_summary"
    assert rows[0]["Simulation ID"] == sim_id
    assert "تقرير محاكاة" in rows[0]["Rationale / Notes"]
    # Every row must have uniform columns with no broken splits
    assert all(len(r) == 13 and None not in r for r in rows)

    # Also test platform-wide summary CSV
    rep_all = client.post(
        "/api/v1/reports/generate",
        json={"report_type": "platform_summary", "title": "All Runs", "format": "csv"},
    ).json()
    dl_all = client.get(f"/api/v1/reports/{rep_all['id']}/download")
    assert dl_all.content.startswith(b"\xef\xbb\xbf")
    rows_all = list(csv.DictReader(io.StringIO(dl_all.content.decode("utf-8-sig"))))
    assert len(rows_all) >= 1
    assert "Simulation ID" in rows_all[0] and "Expected Utility" in rows_all[0]


def test_input_validation_rejects_malformed_payloads(client):
    # Unknown domain returns structured 404
    res = client.post(
        "/api/v1/scenarios",
        json={"domain_id": "nonexistent_domain", "name": "Bad", "observations": []},
    )
    assert res.status_code == 404

    # Missing required scenario_id returns 422
    assert client.post("/api/v1/simulations/run", json={}).status_code == 422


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
