from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.database.models import CognitiveModuleRecord, ModelRegistryRecord
from backend.database.session import get_db

router = APIRouter(prefix="/models", tags=["Model Registry"])


@router.get("")
def list_models(db: Session = Depends(get_db)):
    models = db.query(ModelRegistryRecord).all()
    return [
        {
            "id": m.id,
            "name": m.name,
            "model_type": m.model_type,
            "version": m.version,
            "status": m.status,
            "domain_compatibility": m.domain_compatibility,
            "config": m.config,
            "evaluation_results": m.evaluation_results,
            "created_at": m.created_at.isoformat(),
        }
        for m in models
    ]


@router.get("/cognitive-modules")
def list_cognitive_modules(db: Session = Depends(get_db)):
    mods = db.query(CognitiveModuleRecord).all()
    return [
        {
            "id": m.id,
            "name": m.name,
            "version": m.version,
            "description": m.description,
            "mathematical_model": m.mathematical_model,
            "status": m.status,
            "config": m.config,
        }
        for m in mods
    ]
