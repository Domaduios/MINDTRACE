from __future__ import annotations

import time
from typing import Any, Callable, Dict, List, Optional
from pydantic import BaseModel, Field

from backend.agents.base import AgentExecutionOutput, AgentMessage
from backend.agents.registry import get_agent_map
from backend.cognitive.emotion import EmotionMotivationModule
from backend.cognitive.state import CognitiveState, MemoryEntry, RawObservation
from backend.domains.registry import get_domain


class TraceEvent(BaseModel):
    sequence: int
    stage: str
    event_type: str
    actor: str
    status: str = "completed"
    duration_ms: float = 0.0
    payload: Dict[str, Any] = Field(default_factory=dict)


class SnapshotRecord(BaseModel):
    version: int
    stage: str
    state_data: Dict[str, Any]


class OrchestrationResult(BaseModel):
    final_state: CognitiveState
    events: List[TraceEvent] = Field(default_factory=list)
    snapshots: List[SnapshotRecord] = Field(default_factory=list)
    agent_executions: List[AgentExecutionOutput] = Field(default_factory=list)
    messages: List[AgentMessage] = Field(default_factory=list)
    evaluation_metrics: Dict[str, float] = Field(default_factory=dict)
    total_duration_ms: float = 0.0


class CognitiveOrchestrator:
    """
    Deterministic multi-agent coordinator executing the MINDTRACE cognitive lifecycle.
    Supports controlled ablation flags (attention, memory, critic, learning, affective)
    for reproducible scientific experiments.
    """

    def run(
        self,
        simulation_id: str,
        scenario_id: str,
        domain_id: str,
        raw_observations: List[Dict[str, Any]],
        goals: List[Dict[str, Any]],
        constraints: Dict[str, Any],
        parameters: Dict[str, Any],
        memory_bank: Optional[List[MemoryEntry]] = None,
        random_seed: int = 42,
        on_event: Optional[Callable[[TraceEvent], None]] = None,
    ) -> OrchestrationResult:
        t0 = time.perf_counter()
        domain = get_domain(domain_id)
        agents = get_agent_map()

        state = CognitiveState(
            simulation_id=simulation_id,
            scenario_id=scenario_id,
            domain_id=domain_id,
            random_seed=random_seed,
            raw_observations=[RawObservation(**o) for o in raw_observations],
            goals=goals,
            constraints=constraints,
            parameters=parameters,
        )

        events: List[TraceEvent] = []
        snapshots: List[SnapshotRecord] = []
        executions: List[AgentExecutionOutput] = []
        messages: List[AgentMessage] = []

        def record_stage(stage: str, actor: str, event_type: str, duration_ms: float, payload: Dict[str, Any]) -> None:
            ev = TraceEvent(
                sequence=len(events) + 1,
                stage=stage,
                event_type=event_type,
                actor=actor,
                duration_ms=round(duration_ms, 3),
                payload=payload,
            )
            events.append(ev)
            snapshots.append(
                SnapshotRecord(
                    version=state.version,
                    stage=stage,
                    state_data=state.model_dump(mode="json"),
                )
            )
            if on_event:
                on_event(ev)

        def run_agent(agent_id: str, stage: str, **kwargs: Any) -> AgentExecutionOutput:
            out = agents[agent_id].execute(state, stage, **kwargs)
            executions.append(out)
            messages.extend(out.messages)
            record_stage(stage, agent_id, "agent_execution", out.duration_ms, out.output_summary)
            return out

        record_stage("state_initialization", "coordinator_agent", "lifecycle", 0.1, {"scenario_id": scenario_id, "domain_id": domain_id, "seed": random_seed})

        # 1. Perception
        run_agent("perception_agent", "perception")

        # 2. Attention
        run_agent(
            "attention_agent",
            "attention",
            attention_enabled=parameters.get("attention_enabled", True),
            attention_capacity=parameters.get("attention_capacity", 5),
        )

        # 3. Memory
        combined_bank = list(domain.get_semantic_memories()) + list(memory_bank or [])
        run_agent(
            "memory_agent",
            "memory",
            memory_enabled=parameters.get("memory_enabled", True),
            memory_bank=combined_bank,
            working_capacity=parameters.get("working_capacity", 7),
        )

        # 4. Reasoning
        run_agent("reasoning_agent", "reasoning", domain_rules=domain.get_rules())

        # 5. Emotion & Motivation Modulation
        t_em = time.perf_counter()
        affect_enabled = bool(parameters.get("affective_enabled", True))
        affect = EmotionMotivationModule().run(state, enabled=affect_enabled)
        record_stage(
            "affective_modulation",
            "emotion_motivation_module",
            "module_execution",
            (time.perf_counter() - t_em) * 1000.0,
            affect.model_dump(mode="json"),
        )

        # 6. Planning
        run_agent("planning_agent", "planning", domain_plans=domain.get_plans())

        # 7. Outcome Simulation
        run_agent("simulation_agent", "outcome_simulation")

        # 8. Decision Evaluation
        run_agent("decision_agent", "decision_evaluation", criteria_weights=domain.get_criteria_weights())

        # 9. Critic Review & Conflict Resolution
        if parameters.get("critic_enabled", True):
            run_agent("critic_agent", "critic_review")
            # If unresolved constraint violation conflict, trigger replanning once and re-verify
            if any(not c.get("resolved", True) for c in state.conflicts):
                run_agent("planning_agent", "replanning", domain_plans=domain.get_plans(), replan=True)
                run_agent("decision_agent", "decision_reevaluation", criteria_weights=domain.get_criteria_weights())
                run_agent("critic_agent", "critic_recheck")

        # 10. Learning
        run_agent(
            "learning_agent",
            "learning",
            learning_enabled=parameters.get("learning_enabled", True),
            previous_performance=parameters.get("previous_performance", 0.65),
        )

        # 11. Metacognition & Finalization
        run_agent("coordinator_agent", "metacognition_finalization")

        # 12. Domain Evaluation
        metrics = domain.evaluate(state)
        total_ms = round((time.perf_counter() - t0) * 1000.0, 3)

        return OrchestrationResult(
            final_state=state,
            events=events,
            snapshots=snapshots,
            agent_executions=executions,
            messages=messages,
            evaluation_metrics=metrics,
            total_duration_ms=total_ms,
        )
