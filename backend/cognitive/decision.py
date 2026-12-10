"""
Decision-Making Module
----------------------
Scientific Motivation:
    Evaluates decision alternatives via Multi-Criteria Decision Analysis (MCDA),
    Expected Utility Theory, Constraint Satisfaction, and Minimax Regret Analysis.

Mathematical Model:
    Expected Utility U(a) = sum_c (w_c * score_{a,c}) - risk_aversion_modifier * risk_a * 0.25
    Regret R(a) = max_{a'} U(a') - U(a)
"""

from typing import Any, Dict, List
from backend.cognitive.state import (
    CognitiveState,
    DecisionAlternative,
    DecisionResult,
)


class DecisionMakingModule:
    name = "decision_making"
    version = "1.0.0"

    def run(
        self,
        state: CognitiveState,
        custom_alternatives: List[Dict[str, Any]] | None = None,
        criteria_weights: Dict[str, float] | None = None,
    ) -> DecisionResult:
        weights = criteria_weights or {
            "effectiveness": 0.35,
            "safety": 0.30,
            "cost_efficiency": 0.20,
            "speed": 0.15,
        }
        # Normalize weights
        w_sum = sum(weights.values()) or 1.0
        norm_weights = {k: round(v / w_sum, 4) for k, v in weights.items()}

        budget = float(state.constraints.get("budget", 1.0)) or 1.0
        max_risk = float(state.constraints.get("max_risk", 0.85))
        risk_mod = state.affective_state.risk_aversion_modifier if state.affective_state.enabled else 1.0
        intervention_prob = (
            state.reasoning.beliefs.get("intervention_needed", 0.5)
            if state.reasoning
            else 0.5
        )

        plans = state.planning.candidate_plans if state.planning else []
        raw_alts = custom_alternatives or []

        alternatives: List[DecisionAlternative] = []
        if raw_alts:
            for alt in raw_alts:
                scores = alt.get("criteria_scores", {})
                risk = float(alt.get("risk_score", 0.3))
                cost = float(alt.get("cost", 0.4))
                violations: List[str] = []
                if cost > budget:
                    violations.append(f"Cost {cost:.2f} exceeds budget {budget:.2f}")
                if risk > max_risk:
                    violations.append(f"Risk {risk:.2f} exceeds max_risk {max_risk:.2f}")
                raw_u = sum(norm_weights.get(k, 0.0) * float(scores.get(k, 0.5)) for k in norm_weights)
                eu = round(max(0.0, min(1.0, raw_u - risk_mod * risk * 0.20)), 4)
                alternatives.append(
                    DecisionAlternative(
                        alternative_id=alt["alternative_id"],
                        name=alt["name"],
                        description=alt.get("description", ""),
                        plan_id=alt.get("plan_id"),
                        criteria_scores={k: round(float(scores.get(k, 0.5)), 4) for k in norm_weights},
                        expected_utility=eu,
                        risk_score=round(risk, 4),
                        constraints_satisfied=len(violations) == 0,
                        constraint_violations=violations,
                        simulated_outcome=alt.get("simulated_outcome", {}),
                    )
                )
        else:
            for idx, plan in enumerate(plans):
                cost = plan.total_resource_cost
                # Derive interpretable criteria scores from plan structure & beliefs
                effectiveness = round(min(0.95, 0.45 + 0.4 * intervention_prob + (0.15 if idx == 0 else 0.05)), 4)
                safety = round(min(0.95, plan.feasibility_score * 0.9 + 0.08), 4)
                cost_eff = round(max(0.1, min(0.95, 1.0 - (cost / max(budget * 1.5, 0.5)))), 4)
                total_dur = sum(s.estimated_duration for s in plan.steps) or 1.0
                speed = round(max(0.1, min(0.95, 1.0 - total_dur / 10.0)), 4)
                risk = round(max(0.05, min(0.9, 1.0 - safety * 0.85)), 4)

                scores = {
                    "effectiveness": effectiveness,
                    "safety": safety,
                    "cost_efficiency": cost_eff,
                    "speed": speed,
                }
                violations: List[str] = []
                if cost > budget:
                    violations.append(f"Plan cost {cost:.2f} exceeds budget {budget:.2f}")
                if risk > max_risk:
                    violations.append(f"Risk {risk:.2f} exceeds max_risk {max_risk:.2f}")

                raw_u = sum(norm_weights.get(k, 0.0) * scores.get(k, 0.5) for k in norm_weights)
                eu = round(max(0.0, min(1.0, raw_u - risk_mod * risk * 0.20)), 4)

                alternatives.append(
                    DecisionAlternative(
                        alternative_id=f"alt_{plan.plan_id}",
                        name=plan.name,
                        description=f"Derived from {plan.plan_id} ({len(plan.steps)} steps)",
                        plan_id=plan.plan_id,
                        criteria_scores=scores,
                        expected_utility=eu,
                        risk_score=risk,
                        constraints_satisfied=len(violations) == 0,
                        constraint_violations=violations,
                        simulated_outcome={
                            "projected_risk_reduction": round(effectiveness * 0.75, 4),
                            "resource_utilization": round(cost / max(budget, 0.1), 4),
                            "estimated_duration": round(total_dur, 2),
                        },
                    )
                )

        max_u = max((a.expected_utility for a in alternatives), default=0.0)
        for alt in alternatives:
            alt.regret_score = round(max(0.0, max_u - alt.expected_utility), 4)

        feasible = [a for a in alternatives if a.constraints_satisfied]
        pool = feasible if feasible else alternatives
        pool_sorted = sorted(pool, key=lambda a: (-a.expected_utility, a.risk_score, a.alternative_id))
        selected = pool_sorted[0] if pool_sorted else None

        trade_offs = []
        if len(alternatives) >= 2 and selected:
            for alt in alternatives:
                if alt.alternative_id != selected.alternative_id:
                    trade_offs.append({
                        "compared_to": alt.name,
                        "utility_gain": round(selected.expected_utility - alt.expected_utility, 4),
                        "risk_difference": round(selected.risk_score - alt.risk_score, 4),
                    })

        result = DecisionResult(
            alternatives=alternatives,
            criteria_weights=norm_weights,
            selected_alternative_id=selected.alternative_id if selected else None,
            selected_name=selected.name if selected else "No feasible alternative",
            expected_utility=selected.expected_utility if selected else 0.0,
            trade_offs=trade_offs,
            assumptions=[
                f"Criteria weights normalized to sum=1.0 ({norm_weights}).",
                f"Affective risk aversion modifier={risk_mod:.2f}.",
            ],
            rationale=(
                f"Selected '{selected.name}' with expected utility {selected.expected_utility:.3f}, "
                f"risk {selected.risk_score:.3f}, and regret {selected.regret_score:.3f}."
                if selected
                else "No alternatives available."
            ),
        )
        state.decision = result
        state.bump_version("decision_making")
        return result
