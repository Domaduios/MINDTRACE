# MINDTRACE — AI311 Live Defense Simulation & Evaluator Q&A

## 1. Unseen Live Evaluation Scenario (Executed via `scripts/run_live_defense_simulation.py`)
- **Domain**: `human_safety`
- **Scenario Name**: `Defense Live Demo: Substation Flooding & Gas Sensor`
- **Inputs**:
  - `obs_substation`: Substation Water Ingress (`category=electrical`, `severity=0.91`, `urgency=0.93`, `reliability=0.94`)
  - `obs_methane`: Methane Pocket Reading (`category=chemical`, `severity=0.84`, `urgency=0.87`, `reliability=0.90`)
  - `obs_hum`: Routine Exhaust Hum (`category=noise`, `severity=0.09`, `urgency=0.06`, `reliability=0.88`)
  - `obs_gate`: Scheduled Gate Inspection (`category=noise`, `severity=0.05`, `urgency=0.05`, `reliability=0.95`)
- **Constraints**: `budget=0.85`, `max_risk=0.55`
- **Parameters**: `attention_capacity=2`, `affective_enabled=True`, `random_seed=77`

## 2. Verified Live Execution Outputs
- **Attended Observations**: `["obs_substation", "obs_methane"]`
- **Suppressed Distractors**: `["obs_hum", "obs_gate"]`
- **Trace Events Recorded**: `12`
- **Typed Agent Messages Recorded**: `10`
- **Selected Decision**: `Enhanced Sensor Monitoring`
- **Expected Utility**: `0.8086` | **Calibrated Confidence**: `0.8589`
- **Deterministic Replay (`POST /simulations/{id}/replay`)**: `replay_matches_decision = true`, `replay_matches_utility = true`
- **What-If Perturbation (`affective_enabled=False, budget=0.40`)**: `what_if_utility_delta = -0.0341`

## 3. UI Demonstration Steps (10–12 Minutes)
1. **Dashboard (`/`)**: Show 9 cognitive modules, 10 agents, 10 domains, and real run KPIs.
2. **Scenario Builder (`/scenarios`)**: Enter the Substation Flooding & Gas Sensor scenario, click **Validate** → **Run**.
3. **Cognitive Studio (`/studio`)**: Walk through all 12 React Flow stages, inspect `CognitiveState` snapshots, and click **Deterministic Replay**.
4. **Agent Network (`/agents`)**: Show the 10-agent graph and typed messages (`Observation`, `Evidence`, `Proposal`, `Approval`).
5. **Decision Lab (`/decisions`)** & **What-if Simulator (`/what-if`)**: Show MCDA trade-offs and live counterfactual delta (`-0.0341`).
6. **Settings (`/settings`)**: Toggle **AR (RTL)** to demonstrate full bilingual Arabic RTL support.

## 4. Likely AI311 Evaluator Questions & Accurate Answers
- **Q1: How is MINDTRACE different from a standard LLM chatbot?**
  *A*: It does not rely on an opaque LLM to generate text. It executes 9 explicit mathematical cognitive modules over a shared versioned `CognitiveState` through 10 message-passing agents, producing auditable evidence chains, Bayesian posteriors, MCDA utility/regret matrices, and deterministic replay.
- **Q2: Does EmotionModule claim the software feels human emotions?**
  *A*: No. It is an explicit computational appraisal abstraction (`valence`, `arousal`, `risk_aversion_modifier`) that can be toggled off (`affective_enabled=False`) for controlled ablation.
- **Q3: What are the honest limitations discovered in your ablation studies?**
  *A*: On small 2–4 observation templates, low-cost plans score high on `cost_efficiency`, so disabling single modules changes internal `CognitiveState` and latency without always changing the top MCDA decision. Also, deterministic execution gives `0.0` inter-seed variance without stochastic noise injection.
