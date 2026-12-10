# MINDTRACE — Full Cognitive Simulation & Multi-Agent Intelligence Platform

MINDTRACE is a research-oriented **Computational Cognitive Sciences** platform that models interconnected cognitive processes, simulates multi-agent reasoning and conflict resolution, and evaluates decisions across ten target domains.

## Essential Handover & Project Documentation

- **Human Project Manual (PDF)**: [MINDTRACE_COMPLETE_PROJECT_GUIDE.pdf](docs/MINDTRACE_COMPLETE_PROJECT_GUIDE.pdf) — Complete 14-section architectural, cognitive, domain, setup, scientific validation, and troubleshooting guide.
- **AI Coding Agent Handover**: [MINDTRACE_AGENT_HANDOVER.md](docs/MINDTRACE_AGENT_HANDOVER.md) — Authoritative technical reference and onboarding instructions for AI coding agents.
- **Additional Reports**:
  - [MINDTRACE_FINAL_COMPLETION_REPORT.md](docs/MINDTRACE_FINAL_COMPLETION_REPORT.md)
  - [FINAL_SYSTEM_AUDIT.md](docs/FINAL_SYSTEM_AUDIT.md)
  - [FINAL_RESEARCH_VALIDATION.md](docs/FINAL_RESEARCH_VALIDATION.md)
  - [FINAL_SECURITY_AND_RELIABILITY_REPORT.md](docs/FINAL_SECURITY_AND_RELIABILITY_REPORT.md)
  - [USER_GUIDE.md](docs/USER_GUIDE.md) & [DEMONSTRATION_SCRIPT.md](docs/DEMONSTRATION_SCRIPT.md)

## Key Capabilities

- **9 Computational Cognitive Modules**: Perception, Attention, Memory (5 stores: Sensory Buffer, Working `7+/-2`, Episodic, Semantic, Consolidated Long-Term), Reasoning (Bayesian odds + rule-based + contradiction detection), Emotion & Motivation (toggleable appraisal abstraction), Planning, Decision-Making (MCDA + Expected Utility + Minimax Regret), Learning (closed-loop feedback), and Metacognition.
- **10 Specialized Agents**: Perception, Attention, Memory, Reasoning, Planning, Simulation, Decision, Critic, Learning, and Coordinator communicating via typed messages (`Observation`, `Evidence`, `Proposal`, `Critique`, `Conflict`, `Approval`, `ReplanningRequest`).
- **10 Target Domains**: Human Safety & Risk Assessment, Medical Cognitive Simulation (educational only), Education & Learning, Complex Decision Making, Smart Cities & Transportation, Cybersecurity Reasoning (defensive/educational only), Business Intelligence, Social & Behavioral Simulation (synthetic populations only), Environmental Decisions, and Autonomous Cognitive Agents.
- **MINDTRACE Studio (14 Pages)**: Dashboard, Scenario Builder, Cognitive Studio (React Flow trace graph), Agent Network, Memory Explorer, Decision Lab, What-if Simulator, Experiment Lab (ablation studies), Analytics, Domain Library, Model Registry, Reports (CSV/JSON), Settings (English LTR + Arabic RTL), and Help.
- **Zero Paid API Dependencies**: Runs deterministically locally on Python 3.12 + FastAPI + SQLite/PostgreSQL and React 18 + TypeScript + Vite.

## Quick Start (Windows Local Development)

### 1. Backend (FastAPI)

```powershell
python -m venv backend\.venv
backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
backend\.venv\Scripts\python.exe -m uvicorn backend.main:app --reload --port 8000
```

API docs are available at `http://127.0.0.1:8000/docs`.

### 2. Frontend (MINDTRACE Studio)

```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```

Open `http://localhost:5173`.

### 3. Docker Compose (PostgreSQL + Backend + Frontend)

```powershell
docker compose up --build
```

## Verification Commands

- Backend tests: `backend\.venv\Scripts\python.exe -m pytest backend\tests -v`
- Alembic migration: `backend\.venv\Scripts\python.exe -m alembic -c backend\alembic.ini upgrade head`
- Frontend tests: `cd frontend && npm.cmd test`
- Frontend production build: `cd frontend && npm.cmd run build`
- 180-run scientific validation: `backend\.venv\Scripts\python.exe research\experiments\run_phase3_validation.py`

## GitHub Collaboration Workflow

Both developers collaborate on the same **private** `MINDTRACE` GitHub repository (`main` stays stable and deployable):

1. **Clone the repository**:
   ```powershell
   git clone <REPO_URL>
   cd MINDTRACE
   ```
2. **Always pull latest `main` before starting new work**:
   ```powershell
   git checkout main
   git pull origin main
   ```
3. **Create a feature branch** (never commit directly to `main` for non-trivial changes):
   ```powershell
   git checkout -b feat/<short-topic>
   ```
4. **Develop, test, and commit your own work**:
   - Run `pytest` and `npm.cmd test` + `npm.cmd run build` before committing.
   - Never commit `.env`, local `*.db` files, `node_modules/`, or `backend/.venv/`.
   ```powershell
   git status
   git add <specific-files>
   git commit -m "feat: concise description of change"
   git push -u origin feat/<short-topic>
   ```
5. **Open a Pull Request (PR)**:
   - Open a PR on GitHub targeting `main`, request review from your collaborator, and verify tests pass.
   - Merge via GitHub PR once approved.
6. **Resolve conflicts safely**:
   - Pull `origin/main` into your feature branch (`git fetch origin && git merge origin/main`), resolve conflicts carefully, re-run tests, and push.
   - **Never force-push (`git push --force`)** to `main` or shared branches.
