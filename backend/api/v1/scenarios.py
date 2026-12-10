from fastapi import APIRouter, Depends
from sqlalchemy import or_
from sqlalchemy.orm import Session

from backend.api.deps import get_current_user
from backend.core.exceptions import AuthorizationError, NotFoundError, ValidationError
from backend.database.models import Scenario, User
from backend.database.session import get_db
from backend.domains.registry import get_domain
from backend.schemas import ScenarioCreate, ScenarioUpdate

router = APIRouter(prefix="/scenarios", tags=["Scenarios"])


def _serialize(s: Scenario) -> dict:
    return {
        "id": s.id,
        "domain_id": s.domain_id,
        "template_id": s.template_id,
        "name": s.name,
        "description": s.description,
        "status": s.status,
        "observations": s.observations,
        "goals": s.goals,
        "constraints": s.constraints,
        "parameters": s.parameters,
        "enabled_modules": s.enabled_modules,
        "enabled_agents": s.enabled_agents,
        "memory_policy": s.memory_policy,
        "is_demo": s.is_demo,
        "created_at": s.created_at.isoformat(),
        "updated_at": s.updated_at.isoformat(),
    }


def _assert_scenario_access(sc: Scenario, user: User, write: bool = False) -> None:
    if sc.created_by and sc.created_by != user.id:
        if write or not sc.is_demo:
            raise AuthorizationError("Not authorized to access or modify another user's scenario.")


@router.get("")
def list_scenarios(
    domain_id: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = db.query(Scenario).filter(
        or_(Scenario.created_by == current_user.id, Scenario.is_demo.is_(True), Scenario.created_by.is_(None))
    )
    if domain_id:
        q = q.filter(Scenario.domain_id == domain_id)
    return [_serialize(s) for s in q.order_by(Scenario.created_at.desc()).all()]


@router.post("")
def create_scenario(
    payload: ScenarioCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        domain = get_domain(payload.domain_id)
    except KeyError:
        raise NotFoundError("Domain", payload.domain_id)

    errors = domain.validate_scenario(payload.observations, payload.constraints)
    if errors:
        raise ValidationError("; ".join(errors))

    sc = Scenario(
        created_by=current_user.id,
        domain_id=payload.domain_id,
        template_id=payload.template_id,
        name=payload.name,
        description=payload.description,
        observations=payload.observations,
        goals=payload.goals,
        constraints=payload.constraints,
        parameters=payload.parameters,
        enabled_modules=payload.enabled_modules,
        enabled_agents=payload.enabled_agents,
        memory_policy=payload.memory_policy,
        is_demo=False,
    )
    db.add(sc)
    db.commit()
    db.refresh(sc)
    return _serialize(sc)


@router.post("/validate")
def validate_scenario_payload(payload: ScenarioCreate):
    try:
        domain = get_domain(payload.domain_id)
    except KeyError:
        return {"valid": False, "errors": [f"Unknown domain '{payload.domain_id}'"]}
    errors = domain.validate_scenario(payload.observations, payload.constraints)
    return {"valid": len(errors) == 0, "errors": errors}


@router.get("/{scenario_id}")
def get_scenario(
    scenario_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    sc = db.get(Scenario, scenario_id)
    if not sc:
        raise NotFoundError("Scenario", scenario_id)
    _assert_scenario_access(sc, current_user, write=False)
    return _serialize(sc)


@router.patch("/{scenario_id}")
def update_scenario(
    scenario_id: str,
    payload: ScenarioUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    sc = db.get(Scenario, scenario_id)
    if not sc:
        raise NotFoundError("Scenario", scenario_id)
    _assert_scenario_access(sc, current_user, write=True)
    for field in ["name", "description", "observations", "goals", "constraints", "parameters"]:
        val = getattr(payload, field)
        if val is not None:
            setattr(sc, field, val)
    db.commit()
    db.refresh(sc)
    return _serialize(sc)


@router.post("/{scenario_id}/duplicate")
def duplicate_scenario(
    scenario_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    sc = db.get(Scenario, scenario_id)
    if not sc:
        raise NotFoundError("Scenario", scenario_id)
    _assert_scenario_access(sc, current_user, write=False)
    copy = Scenario(
        workspace_id=sc.workspace_id,
        created_by=current_user.id,
        domain_id=sc.domain_id,
        template_id=sc.template_id,
        name=f"{sc.name} (Copy)",
        description=sc.description,
        observations=list(sc.observations),
        goals=list(sc.goals),
        constraints=dict(sc.constraints),
        parameters=dict(sc.parameters),
        enabled_modules=list(sc.enabled_modules),
        enabled_agents=list(sc.enabled_agents),
        memory_policy=dict(sc.memory_policy),
        is_demo=False,
    )
    db.add(copy)
    db.commit()
    db.refresh(copy)
    return _serialize(copy)


@router.delete("/{scenario_id}")
def delete_scenario(
    scenario_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    sc = db.get(Scenario, scenario_id)
    if not sc:
        raise NotFoundError("Scenario", scenario_id)
    _assert_scenario_access(sc, current_user, write=True)
    db.delete(sc)
    db.commit()
    return {"deleted": True, "id": scenario_id}
