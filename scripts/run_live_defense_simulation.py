"""Live Defense Simulation: Executes an unseen multi-hazard + distractor scenario end-to-end."""

import json
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
os.environ["DATABASE_URL"] = "sqlite:///./defense_demo.db"

from fastapi.testclient import TestClient
from backend.database.base import Base
from backend.database.seed import seed_database
from backend.database.session import SessionLocal, engine
from backend.main import create_app


def main() -> None:
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    seed_database(db)
    db.close()

    app = create_app()
    with TestClient(app) as client:
        # Unseen defense scenario: Smart City Flooded Tunnel + Power Substation + Distractor Noise
        sc = client.post(
            "/api/v1/scenarios",
            json={
                "domain_id": "human_safety",
                "name": "Defense Live Demo: Substation Flooding & Gas Sensor",
                "description": "Unseen evaluation scenario with 2 critical hazards and 2 routine distractors.",
                "observations": [
                    {"id": "obs_substation", "source": "grid_scada", "label": "Substation Water Ingress", "category": "electrical", "value": 1, "severity": 0.91, "urgency": 0.93, "reliability": 0.94},
                    {"id": "obs_methane", "source": "tunnel_gas", "label": "Methane Pocket Reading", "category": "chemical", "value": 310, "severity": 0.84, "urgency": 0.87, "reliability": 0.90},
                    {"id": "obs_hum", "source": "hvac_1", "label": "Routine Exhaust Hum", "category": "noise", "value": 12, "severity": 0.09, "urgency": 0.06, "reliability": 0.88},
                    {"id": "obs_gate", "source": "gate_2", "label": "Scheduled Gate Inspection", "category": "noise", "value": 0, "severity": 0.05, "urgency": 0.05, "reliability": 0.95},
                ],
                "goals": [{"id": "G_def", "name": "Prevent electrical/gas catastrophe", "category": "electrical", "importance": 0.96}],
                "constraints": {"budget": 0.85, "max_risk": 0.55},
                "parameters": {"attention_capacity": 2, "affective_enabled": True},
            },
        ).json()

        run1 = client.post("/api/v1/simulations/run", json={"scenario_id": sc["id"], "random_seed": 77}).json()
        replay = client.post(f"/api/v1/simulations/{run1['id']}/replay").json()
        events = client.get(f"/api/v1/simulations/{run1['id']}/events").json()
        msgs = client.get(f"/api/v1/simulations/{run1['id']}/messages").json()
        wi = client.post(
            "/api/v1/simulations/what-if",
            json={"base_simulation_id": run1["id"], "parameter_overrides": {"affective_enabled": False}, "constraint_overrides": {"budget": 0.40}},
        ).json()

        report = {
            "scenario_id": sc["id"],
            "run1_decision": run1["outcome_summary"]["selected_decision"],
            "run1_utility": run1["outcome_summary"]["expected_utility"],
            "run1_confidence": run1["confidence"],
            "replay_matches_decision": run1["outcome_summary"]["selected_decision"] == replay["outcome_summary"]["selected_decision"],
            "replay_matches_utility": run1["outcome_summary"]["expected_utility"] == replay["outcome_summary"]["expected_utility"],
            "attended_ids": [o["id"] for o in run1["final_state"]["attention"]["selected_observations"]],
            "suppressed_ids": run1["final_state"]["attention"]["suppressed_ids"],
            "trace_events_count": len(events),
            "agent_messages_count": len(msgs),
            "what_if_utility_delta": wi["diff"]["utility_delta"],
        }
        print(json.dumps(report, indent=2))

    engine.dispose()
    if os.path.exists("defense_demo.db"):
        os.remove("defense_demo.db")


if __name__ == "__main__":
    main()
