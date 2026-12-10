"""
Learning Module
---------------
Scientific Motivation:
    Processes simulation outcomes and external feedback to perform incremental,
    versioned, and reproducible parameter adaptation while recording episodic
    experiences.
"""

from typing import Dict
from backend.cognitive.state import CognitiveState, LearningResult


class LearningModule:
    name = "learning"
    version = "1.0.0"

    def run(
        self,
        state: CognitiveState,
        enabled: bool = True,
        feedback_score: float | None = None,
        previous_performance: float = 0.65,
    ) -> LearningResult:
        if not enabled:
            result = LearningResult(
                learning_enabled=False,
                previous_performance=previous_performance,
                current_performance=previous_performance,
                performance_delta=0.0,
                parameter_updates={},
                update_version=state.version,
            )
            state.learning = result
            state.bump_version("learning")
            return result

        utility = state.decision.expected_utility if state.decision else 0.5
        current_perf = round(
            feedback_score if feedback_score is not None else min(0.98, 0.55 * utility + 0.45 * 0.78),
            4,
        )
        delta = round(current_perf - previous_performance, 4)
        lr = 0.1
        updates: Dict[str, float] = {
            "attention_salience_weight_delta": round(lr * delta, 4),
            "bayesian_prior_shift": round(lr * 0.5 * delta, 4),
        }

        result = LearningResult(
            learning_enabled=True,
            previous_performance=previous_performance,
            current_performance=current_perf,
            performance_delta=delta,
            parameter_updates=updates,
            stored_experience_id=f"exp_{state.simulation_id[:8]}",
            update_version=state.version + 1,
        )
        state.learning = result
        state.bump_version("learning")
        return result
