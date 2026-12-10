"""Domain 8: Social & Behavioral Simulation (Synthetic Populations Only)."""

from typing import Any, Dict, List
from backend.cognitive.state import CognitiveState, MemoryEntry
from backend.domains.base import BaseDomain, DomainTemplate


class SocialBehavioralDomain(BaseDomain):
    domain_id = "social_behavioral"
    name = "Social & Behavioral Simulation"
    category = "Computational Social Science"
    description = "Simulates synthetic population interactions, information diffusion, and group-level behavioral dynamics."
    safety_notice = "Operates strictly on synthetic population aggregates; does not infer sensitive traits of real individuals."
    evaluation_metrics = ["decision_utility", "diffusion_stabilization", "calibrated_confidence", "risk_score"]

    def get_rules(self) -> List[Dict[str, Any]]:
        return [{"id": "rule_cascade_dampening", "name": "Early Cascade Counter-Messaging", "severity_threshold": 0.65}]

    def get_semantic_memories(self) -> List[MemoryEntry]:
        return [
            MemoryEntry(
                id="sem_soc_1",
                memory_type="semantic",
                title="Network Diffusion Threshold Principle",
                content={"rule": "High-centrality trusted nodes stabilize information cascades faster than broadcast corrections."},
                tags=["social_behavioral", "diffusion", "trust"],
                importance=0.86,
                recency_score=0.9,
                provenance="domain_knowledge:social_behavioral",
            )
        ]

    def get_templates(self) -> List[DomainTemplate]:
        return [
            DomainTemplate(
                id="soc_misinfo_diffusion",
                domain_id=self.domain_id,
                name="Synthetic Information Diffusion & Trust Calibration",
                description="Evaluate public communication interventions in a synthetic network experiencing rumor cascade.",
                difficulty="medium",
                observations=[
                    {"id": "obs_cascade", "source": "synthetic_graph", "label": "High-Velocity Rumor Cascade (Cluster 4)", "category": "diffusion", "value": 0.74, "severity": 0.76, "urgency": 0.78, "reliability": 0.86},
                    {"id": "obs_trust", "source": "synthetic_survey", "label": "Baseline Institutional Trust Index", "category": "trust", "value": 0.58, "severity": 0.48, "urgency": 0.45, "reliability": 0.82},
                ],
                goals=[{"id": "G_social", "name": "Maximize accurate information adoption", "category": "communication", "importance": 0.88}],
                constraints={"budget": 0.80, "max_risk": 0.55},
            )
        ]

    def evaluate(self, state: CognitiveState) -> Dict[str, float]:
        base = super().evaluate(state)
        base["diffusion_stabilization"] = round(min(0.95, base["decision_utility"] * 0.88 + 0.08), 4)
        return base
