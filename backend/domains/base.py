from __future__ import annotations

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

from backend.cognitive.state import CognitiveState, MemoryEntry


class DomainTemplate(BaseModel):
    id: str
    domain_id: str
    name: str
    description: str
    difficulty: str = "medium"
    observations: List[Dict[str, Any]] = Field(default_factory=list)
    goals: List[Dict[str, Any]] = Field(default_factory=list)
    constraints: Dict[str, Any] = Field(default_factory=dict)
    parameters: Dict[str, Any] = Field(default_factory=dict)


class BaseDomain:
    domain_id: str = "base"
    name: str = "Base Domain"
    category: str = "General"
    description: str = ""
    status: str = "active"
    safety_notice: Optional[str] = None
    supported_modules: List[str] = [
        "perception",
        "attention",
        "memory",
        "reasoning",
        "emotion_motivation",
        "planning",
        "decision_making",
        "learning",
        "metacognition",
    ]
    evaluation_metrics: List[str] = [
        "decision_utility",
        "calibrated_confidence",
        "epistemic_uncertainty",
        "risk_score",
    ]

    def get_rules(self) -> List[Dict[str, Any]]:
        return []

    def get_plans(self) -> List[Dict[str, Any]] | None:
        return None

    def get_criteria_weights(self) -> Dict[str, float]:
        return {
            "effectiveness": 0.35,
            "safety": 0.30,
            "cost_efficiency": 0.20,
            "speed": 0.15,
        }

    def get_semantic_memories(self) -> List[MemoryEntry]:
        return []

    def get_templates(self) -> List[DomainTemplate]:
        return []

    def validate_scenario(self, observations: List[Dict[str, Any]], constraints: Dict[str, Any]) -> List[str]:
        errors: List[str] = []
        if not observations:
            errors.append("At least one observation is required.")
        if "budget" in constraints and float(constraints["budget"]) <= 0:
            errors.append("Constraint 'budget' must be positive.")
        return errors

    def evaluate(self, state: CognitiveState) -> Dict[str, float]:
        utility = state.decision.expected_utility if state.decision else 0.0
        conf = state.metacognition.calibrated_confidence if state.metacognition else 0.5
        unc = state.metacognition.epistemic_uncertainty if state.metacognition else 0.5
        sel_id = state.decision.selected_alternative_id if state.decision else None
        sel_alt = (
            next((a for a in state.decision.alternatives if a.alternative_id == sel_id), None)
            if state.decision and sel_id
            else None
        )
        risk = sel_alt.risk_score if sel_alt else 0.5
        return {
            "decision_utility": round(utility, 4),
            "calibrated_confidence": round(conf, 4),
            "epistemic_uncertainty": round(unc, 4),
            "risk_score": round(risk, 4),
        }

    def metadata(self) -> Dict[str, Any]:
        return {
            "id": self.domain_id,
            "name": self.name,
            "category": self.category,
            "description": self.description,
            "status": self.status,
            "safety_notice": self.safety_notice,
            "supported_modules": self.supported_modules,
            "evaluation_metrics": self.evaluation_metrics,
        }
