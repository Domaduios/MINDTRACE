from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.api.deps import accessible_simulation_ids, assert_simulation_access, get_current_user
from backend.core.exceptions import NotFoundError
from backend.database.models import DecisionAlternativeRecord, DecisionRecord, SimulationRun, User
from backend.database.session import get_db

router = APIRouter(prefix="/decisions", tags=["Decisions"])


@router.get("")
def list_decisions(
    simulation_id: str | None = None,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if simulation_id:
        run = db.get(SimulationRun, simulation_id)
        if not run:
            return []
        assert_simulation_access(db, run, current_user, write=False)
        q = db.query(DecisionRecord).filter(DecisionRecord.simulation_id == simulation_id)
    else:
        sim_ids = accessible_simulation_ids(db, current_user)
        if not sim_ids:
            return []
        q = db.query(DecisionRecord).filter(DecisionRecord.simulation_id.in_(sim_ids))
    decisions = q.order_by(DecisionRecord.created_at.desc()).limit(limit).all()
    results = []
    for d in decisions:
        alts = (
            db.query(DecisionAlternativeRecord)
            .filter(DecisionAlternativeRecord.decision_id == d.id)
            .all()
        )
        results.append({
            "id": d.id,
            "simulation_id": d.simulation_id,
            "selected_alternative_id": d.selected_alternative_id,
            "selected_name": d.selected_name,
            "expected_utility": d.expected_utility,
            "confidence": d.confidence,
            "rationale": d.rationale,
            "criteria_weights": d.criteria_weights,
            "trade_offs": d.trade_offs,
            "created_at": d.created_at.isoformat(),
            "alternatives": [
                {
                    "id": a.id,
                    "alternative_key": a.alternative_key,
                    "name": a.name,
                    "utility_score": a.utility_score,
                    "risk_score": a.risk_score,
                    "regret_score": a.regret_score,
                    "criteria_scores": a.criteria_scores,
                    "constraints_satisfied": a.constraints_satisfied,
                    "is_selected": a.is_selected,
                }
                for a in alts
            ],
        })
    return results


@router.get("/{decision_id}")
def get_decision(
    decision_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    d = db.get(DecisionRecord, decision_id)
    if not d:
        raise NotFoundError("Decision", decision_id)
    run = db.get(SimulationRun, d.simulation_id)
    if run:
        assert_simulation_access(db, run, current_user, write=False)
    alts = (
        db.query(DecisionAlternativeRecord)
        .filter(DecisionAlternativeRecord.decision_id == d.id)
        .all()
    )
    return {
        "id": d.id,
        "simulation_id": d.simulation_id,
        "selected_alternative_id": d.selected_alternative_id,
        "selected_name": d.selected_name,
        "expected_utility": d.expected_utility,
        "confidence": d.confidence,
        "rationale": d.rationale,
        "criteria_weights": d.criteria_weights,
        "trade_offs": d.trade_offs,
        "alternatives": [
            {
                "id": a.id,
                "alternative_key": a.alternative_key,
                "name": a.name,
                "utility_score": a.utility_score,
                "risk_score": a.risk_score,
                "regret_score": a.regret_score,
                "criteria_scores": a.criteria_scores,
                "constraints_satisfied": a.constraints_satisfied,
                "is_selected": a.is_selected,
            }
            for a in alts
        ],
    }
