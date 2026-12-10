from backend.domains.registry import get_all_domains, get_all_templates
from backend.orchestration.coordinator import CognitiveOrchestrator


def test_all_ten_domains_registered_and_have_templates():
    domains = get_all_domains()
    assert len(domains) == 10
    templates = get_all_templates()
    assert len(templates) >= 10


def test_orchestrator_deterministic_replay():
    orch = CognitiveOrchestrator()
    domain_id = "human_safety"
    tpl = get_all_domains()[0].get_templates()[0]

    res1 = orch.run(
        simulation_id="sim_a",
        scenario_id="sc_1",
        domain_id=domain_id,
        raw_observations=tpl.observations,
        goals=tpl.goals,
        constraints=tpl.constraints,
        parameters=tpl.parameters,
        random_seed=42,
    )
    res2 = orch.run(
        simulation_id="sim_a",
        scenario_id="sc_1",
        domain_id=domain_id,
        raw_observations=tpl.observations,
        goals=tpl.goals,
        constraints=tpl.constraints,
        parameters=tpl.parameters,
        random_seed=42,
    )

    assert res1.final_state.decision.selected_alternative_id == res2.final_state.decision.selected_alternative_id
    assert res1.final_state.metacognition.calibrated_confidence == res2.final_state.metacognition.calibrated_confidence
    assert res1.evaluation_metrics == res2.evaluation_metrics
    assert len(res1.agent_executions) >= 9
    assert len(res1.messages) >= 8
