from backend.domains.registry import get_all_domains
from backend.orchestration.coordinator import CognitiveOrchestrator


def test_all_ten_domains_execute_through_orchestrator():
    orch = CognitiveOrchestrator()
    for dom in get_all_domains():
        templates = dom.get_templates()
        assert len(templates) >= 1, f"{dom.domain_id} missing templates"
        tpl = templates[0]
        res = orch.run(
            simulation_id=f"sim_{dom.domain_id}",
            scenario_id=tpl.id,
            domain_id=dom.domain_id,
            raw_observations=tpl.observations,
            goals=tpl.goals,
            constraints=tpl.constraints,
            parameters=tpl.parameters,
            random_seed=42,
        )
        assert res.final_state.decision is not None
        assert res.final_state.metacognition is not None
        for metric_name in dom.evaluation_metrics:
            assert metric_name in res.evaluation_metrics, f"{dom.domain_id} missing metric {metric_name}"


def test_critic_conflict_and_replanning_under_tight_budget():
    orch = CognitiveOrchestrator()
    dom = get_all_domains()[0]  # human_safety
    tpl = dom.get_templates()[0]
    res = orch.run(
        simulation_id="sim_tight_budget",
        scenario_id=tpl.id,
        domain_id="human_safety",
        raw_observations=tpl.observations,
        goals=tpl.goals,
        constraints={"budget": 0.05, "max_risk": 0.10},
        parameters={"attention_capacity": 4, "affective_enabled": True, "critic_enabled": True},
        random_seed=42,
    )
    stages = [e.stage for e in res.events]
    assert "critic_review" in stages
    # Under tight budget (0.30), Critic flags constraint violation and triggers replanning
    assert "replanning" in stages
    assert "critic_recheck" in stages


def test_public_scenario_crud_and_validation(client):
    # Public research mode: no fake auth routes
    assert client.post("/api/v1/auth/demo-login").status_code == 404

    # Create scenario directly
    sc_res = client.post(
        "/api/v1/scenarios",
        json={
            "domain_id": "human_safety",
            "name": "Public Safety Scenario",
            "observations": [
                {"id": "o1", "label": "Vapor", "category": "chemical", "value": 100, "severity": 0.7, "urgency": 0.7, "reliability": 0.9}
            ],
            "goals": [{"id": "G1", "name": "Safety", "importance": 0.9}],
            "constraints": {"budget": 0.8},
        },
    )
    assert sc_res.status_code == 200
    sc_id = sc_res.json()["id"]

    # Read, update, and delete cleanly
    assert client.get(f"/api/v1/scenarios/{sc_id}").status_code == 200
    assert client.patch(f"/api/v1/scenarios/{sc_id}", json={"name": "Updated Safety Scenario"}).status_code == 200
    assert client.get(f"/api/v1/scenarios/{sc_id}").json()["name"] == "Updated Safety Scenario"
    assert client.delete(f"/api/v1/scenarios/{sc_id}").status_code == 200
    assert client.get(f"/api/v1/scenarios/{sc_id}").status_code == 404


def test_closed_loop_feedback_and_compare_runs(client):
    sc_res = client.post(
        "/api/v1/scenarios",
        json={
            "domain_id": "education_learning",
            "name": "Feedback Loop Test",
            "observations": [
                {"id": "o1", "label": "Prereq Gap", "category": "pedagogy", "value": 0.6, "severity": 0.75, "urgency": 0.7, "reliability": 0.9}
            ],
            "goals": [{"id": "G1", "name": "Mastery", "importance": 0.9}],
            "constraints": {"budget": 0.85},
        },
    )
    sc_id = sc_res.json()["id"]

    run1 = client.post("/api/v1/simulations/run", json={"scenario_id": sc_id, "random_seed": 42}).json()
    fb = client.post(f"/api/v1/simulations/{run1['id']}/feedback?outcome_score=0.91&notes=High+mastery").json()
    assert fb["learning_delta"]["current_performance"] == 0.91

    run2 = client.post("/api/v1/simulations/run", json={"scenario_id": sc_id, "random_seed": 42}).json()
    assert run2["final_state"]["learning"]["previous_performance"] == 0.91

    cmp_res = client.get(f"/api/v1/simulations/compare?run_a={run1['id']}&run_b={run2['id']}")
    assert cmp_res.status_code == 200
    assert "diff" in cmp_res.json()
