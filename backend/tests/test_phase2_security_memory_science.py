from backend.core.config import get_settings
from backend.database.models import MemoryAssociationRecord, MemoryItemRecord
from backend.domains.registry import get_domain
from backend.orchestration.coordinator import CognitiveOrchestrator


def test_strict_production_auth_mode_rejects_unauthenticated(client, monkeypatch):
    monkeypatch.setenv("AUTH_MODE", "strict")
    get_settings.cache_clear()
    try:
        # Unauthenticated requests must be rejected with 401
        assert client.get("/api/v1/scenarios").status_code == 401
        assert client.get("/api/v1/simulations").status_code == 401
        assert client.get("/api/v1/memory").status_code == 401
        assert client.get("/api/v1/reports").status_code == 401

        # Invalid token must be rejected
        assert client.get(
            "/api/v1/scenarios",
            headers={"Authorization": "Bearer invalid.jwt.token"},
        ).status_code == 401

        # Demo login must be disabled in strict mode
        assert client.post("/api/v1/auth/demo-login").status_code == 403

        # Health remains accessible
        assert client.get("/api/v1/health").status_code == 200

        # Valid registration & JWT access works
        reg = client.post(
            "/api/v1/auth/register",
            json={"email": "strict_user@mindtrace.lab", "full_name": "Strict User", "password": "strict-password-123"},
        )
        assert reg.status_code == 200
        token = reg.json()["access_token"]
        assert client.get("/api/v1/scenarios", headers={"Authorization": f"Bearer {token}"}).status_code == 200
    finally:
        monkeypatch.delenv("AUTH_MODE", raising=False)
        get_settings.cache_clear()


def test_rate_limiting_protects_auth_endpoints(client, monkeypatch):
    monkeypatch.setenv("AUTH_RATE_LIMIT_PER_MINUTE", "3")
    get_settings.cache_clear()
    try:
        for _ in range(3):
            r = client.post("/api/v1/auth/logout")
            assert r.status_code == 200
        blocked = client.post("/api/v1/auth/logout")
        assert blocked.status_code == 429
        assert "Retry-After" in blocked.headers
    finally:
        monkeypatch.delenv("AUTH_RATE_LIMIT_PER_MINUTE", raising=False)
        get_settings.cache_clear()


def test_five_memory_stores_and_associations_persist(client, db_session):
    sc_res = client.post(
        "/api/v1/scenarios",
        json={
            "domain_id": "human_safety",
            "name": "Memory Consolidation Test",
            "observations": [
                {"id": "o1", "label": "Solvent Vapor", "category": "chemical", "value": 380, "severity": 0.85, "urgency": 0.85, "reliability": 0.95}
            ],
            "goals": [{"id": "G1", "name": "Safety", "category": "chemical", "importance": 0.95}],
            "constraints": {"budget": 0.90, "max_risk": 0.60},
        },
    )
    assert sc_res.status_code == 200
    sc_id = sc_res.json()["id"]

    run1 = client.post("/api/v1/simulations/run", json={"scenario_id": sc_id, "random_seed": 42}).json()
    mem1 = run1["final_state"]["memory"]
    assert len(mem1["sensory_buffer"]) == 1
    assert mem1["sensory_buffer"][0]["memory_type"] == "sensory"
    assert len(mem1["working_memory"]) == 1
    assert len(mem1["retrieved_semantic"]) >= 1

    # Verify Long-Term and Episodic records + associations created in DB
    lt_count = db_session.query(MemoryItemRecord).filter(MemoryItemRecord.memory_type == "long_term").count()
    ep_count = db_session.query(MemoryItemRecord).filter(MemoryItemRecord.memory_type == "episodic").count()
    assoc_count = db_session.query(MemoryAssociationRecord).count()
    assert ep_count >= 1
    assert lt_count >= 1
    assert assoc_count >= 1

    # Second run retrieves consolidated long-term memory
    run2 = client.post("/api/v1/simulations/run", json={"scenario_id": sc_id, "random_seed": 42}).json()
    mem2 = run2["final_state"]["memory"]
    assert len(mem2["retrieved_long_term"]) >= 1


def test_controlled_scientific_ablation_suite():
    orch = CognitiveOrchestrator()
    target_domains = ["human_safety", "education_learning", "complex_decision"]
    ablation_configs = {
        "baseline": {"attention_enabled": False, "memory_enabled": False, "critic_enabled": False, "learning_enabled": False, "affective_enabled": False},
        "full_core": {"attention_enabled": True, "memory_enabled": True, "critic_enabled": True, "learning_enabled": True, "affective_enabled": True},
        "no_attention": {"attention_enabled": False, "memory_enabled": True, "critic_enabled": True, "learning_enabled": True, "affective_enabled": True},
        "no_memory": {"attention_enabled": True, "memory_enabled": False, "critic_enabled": True, "learning_enabled": True, "affective_enabled": True},
        "no_critic": {"attention_enabled": True, "memory_enabled": True, "critic_enabled": False, "learning_enabled": True, "affective_enabled": True},
        "no_learning": {"attention_enabled": True, "memory_enabled": True, "critic_enabled": True, "learning_enabled": False, "affective_enabled": True},
    }

    for dom_id in target_domains:
        tpl = get_domain(dom_id).get_templates()[0]
        results = {}
        for cfg_name, params in ablation_configs.items():
            res = orch.run(
                simulation_id=f"sci_{dom_id}_{cfg_name}",
                scenario_id=tpl.id,
                domain_id=dom_id,
                raw_observations=tpl.observations,
                goals=tpl.goals,
                constraints=tpl.constraints,
                parameters={**tpl.parameters, **params},
                random_seed=42,
            )
            results[cfg_name] = res

        # Verify ablation flags genuinely alter cognitive state
        assert results["no_memory"].final_state.memory.working_memory == []
        assert results["full_core"].final_state.memory.working_memory != []
        assert results["no_learning"].final_state.learning.learning_enabled is False
        assert results["full_core"].final_state.learning.learning_enabled is True
        assert any(e.stage == "critic_review" for e in results["full_core"].events)
        assert not any(e.stage == "critic_review" for e in results["no_critic"].events)
