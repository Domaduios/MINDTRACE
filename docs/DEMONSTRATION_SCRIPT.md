# MINDTRACE — 12-Minute Academic Live Demonstration Script

## Setup Before Presenting (1 min)
1. Start backend: `backend\.venv\Scripts\python.exe -m uvicorn backend.main:app --port 8000`
2. Start frontend: `cd frontend && npm.cmd run dev`
3. Open `http://localhost:5173` in browser.

## Step 1: Observatory & Empty/Initial State (1.5 min)
- Show **Dashboard (`/`)**: highlight the 9 active cognitive modules, 10 registered agents, and 10 target domains. Explain that no fabricated statistics are shown until real simulations execute.

## Step 2: Scenario Builder — Human Safety Multi-Hazard (2 min)
- Navigate to **Scenario Builder (`/scenarios`)**.
- Select **Human Safety & Risk Assessment** and click the template **Workplace Multi-Hazard Emergency (Sector B)**.
- Show the observations (solvent vapor, arc fault, obstructed exit, routine HVAC noise), constraints (`budget=0.85`, `max_risk=0.45`), and attention capacity (`4`).
- Click **Validate** → **Run**.

## Step 3: Cognitive Studio — Traceable Lifecycle (2.5 min)
- In **Cognitive Studio (`/studio`)**, click through the React Flow stages:
  - `perception`: normalized severity/urgency & ambiguity score.
  - `attention`: prioritized hazards vs suppressed low-salience signal.
  - `memory`: sensory buffer, working memory, retrieved semantic protocols.
  - `reasoning`: Bayesian posteriors & triggered domain rules.
  - `affective_modulation` & `decision_evaluation`: risk-aversion modifier & MCDA utility.
  - `metacognition_finalization`: calibrated confidence & epistemic uncertainty.
- Click **Deterministic Replay** to demonstrate identical reproducible output under seed `42`.

## Step 4: Agent Network & Decision Lab (2 min)
- Open **Agent Network (`/agents`)**: inspect the 10-agent graph and real typed messages (`Observation`, `Evidence`, `Proposal`, `Approval`/`Conflict`).
- Open **Decision Lab (`/decisions`)**: compare candidate plans across Expected Utility, Risk, and Minimax Regret.

## Step 5: What-If Counterfactual & Experiment Lab (2 min)
- Open **What-if Simulator (`/what-if`)**: toggle **Affect On** off and reduce **Modified Budget** to `0.50`, click **Compare**, and inspect the live causal utility delta.
- Open **Experiment Lab (`/experiments`)**: run `baseline_vs_core` (3 repetitions) and explain the measured differences honestly.

## Step 6: Memory, Reports & Arabic RTL Localization (1 min)
- Show **Memory Explorer (`/memory`)** (consolidated Long-Term & Episodic memories) and **Reports (`/reports`)** (download CSV cognitive trace).
- Click **AR** in the top bar (or **Settings**) to show live **Arabic RTL** layout across the interface, then conclude with **Help (`/help`)** highlighting scientific boundaries and limitations.
