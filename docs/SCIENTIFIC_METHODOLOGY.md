# MINDTRACE — Scientific Methodology

## 1. Research Hypotheses
- **H1**: Toggleable computational affective modulation (`affective_enabled`) produces measurable shifts in MCDA expected utility via risk-aversion weighting.
- **H2**: Capacity-bounded salience attention (`attention_enabled`) suppresses low-severity distractors when stimulus count exceeds bandwidth (`cap=4`).
- **H3**: Multi-store memory retrieval retrieves relevant semantic priors and consolidates high-confidence outcomes into long-term memory across runs.
- **H4**: Adversarial Critic review detects constraint violations and invokes budget-aware replanning.

## 2. Experimental Design & Ablation Protocol
- **Fixed Seeds**: `42, 43, 44` stored in `research/experiments/phase3_ablation_config.json`.
- **Six Configurations**: `baseline` (all toggles off), `full_core` (all toggles on), `no_attention`, `no_memory`, `no_critic`, `no_learning`.
- **Coverage**: All 10 domains × 6 configurations × 3 seeds = **180 controlled simulation runs** plus an 8-observation synthetic ground-truth distractor benchmark.
- **Metrics Recorded**: `expected_utility`, `calibrated_confidence`, `epistemic_uncertainty`, `duration_ms`, `memory_retrieval_score`, `conflicts_detected`, `selected_decision`, and hazard precision.

## 3. Observed Results & Honest Limitations
- Raw outputs are archived in `research/results/phase3_raw_results.csv` and `research/results/phase3_summary.json`.
- **Verified Effects**: Affective modulation shifts utility across all 10 domains; Attention yields `1.00` hazard precision vs `0.50` without attention on the 8-observation distractor benchmark; Memory increases retrieval score from `0.0` to `0.6395` in `human_safety`.
- **Limitations**: Deterministic execution yields `std_utility = 0.0` across seeds; small default templates (2–4 observations) do not change top MCDA decision under single-module ablation; models are engineering/computational abstractions and not biological brain simulations.
