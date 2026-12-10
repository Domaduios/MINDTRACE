"""
Emotion & Motivation Module
---------------------------
Scientific Motivation:
    Computational abstraction of affective appraisal (valence, arousal, urgency,
    goal importance, reward sensitivity) that modulates utility weights and risk
    aversion. Does NOT claim software experiences human emotions.

Mathematical Model:
    - Arousal A = clamp(0.5 * mean_urgency + 0.5 * escalation_risk, 0, 1)
    - Valence V = clamp(nominal_prob - intervention_prob, -1, 1)
    - Risk Aversion Modifier R = 1.0 + 0.35 * arousal * max(0, -valence) (when enabled)

Assumptions & Limitations:
    - When disabled (`enabled=False`), returns neutral baseline (`risk_aversion_modifier=1.0`)
      to allow controlled ablation comparisons.
"""

from backend.cognitive.state import AffectiveState, CognitiveState


class EmotionMotivationModule:
    name = "emotion_motivation"
    version = "1.0.0"

    def run(self, state: CognitiveState, enabled: bool = True) -> AffectiveState:
        if not enabled:
            affect = AffectiveState(
                enabled=False,
                valence=0.0,
                arousal=0.0,
                motivation_intensity=0.5,
                goal_importance=0.5,
                urgency=0.5,
                reward_sensitivity=0.5,
                risk_aversion_modifier=1.0,
                assumptions=["Affective modulation explicitly disabled for neutral baseline."],
            )
            state.affective_state = affect
            state.bump_version("emotion_motivation")
            return affect

        mean_urg = (
            state.perception.feature_vector.get("mean_urgency", 0.5)
            if state.perception
            else 0.5
        )
        escalation = (
            state.reasoning.beliefs.get("escalation_risk", 0.3)
            if state.reasoning
            else 0.3
        )
        nominal = (
            state.reasoning.beliefs.get("nominal_state", 0.3)
            if state.reasoning
            else 0.3
        )
        intervention = (
            state.reasoning.beliefs.get("intervention_needed", 0.4)
            if state.reasoning
            else 0.4
        )

        goal_imp = max(
            [float(g.get("importance", 0.7)) for g in state.goals],
            default=0.7,
        )
        arousal = round(max(0.0, min(1.0, 0.5 * mean_urg + 0.5 * escalation)), 4)
        valence = round(max(-1.0, min(1.0, nominal - intervention)), 4)
        motivation = round(max(0.1, min(1.0, 0.5 * goal_imp + 0.5 * arousal)), 4)
        reward_sens = round(max(0.1, min(1.0, 0.5 + 0.3 * valence)), 4)
        risk_mod = round(1.0 + 0.35 * arousal * max(0.0, -valence), 4)

        affect = AffectiveState(
            enabled=True,
            valence=valence,
            arousal=arousal,
            motivation_intensity=motivation,
            goal_importance=round(goal_imp, 4),
            urgency=round(mean_urg, 4),
            reward_sensitivity=reward_sens,
            risk_aversion_modifier=risk_mod,
            assumptions=[
                "Affective state is a computational appraisal abstraction, not subjective experience.",
                "Higher negative valence and arousal increase risk-aversion weighting.",
            ],
        )
        state.affective_state = affect
        state.bump_version("emotion_motivation")
        return affect
