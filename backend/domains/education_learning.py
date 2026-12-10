"""Domain 3: Education & Learning."""

from typing import Any, Dict, List
from backend.cognitive.state import CognitiveState, MemoryEntry
from backend.domains.base import BaseDomain, DomainTemplate


class EducationLearningDomain(BaseDomain):
    domain_id = "education_learning"
    name = "Education & Learning"
    category = "Cognitive Pedagogy"
    description = (
        "Models student knowledge state, prerequisite mastery, adaptive difficulty selection, "
        "memory retrieval strength, and personalized learning path evaluation."
    )
    evaluation_metrics = [
        "decision_utility",
        "mastery_gain_estimate",
        "cognitive_load_balance",
        "calibrated_confidence",
    ]

    def get_rules(self) -> List[Dict[str, Any]]:
        return [
            {"id": "rule_prerequisite_gap", "name": "Prerequisite Remediation Trigger", "severity_threshold": 0.60},
            {"id": "rule_zone_proximal", "name": "Zone of Proximal Development Calibration", "severity_threshold": 0.45},
        ]

    def get_criteria_weights(self) -> Dict[str, float]:
        return {
            "effectiveness": 0.40,
            "safety": 0.25,  # cognitive overload avoidance
            "cost_efficiency": 0.20,
            "speed": 0.15,
        }

    def get_plans(self) -> List[Dict[str, Any]]:
        return [
            {
                "plan_id": "edu_scaffolded_remediation",
                "name": "Scaffolded Prerequisite Review + Guided Practice",
                "steps": [
                    {"step_id": "s1", "action": "Present worked example on foundational concept", "dependencies": [], "resource_cost": 0.25, "estimated_duration": 1.5},
                    {"step_id": "s2", "action": "Administer medium-difficulty adaptive problem set", "dependencies": ["s1"], "resource_cost": 0.30, "estimated_duration": 2.0},
                ],
                "obstacles": ["Requires 15-minute review block"],
            },
            {
                "plan_id": "edu_accelerated_challenge",
                "name": "Accelerated Challenge Module",
                "steps": [
                    {"step_id": "s1", "action": "Assign synthesis problem with minimal hints", "dependencies": [], "resource_cost": 0.20, "estimated_duration": 2.5},
                ],
                "obstacles": ["Risk of cognitive overload if prerequisites are weak"],
            },
            {
                "plan_id": "edu_spaced_retrieval",
                "name": "Spaced Retrieval & Micro-Quiz",
                "steps": [
                    {"step_id": "s1", "action": "Run 5-item interleaved retrieval quiz", "dependencies": [], "resource_cost": 0.15, "estimated_duration": 1.0},
                    {"step_id": "s2", "action": "Provide immediate corrective feedback", "dependencies": ["s1"], "resource_cost": 0.15, "estimated_duration": 1.0},
                ],
                "obstacles": ["Lower depth on novel synthesis"],
            },
        ]

    def get_semantic_memories(self) -> List[MemoryEntry]:
        return [
            MemoryEntry(
                id="sem_edu_1",
                memory_type="semantic",
                title="Cognitive Load & Worked-Example Effect",
                content={"rule": "Novice learners with high error rates benefit from worked examples before independent problem solving."},
                tags=["education_learning", "pedagogy", "mastery", "cognitive_load"],
                importance=0.88,
                recency_score=0.9,
                provenance="domain_knowledge:education_learning",
            ),
        ]

    def get_templates(self) -> List[DomainTemplate]:
        return [
            DomainTemplate(
                id="edu_adaptive_calculus",
                domain_id=self.domain_id,
                name="Adaptive STEM Mastery & Cognitive Load Balancing",
                description="Student attempting differential equations with detected prerequisite gap in chain rule and rising frustration.",
                difficulty="medium",
                observations=[
                    {"id": "obs_prereq", "source": "mastery_tracker", "label": "Chain Rule Prerequisite Error Rate (62%)", "category": "pedagogy", "value": 0.62, "severity": 0.78, "urgency": 0.75, "reliability": 0.94, "attributes": {"entity": "Student_Cohort_A"}},
                    {"id": "obs_latency", "source": "quiz_telemetry", "label": "Response Latency Spike on Multi-Step Items", "category": "cognitive_load", "value": 94, "severity": 0.65, "urgency": 0.60, "reliability": 0.88, "attributes": {"entity": "Session_12"}},
                    {"id": "obs_motivation", "source": "engagement_log", "label": "Persistent Retry Behavior (Positive Persistence)", "category": "engagement", "value": 0.75, "severity": 0.30, "urgency": 0.40, "reliability": 0.85, "attributes": {"entity": "Student_Cohort_A"}},
                ],
                goals=[{"id": "G_mastery", "name": "Maximize concept mastery without cognitive overload", "category": "pedagogy", "importance": 0.90}],
                constraints={"budget": 0.80, "max_risk": 0.55},
                parameters={"attention_capacity": 4, "affective_enabled": True},
            ),
        ]

    def evaluate(self, state: CognitiveState) -> Dict[str, float]:
        base = super().evaluate(state)
        base["mastery_gain_estimate"] = round(min(0.95, base["decision_utility"] * 0.85 + 0.12), 4)
        base["cognitive_load_balance"] = round(max(0.1, 1.0 - base["risk_score"] * 0.8), 4)
        return base
