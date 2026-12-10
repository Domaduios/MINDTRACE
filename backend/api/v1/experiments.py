from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.api.deps import accessible_scenario_ids, assert_scenario_access, get_current_user
from backend.core.exceptions import NotFoundError
from backend.database.models import ExperimentConfigRecord, ExperimentRunRecord, Scenario, User
from backend.database.session import get_db
from backend.evaluation.experiments import ABLATION_PRESETS, execute_experiment
from backend.schemas import ExperimentCreateRequest

router = APIRouter(prefix="/experiments", tags=["Experiments"])


@router.get("/presets")
def list_ablation_presets():
    return ABLATION_PRESETS


@router.get("")
def list_experiments(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    sc_ids = accessible_scenario_ids(db, current_user)
    if not sc_ids:
        return []
    configs = (
        db.query(ExperimentConfigRecord)
        .filter(ExperimentConfigRecord.scenario_id.in_(sc_ids))
        .order_by(ExperimentConfigRecord.created_at.desc())
        .all()
    )
    cfg_ids = [c.id for c in configs]
    runs = (
        db.query(ExperimentRunRecord)
        .filter(ExperimentRunRecord.experiment_config_id.in_(cfg_ids))
        .order_by(ExperimentRunRecord.created_at.desc())
        .all()
        if cfg_ids
        else []
    )
    runs_by_cfg: dict[str, list] = {}
    for r in runs:
        runs_by_cfg.setdefault(r.experiment_config_id, []).append({
            "id": r.id,
            "status": r.status,
            "results_summary": r.results_summary,
            "reproducibility_metadata": r.reproducibility_metadata,
            "created_at": r.created_at.isoformat(),
        })
    return [
        {
            "id": c.id,
            "name": c.name,
            "description": c.description,
            "domain_id": c.domain_id,
            "scenario_id": c.scenario_id,
            "ablation_type": c.ablation_type,
            "repetitions": c.repetitions,
            "base_seed": c.base_seed,
            "variants": c.variants,
            "created_at": c.created_at.isoformat(),
            "runs": runs_by_cfg.get(c.id, []),
        }
        for c in configs
    ]


@router.post("")
def create_and_run_experiment(
    payload: ExperimentCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    sc = db.get(Scenario, payload.scenario_id)
    if not sc:
        raise NotFoundError("Scenario", payload.scenario_id)
    assert_scenario_access(sc, current_user, write=False)
    variants = ABLATION_PRESETS.get(payload.ablation_type, ABLATION_PRESETS["baseline_vs_core"])
    cfg = ExperimentConfigRecord(
        name=payload.name,
        description=payload.description,
        domain_id=payload.domain_id,
        scenario_id=payload.scenario_id,
        ablation_type=payload.ablation_type,
        repetitions=payload.repetitions,
        base_seed=payload.base_seed,
        variants=variants,
    )
    db.add(cfg)
    db.commit()
    db.refresh(cfg)

    exp_run = execute_experiment(db, cfg, sc)
    return {
        "config": {
            "id": cfg.id,
            "name": cfg.name,
            "ablation_type": cfg.ablation_type,
            "repetitions": cfg.repetitions,
            "base_seed": cfg.base_seed,
        },
        "run": {
            "id": exp_run.id,
            "status": exp_run.status,
            "results_summary": exp_run.results_summary,
            "reproducibility_metadata": exp_run.reproducibility_metadata,
            "created_at": exp_run.created_at.isoformat(),
        },
    }
