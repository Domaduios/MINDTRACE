# MINDTRACE Architecture & Mathematical Models

## System Architecture

1. **Backend (`backend/`)**:
   - `cognitive/`: 9 independent modules operating on a strongly typed, versioned `CognitiveState` (`backend/cognitive/state.py`).
   - `agents/` & `orchestration/`: 10 specialized agents coordinated deterministically by `CognitiveOrchestrator` with stage snapshots, trace events, typed messages, and Critic conflict detection.
   - `domains/`: 10 domain boundaries (`BaseDomain`) with rules, semantic priors, scenario templates, safety notices, and domain-specific evaluation metrics.
   - `database/`: Normalized SQLAlchemy 2.0 schema supporting PostgreSQL and SQLite, plus Alembic migrations.
   - `api/v1/`: REST + WebSocket endpoints for scenarios, simulations, what-if counterfactuals, ablation experiments, memory, decisions, analytics, and report exports.

2. **Frontend (`frontend/`)**:
   - React 18 + TypeScript + Vite + Tailwind CSS + React Flow + Recharts.
   - Dark scientific palette (`#070B18`, `#101A30`, `#24324B`, `#3B82F6`, `#22D3EE`, `#8B5CF6`).
   - Full English & Arabic RTL localization.

## Mathematical Formulations

- **Perception Ambiguity**: `A = 0.6 * missing_ratio + 0.4 * (1 - mean_reliability)`
- **Attention Salience & Entropy**: `S_i = 0.42*sev + 0.33*urg + 0.15*rel + goal_bonus`, `H = -sum(P_i * log2(P_i))`
- **Memory Retrieval**: `R_m = 0.50*relevance + 0.30*recency + 0.20*importance`
- **Bayesian Reasoning**: `O(H|E) = O(H) * prod(1 + (LR_i - 1) * rel_i)`
- **Affective Appraisal**: `R_mod = 1.0 + 0.35 * arousal * max(0, -valence)` (disabled => `1.0`)
- **MCDA & Minimax Regret**: `U(a) = sum(w_c * score_{a,c}) - R_mod * risk_a * 0.20`, `Regret(a) = max(U) - U(a)`
- **Metacognition**: `Conf = 0.40*E_complete + 0.35*R_conf + 0.25*Consistency`, `Uncertainty = 1 - Conf`
