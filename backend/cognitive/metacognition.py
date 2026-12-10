"""
Metacognition Module
--------------------
Scientific Motivation:
    Monitors reasoning consistency, evidence completeness, epistemic uncertainty,
    and confidence calibration to assess decision quality and trigger information-
    seeking when uncertainty is excessive.

Mathematical Model:
    - Evidence Completeness E = 1 - ambiguity_score
    - Consistency C = max(0.1, 1 - 0.15 * len(contradictions) - 0.12 * len(conflicts))
    - Epistemic Uncertainty U = 1 - (0.45 * E + 0.35 * reasoning_conf + 0.20 * C)
    - Calibrated Confidence = clamp(1 - U, 0.05, 0.98)
"""

from typing import List
from backend.cognitive.state import CognitiveState, MetacognitiveResult


class MetacognitionModule:
    name = "metacognition"
    version = "1.0.0"

    def run(self, state: CognitiveState) -> MetacognitiveResult:
        ambiguity = state.perception.ambiguity_score if state.perception else 0.5
        evidence_completeness = round(max(0.0, min(1.0, 1.0 - ambiguity)), 4)

        contradictions = state.reasoning.contradictions if state.reasoning else []
        conflicts = state.conflicts
        consistency = round(
            max(0.1, min(1.0, 1.0 - 0.15 * len(contradictions) - 0.12 * len(conflicts))),
            4,
        )

        reasoning_conf = state.reasoning.reasoning_confidence if state.reasoning else 0.5
        calibrated_conf = round(
            max(0.05, min(0.98, 0.40 * evidence_completeness + 0.35 * reasoning_conf + 0.25 * consistency)),
            4,
        )
        epistemic_uncertainty = round(max(0.02, min(0.95, 1.0 - calibrated_conf)), 4)

        biases_or_errors: List[str] = []
        if ambiguity > 0.35:
            biases_or_errors.append("High input ambiguity may distort posterior probabilities.")
        if contradictions:
            biases_or_errors.append(f"{len(contradictions)} reasoning contradiction(s) detected.")
        if conflicts:
            biases_or_errors.append(f"{len(conflicts)} unresolved or recorded inter-agent conflict(s).")
        if state.attention and len(state.attention.suppressed_ids) > 2:
            biases_or_errors.append("Attention bottleneck suppressed >2 observations; verify no critical signal lost.")

        needs_more_info = evidence_completeness < 0.65 or epistemic_uncertainty > 0.45
        decision_utility = state.decision.expected_utility if state.decision else 0.5
        quality_est = round(max(0.05, min(0.99, 0.55 * decision_utility + 0.45 * calibrated_conf)), 4)

        result = MetacognitiveResult(
            calibrated_confidence=calibrated_conf,
            epistemic_uncertainty=epistemic_uncertainty,
            evidence_completeness=evidence_completeness,
            consistency_score=consistency,
            detected_biases_or_errors=biases_or_errors,
            needs_more_information=needs_more_info,
            decision_quality_estimate=quality_est,
        )
        state.metacognition = result
        state.bump_version("metacognition")
        return result
