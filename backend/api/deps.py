from typing import List, Optional

from fastapi import Depends, Header, HTTPException, status
from sqlalchemy import or_
from sqlalchemy.orm import Session

from backend.core.config import get_settings
from backend.core.exceptions import AuthorizationError, NotFoundError
from backend.core.security import decode_access_token
from backend.database.models import MemoryItemRecord, Scenario, SimulationRun, User
from backend.database.session import get_db


def get_current_user_optional(
    authorization: Optional[str] = Header(default=None),
    db: Session = Depends(get_db),
) -> Optional[User]:
    if not authorization or not authorization.lower().startswith("bearer "):
        return None
    token = authorization.split(" ", 1)[1].strip()
    payload = decode_access_token(token)
    if not payload or "sub" not in payload:
        return None
    user = db.get(User, payload["sub"])
    if user and not user.is_active:
        return None
    return user


def get_current_user(
    user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
) -> User:
    if user:
        return user
    settings = get_settings()
    if settings.is_strict_auth:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required in strict/production mode.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    # Local demo workstation fallback when AUTH_MODE=demo and not in production
    demo = db.query(User).filter(User.email == "scholar@mindtrace.lab").first()
    if demo:
        return demo
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Authentication required.",
    )


def assert_scenario_access(sc: Scenario, user: User, write: bool = False) -> None:
    if sc.created_by and sc.created_by != user.id:
        if write or not sc.is_demo:
            raise AuthorizationError("Not authorized to access or modify another user's scenario.")


def assert_simulation_access(db: Session, sim: SimulationRun, user: User, write: bool = False) -> None:
    sc = db.get(Scenario, sim.scenario_id)
    if sc:
        assert_scenario_access(sc, user, write=write)


def accessible_scenario_ids(db: Session, user: User) -> List[str]:
    rows = (
        db.query(Scenario.id)
        .filter(
            or_(
                Scenario.created_by == user.id,
                Scenario.is_demo.is_(True),
                Scenario.created_by.is_(None),
            )
        )
        .all()
    )
    return [r[0] for r in rows]


def accessible_simulation_ids(db: Session, user: User) -> List[str]:
    sc_ids = accessible_scenario_ids(db, user)
    if not sc_ids:
        return []
    rows = (
        db.query(SimulationRun.id)
        .filter(SimulationRun.scenario_id.in_(sc_ids))
        .all()
    )
    return [r[0] for r in rows]


def assert_memory_access(db: Session, mem: MemoryItemRecord, user: User, write: bool = False) -> None:
    if mem.simulation_id:
        sim = db.get(SimulationRun, mem.simulation_id)
        if sim:
            assert_simulation_access(db, sim, user, write=write)
            return
    if mem.provenance.startswith("user:"):
        owner_id = mem.provenance.split("user:", 1)[1]
        if owner_id != user.id:
            raise AuthorizationError("Not authorized to access or modify another user's memory item.")
