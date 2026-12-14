def test_e2e_scenario_simulation_whatif_experiment_report(client):
    # 1. Health check
    r = client.get("/api/v1/health")
    assert r.status_code == 200
    assert r.json()["status"] == "healthy"

    # 2. List domains (all 10)
    r = client.get("/api/v1/domains")
    assert r.status_code == 200
    domains = r.json()
    assert len(domains) == 10

    # 3. Create scenario
    sc_payload = {
        "domain_id": "complex_decision",
        "name": "E2E Test Strategic Allocation",
        "description": "Automated E2E test scenario",
        "observations": [
            {"id": "obs_1", "source": "sensor", "label": "Demand Surge", "category": "market", "value": 0.8, "severity": 0.78, "urgency": 0.75, "reliability": 0.9},
            {"id": "obs_2", "source": "ledger", "label": "Supply Bottleneck", "category": "ops", "value": 0.6, "severity": 0.65, "urgency": 0.70, "reliability": 0.85},
        ],
        "goals": [{"id": "G1", "name": "Maximize resilience", "importance": 0.9}],
        "constraints": {"budget": 0.85, "max_risk": 0.60},
        "parameters": {"attention_capacity": 4, "affective_enabled": True},
    }
    r = client.post("/api/v1/scenarios", json=sc_payload)
    assert r.status_code == 200
    scenario_id = r.json()["id"]

    # 4. Run simulation
    r = client.post("/api/v1/simulations/run", json={"scenario_id": scenario_id, "random_seed": 42})
    assert r.status_code == 200
    sim = r.json()
    sim_id = sim["id"]
    assert sim["status"] == "completed"
    assert sim["outcome_summary"]["selected_decision"] != ""

    # 5. Inspect events, snapshots, messages, decisions
    assert len(client.get(f"/api/v1/simulations/{sim_id}/events").json()) >= 10
    assert len(client.get(f"/api/v1/simulations/{sim_id}/snapshots").json()) >= 10
    assert len(client.get(f"/api/v1/simulations/{sim_id}/messages").json()) >= 8
    assert len(client.get(f"/api/v1/decisions?simulation_id={sim_id}").json()) == 1

    # 6. Run What-If comparison
    r = client.post(
        "/api/v1/simulations/what-if",
        json={
            "base_simulation_id": sim_id,
            "parameter_overrides": {"affective_enabled": False},
            "constraint_overrides": {"budget": 0.50},
        },
    )
    assert r.status_code == 200
    assert "diff" in r.json()

    # 7. Run Experiment (Baseline vs Cognitive Core)
    r = client.post(
        "/api/v1/experiments",
        json={
            "name": "E2E Baseline vs Core",
            "domain_id": "complex_decision",
            "scenario_id": scenario_id,
            "ablation_type": "baseline_vs_core",
            "repetitions": 2,
            "base_seed": 42,
        },
    )
    assert r.status_code == 200
    assert len(r.json()["run"]["results_summary"]["variants"]) == 2

    # 8. Generate & download CSV report (UTF-8 BOM + clean academic columns)
    r = client.post(
        "/api/v1/reports/generate",
        json={"report_type": "cognitive_trace", "title": "E2E Trace", "format": "csv", "simulation_id": sim_id},
    )
    assert r.status_code == 200
    rep_id = r.json()["id"]
    dl = client.get(f"/api/v1/reports/{rep_id}/download")
    assert dl.status_code == 200
    assert dl.content.startswith(b"\xef\xbb\xbf")
    text = dl.content.decode("utf-8-sig")
    assert "Record Type,Simulation ID,Domain,Sequence,Cognitive Stage,Actor / Agent" in text
    assert "simulation_summary" in text
    assert "cognitive_stage" in text
