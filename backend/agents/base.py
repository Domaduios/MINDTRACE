from __future__ import annotations

import time
import uuid
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

from backend.cognitive.state import CognitiveState


class MessageType(str, Enum):
    REQUEST = "Request"
    RESPONSE = "Response"
    OBSERVATION = "Observation"
    EVIDENCE = "Evidence"
    PROPOSAL = "Proposal"
    CRITIQUE = "Critique"
    CONFLICT = "Conflict"
    APPROVAL = "Approval"
    REJECTION = "Rejection"
    REPLANNING_REQUEST = "ReplanningRequest"


class AgentMessage(BaseModel):
    message_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    sender: str
    recipient: str
    message_type: MessageType
    simulation_id: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    payload: Dict[str, Any] = Field(default_factory=dict)
    correlation_id: Optional[str] = None
    status: str = "delivered"


class AgentExecutionOutput(BaseModel):
    agent_id: str
    stage: str
    status: str = "completed"
    duration_ms: float = 0.0
    confidence: Optional[float] = None
    input_summary: Dict[str, Any] = Field(default_factory=dict)
    output_summary: Dict[str, Any] = Field(default_factory=dict)
    messages: List[AgentMessage] = Field(default_factory=list)
    provenance_refs: List[str] = Field(default_factory=list)
    error_message: Optional[str] = None


class BaseAgent:
    agent_id: str = "base_agent"
    name: str = "Base Agent"
    role: str = "Generic"
    agent_type: str = "core"
    version: str = "1.0.0"
    description: str = ""

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.status = "idle"

    def metadata(self) -> Dict[str, Any]:
        return {
            "id": self.agent_id,
            "name": self.name,
            "role": self.role,
            "agent_type": self.agent_type,
            "version": self.version,
            "status": self.status,
            "config": self.config,
            "description": self.description,
        }

    def make_message(
        self,
        simulation_id: str,
        recipient: str,
        message_type: MessageType,
        payload: Dict[str, Any],
        correlation_id: Optional[str] = None,
    ) -> AgentMessage:
        return AgentMessage(
            sender=self.agent_id,
            recipient=recipient,
            message_type=message_type,
            simulation_id=simulation_id,
            payload=payload,
            correlation_id=correlation_id,
        )

    def execute(self, state: CognitiveState, stage: str, **kwargs: Any) -> AgentExecutionOutput:
        t0 = time.perf_counter()
        self.status = "running"
        try:
            out = self._run(state, stage, **kwargs)
            self.status = "idle"
            out.duration_ms = round((time.perf_counter() - t0) * 1000.0, 3)
            return out
        except Exception as exc:
            self.status = "error"
            return AgentExecutionOutput(
                agent_id=self.agent_id,
                stage=stage,
                status="failed",
                duration_ms=round((time.perf_counter() - t0) * 1000.0, 3),
                error_message=str(exc),
            )

    def _run(self, state: CognitiveState, stage: str, **kwargs: Any) -> AgentExecutionOutput:
        raise NotImplementedError
