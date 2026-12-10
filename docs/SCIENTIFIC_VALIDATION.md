# MINDTRACE — Phase 3 Scientific Validation Report

## 1. Experiment Configuration & Reproducibility
- **Config File**: `research/experiments/phase3_ablation_config.json`
- **Runner Script**: `research/experiments/run_phase3_validation.py`
- **Raw Outputs**: `research/results/phase3_raw_results.csv` (180 simulation runs: 10 domains × 6 configurations × 3 seeds `42, 43, 44`)
- **Summary Metrics**: `research/results/phase3_summary.json`

## 2. Controlled Ablation Findings (All 10 Domains)
1. **Baseline vs. Full Cognitive Core**:
   - Enabling the full pipeline shifts `expected_utility` in all 10 domains (e.g., `human_safety`: `0.8125 -> 0.8072`; `medical_simulation`: `0.7345 -> 0.7289`; `complex_decision`: `0.7182 -> 0.7117`) due to `EmotionMotivationModule`'s risk-aversion penalty (`R_mod = 1 + 0.35 * arousal * max(0, -valence)`).
   - `MemoryModule` increases `mean_memory_score` from `0.0000` (`baseline`/`no_memory`) to `0.6395` (`full_core` in `human_safety`) when domain semantic memories are present.
2. **Synthetic Ground-Truth Distractor Filtering Benchmark**:
   - Scenario: 4 critical hazards (`severity=0.90`) + 4 low-severity distractors (`severity=0.10`), `attention_capacity=4`.
   - **Attention On**: `1.00` hazard precision (4/4 hazards selected, all 4 distractors suppressed).
   - **Attention Off**: `0.50` hazard precision (4/8 selected observations are noise).
3. **Critic Conflict Detection & Replanning**:
   - Under tight constraints (`budget=0.05, max_risk=0.10`), `CriticAgent` detects constraint violations, records a structured `Conflict` message, and triggers `replanning` + `decision_reevaluation` + `critic_recheck`.

## 3. Honest Negative / Inconclusive Findings & Limitations
- **Why `no_attention`, `no_memory`, `no_critic`, and `no_learning` often do not change `selected_decision` on default templates**:
  - Default domain templates contain 2–4 observations, so `attention_capacity=4` does not drop observations.
  - `DecisionMakingModule` currently weights `cost_efficiency` strongly for low-cost plans (`Enhanced Sensor Monitoring` / `Conservative Observation & Reserve`), which dominates moderate `intervention_needed` posteriors.
- **Zero Inter-Seed Variance (`std_utility = 0.0`)**:
  - The current deterministic execution engine injects no stochastic observation noise across `seeds=[42, 43, 44]`.
- **Engineering Abstraction vs. Cognitive Science**:
  - `EmotionMotivationModule` is a mathematical appraisal modifier, not subjective emotion; `MemoryModule` uses lexical/tag overlap rather than neural embeddings.
