"""Domain 7: Business Intelligence."""

from typing import Any, Dict, List
from backend.cognitive.state import CognitiveState, MemoryEntry
from backend.domains.base import BaseDomain, DomainTemplate


class BusinessIntelligenceDomain(BaseDomain):
    domain_id = "business_intelligence"
    name = "Business Intelligence"
    category = "Enterprise Strategy"
    description = "Models strategic resource allocation, market risk evaluation, and expected utility trade-offs."
    evaluation_metrics = ["decision_utility", "roi_efficiency", "calibrated_confidence", "risk_score"]

    def get_rules(self) -> List[Dict[str, Any]]:
        return [{"id": "rule_margin_guardrail", "name": "Capital Margin Preservation", "severity_threshold": 0.60}]

    def get_semantic_memories(self) -> List[MemoryEntry]:
        return [
            MemoryEntry(
                id="sem_bi_1",
                memory_type="semantic",
                title="Capital Allocation Under Cost Inflation",
                content={"rule": "Staged capacity expansion reduces downside risk during freight cost volatility."},
                tags=["business_intelligence", "market", "cost", "roi"],
                importance=0.84,
                recency_score=0.9,
                provenance="domain_knowledge:business_intelligence",
            )
        ]

    def get_templates(self) -> List[DomainTemplate]:
        return [
            DomainTemplate(
                id="bi_capacity_expansion",
                domain_id=self.domain_id,
                name="Q3 Capacity Expansion vs Margin Preservation",
                description="Evaluate regional fulfillment expansion under demand uncertainty and capital constraints.",
                difficulty="medium",
                observations=[
                    {"id": "obs_demand", "source": "forecast_model", "label": "Regional Order Growth (+22%)", "category": "market", "value": 0.22, "severity": 0.65, "urgency": 0.60, "reliability": 0.85},
                    {"id": "obs_margin", "source": "finance_ledger", "label": "Freight Cost Inflation (+11%)", "category": "cost", "value": 0.11, "severity": 0.58, "urgency": 0.55, "reliability": 0.92},
                ],
                goals=[{"id": "G_roi", "name": "Balance growth capture with capital risk", "category": "strategy", "importance": 0.85}],
                constraints={"budget": 0.75, "max_risk": 0.60},
            )
        ]

    def evaluate(self, state: CognitiveState) -> Dict[str, float]:
        base = super().evaluate(state)
        base["roi_efficiency"] = round(min(0.95, base["decision_utility"] * 0.90 + 0.08), 4)
        return base
