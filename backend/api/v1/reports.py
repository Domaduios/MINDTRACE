import csv
import io
import json
from fastapi import APIRouter, Depends
from fastapi.responses import Response
from sqlalchemy import or_
from sqlalchemy.orm import Session

from backend.api.deps import (
    accessible_scenario_ids,
    accessible_simulation_ids,
    assert_simulation_access,
    get_current_user,
)
from backend.core.exceptions import NotFoundError
from backend.database.models import (
    AgentMessageRecord,
    DecisionRecord,
    ReportExportRecord,
    SimulationEvent,
    SimulationRun,
    User,
)
from backend.database.session import get_db
from backend.schemas import ReportGenerateRequest

router = APIRouter(prefix="/reports", tags=["Reports"])


@router.get("")
def list_reports(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    sim_ids = accessible_simulation_ids(db, current_user)
    q = db.query(ReportExportRecord)
    if sim_ids:
        q = q.filter(or_(ReportExportRecord.simulation_id.in_(sim_ids), ReportExportRecord.simulation_id.is_(None)))
    else:
        q = q.filter(ReportExportRecord.simulation_id.is_(None))
    reports = q.order_by(ReportExportRecord.created_at.desc()).limit(50).all()
    return [
        {
            "id": r.id,
            "report_type": r.report_type,
            "title": r.title,
            "format": r.format,
            "simulation_id": r.simulation_id,
            "created_at": r.created_at.isoformat(),
        }
        for r in reports
    ]


@router.post("/generate")
def generate_report(
    payload: ReportGenerateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    data: dict = {"report_type": payload.report_type, "title": payload.title}

    if payload.simulation_id:
        run = db.get(SimulationRun, payload.simulation_id)
        if not run:
            raise NotFoundError("SimulationRun", payload.simulation_id)
        assert_simulation_access(db, run, current_user, write=False)
        events = (
            db.query(SimulationEvent)
            .filter(SimulationEvent.simulation_id == run.id)
            .order_by(SimulationEvent.sequence.asc())
            .all()
        )
        msgs = db.query(AgentMessageRecord).filter(AgentMessageRecord.simulation_id == run.id).all()
        decs = db.query(DecisionRecord).filter(DecisionRecord.simulation_id == run.id).all()
        data["simulation"] = {
            "id": run.id,
            "domain_id": run.domain_id,
            "status": run.status,
            "random_seed": run.random_seed,
            "confidence": run.confidence,
            "uncertainty": run.uncertainty,
            "duration_ms": run.duration_ms,
            "outcome_summary": run.outcome_summary,
        }
        data["events"] = [
            {"seq": e.sequence, "stage": e.stage, "actor": e.actor, "duration_ms": e.duration_ms}
            for e in events
        ]
        data["messages_count"] = len(msgs)
        data["decisions"] = [
            {"selected": d.selected_name, "utility": d.expected_utility, "rationale": d.rationale}
            for d in decs
        ]
    else:
        sc_ids = accessible_scenario_ids(db, current_user)
        runs = (
            db.query(SimulationRun)
            .filter(SimulationRun.scenario_id.in_(sc_ids))
            .order_by(SimulationRun.created_at.desc())
            .limit(25)
            .all()
            if sc_ids
            else []
        )
        data["simulations"] = [
            {
                "id": r.id,
                "domain_id": r.domain_id,
                "status": r.status,
                "confidence": r.confidence,
                "uncertainty": r.uncertainty,
                "duration_ms": r.duration_ms,
                "selected_decision": r.outcome_summary.get("selected_decision", ""),
                "expected_utility": r.outcome_summary.get("expected_utility", 0.0),
            }
            for r in runs
        ]

    if payload.format.lower() == "csv":
        buf = io.StringIO()
        writer = csv.writer(buf)
        if "events" in data:
            writer.writerow(["sequence", "stage", "actor", "duration_ms"])
            for ev in data["events"]:
                writer.writerow([ev["seq"], ev["stage"], ev["actor"], ev["duration_ms"]])
        else:
            writer.writerow(["simulation_id", "domain_id", "status", "confidence", "uncertainty", "duration_ms", "selected_decision", "expected_utility"])
            for s in data.get("simulations", []):
                writer.writerow([s["id"], s["domain_id"], s["status"], s["confidence"], s["uncertainty"], s["duration_ms"], s["selected_decision"], s["expected_utility"]])
        content_str = buf.getvalue()
    else:
        content_str = json.dumps(data, indent=2)

    rec = ReportExportRecord(
        report_type=payload.report_type,
        title=payload.title,
        format=payload.format.lower(),
        simulation_id=payload.simulation_id,
        content=content_str,
    )
    db.add(rec)
    db.commit()
    db.refresh(rec)
    return {
        "id": rec.id,
        "report_type": rec.report_type,
        "title": rec.title,
        "format": rec.format,
        "content": rec.content,
        "created_at": rec.created_at.isoformat(),
    }


@router.get("/{report_id}/download")
def download_report(
    report_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    rec = db.get(ReportExportRecord, report_id)
    if not rec:
        raise NotFoundError("ReportExport", report_id)
    if rec.simulation_id:
        run = db.get(SimulationRun, rec.simulation_id)
        if run:
            assert_simulation_access(db, run, current_user, write=False)
    media_type = "text/csv" if rec.format == "csv" else "application/json"
    ext = "csv" if rec.format == "csv" else "json"
    filename = f"mindtrace_report_{rec.id[:8]}.{ext}"
    return Response(
        content=rec.content,
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
