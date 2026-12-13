import json
import os
from pathlib import Path

from fastapi.testclient import TestClient

from copilot.agents.onboarding_plan import OnboardingPlanner
from copilot.api.app import create_app

DATA = Path(os.environ.get("COHORT_DATA_DIR", "data"))


def test_missing_account_evidence_blocks_downstream_handoff(tmp_path):
    state = tmp_path / "state.sqlite3"
    planner = OnboardingPlanner(state, DATA)
    plan = planner.create("E1062", "C-2041", "2026-11-16")
    plan = planner.advance("E1062", plan["id"])
    plan["steps"]["account"]["evidence"] = {}
    with planner.connect() as db:
        db.execute(
            "UPDATE onboarding_plans SET payload=? WHERE id=?", (json.dumps(plan), plan["id"])
        )
    with TestClient(create_app(DATA, state, {"manager": "E1062", "operator": "E1203"})) as api:
        response = api.post(
            f"/onboarding/plans/{plan['id']}/handoff",
            json={},
            headers={"Authorization": "Bearer manager"},
        )
        handoff = response.raise_for_status().json()
        assert handoff["correlation_id"] == plan["id"]
        assert handoff["status"] == "needs_evidence"
        assert [item["step"] for item in handoff["evidence"]] == ["hr"]
        by_step = {item["step"]: item for item in handoff["unresolved"]}
        assert by_step["account"]["reason"] == "missing_evidence"
        assert by_step["laptop"]["waiting_for"] == ["account"]
        queue = api.get("/onboarding/analyst-queue", headers={"Authorization": "Bearer operator"})
        assert queue.raise_for_status().json() == [handoff]
