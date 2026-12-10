from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session

from backend.cognitive.state import MemoryEntry
from backend.database.models import (
    AgentExecutionRecord,
    AgentMessageRecord,
    CognitiveSnapshot,
    DecisionAlternativeRecord,
    DecisionRecord,
    EvaluationRecord,
    FeedbackRecord,
    MemoryAssociationRecord,
    MemoryItemRecord,
    Scenario,
    SimulationEvent,
    SimulationRun,
)
from backend.orchestration.coordinator import CognitiveOrchestrator, OrchestrationResult


class SimulationEngine:
    """Executes cognitive simulations and persists full traceable artifacts to the database."""

    def __init__(self) -> None:
        self.orchestrator = CognitiveOrchestrator()

    def run_scenario(
        self,
        db: Session,
        scenario: Scenario,
        random_seed: int = 42,
        parameter_overrides: Optional[Dict[str, Any]] = None,
        parent_run_id: Optional[str] = None,
        experiment_run_id: Optional[str] = None,
    ) -> SimulationRun:
        sim_id = str(uuid.uuid4())
        merged_params = dict(scenario.parameters or {})
        if parameter_overrides:
            merged_params.update(parameter_overrides)

        # Propagate most recent domain feedback performance if not explicitly overridden
        if "previous_performance" not in merged_params:
            last_fb = (
                db.query(FeedbackRecord)
                .join(SimulationRun, FeedbackRecord.simulation_id == SimulationRun.id)
                .filter(SimulationRun.domain_id == scenario.domain_id)
                .order_by(FeedbackRecord.created_at.desc())
                .first()
            )
            if last_fb:
                merged_params["previous_performance"] = last_fb.outcome_score

        run = SimulationRun(
            id=sim_id,
            scenario_id=scenario.id,
            domain_id=scenario.domain_id,
            parent_run_id=parent_run_id,
            experiment_run_id=experiment_run_id,
            status="running",
            random_seed=random_seed,
            config={
                "parameters": merged_params,
                "constraints": scenario.constraints,
                "enabled_modules": scenario.enabled_modules,
                "enabled_agents": scenario.enabled_agents,
            },
        )
        db.add(run)
        db.flush()

        # Load recent domain episodic/semantic memories from DB
        db_memories = (
            db.query(MemoryItemRecord)
            .filter(MemoryItemRecord.domain_id == scenario.domain_id)
            .order_by(MemoryItemRecord.created_at.desc())
            .limit(20)
            .all()
        )
        memory_bank: List[MemoryEntry] = [
            MemoryEntry(
                id=m.id,
                memory_type=m.memory_type,
                title=m.title,
                content=m.content,
                tags=m.tags,
                importance=m.importance,
                recency_score=0.85,
                provenance=m.provenance,
            )
            for m in db_memories
        ]

        try:
            orch: OrchestrationResult = self.orchestrator.run(
                simulation_id=sim_id,
                scenario_id=scenario.id,
                domain_id=scenario.domain_id,
                raw_observations=scenario.observations,
                goals=scenario.goals,
                constraints=scenario.constraints,
                parameters=merged_params,
                memory_bank=memory_bank,
                random_seed=random_seed,
            )
        except Exception as exc:
            run.status = "failed"
            run.error_message = str(exc)
            run.completed_at = datetime.now(timezone.utc)
            db.commit()
            db.refresh(run)
            return run

        final_state = orch.final_state
        run.status = "completed"
        run.final_state = final_state.model_dump(mode="json")
        run.confidence = final_state.metacognition.calibrated_confidence if final_state.metacognition else 0.5
        run.uncertainty = final_state.metacognition.epistemic_uncertainty if final_state.metacognition else 0.5
        run.duration_ms = orch.total_duration_ms
        run.completed_at = datetime.now(timezone.utc)
        run.outcome_summary = {
            "selected_decision": final_state.decision.selected_name if final_state.decision else "",
            "expected_utility": final_state.decision.expected_utility if final_state.decision else 0.0,
            "conflicts_count": len(final_state.conflicts),
            "evaluation_metrics": orch.evaluation_metrics,
        }

        # Persist trace events
        for ev in orch.events:
            db.add(
                SimulationEvent(
                    simulation_id=sim_id,
                    sequence=ev.sequence,
                    stage=ev.stage,
                    event_type=ev.event_type,
                    actor=ev.actor,
                    status=ev.status,
                    duration_ms=ev.duration_ms,
                    payload=ev.payload,
                )
            )

        # Persist cognitive snapshots
        for snap in orch.snapshots:
            db.add(
                CognitiveSnapshot(
                    simulation_id=sim_id,
                    version=snap.version,
                    stage=snap.stage,
                    state_data=snap.state_data,
                )
            )

        # Persist agent executions & messages
        for ex in orch.agent_executions:
            db.add(
                AgentExecutionRecord(
                    simulation_id=sim_id,
                    agent_id=ex.agent_id,
                    stage=ex.stage,
                    status=ex.status,
                    duration_ms=ex.duration_ms,
                    confidence=ex.confidence,
                    input_summary=ex.input_summary,
                    output_summary=ex.output_summary,
                    error_message=ex.error_message,
                )
            )
        for msg in orch.messages:
            db.add(
                AgentMessageRecord(
                    id=msg.message_id,
                    simulation_id=sim_id,
                    sender=msg.sender,
                    recipient=msg.recipient,
                    message_type=msg.message_type.value,
                    correlation_id=msg.correlation_id,
                    status=msg.status,
                    payload=msg.payload,
                )
            )

        # Persist decision & alternatives
        if final_state.decision:
            dec = final_state.decision
            dec_rec = DecisionRecord(
                simulation_id=sim_id,
                selected_alternative_id=dec.selected_alternative_id or "",
                selected_name=dec.selected_name,
                expected_utility=dec.expected_utility,
                confidence=run.confidence,
                rationale=dec.rationale,
                criteria_weights=dec.criteria_weights,
                trade_offs=dec.trade_offs,
            )
            db.add(dec_rec)
            db.flush()
            for alt in dec.alternatives:
                db.add(
                    DecisionAlternativeRecord(
                        decision_id=dec_rec.id,
                        alternative_key=alt.alternative_id,
                        name=alt.name,
                        utility_score=alt.expected_utility,
                        risk_score=alt.risk_score,
                        regret_score=alt.regret_score,
                        criteria_scores=alt.criteria_scores,
                        constraints_satisfied=alt.constraints_satisfied,
                        is_selected=(alt.alternative_id == dec.selected_alternative_id),
                    )
                )

        # Persist episodic memory from completed run & link associations to DB memories
        ep_mem = MemoryItemRecord(
            simulation_id=sim_id,
            domain_id=scenario.domain_id,
            memory_type="episodic",
            title=f"Outcome: {scenario.name} -> {run.outcome_summary['selected_decision']}",
            content={
                "scenario_id": scenario.id,
                "selected_decision": run.outcome_summary["selected_decision"],
                "expected_utility": run.outcome_summary["expected_utility"],
                "confidence": run.confidence,
            },
            tags=[scenario.domain_id, "episodic", "simulation_outcome"],
            importance=round(min(0.95, 0.5 + run.confidence * 0.4), 4),
            retrieval_score=run.confidence,
            provenance=f"simulation:{sim_id[:8]}",
        )
        db.add(ep_mem)
        db.flush()
        # Consolidate high-confidence outcomes into Long-Term Memory
        if run.confidence >= 0.70:
            lt_mem = MemoryItemRecord(
                simulation_id=sim_id,
                domain_id=scenario.domain_id,
                memory_type="long_term",
                title=f"Consolidated Pattern ({scenario.domain_id}): {run.outcome_summary['selected_decision']}",
                content={
                    "decision": run.outcome_summary["selected_decision"],
                    "utility": run.outcome_summary["expected_utility"],
                    "confidence": run.confidence,
                },
                tags=[scenario.domain_id, "long_term", "consolidated"],
                importance=round(run.confidence, 4),
                retrieval_score=run.confidence,
                provenance=f"consolidation:{sim_id[:8]}",
            )
            db.add(lt_mem)
            db.flush()
            db.add(
                MemoryAssociationRecord(
                    source_memory_id=lt_mem.id,
                    target_memory_id=ep_mem.id,
                    relation_type="consolidated_from",
                    weight=round(run.confidence, 4),
                )
            )
        for prior_mem in db_memories[:3]:
            db.add(
                MemoryAssociationRecord(
                    source_memory_id=ep_mem.id,
                    target_memory_id=prior_mem.id,
                    relation_type="informed_by",
                    weight=round(prior_mem.retrieval_score or 0.5, 4),
                )
            )

        # Persist evaluation metrics
        db.add(
            EvaluationRecord(
                simulation_id=sim_id,
                domain_id=scenario.domain_id,
                metrics=orch.evaluation_metrics,
            )
        )

        db.commit()
        db.refresh(run)
        return run
