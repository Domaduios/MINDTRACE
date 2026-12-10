"""
Reasoning Module
----------------
Scientific Motivation:
    Combines rule-based inference, Bayesian belief updating, evidence combination,
    hypothesis evaluation, and contradiction detection with explicit provenance.

Mathematical Model:
    Bayesian Odds Update:
        O(H | E) = O(H) * prod_i(LR_i)
        P(H | E) = O(H | E) / (1 + O(H | E))
    where LR_i is the likelihood ratio weighted by evidence reliability.

Assumptions & Limitations:
    - Assumes conditional independence of evidence items given a hypothesis.
    - Contradictions are flagged when opposing evidence or low-reliability high-severity
      signals co-occur.
"""

from typing import Any, Dict, List
from backend.cognitive.state import (
    CognitiveState,
    EvidenceItem,
    Hypothesis,
    ReasoningResult,
)


class ReasoningModule:
    name = "reasoning"
    version = "1.0.0"

    def run(
        self,
        state: CognitiveState,
        domain_rules: List[Dict[str, Any]] | None = None,
    ) -> ReasoningResult:
        obs_list = (
            state.attention.selected_observations
            if state.attention
            else (state.perception.observations if state.perception else [])
        )
        semantic_memories = state.memory.retrieved_semantic if state.memory else []

        evidence_items: List[EvidenceItem] = []
        for idx, obs in enumerate(obs_list):
            lr = 1.0 + (obs.normalized_severity * 1.8 + obs.normalized_urgency * 0.9) * obs.reliability
            evidence_items.append(
                EvidenceItem(
                    id=f"ev_{idx + 1}",
                    source_id=obs.id,
                    statement=f"{obs.label} (category={obs.category}, severity={obs.normalized_severity:.2f})",
                    support_strength=round(obs.normalized_severity * obs.reliability, 4),
                    likelihood_ratio=round(lr, 4),
                    reliability=obs.reliability,
                )
            )

        # Evaluate hypotheses: primary risk/need hypothesis, systemic escalation, benign/nominal
        prior_primary = 0.45
        prior_escalation = 0.30
        prior_nominal = 0.25

        def bayesian_update(prior: float, ev_list: List[EvidenceItem], invert: bool = False) -> float:
            odds = prior / max(1.0 - prior, 1e-6)
            for ev in ev_list:
                effective_lr = ev.likelihood_ratio if not invert else (1.0 / max(ev.likelihood_ratio, 0.25))
                # Dampen by reliability
                damped_lr = 1.0 + (effective_lr - 1.0) * ev.reliability
                odds *= max(0.1, min(5.0, damped_lr))
            posterior = odds / (1.0 + odds)
            return round(max(0.01, min(0.99, posterior)), 4)

        rules_triggered: List[str] = []
        for rule in (domain_rules or []):
            threshold = float(rule.get("severity_threshold", 0.6))
            if any(o.normalized_severity >= threshold for o in obs_list):
                rules_triggered.append(str(rule.get("id", rule.get("name", "domain_rule"))))

        if semantic_memories:
            rules_triggered.append(f"semantic_prior_support:{len(semantic_memories)}")

        post_primary = bayesian_update(prior_primary, evidence_items)
        high_sev_ev = [e for e in evidence_items if e.support_strength >= 0.45]
        post_escalation = bayesian_update(prior_escalation, high_sev_ev) if high_sev_ev else round(prior_escalation * 0.8, 4)
        post_nominal = bayesian_update(prior_nominal, evidence_items, invert=True)

        # Normalize posteriors
        total_p = post_primary + post_escalation + post_nominal or 1.0
        post_primary = round(post_primary / total_p, 4)
        post_escalation = round(post_escalation / total_p, 4)
        post_nominal = round(1.0 - post_primary - post_escalation, 4)

        hypotheses = [
            Hypothesis(
                id="H1_primary_intervention",
                statement="Active intervention required based on prioritized high-salience evidence.",
                prior_probability=prior_primary,
                posterior_probability=post_primary,
                supporting_evidence_ids=[e.id for e in evidence_items if e.support_strength >= 0.3],
                contradicting_evidence_ids=[e.id for e in evidence_items if e.reliability < 0.5],
                rules_applied=rules_triggered or ["bayesian_evidence_aggregation"],
                assumptions=["Observations are conditionally independent given hypothesis state."],
            ),
            Hypothesis(
                id="H2_systemic_escalation",
                statement="Compounding multi-factor escalation risk across coupled entities.",
                prior_probability=prior_escalation,
                posterior_probability=post_escalation,
                supporting_evidence_ids=[e.id for e in high_sev_ev],
                contradicting_evidence_ids=[],
                rules_applied=["escalation_coupling_rule"] if high_sev_ev else [],
                assumptions=["High-severity signals may interact non-linearly."],
            ),
            Hypothesis(
                id="H3_nominal_monitoring",
                statement="Situation remains within nominal bounds; monitoring suffices.",
                prior_probability=prior_nominal,
                posterior_probability=max(0.0, post_nominal),
                supporting_evidence_ids=[e.id for e in evidence_items if e.support_strength < 0.3],
                contradicting_evidence_ids=[e.id for e in high_sev_ev],
                rules_applied=["baseline_nominal_prior"],
                assumptions=["Unobserved factors remain stable."],
            ),
        ]

        contradictions: List[Dict[str, Any]] = []
        if any(e.reliability < 0.55 and e.support_strength > 0.35 for e in evidence_items):
            contradictions.append({
                "type": "reliability_vs_severity",
                "description": "High-severity observation originates from a low-reliability source.",
                "severity": "medium",
            })
        if state.perception and state.perception.missing_fields:
            contradictions.append({
                "type": "incomplete_evidence",
                "description": f"{len(state.perception.missing_fields)} observation value(s) missing during inference.",
                "severity": "low",
            })

        mean_rel = sum(e.reliability for e in evidence_items) / max(len(evidence_items), 1)
        reasoning_confidence = round(
            max(0.1, min(0.98, max(post_primary, post_escalation, post_nominal) * 0.7 + mean_rel * 0.3)),
            4,
        )

        result = ReasoningResult(
            beliefs={
                "intervention_needed": post_primary,
                "escalation_risk": post_escalation,
                "nominal_state": max(0.0, post_nominal),
            },
            evidence=evidence_items,
            hypotheses=hypotheses,
            contradictions=contradictions,
            rules_triggered=rules_triggered,
            reasoning_confidence=reasoning_confidence,
        )
        state.reasoning = result
        state.bump_version("reasoning")
        return result
