from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from backend.api.deps import accessible_scenario_ids, accessible_simulation_ids, get_current_user
from backend.database.models import (
    AgentExecutionRecord,
    AgentRecord,
    CognitiveModuleRecord,
    DomainRecord,
    EvaluationRecord,
    ExperimentConfigRecord,
    ExperimentRunRecord,
    Scenario,
    SimulationRun,
    User,
)
from backend.database.session import get_db

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/overview")
def get_overview(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    sc_ids = accessible_scenario_ids(db, current_user)
    sim_q = db.query(SimulationRun).filter(SimulationRun.scenario_id.in_(sc_ids)) if sc_ids else db.query(SimulationRun).filter(False)
    total_sims = sim_q.count()
    active_sims = sim_q.filter(SimulationRun.status == "running").count()
    completed_sims = sim_q.filter(SimulationRun.status == "completed").count()
    total_scenarios = len(sc_ids)
    registered_agents = db.query(AgentRecord).count()
    available_domains = db.query(DomainRecord).count()
    total_experiments = (
        db.query(ExperimentRunRecord)
        .join(ExperimentConfigRecord, ExperimentRunRecord.experiment_config_id == ExperimentConfigRecord.id)
        .filter(ExperimentConfigRecord.scenario_id.in_(sc_ids))
        .count()
        if sc_ids
        else 0
    )

    avg_duration = (
        db.query(func.avg(SimulationRun.duration_ms))
        .filter(SimulationRun.scenario_id.in_(sc_ids), SimulationRun.status == "completed")
        .scalar()
        if sc_ids
        else 0.0
    ) or 0.0
    avg_confidence = (
        db.query(func.avg(SimulationRun.confidence))
        .filter(SimulationRun.scenario_id.in_(sc_ids), SimulationRun.status == "completed")
        .scalar()
        if sc_ids
        else 0.0
    ) or 0.0

    recent_runs = sim_q.order_by(SimulationRun.created_at.desc()).limit(10).all()

    quality_trend = [
        {
            "run_id": r.id[:8],
            "domain_id": r.domain_id,
            "utility": round(float(r.outcome_summary.get("expected_utility", 0.0)), 4),
            "confidence": round(r.confidence, 4),
            "uncertainty": round(r.uncertainty, 4),
            "duration_ms": round(r.duration_ms, 2),
        }
        for r in reversed(recent_runs)
    ]

    modules = db.query(CognitiveModuleRecord).all()

    return {
        "kpis": {
            "total_simulations": total_sims,
            "active_simulations": active_sims,
            "completed_simulations": completed_sims,
            "total_scenarios": total_scenarios,
            "registered_agents": registered_agents,
            "available_domains": available_domains,
            "total_experiments": total_experiments,
            "avg_execution_ms": round(float(avg_duration), 2),
            "avg_confidence": round(float(avg_confidence), 4),
        },
        "quality_trend": quality_trend,
        "recent_runs": [
            {
                "id": r.id,
                "scenario_id": r.scenario_id,
                "domain_id": r.domain_id,
                "status": r.status,
                "confidence": r.confidence,
                "uncertainty": r.uncertainty,
                "duration_ms": r.duration_ms,
                "outcome_summary": r.outcome_summary,
                "created_at": r.created_at.isoformat(),
            }
            for r in recent_runs[:6]
        ],
        "cognitive_modules": [
            {
                "id": m.id,
                "name": m.name,
                "version": m.version,
                "status": m.status,
            }
            for m in modules
        ],
    }


@router.get("/agents")
def get_agent_metrics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    sim_ids = accessible_simulation_ids(db, current_user)
    if not sim_ids:
        return []
    rows = (
        db.query(
            AgentExecutionRecord.agent_id,
            func.count(AgentExecutionRecord.id).label("executions"),
            func.avg(AgentExecutionRecord.duration_ms).label("avg_ms"),
            func.avg(AgentExecutionRecord.confidence).label("avg_conf"),
        )
        .filter(AgentExecutionRecord.simulation_id.in_(sim_ids))
        .group_by(AgentExecutionRecord.agent_id)
        .all()
    )
    return [
        {
            "agent_id": r.agent_id,
            "executions": r.executions,
            "avg_duration_ms": round(float(r.avg_ms or 0.0), 3),
            "avg_confidence": round(float(r.avg_conf or 0.0), 4),
        }
        for r in rows
    ]


@router.get("/domains")
def get_domain_metrics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    sim_ids = accessible_simulation_ids(db, current_user)
    if not sim_ids:
        return []
    evals = db.query(EvaluationRecord).filter(EvaluationRecord.simulation_id.in_(sim_ids)).all()
    by_domain: dict[str, list] = {}
    for ev in evals:
        by_domain.setdefault(ev.domain_id, []).append(ev.metrics)
    summary = []
    for dom_id, metrics_list in by_domain.items():
        n = len(metrics_list)
        avg_u = sum(m.get("decision_utility", 0.0) for m in metrics_list) / n
        avg_c = sum(m.get("calibrated_confidence", 0.0) for m in metrics_list) / n
        summary.append({
            "domain_id": dom_id,
            "runs_evaluated": n,
            "avg_decision_utility": round(avg_u, 4),
            "avg_calibrated_confidence": round(avg_c, 4),
        })
    return summary
