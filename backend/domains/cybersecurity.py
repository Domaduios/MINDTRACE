"""Domain 6: Cybersecurity Reasoning (Defensive & Educational Simulation Only)."""

from typing import Any, Dict, List
from backend.cognitive.state import CognitiveState
from backend.domains.base import BaseDomain, DomainTemplate


class CybersecurityDomain(BaseDomain):
    domain_id = "cybersecurity"
    name = "Cybersecurity Reasoning"
    category = "Defensive Security"
    description = (
        "Defensive and educational simulation of synthetic security alert ingestion, "
        "threat prioritization, false-positive analysis, and containment trade-offs."
    )
    safety_notice = (
        "DEFENSIVE & EDUCATIONAL SIMULATION ONLY. Contains no offensive exploitation "
        "or intrusion capabilities."
    )
    evaluation_metrics = ["decision_utility", "false_positive_resilience", "calibrated_confidence", "risk_score"]

    def get_rules(self) -> List[Dict[str, Any]]:
        return [{"id": "rule_isolate_endpoint", "name": "Suspicious Auth Spike Isolation", "severity_threshold": 0.75}]

    def get_templates(self) -> List[DomainTemplate]:
        return [
            DomainTemplate(
                id="sec_soc_triage",
                domain_id=self.domain_id,
                name="Synthetic SOC Alert Triage & False-Positive Check",
                description="Simulated burst of anomalous authentication alerts alongside scheduled backup traffic.",
                difficulty="medium",
                observations=[
                    {"id": "obs_auth", "source": "synthetic_siem", "label": "Anomalous Token Refresh Burst", "category": "identity", "value": 140, "severity": 0.79, "urgency": 0.82, "reliability": 0.84},
                    {"id": "obs_backup", "source": "ops_calendar", "label": "Scheduled Nightly Snapshot Window", "category": "maintenance", "value": "active", "severity": 0.25, "urgency": 0.20, "reliability": 0.96},
                ],
                goals=[{"id": "G_defend", "name": "Contain true threats while minimizing operational false positives", "category": "defense", "importance": 0.92}],
                constraints={"budget": 0.80, "max_risk": 0.50},
            )
        ]

    def evaluate(self, state: CognitiveState) -> Dict[str, float]:
        base = super().evaluate(state)
        base["false_positive_resilience"] = round(max(0.1, 1.0 - (state.perception.ambiguity_score if state.perception else 0.3)), 4)
        return base
