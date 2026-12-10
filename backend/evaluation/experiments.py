from __future__ import annotations

import statistics
import uuid
from typing import Any, Dict, List

from sqlalchemy.orm import Session

from backend.database.models import ExperimentConfigRecord, ExperimentRunRecord, Scenario
from backend.simulation.engine import SimulationEngine


ABLATION_PRESETS: Dict[str, List[Dict[str, Any]]] = {
    "baseline_vs_core": [
        {"name": "Baseline (No Attention/Memory/Critic)", "parameters": {"attention_enabled": False, "memory_enabled": False, "critic_enabled": False, "learning_enabled": False, "affective_enabled": False}},
        {"name": "Full Cognitive Core", "parameters": {"attention_enabled": True, "memory_enabled": True, "critic_enabled": True, "learning_enabled": True, "affective_enabled": True}},
    ],
    "attention_ablation": [
        {"name": "Without Attention", "parameters": {"attention_enabled": False}},
        {"name": "With Attention (cap=4)", "parameters": {"attention_enabled": True, "attention_capacity": 4}},
    ],
    "memory_ablation": [
        {"name": "Without Memory", "parameters": {"memory_enabled": False}},
        {"name": "With Memory", "parameters": {"memory_enabled": True}},
    ],
    "critic_ablation": [
        {"name": "Without Critic", "parameters": {"critic_enabled": False}},
        {"name": "With Critic", "parameters": {"critic_enabled": True}},
    ],
    "learning_ablation": [
        {"name": "Without Learning", "parameters": {"learning_enabled": False}},
        {"name": "With Learning", "parameters": {"learning_enabled": True}},
    ],
    "affective_ablation": [
        {"name": "Neutral Baseline (Affect Off)", "parameters": {"affective_enabled": False}},
        {"name": "Affective Modulation On", "parameters": {"affective_enabled": True}},
    ],
}


def execute_experiment(
    db: Session,
    config: ExperimentConfigRecord,
    scenario: Scenario,
) -> ExperimentRunRecord:
    engine = SimulationEngine()
    exp_run_id = str(uuid.uuid4())
    variants = config.variants or ABLATION_PRESETS.get(config.ablation_type, ABLATION_PRESETS["baseline_vs_core"])

    variant_results: List[Dict[str, Any]] = []
    for variant in variants:
        utilities: List[float] = []
        confidences: List[float] = []
        uncertainties: List[float] = []
        durations: List[float] = []
        run_ids: List[str] = []

        for rep in range(config.repetitions):
            seed = config.base_seed + rep
            sim_run = engine.run_scenario(
                db=db,
                scenario=scenario,
                random_seed=seed,
                parameter_overrides=variant.get("parameters", {}),
                experiment_run_id=exp_run_id,
            )
            run_ids.append(sim_run.id)
            utilities.append(float(sim_run.outcome_summary.get("expected_utility", 0.0)))
            confidences.append(float(sim_run.confidence))
            uncertainties.append(float(sim_run.uncertainty))
            durations.append(float(sim_run.duration_ms))

        variant_results.append({
            "variant_name": variant["name"],
            "parameters": variant.get("parameters", {}),
            "run_ids": run_ids,
            "mean_utility": round(statistics.mean(utilities), 4) if utilities else 0.0,
            "std_utility": round(statistics.pstdev(utilities), 4) if len(utilities) > 1 else 0.0,
            "mean_confidence": round(statistics.mean(confidences), 4) if confidences else 0.0,
            "mean_uncertainty": round(statistics.mean(uncertainties), 4) if uncertainties else 0.0,
            "mean_duration_ms": round(statistics.mean(durations), 3) if durations else 0.0,
        })

    exp_run = ExperimentRunRecord(
        id=exp_run_id,
        experiment_config_id=config.id,
        status="completed",
        results_summary={"variants": variant_results},
        reproducibility_metadata={
            "base_seed": config.base_seed,
            "repetitions": config.repetitions,
            "ablation_type": config.ablation_type,
            "scenario_id": scenario.id,
            "domain_id": scenario.domain_id,
        },
    )
    db.add(exp_run)
    db.commit()
    db.refresh(exp_run)
    return exp_run
