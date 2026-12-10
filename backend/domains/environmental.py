"""Domain 9: Environmental Decisions."""

from typing import Any, Dict, List
from backend.cognitive.state import CognitiveState, MemoryEntry
from backend.domains.base import BaseDomain, DomainTemplate


class EnvironmentalDomain(BaseDomain):
    domain_id = "environmental"
    name = "Environmental Decisions"
    category = "Sustainability & Ecology"
    description = "Models resource scarcity, watershed/ecological interventions, and long-term sustainability trade-offs."
    evaluation_metrics = ["decision_utility", "sustainability_index", "calibrated_confidence", "risk_score"]

    def get_rules(self) -> List[Dict[str, Any]]:
        return [{"id": "rule_ecological_floor", "name": "Minimum Ecological Flow Reserve", "severity_threshold": 0.70}]

    def get_semantic_memories(self) -> List[MemoryEntry]:
        return [
            MemoryEntry(
                id="sem_env_1",
                memory_type="semantic",
                title="Watershed Ecological Threshold Standard",
                content={"rule": "Maintain minimum dissolved oxygen and downstream reserve before discretionary allocation."},
                tags=["environmental", "scarcity", "ecology"],
                importance=0.90,
                recency_score=0.92,
                provenance="domain_knowledge:environmental",
            )
        ]

    def get_templates(self) -> List[DomainTemplate]:
        return [
            DomainTemplate(
                id="env_watershed_scarcity",
                domain_id=self.domain_id,
                name="Watershed Drought Allocation & Ecological Reserve",
                description="Balance agricultural, municipal, and ecological reserve water allocations under drought projections.",
                difficulty="high",
                observations=[
                    {"id": "obs_reservoir", "source": "hydro_gauge", "label": "Reservoir Storage at 34% Capacity", "category": "scarcity", "value": 0.34, "severity": 0.81, "urgency": 0.75, "reliability": 0.96},
                    {"id": "obs_eco", "source": "bio_sensor", "label": "Downstream Dissolved Oxygen Drop", "category": "ecology", "value": 4.2, "severity": 0.74, "urgency": 0.70, "reliability": 0.90},
                ],
                goals=[{"id": "G_sustain", "name": "Preserve ecological threshold while meeting core demand", "category": "sustainability", "importance": 0.93}],
                constraints={"budget": 0.85, "max_risk": 0.50},
            )
        ]

    def evaluate(self, state: CognitiveState) -> Dict[str, float]:
        base = super().evaluate(state)
        base["sustainability_index"] = round(max(0.1, 1.0 - base["risk_score"] * 0.75), 4)
        return base
