"""Domain 5: Smart Cities & Transportation."""

from typing import Any, Dict, List
from backend.cognitive.state import CognitiveState
from backend.domains.base import BaseDomain, DomainTemplate


class SmartCitiesDomain(BaseDomain):
    domain_id = "smart_cities"
    name = "Smart Cities & Transportation"
    category = "Urban Systems"
    description = "Simulates urban traffic congestion, transit incident response, and multi-corridor resource allocation."
    evaluation_metrics = ["decision_utility", "congestion_mitigation_score", "calibrated_confidence", "risk_score"]

    def get_rules(self) -> List[Dict[str, Any]]:
        return [{"id": "rule_corridor_reroute", "name": "Arterial Bottleneck Reroute", "severity_threshold": 0.70}]

    def get_templates(self) -> List[DomainTemplate]:
        return [
            DomainTemplate(
                id="city_arterial_incident",
                domain_id=self.domain_id,
                name="Arterial Highway Incident & Transit Rerouting",
                description="Simulated peak-hour lane blockage with cascading bus corridor delays.",
                difficulty="medium",
                observations=[
                    {"id": "obs_block", "source": "loop_detector_14", "label": "Two-Lane Blockage on Ring Road", "category": "traffic", "value": 0.85, "severity": 0.84, "urgency": 0.88, "reliability": 0.94},
                    {"id": "obs_transit", "source": "transit_avl", "label": "Bus Line 7 Headway Delay (+14m)", "category": "transit", "value": 14, "severity": 0.66, "urgency": 0.72, "reliability": 0.90},
                ],
                goals=[{"id": "G_flow", "name": "Restore corridor throughput and emergency access", "category": "mobility", "importance": 0.88}],
                constraints={"budget": 0.85, "max_risk": 0.55},
            )
        ]

    def evaluate(self, state: CognitiveState) -> Dict[str, float]:
        base = super().evaluate(state)
        base["congestion_mitigation_score"] = round(min(0.96, base["decision_utility"] * 0.92 + 0.05), 4)
        return base
