from fastapi import APIRouter, Depends
from sqlalchemy import or_
from sqlalchemy.orm import Session

from backend.api.deps import accessible_simulation_ids, assert_memory_access, get_current_user
from backend.core.exceptions import NotFoundError
from backend.database.models import MemoryAssociationRecord, MemoryItemRecord, User
from backend.database.session import get_db
from backend.schemas import MemoryCreateRequest

router = APIRouter(prefix="/memory", tags=["Memory"])


def _serialize(m: MemoryItemRecord) -> dict:
    return {
        "id": m.id,
        "simulation_id": m.simulation_id,
        "domain_id": m.domain_id,
        "memory_type": m.memory_type,
        "title": m.title,
        "content": m.content,
        "tags": m.tags,
        "importance": m.importance,
        "retrieval_score": m.retrieval_score,
        "provenance": m.provenance,
        "expires_at": m.expires_at.isoformat() if m.expires_at else None,
        "created_at": m.created_at.isoformat(),
    }


@router.get("")
def list_memories(
    memory_type: str | None = None,
    domain_id: str | None = None,
    q: str | None = None,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    sim_ids = accessible_simulation_ids(db, current_user)
    query = db.query(MemoryItemRecord)
    # Show memories belonging to accessible simulations, domain/system knowledge, or owned by current user
    sim_filter = MemoryItemRecord.simulation_id.in_(sim_ids) if sim_ids else False
    query = query.filter(
        or_(
            sim_filter,
            MemoryItemRecord.simulation_id.is_(None),
        )
    )
    if memory_type:
        query = query.filter(MemoryItemRecord.memory_type == memory_type)
    if domain_id:
        query = query.filter(MemoryItemRecord.domain_id == domain_id)
    items = query.order_by(MemoryItemRecord.created_at.desc()).limit(limit).all()
    # Filter out another user's private manual memories
    items = [
        m
        for m in items
        if not (m.provenance.startswith("user:") and m.provenance != f"user:{current_user.id}")
    ]
    if q:
        ql = q.lower()
        items = [m for m in items if ql in m.title.lower() or any(ql in str(t).lower() for t in m.tags)]
    return [_serialize(m) for m in items]


@router.post("")
def create_memory(
    payload: MemoryCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    item = MemoryItemRecord(
        domain_id=payload.domain_id,
        memory_type=payload.memory_type,
        title=payload.title,
        content=payload.content,
        tags=payload.tags,
        importance=payload.importance,
        retrieval_score=payload.importance,
        provenance=f"user:{current_user.id}",
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return _serialize(item)


@router.get("/{memory_id}")
def get_memory(
    memory_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    m = db.get(MemoryItemRecord, memory_id)
    if not m:
        raise NotFoundError("MemoryItem", memory_id)
    assert_memory_access(db, m, current_user, write=False)
    assocs = (
        db.query(MemoryAssociationRecord)
        .filter(
            (MemoryAssociationRecord.source_memory_id == memory_id)
            | (MemoryAssociationRecord.target_memory_id == memory_id)
        )
        .all()
    )
    return {
        **_serialize(m),
        "associations": [
            {
                "id": a.id,
                "source_memory_id": a.source_memory_id,
                "target_memory_id": a.target_memory_id,
                "relation_type": a.relation_type,
                "weight": a.weight,
            }
            for a in assocs
        ],
    }


@router.delete("/{memory_id}")
def delete_memory(
    memory_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    m = db.get(MemoryItemRecord, memory_id)
    if not m:
        raise NotFoundError("MemoryItem", memory_id)
    assert_memory_access(db, m, current_user, write=True)
    db.delete(m)
    db.commit()
    return {"deleted": True, "id": memory_id}
