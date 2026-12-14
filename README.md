<div align="center">
  <img src="docs/assets/banner.svg" alt="MINDTRACE Banner" width="100%" />

  <br/>

  **MINDTRACE — Full Computational Cognitive Simulation & Multi-Agent Intelligence Platform**

  [![Live Demo](https://img.shields.io/badge/Live%20Platform-Vercel-000000?style=for-the-badge&logo=vercel&logoColor=22D3EE)](https://mindtrace-platform-jet.vercel.app)
  [![Python 3.12](https://img.shields.io/badge/Python-3.12-3B82F6?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
  [![FastAPI](https://img.shields.io/badge/FastAPI-0.115-10B981?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
  [![React 18](https://img.shields.io/badge/React-18%20+%20TypeScript-22D3EE?style=for-the-badge&logo=react&logoColor=black)](https://react.dev/)
  [![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16%20/%20Neon-336791?style=for-the-badge&logo=postgresql&logoColor=white)](https://www.postgresql.org/)

</div>

---

## Overview

**MINDTRACE** is an academic and research-oriented **Computational Cognitive Sciences** platform designed for the **AI311** course. Unlike conventional chatbots or isolated decision-support scripts, MINDTRACE models **nine interconnected cognitive modules** operated by **ten cooperating specialized agents** over a shared, versioned `CognitiveState` across **ten real-world and simulated domains**.

Every simulation run produces a **deterministic, traceable, and explainable** execution graph—recording per-stage state snapshots, typed `AgentMessage` exchanges, Multi-Criteria Decision Analysis (MCDA) trade-offs, Critic conflict detection and replanning, closed-loop feedback learning, and optional Gemini XAI commentary.

- **Live Production App:** [https://mindtrace-platform-jet.vercel.app](https://mindtrace-platform-jet.vercel.app)
- **Complete Arabic Guide:** [`شرح المشروع.pdf`](شرح%20المشروع.pdf)

---

## Problem Statement & Research Objectives

### Why MINDTRACE Matters
1. **Black-Box Opacity:** Standard LLM wrappers hide *how* observations become priorities, hypotheses, plans, and decisions. MINDTRACE exposes every intermediate cognitive state (`CognitiveSnapshot`) and typed inter-agent message.
2. **Reproducibility:** Fixed-seed deterministic execution ensures identical inputs and seeds yield identical cognitive traces (`std_utility = 0.0` across repeated deterministic seeds).
3. **Controlled Ablation:** Researchers can toggle Attention, Memory, Affective Appraisal, Critic Review, and Learning on/off to measure causal effects on utility, calibration, and latency.

### Core Objectives
- Model **Perception, Attention, 5-Store Memory, Bayesian/Rule Reasoning, Affective Appraisal, Planning, MCDA Decision-Making, Learning, and Metacognition** as typed, testable Python modules.
- Coordinate **10 specialized agents** through a central `CognitiveOrchestrator` with Critic-triggered replanning under tight resource constraints.
- Provide an interactive **React + TypeScript** research workstation supporting **English (LTR)** and **Arabic (RTL)** localization.

---

## Real Application Screenshots

### 1. Cognitive Observatory Dashboard & Arabic RTL Mode
| English (LTR) Dashboard | Arabic (RTL) Localization |
|---|---|
| ![Dashboard](docs/assets/screenshots/01_dashboard.png) | ![Arabic RTL](docs/assets/screenshots/12_arabic_rtl.png) |

### 2. Cognitive Studio (Interactive Trace + Live Gemini XAI) & Agent Network
| Cognitive Studio & XAI | Multi-Agent Network |
|---|---|
| ![Cognitive Studio](docs/assets/screenshots/03_cognitive_studio.png) | ![Agent Network](docs/assets/screenshots/04_agent_network.png) |

### 3. Decision Lab (MCDA) & What-If Causal Simulator
| Decision Lab | What-If Simulator |
|---|---|
| ![Decision Lab](docs/assets/screenshots/06_decision_lab.png) | ![What-If Simulator](docs/assets/screenshots/07_what_if.png) |

### 4. Scenario Builder, Experiment Lab, Memory Explorer & Reports
| Scenario Builder | Experiment Lab |
|---|---|
| ![Scenario Builder](docs/assets/screenshots/02_scenarios.png) | ![Experiment Lab](docs/assets/screenshots/08_experiment_lab.png) |
| **Memory Explorer** | **Reports & CSV Exports** |
| ![Memory Explorer](docs/assets/screenshots/05_memory_explorer.png) | ![Reports](docs/assets/screenshots/11_reports.png) |

---

## System Architecture

```
┌────────────────────────────────────────────────────────────────────────────┐
│                   React 18 + TypeScript + Vite Frontend                    │
│   Top Navigation Bar  •  React Flow Graphs  •  Recharts  •  EN/AR (RTL)    │
└───────────────────────────────────┬────────────────────────────────────────┘
                                    │ HTTPS / REST (/api/v1)
┌───────────────────────────────────▼────────────────────────────────────────┐
│                       FastAPI Backend (Python 3.12)                        │
│  RateLimitMiddleware (Redis / Memory) • Pydantic Schemas • CORS            │
├────────────────────────────────────────────────────────────────────────────┤
│                  CognitiveOrchestrator & 10 Specialized Agents             │
│  Perception → Attention → Memory → Reasoning → Affect → Planning →         │
│  Simulation → Decision → Critic (+ Replanning) → Learning → Metacognition  │
├────────────────────────────────────────────────────────────────────────────┤
│             PostgreSQL (Neon / Docker PG16) + Alembic + Redis 7            │
│   Scenarios, SimulationRuns, Snapshots, AgentMessages, Memories, Reports   │
└────────────────────────────────────────────────────────────────────────────┘
```

| System Architecture | Database ER Schema |
|---|---|
| ![System Architecture](FINAL_DELIVERY/MINDTRACE_Architecture_Diagrams/system_architecture.png) | ![Database ER](docs/assets/database_er_diagram.svg) |

---

## Cognitive Core (9 Modules) & Multi-Agent System (10 Agents)

### The 9 Cognitive Modules (`backend/cognitive/`)
| # | Module | Key Computational Model | Output Contract |
|---|---|---|---|
| 1 | **Perception** | Feature normalization & ambiguity quantification: $A = 0.6 \cdot r_{\text{missing}} + 0.4 \cdot (1 - \bar{r}_{\text{rel}})$ | `PerceptionResult` |
| 2 | **Attention** | Weighted salience ranking & capacity-bounded filtering ($K$) | `AttentionResult` |
| 3 | **Memory** | 5-store architecture (Sensory, Working, Episodic, Semantic, Long-Term) with recency-relevance decay | `MemoryResult` |
| 4 | **Reasoning** | Rule evaluation, Bayesian posterior update, and contradiction detection | `ReasoningResult` |
| 5 | **Emotion & Motivation** | Computational affective abstraction (valence, arousal, urgency, risk aversion) | `AffectiveState` |
| 6 | **Planning** | Goal-directed candidate plan generation, dependency & resource estimation, replanning | `PlanningResult` |
| 7 | **Decision-Making** | MCDA weighted utility, regret analysis, and constraint satisfaction | `DecisionResult` |
| 8 | **Learning** | Feedback-driven parameter adaptation & versioned delta tracking | `LearningResult` |
| 9 | **Metacognition** | Confidence calibration, epistemic uncertainty, and bias/error monitoring | `MetacognitiveResult` |

### The 10 Cooperating Agents (`backend/agents/`)
`PerceptionAgent` · `AttentionAgent` · `MemoryAgent` · `ReasoningAgent` · `PlanningAgent` · `SimulationAgent` · `DecisionAgent` · `CriticAgent` · `LearningAgent` · `CoordinatorAgent`

---

## Supported Application Domains (10 Domains)

1. **Human Safety & Risk Assessment** (`human_safety`) — Hazard salience, containment planning, distractor filtering.
2. **Medical Cognitive Simulation** (`medical_simulation`) — *Educational & research simulation only; not for clinical diagnosis.*
3. **Education & Learning** (`education_learning`) — Adaptive mastery & cognitive load balancing.
4. **Complex Decision Making** (`complex_decision`) — Multi-criteria strategic trade-offs.
5. **Smart Cities & Transportation** (`smart_cities`) — Urban corridor & congestion optimization.
6. **Cybersecurity Reasoning** (`cybersecurity`) — *Defensive triage & containment only.*
7. **Business Intelligence** (`business_intelligence`) — Capital & operational risk allocation.
8. **Social & Behavioral Simulation** (`social_behavioral`) — *Synthetic population dynamics only.*
9. **Environmental Decisions** (`environmental`) — Ecological & water-resource resilience.
10. **Autonomous Cognitive Agents** (`autonomous_agents`) — *Simulated mission replanning only.*

---

## Explainable AI (XAI) & CSV Exports

- **Stage-by-Stage Cognitive Trace:** Inspect every `SimulationEvent` and `CognitiveSnapshot` version inside **Cognitive Studio**.
- **Optional Gemini XAI Commentary:** `OptionalGeminiAdapter` generates human-readable decision summaries from verified deterministic metrics while preserving full deterministic fallback when disabled or offline.
- **Academic CSV Exports:** UTF-8 with BOM (`\ufeff`) for seamless Arabic & English rendering in Microsoft Excel, uniform column schemas, ISO-8601 UTC timestamps, and proper RFC-4180 quoting.

---

## Technology Stack

| Layer | Technologies |
|---|---|
| **Frontend** | React 18, TypeScript, Vite 6, Tailwind CSS, React Flow (`@xyflow/react`), Recharts, Lucide Icons |
| **Backend** | Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2.0, Alembic, HTTPX |
| **Data & Infra** | PostgreSQL 16 (Docker & Neon Serverless), Redis 7 (multi-worker rate limiting), SQLite (lightweight tests) |
| **Deployment** | Vercel (Static Vite SPA + FastAPI Python Serverless Functions) + Neon PostgreSQL |
| **Testing** | Pytest (29 backend tests), Vitest + Testing Library (13 frontend tests), Playwright/Edge E2E |

---

## Local Installation & Setup

### Prerequisites
- Python 3.12+, Node.js 20+, Docker Desktop (for PostgreSQL 16 & Redis 7)

### 1. Start PostgreSQL 16 & Redis 7
```powershell
docker compose up -d db redis
```

### 2. Backend Setup
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt
cd ..
Copy-Item .env.example .env
# Configure DATABASE_URL, REDIS_URL, and optional GEMINI_API_KEY in .env
backend\.venv\Scripts\alembic.exe -c backend\alembic.ini upgrade head
backend\.venv\Scripts\uvicorn.exe app.main:app --app-dir backend --reload --port 8000
```
*(Or from repo root: `backend\.venv\Scripts\uvicorn.exe backend.main:app --reload --port 8000`)*

### 3. Frontend Setup
```powershell
cd frontend
npm install
npm run dev
```

### 4. Running Tests
```powershell
# Backend tests (SQLite default, or set TEST_DATABASE_URL & TEST_REDIS_URL for live PG16 + Redis 7)
backend\.venv\Scripts\python.exe -m pytest backend\tests -v

# Frontend unit/behavioral tests & production build
cd frontend
npm test
npm run build
```

---

## Repository Structure

```
MINDTRACE/
├── api/index.py                  # Vercel Python serverless FastAPI entrypoint
├── backend/
│   ├── agents/                   # 10 specialized cognitive agents
│   ├── alembic/                  # Database migrations
│   ├── api/v1/                   # FastAPI REST & WebSocket routers
│   ├── cognitive/                # 9 cognitive modules + OptionalGeminiAdapter
│   ├── core/                     # Config, logging, exceptions, Redis rate limiter
│   ├── database/                 # SQLAlchemy models, session, concurrency-safe seed
│   ├── domains/                  # 10 domain definitions & templates
│   ├── evaluation/               # Ablation presets & metrics
│   ├── orchestration/            # CognitiveOrchestrator & message bus
│   └── tests/                    # Backend pytest suite
├── docs/assets/screenshots/      # Genuine screenshots from live deployment
├── frontend/
│   └── src/
│       ├── api/                  # Typed REST client
│       ├── components/           # Top-navbar Layout & NeuralBrainLogo
│       ├── context/              # Global app state, i18n & toasts
│       ├── i18n/                 # English (LTR) & Arabic (RTL) dictionaries
│       └── pages/                # All 14 redesigned pages
├── research/                     # Reproducible datasets, ablation configs & CSVs
├── FINAL_DELIVERY/               # Academic PDFs, DOCX, PPTX & source archive
├── شرح المشروع.pdf               # Comprehensive Arabic technical manual (RTL)
├── vercel.json                   # Vercel Vite + FastAPI routing configuration
└── docker-compose.yml            # PostgreSQL 16 + Redis 7 local stack
```

---

## Team Contributions & Academic Context

- **Course:** AI311 — Computational Cognitive Sciences
- **Team:**
  - **Domaduios** — Primary developer & repository maintainer (cognitive core, multi-agent orchestration, backend APIs, frontend studio, deployment & validation).
  - **nnadamagdy** — Collaborator on `Domaduios/MINDTRACE`.
- **Authentication Design Note:** Fake demo user profiles and incomplete auth routes were intentionally removed (Option B) because no external SMTP provider is configured for real email verification; MINDTRACE operates as an open, rate-limited academic research workstation.
