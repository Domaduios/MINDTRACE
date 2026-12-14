import csv
import io
import json
from datetime import timezone
from fastapi import APIRouter, Depends
from fastapi.responses import Response
from sqlalchemy.orm import Session

from backend.core.exceptions import NotFoundError
from backend.database.models import (
    AgentMessageRecord,
    DecisionRecord,
    ReportExportRecord,
    SimulationEvent,
    SimulationRun,
)
from backend.database.session import get_db
from backend.schemas import ReportGenerateRequest

router = APIRouter(prefix="/reports", tags=["Reports"])


def _fmt_iso(dt) -> str:
    if not dt:
        return ""
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _fmt_float(val, decimals: int = 4) -> str:
    if val is None:
        return "0.0000" if decimals == 4 else "0.00"
    try:
        return f"{float(val):.{decimals}f}"
    except (TypeError, ValueError):
        return "0.0000" if decimals == 4 else "0.00"


def _clean_text(val) -> str:
    if val is None:
        return ""
    return str(val).replace("\r\n", " ").replace("\n", " ").strip()


@router.get("")
def list_reports(db: Session = Depends(get_db)):
    reports = (
        db.query(ReportExportRecord)
        .order_by(ReportExportRecord.created_at.desc())
        .limit(50)
        .all()
    )
    return [
        {
            "id": r.id,
            "report_type": r.report_type,
            "title": r.title,
            "format": r.format,
            "simulation_id": r.simulation_id,
            "created_at": _fmt_iso(r.created_at),
        }
        for r in reports
    ]


@router.post("/generate")
def generate_report(
    payload: ReportGenerateRequest,
    db: Session = Depends(get_db),
):
    data: dict = {"report_type": payload.report_type, "title": payload.title}

    if payload.simulation_id:
        run = db.get(SimulationRun, payload.simulation_id)
        if not run:
            raise NotFoundError("SimulationRun", payload.simulation_id)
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
            "created_at": _fmt_iso(run.created_at),
            "completed_at": _fmt_iso(run.completed_at or run.created_at),
        }
        data["events"] = [
            {
                "seq": e.sequence,
                "stage": e.stage,
                "actor": e.actor,
                "duration_ms": e.duration_ms,
                "created_at": _fmt_iso(e.created_at),
            }
            for e in events
        ]
        data["messages_count"] = len(msgs)
        data["decisions"] = [
            {
                "selected": d.selected_name,
                "utility": d.expected_utility,
                "confidence": d.confidence,
                "rationale": d.rationale,
                "created_at": _fmt_iso(d.created_at),
            }
            for d in decs
        ]
    else:
        runs = (
            db.query(SimulationRun)
            .order_by(SimulationRun.created_at.desc())
            .limit(50)
            .all()
        )
        data["simulations"] = [
            {
                "id": r.id,
                "domain_id": r.domain_id,
                "status": r.status,
                "random_seed": r.random_seed,
                "confidence": r.confidence,
                "uncertainty": r.uncertainty,
                "duration_ms": r.duration_ms,
                "selected_decision": r.outcome_summary.get("selected_decision", ""),
                "expected_utility": r.outcome_summary.get("expected_utility", 0.0),
                "completed_at": _fmt_iso(r.completed_at or r.created_at),
            }
            for r in runs
        ]

    if payload.format.lower() == "csv":
        buf = io.StringIO()
        # UTF-8 BOM ensures Microsoft Excel renders both Arabic and English characters properly
        buf.write("\ufeff")
        writer = csv.writer(buf, lineterminator="\n", quoting=csv.QUOTE_MINIMAL)
        if "events" in data:
            sim = data["simulation"]
            writer.writerow([
                "Record Type",
                "Simulation ID",
                "Domain",
                "Sequence",
                "Cognitive Stage",
                "Actor / Agent",
                "Selected Decision",
                "Expected Utility",
                "Confidence Score",
                "Epistemic Uncertainty",
                "Duration (ms)",
                "Rationale / Notes",
                "Timestamp (UTC)",
            ])
            writer.writerow([
                "simulation_summary",
                sim["id"],
                sim["domain_id"],
                0,
                "overview",
                "CoordinatorAgent",
                _clean_text(sim["outcome_summary"].get("selected_decision", "")),
                _fmt_float(sim["outcome_summary"].get("expected_utility", 0.0), 4),
                _fmt_float(sim["confidence"], 4),
                _fmt_float(sim["uncertainty"], 4),
                _fmt_float(sim["duration_ms"], 2),
                _clean_text(f"Title: {payload.title} | Seed: {sim['random_seed']} | Messages: {data['messages_count']}"),
                sim["completed_at"],
            ])
            for ev in data["events"]:
                writer.writerow([
                    "cognitive_stage",
                    sim["id"],
                    sim["domain_id"],
                    ev["seq"],
                    ev["stage"],
                    ev["actor"],
                    "",
                    "",
                    "",
                    "",
                    _fmt_float(ev["duration_ms"], 2),
                    "",
                    ev["created_at"],
                ])
            for dec in data.get("decisions", []):
                writer.writerow([
                    "decision_outcome",
                    sim["id"],
                    sim["domain_id"],
                    "",
                    "decision",
                    "DecisionAgent",
                    _clean_text(dec["selected"]),
                    _fmt_float(dec["utility"], 4),
                    _fmt_float(dec["confidence"], 4),
                    "",
                    "",
                    _clean_text(dec["rationale"]),
                    dec["created_at"],
                ])
        else:
            writer.writerow([
                "Simulation ID",
                "Domain",
                "Status",
                "Random Seed",
                "Selected Decision",
                "Expected Utility",
                "Confidence Score",
                "Epistemic Uncertainty",
                "Duration (ms)",
                "Completed At (UTC)",
            ])
            for s in data.get("simulations", []):
                writer.writerow([
                    s["id"],
                    s["domain_id"],
                    s["status"],
                    s["random_seed"],
                    _clean_text(s["selected_decision"]),
                    _fmt_float(s["expected_utility"], 4),
                    _fmt_float(s["confidence"], 4),
                    _fmt_float(s["uncertainty"], 4),
                    _fmt_float(s["duration_ms"], 2),
                    s["completed_at"],
                ])
        content_str = buf.getvalue()
    else:
        content_str = json.dumps(data, indent=2, ensure_ascii=False)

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
        "created_at": _fmt_iso(rec.created_at),
    }


@router.get("/{report_id}/download")
def download_report(
    report_id: str,
    db: Session = Depends(get_db),
):
    rec = db.get(ReportExportRecord, report_id)
    if not rec:
        raise NotFoundError("ReportExport", report_id)
    media_type = "text/csv; charset=utf-8" if rec.format == "csv" else "application/json; charset=utf-8"
    ext = "csv" if rec.format == "csv" else "json"
    filename = f"mindtrace_report_{rec.id[:8]}.{ext}"
    return Response(
        content=rec.content.encode("utf-8"),
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
