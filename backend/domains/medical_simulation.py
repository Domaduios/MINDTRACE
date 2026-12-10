"""Domain 2: Medical Cognitive Simulation (Educational & Research Simulation Only)."""

from typing import Any, Dict, List
from backend.cognitive.state import CognitiveState
from backend.domains.base import BaseDomain, DomainTemplate


class MedicalSimulationDomain(BaseDomain):
    domain_id = "medical_simulation"
    name = "Medical Cognitive Simulation"
    category = "Clinical Research Simulation"
    description = (
        "Educational and research simulation of synthetic clinical evidence gathering, "
        "differential hypothesis comparison, and epistemic uncertainty tracking."
    )
    safety_notice = (
        "EDUCATIONAL & RESEARCH SIMULATION ONLY. Never use as a medical diagnosis, "
        "clinical decision support, or treatment tool for real patients."
    )
    evaluation_metrics = ["decision_utility", "evidence_completeness", "calibrated_confidence", "epistemic_uncertainty"]

    def get_rules(self) -> List[Dict[str, Any]]:
        return [{"id": "rule_differential_uncertainty", "name": "High Uncertainty Information-Seeking", "severity_threshold": 0.65}]

    def get_templates(self) -> List[DomainTemplate]:
        return [
            DomainTemplate(
                id="med_synthetic_triage",
                domain_id=self.domain_id,
                name="Synthetic Case: Multi-Symptom Evidence Evaluation",
                description="Synthetic educational case modeling conflicting biomarker reliability and differential uncertainty.",
                difficulty="medium",
                observations=[
                    {"id": "obs_temp", "source": "synthetic_chart", "label": "Synthetic Fever Marker (38.9C)", "category": "vital", "value": 38.9, "severity": 0.72, "urgency": 0.70, "reliability": 0.92},
                    {"id": "obs_lab", "source": "synthetic_lab", "label": "Ambiguous Inflammatory Panel", "category": "biomarker", "value": None, "severity": 0.60, "urgency": 0.65, "reliability": 0.52},
                ],
                goals=[{"id": "G_info", "name": "Maximize differential clarity and minimize premature closure", "category": "research", "importance": 0.90}],
                constraints={"budget": 0.90, "max_risk": 0.50},
            )
        ]

    def evaluate(self, state: CognitiveState) -> Dict[str, float]:
        base = super().evaluate(state)
        base["evidence_completeness"] = state.metacognition.evidence_completeness if state.metacognition else 0.5
        return base
