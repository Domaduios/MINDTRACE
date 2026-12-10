from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class RawObservation(BaseModel):
    id: str
    source: str = "environment"
    label: str
    category: str = "general"
    value: Any = None
    severity: float = Field(default=0.5, ge=0.0, le=1.0)
    urgency: float = Field(default=0.5, ge=0.0, le=1.0)
    reliability: float = Field(default=0.85, ge=0.0, le=1.0)
    attributes: Dict[str, Any] = Field(default_factory=dict)


class StructuredObservation(BaseModel):
    id: str
    label: str
    category: str
    normalized_severity: float = Field(ge=0.0, le=1.0)
    normalized_urgency: float = Field(ge=0.0, le=1.0)
    reliability: float = Field(ge=0.0, le=1.0)
    features: Dict[str, float] = Field(default_factory=dict)
    entities: List[str] = Field(default_factory=list)
    ambiguities: List[str] = Field(default_factory=list)


class PerceptionResult(BaseModel):
    observations: List[StructuredObservation] = Field(default_factory=list)
    entities: List[str] = Field(default_factory=list)
    missing_fields: List[str] = Field(default_factory=list)
    ambiguity_score: float = Field(default=0.0, ge=0.0, le=1.0)
    feature_vector: Dict[str, float] = Field(default_factory=dict)


class AttentionItem(BaseModel):
    observation_id: str
    label: str
    salience_score: float = Field(ge=0.0, le=1.0)
    priority_weight: float = Field(ge=0.0, le=1.0)
    selected: bool
    suppression_reason: Optional[str] = None


class AttentionResult(BaseModel):
    selected_observations: List[StructuredObservation] = Field(default_factory=list)
    suppressed_ids: List[str] = Field(default_factory=list)
    attention_items: List[AttentionItem] = Field(default_factory=list)
    capacity_used: int = 0
    capacity_limit: int = 5
    entropy: float = 0.0


class MemoryEntry(BaseModel):
    id: str
    memory_type: str  # sensory | working | long_term | episodic | semantic
    title: str
    content: Dict[str, Any] = Field(default_factory=dict)
    tags: List[str] = Field(default_factory=list)
    importance: float = Field(default=0.5, ge=0.0, le=1.0)
    recency_score: float = Field(default=1.0, ge=0.0, le=1.0)
    relevance_score: float = Field(default=0.5, ge=0.0, le=1.0)
    retrieval_score: float = Field(default=0.5, ge=0.0, le=1.0)
    provenance: str = "system"


class MemoryResult(BaseModel):
    sensory_buffer: List[MemoryEntry] = Field(default_factory=list)
    working_memory: List[MemoryEntry] = Field(default_factory=list)
    retrieved_episodic: List[MemoryEntry] = Field(default_factory=list)
    retrieved_semantic: List[MemoryEntry] = Field(default_factory=list)
    retrieved_long_term: List[MemoryEntry] = Field(default_factory=list)
    expired_count: int = 0
    working_memory_capacity: int = 7
    average_retrieval_score: float = 0.0


class EvidenceItem(BaseModel):
    id: str
    source_id: str
    statement: str
    support_strength: float = Field(ge=0.0, le=1.0)
    likelihood_ratio: float = Field(default=1.5, ge=0.01)
    reliability: float = Field(default=0.85, ge=0.0, le=1.0)


class Hypothesis(BaseModel):
    id: str
    statement: str
    prior_probability: float = Field(ge=0.0, le=1.0)
    posterior_probability: float = Field(ge=0.0, le=1.0)
    supporting_evidence_ids: List[str] = Field(default_factory=list)
    contradicting_evidence_ids: List[str] = Field(default_factory=list)
    rules_applied: List[str] = Field(default_factory=list)
    assumptions: List[str] = Field(default_factory=list)


class ReasoningResult(BaseModel):
    beliefs: Dict[str, float] = Field(default_factory=dict)
    evidence: List[EvidenceItem] = Field(default_factory=list)
    hypotheses: List[Hypothesis] = Field(default_factory=list)
    contradictions: List[Dict[str, Any]] = Field(default_factory=list)
    rules_triggered: List[str] = Field(default_factory=list)
    reasoning_confidence: float = Field(default=0.5, ge=0.0, le=1.0)


class AffectiveState(BaseModel):
    enabled: bool = True
    valence: float = Field(default=0.0, ge=-1.0, le=1.0)
    arousal: float = Field(default=0.3, ge=0.0, le=1.0)
    motivation_intensity: float = Field(default=0.6, ge=0.0, le=1.0)
    goal_importance: float = Field(default=0.7, ge=0.0, le=1.0)
    urgency: float = Field(default=0.5, ge=0.0, le=1.0)
    reward_sensitivity: float = Field(default=0.5, ge=0.0, le=1.0)
    risk_aversion_modifier: float = 1.0
    assumptions: List[str] = Field(default_factory=list)


class PlanStep(BaseModel):
    step_id: str
    action: str
    dependencies: List[str] = Field(default_factory=list)
    resource_cost: float = Field(default=0.2, ge=0.0)
    estimated_duration: float = Field(default=1.0, ge=0.0)


class CandidatePlan(BaseModel):
    plan_id: str
    name: str
    goal_id: str
    steps: List[PlanStep] = Field(default_factory=list)
    total_resource_cost: float = 0.0
    predicted_obstacles: List[str] = Field(default_factory=list)
    feasibility_score: float = Field(default=0.5, ge=0.0, le=1.0)
    rank: int = 1


class PlanningResult(BaseModel):
    candidate_plans: List[CandidatePlan] = Field(default_factory=list)
    selected_plan_id: Optional[str] = None
    replanning_triggered: bool = False


class DecisionAlternative(BaseModel):
    alternative_id: str
    name: str
    description: str = ""
    plan_id: Optional[str] = None
    criteria_scores: Dict[str, float] = Field(default_factory=dict)
    expected_utility: float = 0.0
    risk_score: float = 0.0
    regret_score: float = 0.0
    constraints_satisfied: bool = True
    constraint_violations: List[str] = Field(default_factory=list)
    simulated_outcome: Dict[str, Any] = Field(default_factory=dict)


class DecisionResult(BaseModel):
    alternatives: List[DecisionAlternative] = Field(default_factory=list)
    criteria_weights: Dict[str, float] = Field(default_factory=dict)
    selected_alternative_id: Optional[str] = None
    selected_name: str = ""
    expected_utility: float = 0.0
    trade_offs: List[Dict[str, Any]] = Field(default_factory=list)
    assumptions: List[str] = Field(default_factory=list)
    rationale: str = ""


class LearningResult(BaseModel):
    learning_enabled: bool = True
    previous_performance: float = 0.5
    current_performance: float = 0.5
    performance_delta: float = 0.0
    parameter_updates: Dict[str, Any] = Field(default_factory=dict)
    stored_experience_id: Optional[str] = None
    update_version: int = 1


class MetacognitiveResult(BaseModel):
    calibrated_confidence: float = Field(default=0.5, ge=0.0, le=1.0)
    epistemic_uncertainty: float = Field(default=0.5, ge=0.0, le=1.0)
    evidence_completeness: float = Field(default=0.5, ge=0.0, le=1.0)
    consistency_score: float = Field(default=0.8, ge=0.0, le=1.0)
    detected_biases_or_errors: List[str] = Field(default_factory=list)
    needs_more_information: bool = False
    decision_quality_estimate: float = Field(default=0.5, ge=0.0, le=1.0)


class CognitiveState(BaseModel):
    simulation_id: str
    scenario_id: str
    domain_id: str
    version: int = 0
    random_seed: int = 42
    raw_observations: List[RawObservation] = Field(default_factory=list)
    goals: List[Dict[str, Any]] = Field(default_factory=list)
    constraints: Dict[str, Any] = Field(default_factory=dict)
    parameters: Dict[str, Any] = Field(default_factory=dict)

    perception: Optional[PerceptionResult] = None
    attention: Optional[AttentionResult] = None
    memory: Optional[MemoryResult] = None
    reasoning: Optional[ReasoningResult] = None
    affective_state: AffectiveState = Field(default_factory=AffectiveState)
    planning: Optional[PlanningResult] = None
    decision: Optional[DecisionResult] = None
    learning: Optional[LearningResult] = None
    metacognition: Optional[MetacognitiveResult] = None

    critic_findings: List[Dict[str, Any]] = Field(default_factory=list)
    conflicts: List[Dict[str, Any]] = Field(default_factory=list)
    execution_metadata: Dict[str, Any] = Field(default_factory=dict)
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    def bump_version(self, stage: str) -> None:
        self.version += 1
        self.updated_at = datetime.now(timezone.utc)
        self.execution_metadata["last_stage"] = stage
