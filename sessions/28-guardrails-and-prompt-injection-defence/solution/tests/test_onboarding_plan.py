from pathlib import Path

import pytest

from copilot.agents.onboarding_plan import OnboardingPlanner

DATA = Path(__file__).resolve().parents[1] / "data"
MANAGER = "E1062"


def test_onboarding_dependencies_persist_and_replan(tmp_path):
    import os

    data = Path(os.getenv("COHORT_DATA_DIR", str(DATA)))
    db = tmp_path / "plans.sqlite3"

    def unavailable(_candidate):
        raise TimeoutError("synthetic account outage")

    planner = OnboardingPlanner(db, data, unavailable)
    plan = planner.create(MANAGER, "C-2041", "2026-11-16")
    assert planner.create(MANAGER, "C-2041", "2026-11-16")["id"] == plan["id"]
    with pytest.raises(PermissionError):
        planner.create("E1166", "C-2041", "2026-11-16")
    with pytest.raises(KeyError):
        planner.load("E1166", plan["id"])
    with pytest.raises(ValueError):
        planner.create(MANAGER, "C-2041", "2026-11-17")
    result = planner.advance(MANAGER, plan["id"])
    assert result["steps"]["account"]["status"] == "failed"
    for step in ("laptop", "licences", "access"):
        assert result["steps"][step]["status"] == "blocked"
        assert result["steps"][step]["attempts"] == 0
        assert result["steps"][step]["evidence"] == {}
    resumed = OnboardingPlanner(db, data)
    assert resumed.load(MANAGER, plan["id"]) == result
    completed = resumed.advance(MANAGER, plan["id"], retry=True)
    assert completed["status"] == "complete"
    assert completed["steps"]["laptop"]["evidence"]["device_type"] == "Standard"
    assert completed["steps"]["licences"]["evidence"]["application_ids"]
    assert completed["steps"]["hr"]["attempts"] == 1
    assert completed["steps"]["account"]["attempts"] == 2
    assert resumed.advance(MANAGER, plan["id"]) == completed
    with pytest.raises(ValueError):
        resumed.advance(MANAGER, plan["id"], retry=True)
