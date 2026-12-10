"""Domain 10: Autonomous Cognitive Agents (Controlled Simulation Environment)."""

from typing import Any, Dict, List
from backend.cognitive.state import CognitiveState, MemoryEntry
from backend.domains.base import BaseDomain, DomainTemplate


class AutonomousAgentsDomain(BaseDomain):
    domain_id = "autonomous_agents"
    name = "Autonomous Cognitive Agents"
    category = "Embodied & Autonomous Systems"
    description = "Simulates goal-directed autonomous agents operating in controlled grid/warehouse environments with obstacle adaptation."
    safety_notice = "Controlled simulation environment only; no physical actuator bindings."
    evaluation_metrics = ["decision_utility", "goal_achievement_rate", "calibrated_confidence", "risk_score"]

    def get_rules(self) -> List[Dict[str, Any]]:
        return [{"id": "rule_energy_reserve", "name": "Safe Return-to-Dock Battery Floor", "severity_threshold": 0.65}]

    def get_semantic_memories(self) -> List[MemoryEntry]:
        return [
            MemoryEntry(
                id="sem_auto_1",
                memory_type="semantic",
                title="Autonomous Fleet Energy & Rerouting Policy",
                content={"rule": "Units below 25% SoC must prioritize shortest obstacle-free path or dock handoff."},
                tags=["autonomous_agents", "navigation", "energy"],
                importance=0.89,
                recency_score=0.91,
                provenance="domain_knowledge:autonomous_agents",
            )
        ]

    def get_templates(self) -> List[DomainTemplate]:
        return [
            DomainTemplate(
                id="auto_warehouse_reroute",
                domain_id=self.domain_id,
                name="Autonomous Warehouse Fleet Obstacle Adaptation",
                description="Simulated autonomous unit encountering blocked aisle, low battery, and high-priority dispatch.",
                difficulty="medium",
                observations=[
                    {"id": "obs_aisle", "source": "lidar_sim", "label": "Aisle 4 Dynamic Obstruction", "category": "navigation", "value": "blocked", "severity": 0.72, "urgency": 0.80, "reliability": 0.95},
                    {"id": "obs_batt", "source": "bms_sim", "label": "Unit Battery at 24% SoC", "category": "energy", "value": 0.24, "severity": 0.68, "urgency": 0.70, "reliability": 0.98},
                ],
                goals=[{"id": "G_nav", "name": "Complete priority delivery safely before battery depletion", "category": "autonomy", "importance": 0.90}],
                constraints={"budget": 0.80, "max_risk": 0.50},
            )
        ]

    def evaluate(self, state: CognitiveState) -> Dict[str, float]:
        base = super().evaluate(state)
        base["goal_achievement_rate"] = round(min(0.97, base["decision_utility"] * 0.94 + 0.04), 4)
        return base
