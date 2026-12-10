from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from backend.api.deps import accessible_simulation_ids, get_current_user
from backend.core.exceptions import NotFoundError
from backend.database.models import AgentExecutionRecord, AgentMessageRecord, AgentRecord, User
from backend.database.session import get_db

router = APIRouter(prefix="/agents", tags=["Agents"])


@router.get("")
def list_agents(db: Session = Depends(get_db)):
    agents = db.query(AgentRecord).all()
    counts = dict(
        db.query(AgentExecutionRecord.agent_id, func.count(AgentExecutionRecord.id))
        .group_by(AgentExecutionRecord.agent_id)
        .all()
    )
    return [
        {
            "id": a.id,
            "name": a.name,
            "role": a.role,
            "agent_type": a.agent_type,
            "version": a.version,
            "status": a.status,
            "description": a.description,
            "executions_count": counts.get(a.id, 0),
        }
        for a in agents
    ]


@router.get("/messages")
def list_recent_messages(
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    sim_ids = accessible_simulation_ids(db, current_user)
    if not sim_ids:
        return []
    msgs = (
        db.query(AgentMessageRecord)
        .filter(AgentMessageRecord.simulation_id.in_(sim_ids))
        .order_by(AgentMessageRecord.created_at.desc())
        .limit(limit)
        .all()
    )
    return [
        {
            "id": m.id,
            "simulation_id": m.simulation_id,
            "sender": m.sender,
            "recipient": m.recipient,
            "message_type": m.message_type,
            "status": m.status,
            "payload": m.payload,
            "created_at": m.created_at.isoformat(),
        }
        for m in msgs
    ]


@router.get("/{agent_id}")
def get_agent_detail(agent_id: str, db: Session = Depends(get_db)):
    a = db.get(AgentRecord, agent_id)
    if not a:
        raise NotFoundError("Agent", agent_id)
    exs = (
        db.query(AgentExecutionRecord)
        .filter(AgentExecutionRecord.agent_id == agent_id)
        .order_by(AgentExecutionRecord.created_at.desc())
        .limit(20)
        .all()
    )
    return {
        "id": a.id,
        "name": a.name,
        "role": a.role,
        "agent_type": a.agent_type,
        "version": a.version,
        "status": a.status,
        "config": a.config,
        "description": a.description,
        "recent_executions": [
            {
                "id": e.id,
                "simulation_id": e.simulation_id,
                "stage": e.stage,
                "status": e.status,
                "duration_ms": e.duration_ms,
                "confidence": e.confidence,
                "output_summary": e.output_summary,
            }
            for e in exs
        ],
    }
