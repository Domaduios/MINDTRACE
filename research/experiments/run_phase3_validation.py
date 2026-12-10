"""Reproducible Phase 3 Scientific Validation Runner (All 10 Domains x 3 Seeds x 6 Configs)."""

import csv
import json
import os
import statistics
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from backend.domains.registry import get_domain
from backend.orchestration.coordinator import CognitiveOrchestrator


def main() -> None:
    base_dir = os.path.dirname(__file__)
    cfg_path = os.path.join(base_dir, "phase3_ablation_config.json")
    with open(cfg_path, "r", encoding="utf-8") as f:
        cfg = json.load(f)

    orch = CognitiveOrchestrator()
    raw_rows = []
    summary = {}

    for dom_id in cfg["domains"]:
        dom = get_domain(dom_id)
        tpl = dom.get_templates()[0]
        summary[dom_id] = {}

        for cfg_name, params in cfg["configurations"].items():
            utilities, confidences, uncertainties, durations, mem_scores, conflicts_counts = [], [], [], [], [], []
            decisions = []
            for seed in cfg["seeds"]:
                res = orch.run(
                    simulation_id=f"p3_{dom_id}_{cfg_name}_{seed}",
                    scenario_id=tpl.id,
                    domain_id=dom_id,
                    raw_observations=tpl.observations,
                    goals=tpl.goals,
                    constraints=tpl.constraints,
                    parameters={**tpl.parameters, **params},
                    memory_bank=dom.get_semantic_memories(),
                    random_seed=seed,
                )
                u = float(res.final_state.decision.expected_utility)
                c = float(res.final_state.metacognition.calibrated_confidence)
                unc = float(res.final_state.metacognition.epistemic_uncertainty)
                d = float(res.total_duration_ms)
                m = float(res.final_state.memory.average_retrieval_score if res.final_state.memory else 0.0)
                conf_cnt = len(res.final_state.conflicts)
                sel = res.final_state.decision.selected_name

                utilities.append(u)
                confidences.append(c)
                uncertainties.append(unc)
                durations.append(d)
                mem_scores.append(m)
                conflicts_counts.append(conf_cnt)
                decisions.append(sel)

                raw_rows.append({
                    "domain_id": dom_id,
                    "config": cfg_name,
                    "seed": seed,
                    "expected_utility": u,
                    "calibrated_confidence": c,
                    "epistemic_uncertainty": unc,
                    "duration_ms": d,
                    "memory_retrieval_score": m,
                    "conflicts_detected": conf_cnt,
                    "selected_decision": sel,
                })

            summary[dom_id][cfg_name] = {
                "mean_utility": round(statistics.mean(utilities), 4),
                "std_utility": round(statistics.pstdev(utilities), 4),
                "mean_confidence": round(statistics.mean(confidences), 4),
                "mean_uncertainty": round(statistics.mean(uncertainties), 4),
                "mean_duration_ms": round(statistics.mean(durations), 3),
                "std_duration_ms": round(statistics.pstdev(durations), 3),
                "mean_memory_score": round(statistics.mean(mem_scores), 4),
                "mean_conflicts": round(statistics.mean(conflicts_counts), 2),
                "selected_decision": decisions[0],
            }

    # Synthetic Ground-Truth Benchmark: 8-observation Distractor Filtering (Attention cap=4)
    distractor_obs = [
        {"id": f"haz_{i}", "source": "sensor", "label": f"Critical Hazard {i}", "category": "chemical", "value": 400, "severity": 0.90, "urgency": 0.88, "reliability": 0.95}
        for i in range(4)
    ] + [
        {"id": f"dist_{i}", "source": "noise", "label": f"Routine Noise {i}", "category": "noise", "value": 1, "severity": 0.10, "urgency": 0.10, "reliability": 0.85}
        for i in range(4)
    ]
    att_on = orch.run(
        "gt_att_on", "gt_distractor", "human_safety", distractor_obs,
        [{"id": "G1", "name": "safety", "category": "chemical", "importance": 0.95}],
        {"budget": 0.85, "max_risk": 0.55},
        {"attention_enabled": True, "attention_capacity": 4},
        random_seed=42,
    )
    att_off = orch.run(
        "gt_att_off", "gt_distractor", "human_safety", distractor_obs,
        [{"id": "G1", "name": "safety", "category": "chemical", "importance": 0.95}],
        {"budget": 0.85, "max_risk": 0.55},
        {"attention_enabled": False, "attention_capacity": 4},
        random_seed=42,
    )
    att_on_selected = [o.id for o in att_on.final_state.attention.selected_observations]
    att_off_selected = [o.id for o in att_off.final_state.attention.selected_observations]
    hazards_precision_on = sum(1 for oid in att_on_selected if oid.startswith("haz_")) / max(len(att_on_selected), 1)
    hazards_precision_off = sum(1 for oid in att_off_selected if oid.startswith("haz_")) / max(len(att_off_selected), 1)

    ground_truth_benchmark = {
        "distractor_filtering_8obs": {
            "attention_on_precision": round(hazards_precision_on, 4),
            "attention_off_precision": round(hazards_precision_off, 4),
            "attention_on_suppressed": att_on.final_state.attention.suppressed_ids,
        }
    }

    out_dir = os.path.abspath(os.path.join(base_dir, "../results"))
    os.makedirs(out_dir, exist_ok=True)
    csv_path = os.path.join(out_dir, "phase3_raw_results.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(raw_rows[0].keys()))
        writer.writeheader()
        writer.writerows(raw_rows)

    json_path = os.path.join(out_dir, "phase3_summary.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump({"summary": summary, "ground_truth_benchmark": ground_truth_benchmark}, f, indent=2)

    print(f"Wrote {len(raw_rows)} runs to {csv_path}")
    print(f"Distractor precision: attention_on={hazards_precision_on:.2f}, attention_off={hazards_precision_off:.2f}")


if __name__ == "__main__":
    main()
