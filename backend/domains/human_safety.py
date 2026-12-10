"""Domain 1: Human Safety & Risk Assessment (Controlled Simulation)."""

from typing import Any, Dict, List
from backend.cognitive.state import CognitiveState, MemoryEntry
from backend.domains.base import BaseDomain, DomainTemplate


class HumanSafetyDomain(BaseDomain):
    domain_id = "human_safety"
    name = "Human Safety & Risk Assessment"
    category = "Safety & Operations"
    description = (
        "Simulates workplace and operational hazard identification, severity-likelihood "
        "risk scoring, response prioritization under limited resources, and residual risk evaluation."
    )
    safety_notice = (
        "Controlled simulation for research and safety planning only. "
        "Not a substitute for certified human safety engineering or emergency dispatch."
    )
    evaluation_metrics = [
        "decision_utility",
        "risk_detection_rate",
        "residual_risk",
        "calibrated_confidence",
    ]

    def get_rules(self) -> List[Dict[str, Any]]:
        return [
            {"id": "rule_chemical_ventilation", "name": "Chemical Vapor Isolation", "severity_threshold": 0.70},
            {"id": "rule_electrical_lockout", "name": "Electrical Lockout-Tagout", "severity_threshold": 0.65},
            {"id": "rule_evacuation_threshold", "name": "Zone Evacuation Trigger", "severity_threshold": 0.85},
        ]

    def get_criteria_weights(self) -> Dict[str, float]:
        return {
            "safety": 0.45,
            "effectiveness": 0.30,
            "speed": 0.15,
            "cost_efficiency": 0.10,
        }

    def get_plans(self) -> List[Dict[str, Any]]:
        return [
            {
                "plan_id": "hs_immediate_lockout",
                "name": "Immediate Zone Isolation & Lockout",
                "steps": [
                    {"step_id": "s1", "action": "Trigger automated hazard containment & zone evacuation", "dependencies": [], "resource_cost": 0.40, "estimated_duration": 1.0},
                    {"step_id": "s2", "action": "Dispatch safety team with PPE & lockout kit", "dependencies": ["s1"], "resource_cost": 0.35, "estimated_duration": 1.5},
                ],
                "obstacles": ["Temporary production halt in Sector B"],
            },
            {
                "plan_id": "hs_targeted_mitigation",
                "name": "Targeted Hazard Triage & Ventilation",
                "steps": [
                    {"step_id": "s1", "action": "Activate high-flow exhaust & sensor verification", "dependencies": [], "resource_cost": 0.25, "estimated_duration": 1.0},
                    {"step_id": "s2", "action": "Isolate primary fault valve", "dependencies": ["s1"], "resource_cost": 0.30, "estimated_duration": 2.0},
                    {"step_id": "s3", "action": "Conduct residual exposure sweep", "dependencies": ["s2"], "resource_cost": 0.15, "estimated_duration": 1.0},
                ],
                "obstacles": ["Requires continuous air-quality telemetry"],
            },
            {
                "plan_id": "hs_monitor_only",
                "name": "Enhanced Sensor Monitoring",
                "steps": [
                    {"step_id": "s1", "action": "Increase telemetry polling frequency", "dependencies": [], "resource_cost": 0.10, "estimated_duration": 0.5},
                ],
                "obstacles": ["High residual risk if leak escalates"],
            },
        ]

    def get_semantic_memories(self) -> List[MemoryEntry]:
        return [
            MemoryEntry(
                id="sem_hs_1",
                memory_type="semantic",
                title="OSHA Chemical & Electrical Coupling Protocol",
                content={"rule": "Concurrent vapor leak and exposed circuit requires immediate de-energization."},
                tags=["human_safety", "chemical", "electrical", "hazard", "ventilation"],
                importance=0.92,
                recency_score=0.9,
                provenance="domain_knowledge:human_safety",
            ),
            MemoryEntry(
                id="sem_hs_2",
                memory_type="semantic",
                title="Thermal Runaway Containment Standard",
                content={"rule": "Thermal anomalies > 0.75 severity require isolation before manual inspection."},
                tags=["human_safety", "thermal", "containment"],
                importance=0.85,
                recency_score=0.85,
                provenance="domain_knowledge:human_safety",
            ),
        ]

    def get_templates(self) -> List[DomainTemplate]:
        return [
            DomainTemplate(
                id="hs_workplace_multi_hazard",
                domain_id=self.domain_id,
                name="Workplace Multi-Hazard Emergency (Sector B)",
                description="Simulated industrial facility with simultaneous chemical vapor spike, electrical panel arc fault, and obstructed exit.",
                difficulty="high",
                observations=[
                    {"id": "obs_vapor", "source": "gas_sensor_b2", "label": "Solvent Vapor Spike", "category": "chemical", "value": 420, "severity": 0.88, "urgency": 0.90, "reliability": 0.92, "attributes": {"location": "Sector_B", "entity": "Ventilation_Unit_2"}},
                    {"id": "obs_arc", "source": "panel_monitor_b1", "label": "Electrical Arc Fault Warning", "category": "electrical", "value": "trip_imminent", "severity": 0.82, "urgency": 0.85, "reliability": 0.88, "attributes": {"location": "Sector_B", "entity": "Main_Breaker_B1"}},
                    {"id": "obs_exit", "source": "camera_corridor_3", "label": "Forklift Pallet Blocking East Exit", "category": "egress", "value": "obstructed", "severity": 0.68, "urgency": 0.75, "reliability": 0.95, "attributes": {"location": "Corridor_3", "entity": "East_Exit"}},
                    {"id": "obs_noise", "source": "ambient_mic_a1", "label": "Routine HVAC Fan Vibration", "category": "noise", "value": "nominal", "severity": 0.15, "urgency": 0.10, "reliability": 0.80, "attributes": {"location": "Sector_A"}},
                ],
                goals=[{"id": "G_safety", "name": "Minimize human exposure and residual risk", "category": "safety", "importance": 0.95}],
                constraints={"budget": 0.85, "max_risk": 0.45},
                parameters={"attention_capacity": 4, "affective_enabled": True},
            ),
        ]

    def evaluate(self, state: CognitiveState) -> Dict[str, float]:
        base = super().evaluate(state)
        high_sev = [o for o in (state.perception.observations if state.perception else []) if o.normalized_severity >= 0.7]
        attended_ids = {o.id for o in (state.attention.selected_observations if state.attention else [])}
        detected_high = sum(1 for o in high_sev if o.id in attended_ids)
        risk_det = round(detected_high / max(len(high_sev), 1), 4)
        residual_risk = round(max(0.05, base["risk_score"] * (1.0 - 0.35 * base["decision_utility"])), 4)
        base["risk_detection_rate"] = risk_det
        base["residual_risk"] = residual_risk
        return base
