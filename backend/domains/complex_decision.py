"""Domain 4: Complex Decision Making."""

from typing import Any, Dict, List
from backend.cognitive.state import CognitiveState, MemoryEntry
from backend.domains.base import BaseDomain, DomainTemplate


class ComplexDecisionDomain(BaseDomain):
    domain_id = "complex_decision"
    name = "Complex Decision Making"
    category = "Decision Science"
    description = (
        "Multi-criteria decision analysis under uncertainty, explicit trade-off matrices, "
        "minimax regret evaluation, and what-if sensitivity analysis."
    )
    evaluation_metrics = [
        "decision_utility",
        "regret_minimization",
        "tradeoff_clarity",
        "calibrated_confidence",
    ]

    def get_rules(self) -> List[Dict[str, Any]]:
        return [
            {"id": "rule_regret_bound", "name": "Minimax Regret Guardrail", "severity_threshold": 0.60},
            {"id": "rule_constraint_budget", "name": "Hard Budget Ceiling", "severity_threshold": 0.50},
        ]

    def get_criteria_weights(self) -> Dict[str, float]:
        return {
            "effectiveness": 0.35,
            "safety": 0.25,
            "cost_efficiency": 0.25,
            "speed": 0.15,
        }

    def get_semantic_memories(self) -> List[MemoryEntry]:
        return [
            MemoryEntry(
                id="sem_cd_1",
                memory_type="semantic",
                title="Multi-Criteria Regret Minimization Principle",
                content={"rule": "Under high epistemic uncertainty, prefer robust alternatives with bounded worst-case regret."},
                tags=["complex_decision", "regret", "mcda", "uncertainty"],
                importance=0.90,
                recency_score=0.92,
                provenance="domain_knowledge:complex_decision",
            ),
        ]

    def get_templates(self) -> List[DomainTemplate]:
        return [
            DomainTemplate(
                id="cd_grid_modernization",
                domain_id=self.domain_id,
                name="Regional Energy Storage & Grid Resilience Allocation",
                description="Evaluate competing capital allocation strategies under demand volatility and supply-chain uncertainty.",
                difficulty="high",
                observations=[
                    {"id": "obs_peak", "source": "grid_forecast", "label": "Summer Peak Load Deficit (+18%)", "category": "demand", "value": 18, "severity": 0.80, "urgency": 0.72, "reliability": 0.86, "attributes": {"entity": "Grid_Region_North"}},
                    {"id": "obs_supply", "source": "procurement_index", "label": "Battery Cell Lead-Time Volatility", "category": "supply_chain", "value": "volatile", "severity": 0.68, "urgency": 0.65, "reliability": 0.78, "attributes": {"entity": "Tier1_Supplier"}},
                    {"id": "obs_policy", "source": "regulatory_feed", "label": "Clean Reserve Mandate Deadline", "category": "compliance", "value": "Q4", "severity": 0.74, "urgency": 0.70, "reliability": 0.95, "attributes": {"entity": "Energy_Regulator"}},
                ],
                goals=[{"id": "G_resilience", "name": "Maximize grid resilience within capital budget", "category": "strategy", "importance": 0.92}],
                constraints={"budget": 0.80, "max_risk": 0.60},
                parameters={"attention_capacity": 5, "affective_enabled": True},
            ),
        ]

    def evaluate(self, state: CognitiveState) -> Dict[str, float]:
        base = super().evaluate(state)
        alts = state.decision.alternatives if state.decision else []
        max_regret = max((a.regret_score for a in alts), default=0.0)
        base["regret_minimization"] = round(max(0.0, 1.0 - max_regret), 4)
        base["tradeoff_clarity"] = round(min(1.0, len(alts) / 3.0), 4)
        return base
