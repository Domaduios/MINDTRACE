# MINDTRACE — AI Coding Agent Handover & Technical Reference

> **Purpose**: This document is the authoritative technical onboarding manual for any AI coding agent or senior engineer taking over **MINDTRACE — Full Cognitive Simulation & Multi-Agent Intelligence Platform**.

---

## INSTRUCTIONS FOR THE NEXT AI CODING AGENT

1. **Read this handover file completely before making changes.**
2. **Inspect the actual source code before assuming anything.** Never rely solely on summaries or filenames.
3. **Preserve the existing architecture** unless a documented technical reason justifies changing it.
4. **Never invent features or claim unfinished functionality is implemented.** Distinguish verified facts from assumptions.
5. **Never expose secrets, tokens, passwords, or private credentials** in code, logs, documentation, or commits.
6. **Never weaken authentication, authorization, rate limiting, or security policies** to make tests pass.
7. **Never perform destructive database operations** (dropping tables, resetting user data) without explicit authorization.
8. **Never commit, push, deploy, or publish without explicit user approval.**
9. **Run relevant tests after every meaningful change** (backend `pytest`, frontend `vitest`, `tsc -b && vite build`).
10. **Report actual test results**, including exact commands, counts, warnings, and durations — never assumed results.
11. **Update this handover document whenever architecture or major functionality changes.**
12. **Keep documentation synchronized with the actual implementation.**

---

## 1. Project Identity & Research Objectives
- **Name**: MINDTRACE — Full Cognitive Simulation & Multi-Agent Intelligence Platform
- **Academic Domain**: Computational Cognitive Sciences
- **Core Objective**: Model interconnected computational cognitive processes (Perception, Attention, Memory, Reasoning, Emotion/Motivation, Planning, Decision-Making, Learning, Metacognition) operating on a shared, versioned `CognitiveState` through 10 cooperating agents across 10 target domains — making cognitive processing observable, testable, explainable, measurable, and reproducible without requiring paid external LLM APIs.

---

## 2. Exact Project Directory Structure
```text
MINDTRACE/
├── .env.example                     # Safe placeholder environment variables
├── .gitignore                       # Excludes .env, .venv, node_modules, dist, *.db, caches
├── docker-compose.yml               # PostgreSQL 16 + FastAPI backend + Vite frontend
├── README.md                        # Quick start, docs links, GitHub collaboration workflow
├── backend/
│   ├── __init__.py
│   ├── main.py                      # FastAPI app factory, lifespan DB init/seed, CORS, RateLimitMiddleware
│   ├── Dockerfile
│   ├── requirements.txt             # FastAPI, Uvicorn, Pydantic v2, SQLAlchemy 2.0, Alembic, psycopg, PyJWT, pytest, httpx
│   ├── alembic.ini
│   ├── alembic/
│   │   ├── env.py
│   │   ├── script.py.mako
│   │   └── versions/
│   │       └── 0039cb621100_initial_schema.py
│   ├── core/
│   │   ├── config.py                # Settings (AUTH_MODE, RATE_LIMIT_*, TRUSTED_PROXY_HOSTS, DATABASE_URL)
│   │   ├── exceptions.py            # MindtraceError, NotFoundError, ValidationError, AuthorizationError
│   │   ├── logging.py               # Structured JSON logger
│   │   ├── rate_limit.py            # Sliding-window in-memory RateLimitMiddleware
│   │   └── security.py              # PBKDF2-SHA256 (120k iters) + HS256 JWT
│   ├── database/
│   │   ├── base.py                  # SQLAlchemy DeclarativeBase
│   │   ├── session.py               # Engine + SessionLocal + SQLite FK pragma
│   │   ├── models.py                # 23 normalized SQLAlchemy ORM tables
│   │   └── seed.py                  # Seeds 10 domains, templates, 9 modules, 10 agents, models, demo user
│   ├── cognitive/
│   │   ├── state.py                 # Shared versioned CognitiveState & module I/O contracts
│   │   ├── perception.py            # PerceptionModule
│   │   ├── attention.py             # AttentionModule (salience + Shannon entropy + capacity cap)
│   │   ├── memory.py                # MemoryModule (5 stores: sensory, working, episodic, semantic, long_term)
│   │   ├── reasoning.py             # ReasoningModule (Bayesian odds + domain rules + contradictions)
│   │   ├── emotion.py               # EmotionMotivationModule (toggleable appraisal abstraction)
│   │   ├── planning.py              # PlanningModule (candidate plans + budget-aware replanning)
│   │   ├── decision.py              # DecisionMakingModule (MCDA + Expected Utility + Minimax Regret)
│   │   ├── learning.py              # LearningModule (feedback-driven parameter updates)
│   │   └── metacognition.py         # MetacognitionModule (calibrated confidence + epistemic uncertainty)
│   ├── agents/
│   │   ├── base.py                  # AgentMessage, MessageType, AgentExecutionOutput, BaseAgent
│   │   └── registry.py              # All 10 specialized agent classes
│   ├── orchestration/
│   │   └── coordinator.py           # CognitiveOrchestrator (deterministic lifecycle + Critic replanning)
│   ├── simulation/
│   │   └── engine.py                # SimulationEngine (DB persistence, snapshots, memory consolidation)
│   ├── domains/
│   │   ├── base.py                  # BaseDomain & DomainTemplate
│   │   ├── registry.py              # DOMAIN_MAP (10 domains)
│   │   ├── human_safety.py          # Domain 1
│   │   ├── medical_simulation.py    # Domain 2 (educational/research only)
│   │   ├── education_learning.py    # Domain 3
│   │   ├── complex_decision.py      # Domain 4
│   │   ├── smart_cities.py          # Domain 5
│   │   ├── cybersecurity.py         # Domain 6 (defensive/educational only)
│   │   ├── business_intelligence.py # Domain 7
│   │   ├── social_behavioral.py     # Domain 8 (synthetic populations only)
│   │   ├── environmental.py         # Domain 9
│   │   └── autonomous_agents.py     # Domain 10 (controlled simulation only)
│   ├── evaluation/
│   │   └── experiments.py           # ABLATION_PRESETS & execute_experiment
│   ├── schemas/
│   │   └── __init__.py              # Pydantic request/response schemas
│   ├── api/
│   │   ├── deps.py                  # get_current_user, assert_scenario_access, assert_simulation_access, assert_memory_access
│   │   └── v1/
│   │       ├── __init__.py          # api_v1_router (mounts protected routers + ws_router)
│   │       ├── health.py
│   │       ├── auth.py
│   │       ├── domains.py
│   │       ├── scenarios.py
│   │       ├── simulations.py       # REST + WebSocket /ws/{simulation_id}
│   │       ├── agents.py
│   │       ├── memory.py
│   │       ├── decisions.py
│   │       ├── experiments.py
│   │       ├── analytics.py
│   │       ├── reports.py
│   │       └── models_registry.py
│   └── tests/
│       ├── conftest.py
│       ├── test_cognitive_modules.py
│       ├── test_domains_and_orchestration.py
│       ├── test_api_e2e.py
│       ├── test_audit_verification.py
│       ├── test_phase2_security_memory_science.py
│       ├── test_phase3_security_and_validation.py
│       └── test_final_completion_verification.py
├── frontend/
│   ├── index.html                   # Inter + IBM Plex Sans Arabic fonts
│   ├── package.json                 # React 18, TypeScript, Vite, Tailwind, @xyflow/react, recharts, lucide-react, vitest
│   ├── tsconfig.json
│   ├── vite.config.ts               # Vitest jsdom config + /api proxy
│   ├── tailwind.config.js           # Custom mt.* design tokens
│   └── src/
│       ├── main.tsx
│       ├── App.tsx                  # BrowserRouter with 14 routes
│       ├── index.css
│       ├── api/client.ts            # Typed fetch wrapper for /api/v1
│       ├── context/AppContext.tsx   # Language (en/ar + RTL), activeSimulationId, searchQuery, toast notify
│       ├── i18n/translations.ts     # Full EN + AR dictionary
│       ├── components/
│       │   ├── Layout.tsx           # Collapsible sidebar, top bar, search, EN/AR toggle, profile
│       │   └── NeuralBrainLogo.tsx
│       ├── pages/                   # 14 full pages
│       └── __tests__/
│           ├── setup.ts
│           ├── translations.test.ts
│           └── pages.test.tsx
├── research/
│   ├── experiments/
│   │   ├── phase3_ablation_config.json
│   │   └── run_phase3_validation.py
│   └── results/
│       ├── phase3_raw_results.csv   # 180 runs
│       └── phase3_summary.json
└── docs/                            # Project guides, audits, handover, and methodology
```

---

## 3. Architecture & Entry Points
- **Backend Entry Point**: `backend/main.py` (`app = create_app()`). On startup (`lifespan`), runs `Base.metadata.create_all(bind=engine)` and `seed_database(db)`.
- **Frontend Entry Point**: `frontend/src/main.tsx` → `frontend/src/App.tsx` wrapped in `AppProvider` (`frontend/src/context/AppContext.tsx`).
- **Database**: SQLAlchemy 2.0 ORM in `backend/database/models.py` (23 tables). Uses `DATABASE_URL` (defaults to `sqlite:///./mindtrace_dev.db` locally; PostgreSQL 16 via `postgresql+psycopg://...` in `docker-compose.yml`).

---

## 4. Cognitive Modules, Agents & Orchestration
1. **Cognitive Modules** (`backend/cognitive/`): All operate on `CognitiveState` (`backend/cognitive/state.py`), incrementing `state.version` at each step:
   - `PerceptionModule` → `AttentionModule` → `MemoryModule` → `ReasoningModule` → `EmotionMotivationModule` → `PlanningModule` → `DecisionMakingModule` → `LearningModule` → `MetacognitionModule`.
2. **Agents** (`backend/agents/registry.py`): `PerceptionAgent`, `AttentionAgent`, `MemoryAgent`, `ReasoningAgent`, `PlanningAgent`, `SimulationAgent`, `DecisionAgent`, `CriticAgent`, `LearningAgent`, `CoordinatorAgent`.
3. **Orchestration** (`backend/orchestration/coordinator.py`): `CognitiveOrchestrator.run(...)` executes the pipeline deterministically, records `TraceEvent` + `SnapshotRecord` at every stage, and runs `CriticAgent`. If `CriticAgent` records an unresolved constraint-violation conflict, `PlanningAgent(replan=True)` → `DecisionAgent` → `CriticAgent` re-execute.
4. **Persistence & Closed-Loop Learning** (`backend/simulation/engine.py`): `SimulationEngine.run_scenario(...)` loads prior domain `FeedbackRecord` performance and DB memories, executes `CognitiveOrchestrator`, persists events/snapshots/messages/executions/decisions/evaluations, and consolidates high-confidence (`>= 0.70`) outcomes into `long_term` memory with `MemoryAssociationRecord` links.

---

## 5. Authentication, Authorization & Rate Limiting
- **Modes (`backend/core/config.py`)**:
  - `AUTH_MODE=demo` (default local dev): `get_current_user` falls back to `scholar@mindtrace.lab` if no `Bearer` token is supplied.
  - `AUTH_MODE=strict` or `MINDTRACE_ENV=production`: Missing/invalid/expired JWT returns `401 Unauthorized`; `/api/v1/auth/demo-login` returns `403 Forbidden`.
- **Object-Level Isolation (`backend/api/deps.py`)**: `assert_scenario_access`, `assert_simulation_access`, `assert_memory_access`, `accessible_scenario_ids`, `accessible_simulation_ids` enforce per-user isolation across scenarios, simulations, snapshots, messages, executions, WebSocket `/ws/{simulation_id}`, memory items, decisions, experiments, reports, and analytics.
- **Rate Limiting (`backend/core/rate_limit.py`)**: `RateLimitMiddleware` enforces sliding-window limits (`AUTH_RATE_LIMIT_PER_MINUTE=30`, `RATE_LIMIT_REQUESTS_PER_MINUTE=240`) with `TRUSTED_PROXY_HOSTS` validation.

---

## 6. Environment Variables (Names & Descriptions Only)
- `MINDTRACE_ENV`: `development` or `production` (forces strict auth when `production`).
- `AUTH_MODE`: `demo` (local fallback) or `strict` (JWT required).
- `MINDTRACE_SECRET_KEY`: HS256 JWT signing key.
- `MINDTRACE_ACCESS_TOKEN_EXPIRE_MINUTES`: JWT lifetime in minutes.
- `DATABASE_URL`: SQLAlchemy connection string (SQLite default or PostgreSQL `postgresql+psycopg://...`).
- `CORS_ORIGINS`: Comma-separated allowed origins.
- `RATE_LIMIT_ENABLED`, `RATE_LIMIT_REQUESTS_PER_MINUTE`, `AUTH_RATE_LIMIT_PER_MINUTE`, `TRUSTED_PROXY_HOSTS`: Rate limiter settings.
- `DEFAULT_RANDOM_SEED`, `MAX_SIMULATION_STEPS`, `WORKING_MEMORY_CAPACITY`, `ENABLE_EXTERNAL_LLM`: Simulation defaults.
- `VITE_API_BASE_URL`, `VITE_WS_BASE_URL`: Frontend API & WebSocket base URLs.

---

## 7. Extension Guides (Safe Development Patterns)
- **Add a Cognitive Module**:
  1. Add typed result schema to `CognitiveState` in `backend/cognitive/state.py`.
  2. Create `backend/cognitive/<name>.py` with `run(state: CognitiveState, ...) -> Result` calling `state.bump_version("<name>")`.
  3. Wire into `CognitiveOrchestrator.run()` in `backend/orchestration/coordinator.py` and add unit tests in `backend/tests/`.
- **Add an Agent**:
  1. Subclass `BaseAgent` (`backend/agents/base.py`) in `backend/agents/registry.py`, implement `_run()`, emit typed `AgentMessage`s, and register in `get_all_agents()`.
- **Add a Domain**:
  1. Subclass `BaseDomain` (`backend/domains/base.py`) in `backend/domains/<domain>.py` with `get_rules()`, `get_semantic_memories()`, `get_templates()`, `evaluate()`, and explicit `safety_notice` if sensitive.
  2. Register in `_DOMAINS` in `backend/domains/registry.py`.
- **Add an API Endpoint**:
  1. Add Pydantic schema in `backend/schemas/__init__.py` and router handler in `backend/api/v1/<module>.py`.
  2. Use `Depends(get_current_user)` and `assert_*_access` for any user-owned resource.
- **Add a Frontend Feature**:
  1. Add API method in `frontend/src/api/client.ts`.
  2. Add both `en` and `ar` keys in `frontend/src/i18n/translations.ts` (enforced by `translations.test.ts`).
  3. Add page/component using `t(...)` and Tailwind `mt-*` tokens; add behavioral test in `frontend/src/__tests__/pages.test.tsx`.

---

## 8. Verified Test & Build Commands
- **Backend Tests** (`19 passed, 0 failed` in `2.55s`):
  ```powershell
  backend\.venv\Scripts\python.exe -m pytest backend\tests -v
  ```
- **Frontend Tests** (`2 files, 12 tests passed` in `2.76s`):
  ```powershell
  cd frontend; npm.cmd test
  ```
- **Frontend Production Build** (`tsc -b && vite build`):
  ```powershell
  cd frontend; npm.cmd run build
  ```
- **Alembic Migration**:
  ```powershell
  backend\.venv\Scripts\python.exe -m alembic -c backend\alembic.ini upgrade head
  ```
- **180-Run Scientific Validation**:
  ```powershell
  backend\.venv\Scripts\python.exe research\experiments\run_phase3_validation.py
  ```

---

## 9. Known Limitations & Technical Debt
1. **Single-Process Rate Limiter**: `RateLimitMiddleware` is in-memory; multi-worker production requires a shared store (e.g., Redis).
2. **Database Test Target**: Automated tests ran against SQLite; PostgreSQL 16 (`docker-compose.yml`) needs live CI verification before public deployment.
3. **No Mid-Run Async Pause/Resume**: Runs execute synchronously (~1–2 ms).
4. **Deterministic Baseline**: Zero stochastic variance across seeds (`std_utility = 0.0` in `phase3_summary.json`); small default templates often select the same low-cost MCDA option under single-module ablation.
