"""
Attention Module
----------------
Scientific Motivation:
    Models selective attention and bounded cognitive bandwidth by prioritizing
    high-salience observations and suppressing low-salience distractors.

Mathematical Model:
    Salience S_i = w_sev * severity_i + w_urg * urgency_i + w_rel * reliability_i + goal_bonus_i
    Priority weights are softmax/sum-normalized across selected items:
    P_i = S_i / sum(S_selected)
    Attention Entropy H = -sum(P_i * log2(P_i))

Assumptions & Limitations:
    - Fixed capacity limit (default top-k = 5) models resource bottleneck.
    - When disabled (ablation mode), all observations pass through with uniform weights.
"""

import math
from typing import List
from backend.cognitive.state import (
    AttentionItem,
    AttentionResult,
    CognitiveState,
    StructuredObservation,
)


class AttentionModule:
    name = "attention"
    version = "1.0.0"

    def run(
        self,
        state: CognitiveState,
        enabled: bool = True,
        capacity_limit: int = 5,
    ) -> AttentionResult:
        observations = state.perception.observations if state.perception else []
        goal_keywords = {
            str(g.get("name", "")).lower()
            for g in state.goals
        } | {
            str(g.get("category", "")).lower()
            for g in state.goals
        }

        if not enabled:
            n = max(len(observations), 1)
            uniform_w = round(1.0 / n, 4)
            items = [
                AttentionItem(
                    observation_id=obs.id,
                    label=obs.label,
                    salience_score=round(obs.features.get("composite_signal", 0.5), 4),
                    priority_weight=uniform_w,
                    selected=True,
                )
                for obs in observations
            ]
            result = AttentionResult(
                selected_observations=list(observations),
                suppressed_ids=[],
                attention_items=items,
                capacity_used=len(observations),
                capacity_limit=len(observations),
                entropy=round(math.log2(n), 4) if len(observations) > 1 else 0.0,
            )
            state.attention = result
            state.bump_version("attention")
            return result

        scored: List[tuple[float, StructuredObservation]] = []
        for obs in observations:
            goal_bonus = (
                0.12
                if any(k and (k in obs.label.lower() or k in obs.category.lower()) for k in goal_keywords)
                else 0.0
            )
            salience = min(
                1.0,
                0.42 * obs.normalized_severity
                + 0.33 * obs.normalized_urgency
                + 0.15 * obs.reliability
                + goal_bonus,
            )
            scored.append((round(salience, 4), obs))

        scored.sort(key=lambda pair: (-pair[0], pair[1].id))
        selected_pairs = scored[:capacity_limit]
        suppressed_pairs = scored[capacity_limit:]

        total_salience = sum(s for s, _ in selected_pairs) or 1.0
        attention_items: List[AttentionItem] = []
        selected_obs: List[StructuredObservation] = []
        suppressed_ids: List[str] = []
        entropy = 0.0

        for sal, obs in selected_pairs:
            weight = round(sal / total_salience, 4)
            if weight > 0:
                entropy -= weight * math.log2(weight)
            selected_obs.append(obs)
            attention_items.append(
                AttentionItem(
                    observation_id=obs.id,
                    label=obs.label,
                    salience_score=sal,
                    priority_weight=weight,
                    selected=True,
                )
            )

        for sal, obs in suppressed_pairs:
            suppressed_ids.append(obs.id)
            attention_items.append(
                AttentionItem(
                    observation_id=obs.id,
                    label=obs.label,
                    salience_score=sal,
                    priority_weight=0.0,
                    selected=False,
                    suppression_reason="Exceeded attention capacity limit; lower salience than selected items.",
                )
            )

        result = AttentionResult(
            selected_observations=selected_obs,
            suppressed_ids=suppressed_ids,
            attention_items=attention_items,
            capacity_used=len(selected_obs),
            capacity_limit=capacity_limit,
            entropy=round(entropy, 4),
        )
        state.attention = result
        state.bump_version("attention")
        return result
