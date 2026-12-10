from backend.cognitive.attention import AttentionModule
from backend.cognitive.decision import DecisionMakingModule
from backend.cognitive.emotion import EmotionMotivationModule
from backend.cognitive.learning import LearningModule
from backend.cognitive.memory import MemoryModule
from backend.cognitive.metacognition import MetacognitionModule
from backend.cognitive.perception import PerceptionModule
from backend.cognitive.planning import PlanningModule
from backend.cognitive.reasoning import ReasoningModule
from backend.cognitive.state import CognitiveState, MemoryEntry, RawObservation


def _sample_state() -> CognitiveState:
    return CognitiveState(
        simulation_id="sim_test_1",
        scenario_id="sc_test_1",
        domain_id="human_safety",
        raw_observations=[
            RawObservation(id="o1", label="Gas Leak", category="chemical", value=400, severity=0.9, urgency=0.9, reliability=0.95),
            RawObservation(id="o2", label="Arc Fault", category="electrical", value=1, severity=0.8, urgency=0.85, reliability=0.9),
            RawObservation(id="o3", label="Missing Sensor", category="thermal", value=None, severity=0.6, urgency=0.5, reliability=0.45),
            RawObservation(id="o4", label="Routine Fan", category="noise", value=10, severity=0.1, urgency=0.1, reliability=0.9),
        ],
        goals=[{"id": "G1", "name": "safety", "category": "chemical", "importance": 0.95}],
        constraints={"budget": 0.85, "max_risk": 0.55},
    )


def test_full_cognitive_pipeline_modules():
    state = _sample_state()

    perc = PerceptionModule().run(state)
    assert len(perc.observations) == 4
    assert "o3.value" in perc.missing_fields
    assert perc.ambiguity_score > 0.0

    att = AttentionModule().run(state, enabled=True, capacity_limit=2)
    assert len(att.selected_observations) == 2
    assert len(att.suppressed_ids) == 2
    assert att.selected_observations[0].id == "o1"

    mem = MemoryModule().run(
        state,
        memory_bank=[
            MemoryEntry(id="m1", memory_type="semantic", title="Gas Leak Protocol", tags=["chemical", "gas"], importance=0.9, recency_score=0.9),
            MemoryEntry(id="m2", memory_type="episodic", title="Prior Sector B Event", tags=["human_safety"], importance=0.7, recency_score=0.8),
        ],
        enabled=True,
    )
    assert len(mem.working_memory) == 2
    assert len(mem.retrieved_semantic) == 1
    assert len(mem.retrieved_episodic) == 1

    reas = ReasoningModule().run(state, domain_rules=[{"id": "r1", "severity_threshold": 0.7}])
    assert "r1" in reas.rules_triggered
    assert abs(sum(reas.beliefs.values()) - 1.0) < 0.02

    aff_on = EmotionMotivationModule().run(state, enabled=True)
    assert aff_on.enabled is True
    assert aff_on.arousal > 0.0

    plan = PlanningModule().run(state)
    assert len(plan.candidate_plans) == 3
    assert plan.selected_plan_id is not None

    dec = DecisionMakingModule().run(state)
    assert len(dec.alternatives) == 3
    assert dec.selected_alternative_id is not None
    assert any(a.regret_score == 0.0 for a in dec.alternatives)

    learn = LearningModule().run(state, enabled=True)
    assert learn.stored_experience_id is not None

    meta = MetacognitionModule().run(state)
    assert 0.0 < meta.calibrated_confidence < 1.0
    assert abs(meta.calibrated_confidence + meta.epistemic_uncertainty - 1.0) < 1e-4


def test_affective_ablation_neutral_baseline():
    state = _sample_state()
    PerceptionModule().run(state)
    ReasoningModule().run(state)
    aff_off = EmotionMotivationModule().run(state, enabled=False)
    assert aff_off.enabled is False
    assert aff_off.risk_aversion_modifier == 1.0
