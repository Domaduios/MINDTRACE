"""Validate and optionally import MINDTRACE reproducible knowledge base & synthetic benchmark."""

import json
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))


def validate_datasets() -> dict:
    base_dir = os.path.dirname(__file__)
    kb_path = os.path.join(base_dir, "knowledge_base.json")
    bench_path = os.path.join(base_dir, "synthetic_benchmark_dataset.json")

    with open(kb_path, "r", encoding="utf-8") as f:
        kb = json.load(f)
    with open(bench_path, "r", encoding="utf-8") as f:
        bench = json.load(f)

    assert "semantic_entries" in kb and len(kb["semantic_entries"]) >= 4
    for entry in kb["semantic_entries"]:
        assert 0.0 <= float(entry["importance"]) <= 1.0
        assert entry["domain_id"] and entry["title"]

    assert "scenarios" in bench and len(bench["scenarios"]) >= 2
    for sc in bench["scenarios"]:
        assert len(sc["observations"]) >= 1
        for obs in sc["observations"]:
            assert 0.0 <= float(obs["severity"]) <= 1.0
            assert 0.0 <= float(obs["urgency"]) <= 1.0
            assert 0.0 <= float(obs["reliability"]) <= 1.0

    return {
        "knowledge_base_entries": len(kb["semantic_entries"]),
        "benchmark_scenarios": len(bench["scenarios"]),
        "status": "valid",
    }


if __name__ == "__main__":
    summary = validate_datasets()
    print(json.dumps(summary, indent=2))
