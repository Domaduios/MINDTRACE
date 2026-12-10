from sqlalchemy.orm import Session

from backend.agents.registry import get_all_agents
from backend.core.security import hash_password
from backend.database.models import (
    AgentRecord,
    CognitiveModuleRecord,
    DomainRecord,
    ModelRegistryRecord,
    Scenario,
    ScenarioTemplate,
    User,
    Workspace,
)
from backend.domains.registry import get_all_domains, get_all_templates


COGNITIVE_MODULES_SEED = [
    {
        "id": "perception",
        "name": "Perception Module",
        "version": "1.0.0",
        "description": "Extracts features, normalizes sensory inputs, identifies entities, and quantifies ambiguity.",
        "mathematical_model": "A = 0.6 * missing_ratio + 0.4 * (1 - mean_reliability)",
        "config": {"normalize_bounds": [0.0, 1.0]},
    },
    {
        "id": "attention",
        "name": "Attention Module",
        "version": "1.0.0",
        "description": "Allocates bounded cognitive bandwidth via salience scoring and suppresses low-priority distractors.",
        "mathematical_model": "S_i = 0.42*sev + 0.33*urg + 0.15*rel + goal_bonus; H = -sum(P_i log2 P_i)",
        "config": {"capacity_limit": 5},
    },
    {
        "id": "memory",
        "name": "Memory Module",
        "version": "1.0.0",
        "description": "Multi-store memory (Sensory, Working 7+/-2, Long-Term, Episodic, Semantic) with provenance and expiration.",
        "mathematical_model": "R_m = 0.50*relevance + 0.30*recency + 0.20*importance",
        "config": {"working_capacity": 7},
    },
    {
        "id": "reasoning",
        "name": "Reasoning Module",
        "version": "1.0.0",
        "description": "Combines rule-based inference, Bayesian odds updating, hypothesis ranking, and contradiction detection.",
        "mathematical_model": "O(H|E) = O(H) * prod(1 + (LR_i - 1) * rel_i)",
        "config": {"bayesian_damping": True},
    },
    {
        "id": "emotion_motivation",
        "name": "Emotion & Motivation Module",
        "version": "1.0.0",
        "description": "Computational affective appraisal (valence, arousal, urgency) modulating risk aversion; toggleable for ablation.",
        "mathematical_model": "R_mod = 1.0 + 0.35 * arousal * max(0, -valence)",
        "config": {"enabled": True},
    },
    {
        "id": "planning",
        "name": "Planning Module",
        "version": "1.0.0",
        "description": "Generates candidate plans with step dependencies, resource estimates, obstacle prediction, and replanning.",
        "mathematical_model": "F(P) = clamp(1 - 0.40*(cost/budget) - 0.08*obstacles, 0.05, 0.99)",
        "config": {"max_candidates": 5},
    },
    {
        "id": "decision_making",
        "name": "Decision-Making Module",
        "version": "1.0.0",
        "description": "Multi-Criteria Decision Analysis (MCDA), Expected Utility, constraint checks, and Minimax Regret.",
        "mathematical_model": "U(a) = sum(w_c * score_{a,c}) - R_mod * risk_a * 0.20",
        "config": {"regret_analysis": True},
    },
    {
        "id": "learning",
        "name": "Learning Module",
        "version": "1.0.0",
        "description": "Versioned incremental parameter adaptation from feedback and episodic outcome storage.",
        "mathematical_model": "delta_w = lr * (perf_current - perf_prev)",
        "config": {"learning_rate": 0.1},
    },
    {
        "id": "metacognition",
        "name": "Metacognition Module",
        "version": "1.0.0",
        "description": "Calibrates confidence, estimates epistemic uncertainty, monitors consistency, and flags information gaps.",
        "mathematical_model": "Conf = 0.40*E_complete + 0.35*R_conf + 0.25*Consistency",
        "config": {"uncertainty_threshold": 0.45},
    },
]

MODEL_REGISTRY_SEED = [
    {
        "id": "mod_bayesian_reasoner_v1",
        "name": "Bayesian Evidence Aggregator",
        "model_type": "reasoning",
        "version": "1.0.0",
        "status": "active",
        "domain_compatibility": ["all"],
        "config": {"damping": "reliability_weighted"},
        "evaluation_results": {"note": "Deterministic baseline model; run Experiment Lab for domain-specific metrics."},
    },
    {
        "id": "mod_mcda_regret_v1",
        "name": "MCDA + Minimax Regret Evaluator",
        "model_type": "decision",
        "version": "1.0.0",
        "status": "active",
        "domain_compatibility": ["all"],
        "config": {"risk_penalty_coef": 0.20},
        "evaluation_results": {"note": "Supports weighted criteria and hard constraint validation."},
    },
    {
        "id": "mod_salience_attention_v1",
        "name": "Capacity-Bounded Salience Filter",
        "model_type": "attention",
        "version": "1.0.0",
        "status": "active",
        "domain_compatibility": ["all"],
        "config": {"default_capacity": 5},
        "evaluation_results": {"note": "Suppresses low-salience distractors while preserving goal-relevant signals."},
    },
    {
        "id": "mod_affective_appraisal_v1",
        "name": "Computational Affective Appraisal",
        "model_type": "emotion_motivation",
        "version": "1.0.0",
        "status": "active",
        "domain_compatibility": ["human_safety", "education_learning", "complex_decision"],
        "config": {"toggleable": True},
        "evaluation_results": {"note": "Explicitly toggleable for controlled ablation studies."},
    },
]


def seed_database(db: Session) -> None:
    # 1. Seed Domains
    for d in get_all_domains():
        if not db.get(DomainRecord, d.domain_id):
            db.add(
                DomainRecord(
                    id=d.domain_id,
                    name=d.name,
                    category=d.category,
                    description=d.description,
                    status=d.status,
                    supported_modules=d.supported_modules,
                    evaluation_metrics=d.evaluation_metrics,
                    safety_notice=d.safety_notice,
                )
            )
    db.flush()

    # 2. Seed Templates
    for tpl in get_all_templates():
        if not db.get(ScenarioTemplate, tpl.id):
            db.add(
                ScenarioTemplate(
                    id=tpl.id,
                    domain_id=tpl.domain_id,
                    name=tpl.name,
                    description=tpl.description,
                    difficulty=tpl.difficulty,
                    payload={
                        "observations": tpl.observations,
                        "goals": tpl.goals,
                        "constraints": tpl.constraints,
                        "parameters": tpl.parameters,
                    },
                )
            )
    db.flush()

    # 3. Seed Cognitive Modules
    for mod in COGNITIVE_MODULES_SEED:
        if not db.get(CognitiveModuleRecord, mod["id"]):
            db.add(CognitiveModuleRecord(**mod))

    # 4. Seed Agents
    for ag in get_all_agents():
        if not db.get(AgentRecord, ag.agent_id):
            db.add(AgentRecord(**ag.metadata()))

    # 5. Seed Model Registry
    for mr in MODEL_REGISTRY_SEED:
        if not db.get(ModelRegistryRecord, mr["id"]):
            db.add(ModelRegistryRecord(**mr))

    # 6. Seed Demo User & Workspace & 3 Initial Demo Scenarios (if no users exist)
    demo_user = db.query(User).filter(User.email == "scholar@mindtrace.lab").first()
    if not demo_user:
        demo_user = User(
            email="scholar@mindtrace.lab",
            full_name="Dr. Scholar",
            hashed_password=hash_password("mindtrace-demo"),
            role="lead_researcher",
            preferences={"language": "en", "theme": "dark"},
        )
        db.add(demo_user)
        db.flush()

        ws = Workspace(
            name="Primary Cognitive Lab",
            description="Default workspace for computational cognitive simulations.",
            owner_id=demo_user.id,
        )
        db.add(ws)
        db.flush()

        # Seed 3 initial demonstration scenarios for the 3 primary domains
        if db.query(Scenario).count() == 0:
            demo_template_ids = [
                "hs_workplace_multi_hazard",
                "edu_adaptive_calculus",
                "cd_grid_modernization",
            ]
            for tpl_id in demo_template_ids:
                tpl = db.get(ScenarioTemplate, tpl_id)
                if tpl:
                    db.add(
                        Scenario(
                            workspace_id=ws.id,
                            created_by=demo_user.id,
                            domain_id=tpl.domain_id,
                            template_id=tpl.id,
                            name=f"[Demo] {tpl.name}",
                            description=tpl.description,
                            observations=tpl.payload.get("observations", []),
                            goals=tpl.payload.get("goals", []),
                            constraints=tpl.payload.get("constraints", {}),
                            parameters=tpl.payload.get("parameters", {}),
                            enabled_modules=[m["id"] for m in COGNITIVE_MODULES_SEED],
                            enabled_agents=[a.agent_id for a in get_all_agents()],
                            memory_policy={"working_capacity": 7, "allow_episodic": True},
                            is_demo=True,
                        )
                    )

    db.commit()
