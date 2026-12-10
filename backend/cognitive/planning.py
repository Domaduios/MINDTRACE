"""
Planning Module
---------------
Scientific Motivation:
    Generates structured candidate plans for active goals, models step dependencies,
    estimates resource costs, predicts obstacles, and ranks plans under constraints.

Mathematical Model:
    Feasibility F(P) = clamp(1 - (cost / budget) * 0.45 - obstacle_penalty, 0.05, 0.99)
"""

from typing import Any, Dict, List
from backend.cognitive.state import (
    CandidatePlan,
    CognitiveState,
    PlanStep,
    PlanningResult,
)


class PlanningModule:
    name = "planning"
    version = "1.0.0"

    def run(
        self,
        state: CognitiveState,
        domain_plans: List[Dict[str, Any]] | None = None,
        replan: bool = False,
    ) -> PlanningResult:
        budget = float(state.constraints.get("budget", 1.0)) or 1.0
        primary_goal = state.goals[0].get("id", "G1") if state.goals else "G1"

        candidates: List[CandidatePlan] = []
        source_templates = domain_plans or [
            {
                "plan_id": "plan_rapid_mitigation",
                "name": "Immediate Targeted Mitigation",
                "steps": [
                    {"step_id": "s1", "action": "Isolate highest-salience risk factor", "dependencies": [], "resource_cost": 0.35, "estimated_duration": 1.5},
                    {"step_id": "s2", "action": "Deploy primary countermeasure", "dependencies": ["s1"], "resource_cost": 0.40, "estimated_duration": 2.0},
                ],
                "obstacles": ["Resource contention under peak load"],
            },
            {
                "plan_id": "plan_balanced_phased",
                "name": "Phased Adaptive Response",
                "steps": [
                    {"step_id": "s1", "action": "Verify ambiguous observations", "dependencies": [], "resource_cost": 0.15, "estimated_duration": 1.0},
                    {"step_id": "s2", "action": "Execute staged intervention", "dependencies": ["s1"], "resource_cost": 0.35, "estimated_duration": 2.5},
                    {"step_id": "s3", "action": "Monitor residual indicators", "dependencies": ["s2"], "resource_cost": 0.15, "estimated_duration": 1.5},
                ],
                "obstacles": ["Slightly longer time-to-effect"],
            },
            {
                "plan_id": "plan_conservative_monitor",
                "name": "Conservative Observation & Reserve",
                "steps": [
                    {"step_id": "s1", "action": "Increase telemetry sampling", "dependencies": [], "resource_cost": 0.15, "estimated_duration": 1.0},
                    {"step_id": "s2", "action": "Hold reserve capacity", "dependencies": ["s1"], "resource_cost": 0.10, "estimated_duration": 2.0},
                ],
                "obstacles": ["Potential escalation if hazard compounds"],
            },
        ]

        for tpl in source_templates:
            steps = [PlanStep(**s) for s in tpl.get("steps", [])]
            total_cost = round(sum(s.resource_cost for s in steps), 4)
            obstacles = list(tpl.get("obstacles", []))
            obstacle_penalty = 0.08 * len(obstacles)
            cost_ratio = total_cost / max(budget, 0.1)
            replan_adj = 0.0
            if replan:
                replan_adj = 0.15 if total_cost <= budget else -0.35
            feasibility = round(max(0.05, min(0.99, 1.0 - 0.40 * cost_ratio - obstacle_penalty + replan_adj)), 4)

            candidates.append(
                CandidatePlan(
                    plan_id=tpl["plan_id"],
                    name=tpl["name"],
                    goal_id=primary_goal,
                    steps=steps,
                    total_resource_cost=total_cost,
                    predicted_obstacles=obstacles,
                    feasibility_score=feasibility,
                    rank=1,
                )
            )

        candidates.sort(key=lambda p: (-p.feasibility_score, p.plan_id))
        for idx, p in enumerate(candidates, start=1):
            p.rank = idx

        result = PlanningResult(
            candidate_plans=candidates,
            selected_plan_id=candidates[0].plan_id if candidates else None,
            replanning_triggered=replan,
        )
        state.planning = result
        state.bump_version("planning")
        return result
