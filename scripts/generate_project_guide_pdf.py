"""Generate docs/MINDTRACE_COMPLETE_PROJECT_GUIDE.pdf using ReportLab."""

import os
from reportlab.graphics.shapes import Drawing, Line, Rect, String
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.platypus.tableofcontents import TableOfContents


OUT_PATH = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "../docs/MINDTRACE_COMPLETE_PROJECT_GUIDE.pdf")
)


class MindtraceDocTemplate(SimpleDocTemplate):
    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph):
            style_name = flowable.style.name
            text = flowable.getPlainText()
            if style_name == "H1":
                self.notify("TOCEntry", (0, text, self.page))
            elif style_name == "H2":
                self.notify("TOCEntry", (1, text, self.page))


def _header_footer(canvas, doc):
    canvas.saveState()
    if doc.page > 1:
        canvas.setStrokeColor(colors.HexColor("#CBD5E1"))
        canvas.setLineWidth(0.5)
        canvas.line(2 * cm, A4[1] - 1.6 * cm, A4[0] - 2 * cm, A4[1] - 1.6 * cm)
        canvas.setFont("Helvetica-Bold", 8)
        canvas.setFillColor(colors.HexColor("#1E3A8A"))
        canvas.drawString(2 * cm, A4[1] - 1.35 * cm, "MINDTRACE — Complete Project Guide")
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor("#64748B"))
        canvas.drawRightString(A4[0] - 2 * cm, 1.2 * cm, f"Page {doc.page}")
        canvas.drawString(2 * cm, 1.2 * cm, "Computational Cognitive Sciences Platform")
    canvas.restoreState()


def _arch_diagram() -> Drawing:
    d = Drawing(460, 170)
    boxes = [
        (10, 105, 115, 45, "#0F172A", "#3B82F6", "React 18 Studio", "14 Pages + RTL"),
        (165, 105, 125, 45, "#0F172A", "#22D3EE", "FastAPI v1 + WS", "Auth + Rate Limit"),
        (330, 105, 120, 45, "#0F172A", "#8B5CF6", "SQLAlchemy + DB", "23 Normalized Tables"),
        (165, 25, 125, 45, "#0F172A", "#10B981", "SimulationEngine", "10 Agents + Critic"),
        (330, 25, 120, 45, "#0F172A", "#F59E0B", "Cognitive Core", "9 Modules + 5 Memory"),
    ]
    for x, y, w, h, bg, stroke, title, sub in boxes:
        d.add(Rect(x, y, w, h, rx=5, ry=5, fillColor=colors.HexColor(bg), strokeColor=colors.HexColor(stroke), strokeWidth=1.5))
        d.add(String(x + 8, y + 26, title, fontName="Helvetica-Bold", fontSize=8.5, fillColor=colors.white))
        d.add(String(x + 8, y + 12, sub, fontName="Helvetica", fontSize=7, fillColor=colors.HexColor("#94A3B8")))

    arrows = [
        (125, 127, 165, 127),
        (290, 127, 330, 127),
        (227, 105, 227, 70),
        (290, 47, 330, 47),
    ]
    for x1, y1, x2, y2 in arrows:
        d.add(Line(x1, y1, x2, y2, strokeColor=colors.HexColor("#3B82F6"), strokeWidth=1.5))
    return d


def _styled_table(data, col_widths):
    t = Table(data, colWidths=col_widths, repeatRows=1)
    t.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E293B")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, 0), 8.5),
            ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
            ("FONTSIZE", (0, 1), (-1, -1), 8),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 5),
            ("RIGHTPADDING", (0, 0), (-1, -1), 5),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ])
    )
    return t


def build_pdf() -> None:
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    doc = MindtraceDocTemplate(
        OUT_PATH,
        pagesize=A4,
        leftMargin=2 * cm,
        rightMargin=2 * cm,
        topMargin=2.1 * cm,
        bottomMargin=1.8 * cm,
        title="MINDTRACE — Complete Project Guide",
        author="MINDTRACE Engineering & Cognitive Sciences Team",
    )

    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="CoverTitle", fontName="Helvetica-Bold", fontSize=24, leading=30, textColor=colors.HexColor("#0F172A"), spaceAfter=10))
    styles.add(ParagraphStyle(name="CoverSub", fontName="Helvetica", fontSize=12, leading=17, textColor=colors.HexColor("#334155"), spaceAfter=18))
    styles.add(ParagraphStyle(name="H1", fontName="Helvetica-Bold", fontSize=14, leading=18, textColor=colors.HexColor("#1E3A8A"), spaceBefore=14, spaceAfter=6))
    styles.add(ParagraphStyle(name="H2", fontName="Helvetica-Bold", fontSize=11, leading=15, textColor=colors.HexColor("#0F172A"), spaceBefore=9, spaceAfter=4))
    styles.add(ParagraphStyle(name="Body", fontName="Helvetica", fontSize=9.5, leading=13.5, textColor=colors.HexColor("#1E293B"), spaceAfter=5))
    styles.add(ParagraphStyle(name="CodeBlock", fontName="Courier", fontSize=8, leading=10.5, backColor=colors.HexColor("#F1F5F9"), textColor=colors.HexColor("#0F172A"), leftIndent=8, rightIndent=8, spaceBefore=3, spaceAfter=6))

    story = []

    # Cover Page
    story.append(Spacer(1, 2.5 * cm))
    story.append(Paragraph("MINDTRACE", styles["CoverTitle"]))
    story.append(Paragraph("Full Cognitive Simulation & Multi-Agent Intelligence Platform<br/>Complete Project Guide, Architecture Manual & Onboarding Reference", styles["CoverSub"]))
    story.append(Paragraph("Academic Domain: Computational Cognitive Sciences | Local Deterministic Research Platform", styles["Body"]))
    story.append(Spacer(1, 0.8 * cm))
    story.append(_arch_diagram())
    story.append(Spacer(1, 0.8 * cm))
    story.append(Paragraph("Repository Documentation Companion: docs/MINDTRACE_AGENT_HANDOVER.md & README.md", styles["Body"]))
    story.append(PageBreak())

    # Table of Contents
    story.append(Paragraph("Table of Contents", styles["H1"]))
    toc = TableOfContents()
    toc.levelStyles = [
        ParagraphStyle(fontName="Helvetica-Bold", fontSize=9.5, name="TOCHeading1", leftIndent=0, firstLineIndent=0, spaceBefore=3, leading=12),
        ParagraphStyle(fontName="Helvetica", fontSize=8.5, name="TOCHeading2", leftIndent=14, firstLineIndent=0, spaceBefore=1, leading=11),
    ]
    story.append(toc)
    story.append(PageBreak())

    def h1(txt):
        story.append(Paragraph(txt, styles["H1"]))

    def h2(txt):
        story.append(Paragraph(txt, styles["H2"]))

    def p(txt):
        story.append(Paragraph(txt, styles["Body"]))

    def code(txt):
        story.append(Paragraph(txt.replace("\n", "<br/>"), styles["CodeBlock"]))

    # 1. Project Introduction
    h1("1. Project Introduction")
    p("MINDTRACE (Full Cognitive Simulation & Multi-Agent Intelligence Platform) is a research-oriented Computational Cognitive Sciences platform. It models how computational representations of perception, attention, memory, reasoning, motivation/affect, planning, decision-making, learning, and metacognition interact to produce auditable decisions.")
    p("Unlike a conversational chatbot or static analytics dashboard, MINDTRACE executes a deterministic, traceable, multi-stage cognitive lifecycle over a shared versioned CognitiveState, supports multi-agent critique and conflict resolution, persists full execution snapshots, and enables controlled ablation experiments without paid external LLM APIs.")

    # 2. Complete System Architecture
    h1("2. Complete System Architecture")
    p("MINDTRACE is organized as a modular monorepo with strict separation between the React TypeScript workstation (frontend/), FastAPI REST/WebSocket API and cognitive engine (backend/), SQLAlchemy/Alembic persistence, and reproducible research scripts (research/).")
    story.append(_arch_diagram())
    story.append(Spacer(1, 0.3 * cm))
    p("Data Flow: User configures a scenario in MINDTRACE Studio -> POST /api/v1/scenarios validates domain constraints -> POST /api/v1/simulations/run invokes SimulationEngine -> CognitiveOrchestrator executes 10 cooperating agents mutating CognitiveState -> Trace events, state snapshots, typed agent messages, MCDA decisions, and consolidated memories are persisted to SQLite/PostgreSQL.")

    # 3. Cognitive Architecture
    h1("3. Cognitive Architecture (9 Modules)")
    cog_rows = [
        ["Module", "Key Inputs & Outputs", "Mechanism & File Path"],
        ["1. Perception", "RawObservation[] -> PerceptionResult", "Normalizes severity/urgency/reliability, extracts entities, computes ambiguity. backend/cognitive/perception.py"],
        ["2. Attention", "PerceptionResult -> AttentionResult", "Goal-weighted salience scoring, capacity-bounded top-k selection, Shannon entropy. backend/cognitive/attention.py"],
        ["3. Memory", "Attended obs + DB bank -> MemoryResult", "5 stores (Sensory Buffer, Working 7+/-2, Episodic, Semantic, Long-Term) + retrieval score. backend/cognitive/memory.py"],
        ["4. Reasoning", "Evidence + Rules -> ReasoningResult", "Reliability-damped Bayesian odds updates, hypothesis posteriors, contradiction checks. backend/cognitive/reasoning.py"],
        ["5. Emotion", "Urgency + Beliefs -> AffectiveState", "Computational appraisal (valence, arousal, risk_aversion_modifier); toggleable. backend/cognitive/emotion.py"],
        ["6. Planning", "Goals + Budget -> PlanningResult", "Multi-step candidate plans, dependency/cost feasibility, budget-aware replanning. backend/cognitive/planning.py"],
        ["7. Decision", "Plans + Weights -> DecisionResult", "MCDA expected utility, affective risk penalty, constraints, minimax regret. backend/cognitive/decision.py"],
        ["8. Learning", "Feedback + Utility -> LearningResult", "Versioned incremental parameter deltas & closed-loop prior performance. backend/cognitive/learning.py"],
        ["9. Metacognition", "Full State -> MetacognitiveResult", "Calibrated confidence, epistemic uncertainty, completeness, consistency flags. backend/cognitive/metacognition.py"],
    ]
    story.append(_styled_table(cog_rows, [2.6 * cm, 4.6 * cm, 9.6 * cm]))

    # 4. Multi-Agent System
    h1("4. Multi-Agent System (10 Agents)")
    p("All 10 specialized agents inherit from BaseAgent (backend/agents/base.py) and are registered in backend/agents/registry.py. They communicate via typed AgentMessage contracts (Observation, Response, Evidence, Proposal, Critique, Conflict, Approval, ReplanningRequest) orchestrated by CognitiveOrchestrator (backend/orchestration/coordinator.py).")
    agent_rows = [
        ["Agent", "Role & Interactions"],
        ["PerceptionAgent", "Normalizes raw scenario inputs; emits Observation to attention_agent."],
        ["AttentionAgent", "Filters observations under capacity limits; emits Response to memory_agent."],
        ["MemoryAgent", "Populates working/sensory stores & retrieves episodic/semantic/long-term; emits Evidence."],
        ["ReasoningAgent", "Updates Bayesian hypothesis beliefs & triggers domain rules; emits Evidence."],
        ["PlanningAgent", "Builds candidate plans & executes budget-aware replanning when Critic flags violations."],
        ["SimulationAgent", "Projects risk reduction and budget utilization for candidate plans."],
        ["DecisionAgent", "Scores alternatives via MCDA & minimax regret; sends Proposal to critic_agent."],
        ["CriticAgent", "Audits ambiguity, contradictions, risk trade-offs & constraint violations; emits Conflict/Critique/Approval."],
        ["LearningAgent", "Records experience deltas using persisted domain feedback performance."],
        ["CoordinatorAgent", "Controls lifecycle order, invokes MetacognitionModule, finalizes state."],
    ]
    story.append(_styled_table(agent_rows, [3.8 * cm, 13.0 * cm]))

    # 5. Supported Domains
    h1("5. Supported Domains (10 Target Domains)")
    dom_rows = [
        ["Domain ID", "Scope & Safety Boundary"],
        ["human_safety", "Workplace multi-hazard identification, risk detection rate, residual risk. Controlled simulation only."],
        ["medical_simulation", "Synthetic clinical evidence & differential uncertainty. EDUCATIONAL & RESEARCH SIMULATION ONLY."],
        ["education_learning", "Student mastery gaps, cognitive load balancing, adaptive pedagogical plans."],
        ["complex_decision", "Multi-criteria capital/grid allocation under uncertainty, trade-off & minimax regret."],
        ["smart_cities", "Urban arterial traffic incidents, transit headway delays, congestion mitigation."],
        ["cybersecurity", "Synthetic SOC alert triage & false-positive analysis. DEFENSIVE & EDUCATIONAL ONLY."],
        ["business_intelligence", "Capacity expansion vs margin preservation, ROI efficiency."],
        ["social_behavioral", "Synthetic population information diffusion & trust. No sensitive real-person inference."],
        ["environmental", "Watershed drought allocation & ecological reserve sustainability index."],
        ["autonomous_agents", "Controlled warehouse fleet obstacle & battery adaptation. No physical actuators."],
    ]
    story.append(_styled_table(dom_rows, [4.2 * cm, 12.6 * cm]))

    # 6. Complete Feature Guide
    h1("6. Complete Feature Guide (14 Pages + Backend Services)")
    p("Every route in MINDTRACE Studio (frontend/src/App.tsx) connects to live /api/v1 endpoints:")
    feat_rows = [
        ["Page / Route", "Purpose & Step-by-Step Usage"],
        ["Dashboard (/)", "KPI summary, cognitive module status, quality trend chart, and 'Run First Simulation' CTA."],
        ["Scenario Builder (/scenarios)", "Select domain, load template or enter custom signals, Validate, Save, Duplicate, Delete, or Run."],
        ["Cognitive Studio (/studio)", "Interactive React Flow stage graph, stage payload & CognitiveState snapshot inspector, Deterministic Replay."],
        ["Agent Network (/agents)", "10-agent interactive graph, agent specs, and real typed AgentMessage history."],
        ["Memory Explorer (/memory)", "Filter all 5 memory stores, search tags, inspect provenance, store or delete semantic rules."],
        ["Decision Lab (/decisions)", "Compare candidate alternatives on Expected Utility, Risk, and Minimax Regret charts."],
        ["What-if Simulator (/what-if)", "Clone a run, adjust Budget, Max Risk, Attention Cap, Affective toggle, and inspect causal deltas."],
        ["Experiment Lab (/experiments)", "Run multi-repetition ablation presets (baseline_vs_core, attention, memory, critic, learning, affective)."],
        ["Analytics (/analytics)", "Aggregated agent execution latency (ms) and per-domain utility/confidence bar charts."],
        ["Domain Library (/domains)", "Browse all 10 domains, safety notices, metrics, and launch templates in 1 click."],
        ["Model Registry (/models)", "Inspect versioned cognitive models and mathematical formulations."],
        ["Reports (/reports)", "Generate and download auditable CSV or JSON simulation/trace reports."],
        ["Settings (/settings)", "Switch English (LTR) / Arabic (RTL), persist default seed & working memory capacity, view diagnostics."],
        ["Help (/help)", "Scientific scope, multi-agent protocol, and explicit research limitations."],
    ]
    story.append(_styled_table(feat_rows, [4.5 * cm, 12.3 * cm]))

    # 7. Technology Stack
    h1("7. Technology Stack")
    p("Backend: Python 3.12, FastAPI 0.115.6, Pydantic 2.10.4, SQLAlchemy 2.0.36, Alembic 1.14.0, psycopg 3.2.3, PyJWT 2.10.1, pytest 8.3.4, httpx 0.28.1.")
    p("Frontend: React 18.3, TypeScript 5.7, Vite 6.0, Tailwind CSS 3.4, @xyflow/react 12.4, Recharts 2.15, Lucide React, Vitest 2.1, React Testing Library.")
    p("Database & Infrastructure: SQLite (zero-config local default) and PostgreSQL 16 (docker-compose.yml). Zero paid APIs or external LLM requirements.")

    # 8. Installation and Setup
    h1("8. Installation and Setup (Windows)")
    code("python -m venv backend\\.venv\nbackend\\.venv\\Scripts\\python.exe -m pip install -r backend\\requirements.txt\nbackend\\.venv\\Scripts\\python.exe -m alembic -c backend\\alembic.ini upgrade head\nbackend\\.venv\\Scripts\\python.exe -m uvicorn backend.main:app --reload --port 8000")
    code("cd frontend\nnpm.cmd install\nnpm.cmd run dev")
    p("Optional PostgreSQL + Full Stack Docker Compose: docker compose up --build")

    # 9. How to Use MINDTRACE
    h1("9. How to Use MINDTRACE (End-to-End Walkthrough)")
    p("1. Open http://localhost:5173 in your browser. 2. Go to Scenario Builder, select Human Safety & Risk Assessment, click the Workplace Multi-Hazard Emergency template, and click Run. 3. Inspect each stage in Cognitive Studio and click Deterministic Replay. 4. View typed messages in Agent Network and MCDA trade-offs in Decision Lab. 5. Open What-if Simulator, reduce budget to 0.50, and compare deltas. 6. Run baseline_vs_core in Experiment Lab and export a CSV trace from Reports.")

    # 10. Scientific Methodology and Validation
    h1("10. Scientific Methodology and Validation")
    p("Phase 3 executed 180 controlled simulations (10 domains x 6 configurations x 3 deterministic seeds 42, 43, 44) via research/experiments/run_phase3_validation.py, exporting raw results to research/results/phase3_raw_results.csv and summary metrics to research/results/phase3_summary.json.")
    p("Key Verified Measurements: (1) Affective modulation shifts expected utility across all 10 domains (e.g., human_safety: 0.8125 baseline -> 0.8072 full_core). (2) On an 8-observation synthetic ground-truth distractor benchmark (4 hazards, 4 noise), AttentionModule(cap=4) achieved 1.00 hazard precision vs 0.50 without attention. (3) MemoryModule raised retrieval score from 0.0000 to 0.6395 in human_safety.")
    p("Honest Limitations: Deterministic execution yields std_utility = 0.0 across seeds; on small 2-4 observation templates, single-module ablations often select the same low-cost MCDA option because cost_efficiency outweighs moderate intervention posteriors.")

    # 11. Security and Reliability
    h1("11. Security and Reliability")
    p("Passwords use PBKDF2-SHA256 (120,000 iterations). JWTs use HS256 with iat/exp validation. AUTH_MODE=strict (or MINDTRACE_ENV=production) disables demo fallback and demo-login, enforcing 401 on missing/invalid/expired tokens. Object-level ownership is enforced across scenarios, simulations, snapshots, messages, executions, WebSocket /ws/{simulation_id}, memory, decisions, experiments, reports, and analytics. RateLimitMiddleware provides single-process sliding-window protection. Multi-worker production requires PostgreSQL runtime verification, a shared Redis rate-limit store, and reverse-proxy TLS.")

    # 12. Troubleshooting
    h1("12. Troubleshooting")
    p("- PowerShell blocks npm.ps1: Always use npm.cmd (e.g., npm.cmd run dev, npm.cmd test, npm.cmd run build).")
    p("- Localhost HTTP client returns 400/403 via proxy: Bypass system proxy for localhost and 127.0.0.1 (or use httpx.Client(trust_env=False)).")
    p("- Clean DB schema sync: Run backend\\.venv\\Scripts\\python.exe -m alembic -c backend\\alembic.ini upgrade head.")

    # 13. Future Development
    h1("13. Future Development")
    p("Recommended next steps: (1) Run full pytest/Alembic CI against live PostgreSQL 16. (2) Add Redis-backed rate limiting for multi-worker scaling. (3) Add optional stochastic observation noise for multi-seed variance studies and optional pgvector semantic retrieval adapter.")

    # 14. Quick Reference
    h1("14. Quick Reference")
    code("Backend Tests:  backend\\.venv\\Scripts\\python.exe -m pytest backend\\tests -v\nFrontend Tests: cd frontend && npm.cmd test\nFrontend Build: cd frontend && npm.cmd run build\nAPI Docs:       http://127.0.0.1:8000/docs\nStudio UI:      http://localhost:5173")

    doc.multiBuild(story, onFirstPage=_header_footer, onLaterPages=_header_footer)
    print(f"Generated PDF: {OUT_PATH}")


if __name__ == "__main__":
    build_pdf()
