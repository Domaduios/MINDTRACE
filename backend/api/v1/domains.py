from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.core.exceptions import NotFoundError
from backend.database.models import DomainRecord, ScenarioTemplate
from backend.database.session import get_db

router = APIRouter(prefix="/domains", tags=["Domains"])


@router.get("")
def list_domains(db: Session = Depends(get_db)):
    domains = db.query(DomainRecord).all()
    templates = db.query(ScenarioTemplate).all()
    tpl_by_domain: dict[str, list] = {}
    for t in templates:
        tpl_by_domain.setdefault(t.domain_id, []).append({
            "id": t.id,
            "name": t.name,
            "description": t.description,
            "difficulty": t.difficulty,
            "payload": t.payload,
        })
    return [
        {
            "id": d.id,
            "name": d.name,
            "category": d.category,
            "description": d.description,
            "status": d.status,
            "supported_modules": d.supported_modules,
            "evaluation_metrics": d.evaluation_metrics,
            "safety_notice": d.safety_notice,
            "templates": tpl_by_domain.get(d.id, []),
        }
        for d in domains
    ]


@router.get("/templates")
def list_templates(domain_id: str | None = None, db: Session = Depends(get_db)):
    q = db.query(ScenarioTemplate)
    if domain_id:
        q = q.filter(ScenarioTemplate.domain_id == domain_id)
    return [
        {
            "id": t.id,
            "domain_id": t.domain_id,
            "name": t.name,
            "description": t.description,
            "difficulty": t.difficulty,
            "payload": t.payload,
        }
        for t in q.all()
    ]


@router.get("/{domain_id}")
def get_domain_detail(domain_id: str, db: Session = Depends(get_db)):
    d = db.get(DomainRecord, domain_id)
    if not d:
        raise NotFoundError("Domain", domain_id)
    templates = db.query(ScenarioTemplate).filter(ScenarioTemplate.domain_id == domain_id).all()
    return {
        "id": d.id,
        "name": d.name,
        "category": d.category,
        "description": d.description,
        "status": d.status,
        "supported_modules": d.supported_modules,
        "evaluation_metrics": d.evaluation_metrics,
        "safety_notice": d.safety_notice,
        "templates": [
            {
                "id": t.id,
                "name": t.name,
                "description": t.description,
                "difficulty": t.difficulty,
                "payload": t.payload,
            }
            for t in templates
        ],
    }
