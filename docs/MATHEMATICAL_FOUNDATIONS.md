# MINDTRACE — Mathematical Foundations (Verified Against Source Code)

Every equation below maps directly to the actual Python implementation in `backend/cognitive/`.

## 1. Perception Ambiguity (`backend/cognitive/perception.py`)
- Composite observation signal: `composite_signal = 0.50 * severity + 0.35 * urgency + 0.15 * reliability`
- Global ambiguity score: `A = min(1.0, (|missing_fields| / max(N, 1)) * 0.60 + (1 - mean_reliability) * 0.40)`
- **Limitations**: Assumes structured observation records; reliability is input-supplied.

## 2. Selective Attention & Entropy (`backend/cognitive/attention.py`)
- Salience score: `S_i = min(1.0, 0.42 * severity_i + 0.33 * urgency_i + 0.15 * reliability_i + goal_bonus_i)` (`goal_bonus_i = 0.12` if label/category matches an active goal keyword).
- Normalized priority weight over top-`k` selected items: `P_i = S_i / sum_{j in selected} S_j`
- Attention Shannon entropy: `H = - sum_{i in selected, P_i > 0} P_i * log2(P_i)`
- **Ablation (`enabled=False`)**: Passes all `N` observations with uniform weight `1 / N`.

## 3. Multi-Store Memory Retrieval (`backend/cognitive/memory.py`)
- Lexical/tag overlap relevance: `rel(m, Q) = min(1.0, |tokens(m) ∩ Q| / max(min(|Q|, 5), 1))`
- Retrieval score: `R_m = 0.50 * rel(m, Q) + 0.30 * recency_m + 0.20 * importance_m`
- Expiration policy: Items with `recency_score <= 0.05` and `importance < 0.30` are expired (`expired_count += 1`).

## 4. Bayesian Reasoning (`backend/cognitive/reasoning.py`)
- Evidence likelihood ratio: `LR_i = 1.0 + (severity_i * 1.8 + urgency_i * 0.9) * reliability_i`
- Reliability-damped odds update for hypothesis `H`:
  `O(H | E) = O(H) * prod_i clamp(1.0 + (LR_i_eff - 1.0) * reliability_i, 0.1, 5.0)`
  `P(H | E) = O(H | E) / (1.0 + O(H | E))`, normalized across `[H1_primary_intervention, H2_systemic_escalation, H3_nominal_monitoring]`.
- **Assumptions**: Conditional independence of observations given hypothesis state.

## 5. Computational Affective Appraisal (`backend/cognitive/emotion.py`)
- `arousal = clamp(0.5 * mean_urgency + 0.5 * escalation_risk, 0, 1)`
- `valence = clamp(P(nominal) - P(intervention), -1, 1)`
- `risk_aversion_modifier = 1.0 + 0.35 * arousal * max(0, -valence)` (`1.0` when `enabled=False`).

## 6. Planning Feasibility (`backend/cognitive/planning.py`)
- `F(P) = clamp(1.0 - 0.40 * (total_cost / max(budget, 0.1)) - 0.08 * |obstacles| + replan_adj, 0.05, 0.99)`
- When `replan=True`: `replan_adj = +0.15` if `total_cost <= budget` else `-0.35`.

## 7. MCDA Decision-Making & Minimax Regret (`backend/cognitive/decision.py`)
- Normalized criteria weights `w_c` (`sum(w_c) = 1.0`).
- Expected utility: `U(a) = clamp(sum_c (w_c * score_{a,c}) - risk_aversion_modifier * risk_a * 0.20, 0, 1)`
- Regret: `Regret(a) = max_{a'} U(a') - U(a)`

## 8. Closed-Loop Learning (`backend/cognitive/learning.py`)
- `perf_delta = current_perf - previous_perf`
- `attention_salience_weight_delta = 0.10 * perf_delta`, `bayesian_prior_shift = 0.05 * perf_delta`.

## 9. Metacognitive Calibration (`backend/cognitive/metacognition.py`)
- `evidence_completeness = 1.0 - ambiguity_score`
- `consistency = clamp(1.0 - 0.15 * |contradictions| - 0.12 * |conflicts|, 0.1, 1.0)`
- `calibrated_confidence = clamp(0.40 * evidence_completeness + 0.35 * reasoning_confidence + 0.25 * consistency, 0.05, 0.98)`
- `epistemic_uncertainty = 1.0 - calibrated_confidence`
