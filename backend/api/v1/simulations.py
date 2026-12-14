from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session

from backend.api.deps import (
    accessible_scenario_ids,
    assert_scenario_access,
    assert_simulation_access,
    get_current_user,
)
from backend.cognitive.learning import LearningModule
from backend.cognitive.llm_adapter import OptionalGeminiAdapter
from backend.cognitive.state import CognitiveState
from backend.core.config import get_settings
from backend.core.exceptions import AuthorizationError, NotFoundError
from backend.core.security import decode_access_token
from backend.database.models import (
    AgentExecutionRecord,
    AgentMessageRecord,
    CognitiveSnapshot,
    DecisionAlternativeRecord,
    DecisionRecord,
    FeedbackRecord,
    Scenario,
    SimulationEvent,
    SimulationRun,
    User,
)
from backend.database.session import SessionLocal, get_db
from backend.schemas import SimulationStartRequest, WhatIfRequest
from backend.simulation.engine import SimulationEngine

router = APIRouter(prefix="/simulations", tags=["Simulations"])
ws_router = APIRouter(prefix="/simulations", tags=["Simulations"])


def _serialize_run(r: SimulationRun) -> dict:
    return {
        "id": r.id,
        "scenario_id": r.scenario_id,
        "domain_id": r.domain_id,
        "parent_run_id": r.parent_run_id,
        "experiment_run_id": r.experiment_run_id,
        "status": r.status,
        "random_seed": r.random_seed,
        "config": r.config,
        "outcome_summary": r.outcome_summary,
        "confidence": r.confidence,
        "uncertainty": r.uncertainty,
        "duration_ms": r.duration_ms,
        "error_message": r.error_message,
        "created_at": r.created_at.isoformat(),
        "completed_at": r.completed_at.isoformat() if r.completed_at else None,
    }


@router.get("")
def list_simulations(
    domain_id: str | None = None,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    sc_ids = accessible_scenario_ids(db, current_user)
    if not sc_ids:
        return []
    q = db.query(SimulationRun).filter(SimulationRun.scenario_id.in_(sc_ids))
    if domain_id:
        q = q.filter(SimulationRun.domain_id == domain_id)
    runs = q.order_by(SimulationRun.created_at.desc()).limit(limit).all()
    return [_serialize_run(r) for r in runs]


@router.post("/run")
def start_simulation(
    payload: SimulationStartRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    sc = db.get(Scenario, payload.scenario_id)
    if not sc:
        raise NotFoundError("Scenario", payload.scenario_id)
    assert_scenario_access(sc, current_user, write=False)
    engine = SimulationEngine()
    run = engine.run_scenario(
        db=db,
        scenario=sc,
        random_seed=payload.random_seed,
        parameter_overrides=payload.parameter_overrides,
        parent_run_id=payload.parent_run_id,
    )
    return {**_serialize_run(run), "final_state": run.final_state}


@router.post("/what-if")
def run_what_if(
    payload: WhatIfRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    base_run = db.get(SimulationRun, payload.base_simulation_id)
    if not base_run:
        raise NotFoundError("SimulationRun", payload.base_simulation_id)
    base_sc = db.get(Scenario, base_run.scenario_id)
    if not base_sc:
        raise NotFoundError("Scenario", base_run.scenario_id)
    assert_scenario_access(base_sc, current_user, write=False)

    # Create modified scenario clone for reproducibility
    mod_sc = Scenario(
        workspace_id=base_sc.workspace_id,
        created_by=current_user.id,
        domain_id=base_sc.domain_id,
        template_id=base_sc.template_id,
        name=payload.modified_name or f"What-If: {base_sc.name}",
        description=f"What-if variation of run {base_run.id[:8]}",
        observations=payload.observation_overrides if payload.observation_overrides is not None else list(base_sc.observations),
        goals=list(base_sc.goals),
        constraints={**base_sc.constraints, **payload.constraint_overrides},
        parameters={**base_sc.parameters, **payload.parameter_overrides},
        enabled_modules=list(base_sc.enabled_modules),
        enabled_agents=list(base_sc.enabled_agents),
        memory_policy=dict(base_sc.memory_policy),
        is_demo=False,
    )
    db.add(mod_sc)
    db.commit()
    db.refresh(mod_sc)

    engine = SimulationEngine()
    new_run = engine.run_scenario(
        db=db,
        scenario=mod_sc,
        random_seed=payload.random_seed,
        parent_run_id=base_run.id,
    )
    return {
        "base_run": _serialize_run(base_run),
        "what_if_run": {**_serialize_run(new_run), "final_state": new_run.final_state},
        "diff": {
            "utility_delta": round(
                float(new_run.outcome_summary.get("expected_utility", 0.0))
                - float(base_run.outcome_summary.get("expected_utility", 0.0)),
                4,
            ),
            "confidence_delta": round(new_run.confidence - base_run.confidence, 4),
            "uncertainty_delta": round(new_run.uncertainty - base_run.uncertainty, 4),
            "decision_changed": (
                new_run.outcome_summary.get("selected_decision")
                != base_run.outcome_summary.get("selected_decision")
            ),
            "parameter_changes": payload.parameter_overrides,
            "constraint_changes": payload.constraint_overrides,
        },
    }


@router.get("/compare")
def compare_simulations(
    run_a: str,
    run_b: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    a = db.get(SimulationRun, run_a)
    b = db.get(SimulationRun, run_b)
    if not a:
        raise NotFoundError("SimulationRun", run_a)
    if not b:
        raise NotFoundError("SimulationRun", run_b)
    assert_simulation_access(db, a, current_user, write=False)
    assert_simulation_access(db, b, current_user, write=False)
    return {
        "run_a": _serialize_run(a),
        "run_b": _serialize_run(b),
        "diff": {
            "utility_delta": round(
                float(b.outcome_summary.get("expected_utility", 0.0))
                - float(a.outcome_summary.get("expected_utility", 0.0)),
                4,
            ),
            "confidence_delta": round(b.confidence - a.confidence, 4),
            "uncertainty_delta": round(b.uncertainty - a.uncertainty, 4),
            "decision_changed": (
                b.outcome_summary.get("selected_decision")
                != a.outcome_summary.get("selected_decision")
            ),
        },
    }


@router.get("/{simulation_id}")
def get_simulation(
    simulation_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    run = db.get(SimulationRun, simulation_id)
    if not run:
        raise NotFoundError("SimulationRun", simulation_id)
    assert_simulation_access(db, run, current_user, write=False)
    return {**_serialize_run(run), "final_state": run.final_state}


@router.post("/{simulation_id}/replay")
def replay_simulation(
    simulation_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    run = db.get(SimulationRun, simulation_id)
    if not run:
        raise NotFoundError("SimulationRun", simulation_id)
    sc = db.get(Scenario, run.scenario_id)
    if not sc:
        raise NotFoundError("Scenario", run.scenario_id)
    assert_scenario_access(sc, current_user, write=False)
    engine = SimulationEngine()
    replayed = engine.run_scenario(
        db=db,
        scenario=sc,
        random_seed=run.random_seed,
        parameter_overrides=run.config.get("parameters", {}),
        parent_run_id=run.id,
    )
    return {**_serialize_run(replayed), "final_state": replayed.final_state}


@router.post("/{simulation_id}/cancel")
def cancel_simulation(
    simulation_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    run = db.get(SimulationRun, simulation_id)
    if not run:
        raise NotFoundError("SimulationRun", simulation_id)
    assert_simulation_access(db, run, current_user, write=True)
    if run.status in ("pending", "running"):
        run.status = "cancelled"
        db.commit()
    return _serialize_run(run)


@router.get("/{simulation_id}/events")
def get_simulation_events(
    simulation_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    run = db.get(SimulationRun, simulation_id)
    if not run:
        raise NotFoundError("SimulationRun", simulation_id)
    assert_simulation_access(db, run, current_user, write=False)
    events = (
        db.query(SimulationEvent)
        .filter(SimulationEvent.simulation_id == simulation_id)
        .order_by(SimulationEvent.sequence.asc())
        .all()
    )
    return [
        {
            "id": e.id,
            "sequence": e.sequence,
            "stage": e.stage,
            "event_type": e.event_type,
            "actor": e.actor,
            "status": e.status,
            "duration_ms": e.duration_ms,
            "payload": e.payload,
            "created_at": e.created_at.isoformat(),
        }
        for e in events
    ]


@router.get("/{simulation_id}/snapshots")
def get_simulation_snapshots(
    simulation_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    run = db.get(SimulationRun, simulation_id)
    if not run:
        raise NotFoundError("SimulationRun", simulation_id)
    assert_simulation_access(db, run, current_user, write=False)
    snaps = (
        db.query(CognitiveSnapshot)
        .filter(CognitiveSnapshot.simulation_id == simulation_id)
        .order_by(CognitiveSnapshot.version.asc())
        .all()
    )
    return [
        {
            "id": s.id,
            "version": s.version,
            "stage": s.stage,
            "state_data": s.state_data,
            "created_at": s.created_at.isoformat(),
        }
        for s in snaps
    ]


@router.get("/{simulation_id}/messages")
def get_simulation_messages(
    simulation_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    run = db.get(SimulationRun, simulation_id)
    if not run:
        raise NotFoundError("SimulationRun", simulation_id)
    assert_simulation_access(db, run, current_user, write=False)
    msgs = (
        db.query(AgentMessageRecord)
        .filter(AgentMessageRecord.simulation_id == simulation_id)
        .order_by(AgentMessageRecord.created_at.asc())
        .all()
    )
    return [
        {
            "id": m.id,
            "sender": m.sender,
            "recipient": m.recipient,
            "message_type": m.message_type,
            "status": m.status,
            "payload": m.payload,
            "created_at": m.created_at.isoformat(),
        }
        for m in msgs
    ]


@router.get("/{simulation_id}/executions")
def get_simulation_executions(
    simulation_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    run = db.get(SimulationRun, simulation_id)
    if not run:
        raise NotFoundError("SimulationRun", simulation_id)
    assert_simulation_access(db, run, current_user, write=False)
    exs = (
        db.query(AgentExecutionRecord)
        .filter(AgentExecutionRecord.simulation_id == simulation_id)
        .order_by(AgentExecutionRecord.created_at.asc())
        .all()
    )
    return [
        {
            "id": ex.id,
            "agent_id": ex.agent_id,
            "stage": ex.stage,
            "status": ex.status,
            "duration_ms": ex.duration_ms,
            "confidence": ex.confidence,
            "input_summary": ex.input_summary,
            "output_summary": ex.output_summary,
            "error_message": ex.error_message,
        }
        for ex in exs
    ]


@router.post("/{simulation_id}/explain")
def explain_simulation(
    simulation_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    run = db.get(SimulationRun, simulation_id)
    if not run:
        raise NotFoundError("SimulationRun", simulation_id)
    assert_simulation_access(db, run, current_user, write=False)
    summary = {
        "simulation_id": run.id,
        "domain_id": run.domain_id,
        "selected_decision": run.outcome_summary.get("selected_decision", ""),
        "expected_utility": run.outcome_summary.get("expected_utility", 0.0),
        "confidence": run.confidence,
        "uncertainty": run.uncertainty,
        "conflicts_count": run.outcome_summary.get("conflicts_count", 0),
    }
    explanation = OptionalGeminiAdapter().explain(summary)
    return {
        "simulation_id": run.id,
        "deterministic_metrics": summary,
        **explanation,
    }


@router.post("/{simulation_id}/feedback")
def submit_feedback(
    simulation_id: str,
    outcome_score: float,
    notes: str = "",
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    run = db.get(SimulationRun, simulation_id)
    if not run:
        raise NotFoundError("SimulationRun", simulation_id)
    assert_simulation_access(db, run, current_user, write=True)
    score = max(0.0, min(1.0, outcome_score))
    cog_state = CognitiveState(**run.final_state) if run.final_state else CognitiveState(
        simulation_id=run.id, scenario_id=run.scenario_id, domain_id=run.domain_id
    )
    prev_perf = cog_state.learning.previous_performance if cog_state.learning else 0.65
    learn_res = LearningModule().run(cog_state, enabled=True, feedback_score=score, previous_performance=prev_perf)
    fb = FeedbackRecord(
        simulation_id=simulation_id,
        outcome_score=score,
        notes=notes,
        learning_delta=learn_res.model_dump(mode="json"),
    )
    db.add(fb)
    db.commit()
    db.refresh(fb)
    return {
        "id": fb.id,
        "simulation_id": simulation_id,
        "outcome_score": fb.outcome_score,
        "notes": fb.notes,
        "learning_delta": fb.learning_delta,
    }


@ws_router.websocket("/ws/{simulation_id}")
async def simulation_ws(websocket: WebSocket, simulation_id: str, db: Session = Depends(get_db)):
    # Authenticate WebSocket via query ?token=... or Authorization header
    token = websocket.query_params.get("token")
    if not token:
        auth_hdr = websocket.headers.get("authorization", "")
        if auth_hdr.lower().startswith("bearer "):
            token = auth_hdr.split(" ", 1)[1].strip()

    user = None
    if token:
        payload = decode_access_token(token)
        if payload and "sub" in payload:
            user = db.get(User, payload["sub"])

    if not user:
        if get_settings().is_strict_auth:
            await websocket.close(code=1008, reason="Authentication required")
            return
        user = db.query(User).filter(User.email == "scholar@mindtrace.lab").first()

    run = db.get(SimulationRun, simulation_id)
    if not run:
        await websocket.close(code=1008, reason="Simulation not found")
        return
    if user:
        try:
            assert_simulation_access(db, run, user, write=False)
        except AuthorizationError:
            await websocket.close(code=1008, reason="Forbidden")
            return

    await websocket.accept()
    try:
        events = (
            db.query(SimulationEvent)
            .filter(SimulationEvent.simulation_id == simulation_id)
            .order_by(SimulationEvent.sequence.asc())
            .all()
        )
        for ev in events:
            await websocket.send_json({
                "sequence": ev.sequence,
                "stage": ev.stage,
                "actor": ev.actor,
                "status": ev.status,
                "duration_ms": ev.duration_ms,
            })
        await websocket.send_json({"type": "complete", "simulation_id": simulation_id})
    except WebSocketDisconnect:
        pass
