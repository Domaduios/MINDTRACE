# MINDTRACE Studio — User Guide

## 1. Local Setup & Launch
### Backend (FastAPI)
```powershell
backend\.venv\Scripts\python.exe -m uvicorn backend.main:app --reload --port 8000
```
- Interactive OpenAPI docs: `http://localhost:8000/docs`
- Health endpoint: `http://localhost:8000/api/v1/health`

### Frontend (MINDTRACE Studio)
```powershell
cd frontend
npm.cmd run dev
```
- Open `http://localhost:5173`.

### Docker Compose (PostgreSQL + Backend + Frontend)
```powershell
docker compose up --build
```

## 2. Authentication Modes
- **Local Demo Mode (`AUTH_MODE=demo`, default)**: Workstation operates immediately as `Dr. Scholar` (`scholar@mindtrace.lab`) with 3 pre-seeded demonstration scenarios.
- **Strict Mode (`AUTH_MODE=strict` or `MINDTRACE_ENV=production`)**: Requires JWT Bearer tokens obtained from `POST /api/v1/auth/register` or `POST /api/v1/auth/login`; demo login is disabled and cross-user isolation is enforced on every resource.

## 3. Page-by-Page Guide (14 Pages)
1. **Dashboard (`/`)**: KPI overview, cognitive module status, quality trends, and one-click "Run First Simulation".
2. **Scenario Builder (`/scenarios`)**: Select domain, load templates, configure observations/constraints/parameters, validate, save, duplicate, delete, or run.
3. **Cognitive Studio (`/studio`)**: Interactive React Flow lifecycle graph, stage-by-stage payload & `CognitiveState` snapshot inspector, metacognitive metrics, and Deterministic Replay.
4. **Agent Network (`/agents`)**: Interactive 10-agent graph, agent specifications, and typed message stream (`Observation`, `Evidence`, `Proposal`, `Critique`, `Conflict`, `Approval`).
5. **Memory Explorer (`/memory`)**: Filter across all 5 stores (`Sensory`, `Working`, `Episodic`, `Semantic`, `Long-Term`), search tags, and store researcher semantic rules.
6. **Decision Lab (`/decisions`)**: Recommended alternative, MCDA criteria weights, utility/risk/regret bar chart, and alternatives matrix.
7. **What-if Simulator (`/what-if`)**: Clone a run, modify budget, max risk, attention cap, and affective toggle, and inspect causal deltas.
8. **Experiment Lab (`/experiments`)**: Run reproducible multi-repetition ablation studies (`baseline_vs_core`, `attention_ablation`, `memory_ablation`, `critic_ablation`, `learning_ablation`, `affective_ablation`).
9. **Analytics (`/analytics`)**: Aggregated agent execution latency and per-domain utility/confidence charts.
10. **Domain Library (`/domains`)**: Inspect all 10 domains, safety notices, metrics, and launch templates directly.
11. **Model Registry (`/models`)**: Inspect versioned computational models and mathematical formulations.
12. **Reports (`/reports`)**: Generate and download CSV or JSON audit reports for completed simulations.
13. **Settings (`/settings`)**: Switch English (LTR) / Arabic (RTL), configure default seed & working memory capacity, and view system diagnostics.
14. **Help & Docs (`/help`)**: Scientific scope, multi-agent overview, and explicit safety/research limitations.
