from __future__ import annotations

from typing import Any, Dict, List

from backend.agents.base import AgentExecutionOutput, BaseAgent, MessageType
from backend.cognitive.attention import AttentionModule
from backend.cognitive.decision import DecisionMakingModule
from backend.cognitive.emotion import EmotionMotivationModule
from backend.cognitive.learning import LearningModule
from backend.cognitive.memory import MemoryModule
from backend.cognitive.metacognition import MetacognitionModule
from backend.cognitive.perception import PerceptionModule
from backend.cognitive.planning import PlanningModule
from backend.cognitive.reasoning import ReasoningModule
from backend.cognitive.state import CognitiveState


class PerceptionAgent(BaseAgent):
    agent_id = "perception_agent"
    name = "Perception Agent"
    role = "Feature Extraction & Entity Recognition"
    agent_type = "sensory"
    description = "Normalizes raw scenario observations, identifies entities, and flags missing or ambiguous signals."

    def _run(self, state: CognitiveState, stage: str, **kwargs: Any) -> AgentExecutionOutput:
        res = PerceptionModule().run(state)
        msg = self.make_message(
            state.simulation_id,
            "attention_agent",
            MessageType.OBSERVATION,
            {"observation_count": len(res.observations), "ambiguity_score": res.ambiguity_score},
        )
        return AgentExecutionOutput(
            agent_id=self.agent_id,
            stage=stage,
            confidence=round(1.0 - res.ambiguity_score, 4),
            input_summary={"raw_observations": len(state.raw_observations)},
            output_summary={"structured_observations": len(res.observations), "entities": res.entities[:10]},
            messages=[msg],
            provenance_refs=[o.id for o in res.observations],
        )


class AttentionAgent(BaseAgent):
    agent_id = "attention_agent"
    name = "Attention Agent"
    role = "Salience Scoring & Resource Allocation"
    agent_type = "filter"
    description = "Allocates bounded attention bandwidth to highest-salience observations and suppresses distractors."

    def _run(self, state: CognitiveState, stage: str, **kwargs: Any) -> AgentExecutionOutput:
        enabled = bool(kwargs.get("attention_enabled", True))
        cap = int(kwargs.get("attention_capacity", 5))
        res = AttentionModule().run(state, enabled=enabled, capacity_limit=cap)
        msg = self.make_message(
            state.simulation_id,
            "memory_agent",
            MessageType.RESPONSE,
            {"selected": len(res.selected_observations), "suppressed": len(res.suppressed_ids)},
        )
        return AgentExecutionOutput(
            agent_id=self.agent_id,
            stage=stage,
            confidence=round(max(0.1, 1.0 - res.entropy * 0.2), 4),
            input_summary={"enabled": enabled, "capacity_limit": cap},
            output_summary={"selected_count": len(res.selected_observations), "suppressed_ids": res.suppressed_ids},
            messages=[msg],
            provenance_refs=[o.id for o in res.selected_observations],
        )


class MemoryAgent(BaseAgent):
    agent_id = "memory_agent"
    name = "Memory Agent"
    role = "Multi-Store Retrieval & Working Memory"
    agent_type = "memory"
    description = "Manages working memory capacity and retrieves relevant episodic and semantic memories with provenance."

    def _run(self, state: CognitiveState, stage: str, **kwargs: Any) -> AgentExecutionOutput:
        enabled = bool(kwargs.get("memory_enabled", True))
        bank = kwargs.get("memory_bank", [])
        cap = int(kwargs.get("working_capacity", 7))
        res = MemoryModule().run(state, memory_bank=bank, enabled=enabled, working_capacity=cap)
        msg = self.make_message(
            state.simulation_id,
            "reasoning_agent",
            MessageType.EVIDENCE,
            {
                "working_memory_count": len(res.working_memory),
                "episodic_count": len(res.retrieved_episodic),
                "semantic_count": len(res.retrieved_semantic),
            },
        )
        return AgentExecutionOutput(
            agent_id=self.agent_id,
            stage=stage,
            confidence=res.average_retrieval_score or 0.5,
            input_summary={"memory_enabled": enabled, "bank_size": len(bank)},
            output_summary={
                "working_memory": len(res.working_memory),
                "retrieved_episodic": len(res.retrieved_episodic),
                "retrieved_semantic": len(res.retrieved_semantic),
            },
            messages=[msg],
            provenance_refs=[m.id for m in res.retrieved_episodic + res.retrieved_semantic],
        )


class ReasoningAgent(BaseAgent):
    agent_id = "reasoning_agent"
    name = "Reasoning Agent"
    role = "Bayesian & Rule-Based Inference"
    agent_type = "reasoning"
    description = "Evaluates hypotheses using Bayesian odds updates and domain rules, and detects contradictions."

    def _run(self, state: CognitiveState, stage: str, **kwargs: Any) -> AgentExecutionOutput:
        domain_rules = kwargs.get("domain_rules", [])
        res = ReasoningModule().run(state, domain_rules=domain_rules)
        msg = self.make_message(
            state.simulation_id,
            "planning_agent",
            MessageType.EVIDENCE,
            {"beliefs": res.beliefs, "contradictions": len(res.contradictions)},
        )
        return AgentExecutionOutput(
            agent_id=self.agent_id,
            stage=stage,
            confidence=res.reasoning_confidence,
            input_summary={"rules_count": len(domain_rules)},
            output_summary={"beliefs": res.beliefs, "hypotheses": len(res.hypotheses), "contradictions": len(res.contradictions)},
            messages=[msg],
            provenance_refs=[e.id for e in res.evidence],
        )


class PlanningAgent(BaseAgent):
    agent_id = "planning_agent"
    name = "Planning Agent"
    role = "Goal Decomposition & Plan Generation"
    agent_type = "planning"
    description = "Constructs candidate plans, models step dependencies, estimates costs, and supports replanning."

    def _run(self, state: CognitiveState, stage: str, **kwargs: Any) -> AgentExecutionOutput:
        domain_plans = kwargs.get("domain_plans")
        replan = bool(kwargs.get("replan", False))
        # Also run affective modulation prior to planning if not yet set
        if "affective_enabled" in kwargs:
            EmotionMotivationModule().run(state, enabled=bool(kwargs.get("affective_enabled", True)))
        res = PlanningModule().run(state, domain_plans=domain_plans, replan=replan)
        msg = self.make_message(
            state.simulation_id,
            "simulation_agent",
            MessageType.PROPOSAL,
            {"candidate_plans": len(res.candidate_plans), "selected_plan_id": res.selected_plan_id},
        )
        return AgentExecutionOutput(
            agent_id=self.agent_id,
            stage=stage,
            confidence=res.candidate_plans[0].feasibility_score if res.candidate_plans else 0.5,
            input_summary={"replan": replan},
            output_summary={"candidate_plans": [p.plan_id for p in res.candidate_plans]},
            messages=[msg],
            provenance_refs=[p.plan_id for p in res.candidate_plans],
        )


class SimulationAgent(BaseAgent):
    agent_id = "simulation_agent"
    name = "Simulation Agent"
    role = "Outcome Projection & Rollout"
    agent_type = "simulation"
    description = "Projects expected outcomes, residual risks, and resource consumption for candidate plans."

    def _run(self, state: CognitiveState, stage: str, **kwargs: Any) -> AgentExecutionOutput:
        plans = state.planning.candidate_plans if state.planning else []
        projections: List[Dict[str, Any]] = []
        budget = float(state.constraints.get("budget", 1.0)) or 1.0
        for p in plans:
            risk_reduction = round(min(0.95, p.feasibility_score * 0.85), 4)
            projections.append({
                "plan_id": p.plan_id,
                "projected_risk_reduction": risk_reduction,
                "budget_utilization": round(p.total_resource_cost / max(budget, 0.1), 4),
            })
        state.execution_metadata["outcome_projections"] = projections
        state.bump_version("outcome_simulation")
        msg = self.make_message(
            state.simulation_id,
            "decision_agent",
            MessageType.RESPONSE,
            {"projections_count": len(projections)},
        )
        return AgentExecutionOutput(
            agent_id=self.agent_id,
            stage=stage,
            confidence=0.82,
            input_summary={"plans_count": len(plans)},
            output_summary={"projections": projections},
            messages=[msg],
        )


class DecisionAgent(BaseAgent):
    agent_id = "decision_agent"
    name = "Decision Agent"
    role = "MCDA Utility & Regret Optimization"
    agent_type = "decision"
    description = "Scores alternatives across weighted criteria, enforces constraints, and computes minimax regret."

    def _run(self, state: CognitiveState, stage: str, **kwargs: Any) -> AgentExecutionOutput:
        custom_alts = kwargs.get("custom_alternatives")
        weights = kwargs.get("criteria_weights")
        res = DecisionMakingModule().run(state, custom_alternatives=custom_alts, criteria_weights=weights)
        msg = self.make_message(
            state.simulation_id,
            "critic_agent",
            MessageType.PROPOSAL,
            {
                "selected_alternative_id": res.selected_alternative_id,
                "expected_utility": res.expected_utility,
            },
        )
        return AgentExecutionOutput(
            agent_id=self.agent_id,
            stage=stage,
            confidence=res.expected_utility,
            input_summary={"alternatives_count": len(res.alternatives)},
            output_summary={
                "selected_name": res.selected_name,
                "expected_utility": res.expected_utility,
            },
            messages=[msg],
            provenance_refs=[a.alternative_id for a in res.alternatives],
        )


class CriticAgent(BaseAgent):
    agent_id = "critic_agent"
    name = "Critic Agent"
    role = "Adversarial Review & Conflict Detection"
    agent_type = "critic"
    description = "Challenges unsupported assumptions, detects contradictions, checks constraint violations, and records conflicts."

    def _run(self, state: CognitiveState, stage: str, **kwargs: Any) -> AgentExecutionOutput:
        findings: List[Dict[str, Any]] = []
        conflicts: List[Dict[str, Any]] = []
        messages = []

        if state.perception and state.perception.ambiguity_score > 0.30:
            findings.append({
                "type": "high_ambiguity",
                "message": f"Input ambiguity is {state.perception.ambiguity_score:.2f} (> 0.30); confidence should be discounted.",
                "severity": "medium",
            })

        if state.reasoning and state.reasoning.contradictions:
            for c in state.reasoning.contradictions:
                findings.append({
                    "type": "reasoning_contradiction",
                    "message": c["description"],
                    "severity": c.get("severity", "medium"),
                })

        # Check if selected decision has higher risk than alternative with close utility
        if state.decision and len(state.decision.alternatives) >= 2:
            sel_id = state.decision.selected_alternative_id
            sel = next((a for a in state.decision.alternatives if a.alternative_id == sel_id), None)
            if sel:
                if not sel.constraints_satisfied:
                    conflicts.append({
                        "conflict_id": "conf_constraint_violation",
                        "agents": ["decision_agent", "critic_agent"],
                        "position_a": f"DecisionAgent proposed '{sel.name}' (utility={sel.expected_utility:.3f})",
                        "position_b": f"CriticAgent flagged constraint violation: {sel.constraint_violations}",
                        "resolution_policy": "preserve_and_trigger_replan",
                        "resolved": False,
                    })
                for alt in state.decision.alternatives:
                    if alt.alternative_id != sel.alternative_id:
                        if alt.risk_score < sel.risk_score - 0.15 and (sel.expected_utility - alt.expected_utility) < 0.08:
                            conflicts.append({
                                "conflict_id": f"conf_risk_tradeoff_{alt.alternative_id}",
                                "agents": ["decision_agent", "critic_agent"],
                                "position_a": f"DecisionAgent favors '{sel.name}' for higher utility ({sel.expected_utility:.3f} vs {alt.expected_utility:.3f}).",
                                "position_b": f"CriticAgent notes '{alt.name}' has substantially lower risk ({alt.risk_score:.3f} vs {sel.risk_score:.3f}).",
                                "resolution_policy": "explicit_tradeoff_recorded",
                                "resolved": True,
                            })

        state.critic_findings = findings
        state.conflicts = conflicts
        state.bump_version("critic_review")

        msg_type = MessageType.CONFLICT if conflicts else (MessageType.CRITIQUE if findings else MessageType.APPROVAL)
        messages.append(
            self.make_message(
                state.simulation_id,
                "coordinator_agent",
                msg_type,
                {"findings_count": len(findings), "conflicts_count": len(conflicts)},
            )
        )
        return AgentExecutionOutput(
            agent_id=self.agent_id,
            stage=stage,
            confidence=0.90 if not conflicts else 0.72,
            input_summary={"decision_selected": state.decision.selected_name if state.decision else None},
            output_summary={"findings": findings, "conflicts": conflicts},
            messages=messages,
        )


class LearningAgent(BaseAgent):
    agent_id = "learning_agent"
    name = "Learning Agent"
    role = "Feedback Processing & Adaptation"
    agent_type = "learning"
    description = "Records experience outcomes and performs versioned incremental parameter updates."

    def _run(self, state: CognitiveState, stage: str, **kwargs: Any) -> AgentExecutionOutput:
        enabled = bool(kwargs.get("learning_enabled", True))
        feedback_score = kwargs.get("feedback_score")
        prev_perf = float(kwargs.get("previous_performance", 0.65))
        res = LearningModule().run(state, enabled=enabled, feedback_score=feedback_score, previous_performance=prev_perf)
        msg = self.make_message(
            state.simulation_id,
            "coordinator_agent",
            MessageType.RESPONSE,
            {"performance_delta": res.performance_delta, "update_version": res.update_version},
        )
        return AgentExecutionOutput(
            agent_id=self.agent_id,
            stage=stage,
            confidence=0.85,
            input_summary={"learning_enabled": enabled},
            output_summary={"current_performance": res.current_performance, "delta": res.performance_delta},
            messages=[msg],
        )


class CoordinatorAgent(BaseAgent):
    agent_id = "coordinator_agent"
    name = "Coordinator Agent"
    role = "Lifecycle Orchestration & Conflict Resolution"
    agent_type = "coordinator"
    description = "Controls stage execution order, dependencies, retries, conflict resolution, and metacognitive finalization."

    def _run(self, state: CognitiveState, stage: str, **kwargs: Any) -> AgentExecutionOutput:
        meta = MetacognitionModule().run(state)
        msg = self.make_message(
            state.simulation_id,
            "all_agents",
            MessageType.APPROVAL if not meta.needs_more_information else MessageType.CRITIQUE,
            {
                "calibrated_confidence": meta.calibrated_confidence,
                "epistemic_uncertainty": meta.epistemic_uncertainty,
                "needs_more_information": meta.needs_more_information,
            },
        )
        return AgentExecutionOutput(
            agent_id=self.agent_id,
            stage=stage,
            confidence=meta.calibrated_confidence,
            input_summary={"conflicts_count": len(state.conflicts)},
            output_summary={
                "calibrated_confidence": meta.calibrated_confidence,
                "epistemic_uncertainty": meta.epistemic_uncertainty,
                "decision_quality_estimate": meta.decision_quality_estimate,
            },
            messages=[msg],
        )


def get_all_agents() -> List[BaseAgent]:
    return [
        PerceptionAgent(),
        AttentionAgent(),
        MemoryAgent(),
        ReasoningAgent(),
        PlanningAgent(),
        SimulationAgent(),
        DecisionAgent(),
        LearningAgent(),
        CriticAgent(),
        CoordinatorAgent(),
    ]


def get_agent_map() -> Dict[str, BaseAgent]:
    return {a.agent_id: a for a in get_all_agents()}
