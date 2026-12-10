from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class RegisterRequest(BaseModel):
    email: str = Field(min_length=4, max_length=255)
    full_name: str = Field(min_length=2, max_length=120)
    password: str = Field(min_length=6, max_length=128)


class LoginRequest(BaseModel):
    email: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: Dict[str, Any]


class ScenarioCreate(BaseModel):
    domain_id: str
    template_id: Optional[str] = None
    name: str = Field(min_length=2, max_length=200)
    description: str = ""
    observations: List[Dict[str, Any]] = Field(default_factory=list)
    goals: List[Dict[str, Any]] = Field(default_factory=list)
    constraints: Dict[str, Any] = Field(default_factory=dict)
    parameters: Dict[str, Any] = Field(default_factory=dict)
    enabled_modules: List[str] = Field(default_factory=list)
    enabled_agents: List[str] = Field(default_factory=list)
    memory_policy: Dict[str, Any] = Field(default_factory=dict)


class ScenarioUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    observations: Optional[List[Dict[str, Any]]] = None
    goals: Optional[List[Dict[str, Any]]] = None
    constraints: Optional[Dict[str, Any]] = None
    parameters: Optional[Dict[str, Any]] = None


class SimulationStartRequest(BaseModel):
    scenario_id: str
    random_seed: int = 42
    parameter_overrides: Dict[str, Any] = Field(default_factory=dict)
    parent_run_id: Optional[str] = None


class WhatIfRequest(BaseModel):
    base_simulation_id: str
    modified_name: Optional[str] = None
    parameter_overrides: Dict[str, Any] = Field(default_factory=dict)
    constraint_overrides: Dict[str, Any] = Field(default_factory=dict)
    observation_overrides: Optional[List[Dict[str, Any]]] = None
    random_seed: int = 42


class MemoryCreateRequest(BaseModel):
    domain_id: str
    memory_type: str = "semantic"
    title: str = Field(min_length=2, max_length=200)
    content: Dict[str, Any] = Field(default_factory=dict)
    tags: List[str] = Field(default_factory=list)
    importance: float = Field(default=0.7, ge=0.0, le=1.0)


class ExperimentCreateRequest(BaseModel):
    name: str = Field(min_length=2, max_length=200)
    description: str = ""
    domain_id: str
    scenario_id: str
    ablation_type: str = "baseline_vs_core"
    repetitions: int = Field(default=3, ge=1, le=20)
    base_seed: int = 42


class ReportGenerateRequest(BaseModel):
    report_type: str  # simulation | cognitive_trace | agent_collaboration | decision_comparison | experiment | domain_evaluation
    title: str
    format: str = "json"  # json | csv
    simulation_id: Optional[str] = None
    experiment_run_id: Optional[str] = None
    domain_id: Optional[str] = None
