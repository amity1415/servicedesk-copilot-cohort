"""Verify onboarding handoff, analyst queue and recovery over loopback HTTP."""

import json
import os
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

import httpx

from copilot.agents.verify_onboarding import fail_account
from copilot.api.app import create_app
from copilot.api.verify import running_server

MANAGER = {"Authorization": "Bearer manager"}
ANALYST = {"Authorization": "Bearer analyst"}
FOREIGN = {"Authorization": "Bearer foreign"}
QUEUE = "/onboarding/analyst-queue"


@contextmanager
def ready(data, state, account=None):
    app = create_app(
        data,
        state,
        {"manager": "E1062", "analyst": "E1203", "foreign": "E1166"},
        onboarding_account=account,
    )
    with running_server(app) as address, httpx.Client(base_url=address, trust_env=False) as api:
        api.get("/health").raise_for_status()
        yield api


def verify(data: Path, state: Path) -> dict:
    with ready(data, state, fail_account) as api:
        plan = (
            api.post(
                "/onboarding/plans",
                headers=MANAGER,
                json={"candidate_id": "C-2041", "start_date": "2026-11-16"},
            )
            .raise_for_status()
            .json()
        )
        endpoint = f"/onboarding/plans/{plan['id']}/handoff"
        assert api.post(endpoint, headers=FOREIGN, json={}).status_code == 404
        assert api.post(endpoint, headers=MANAGER, json={"evidence": []}).status_code == 422
        blocked = api.post(endpoint, headers=MANAGER, json={}).raise_for_status().json()
        assert api.post(endpoint, headers=MANAGER, json={}).raise_for_status().json() == blocked
        assert api.get(QUEUE, headers=MANAGER).status_code == 403
        assert api.get(QUEUE, headers=ANALYST).raise_for_status().json() == [blocked]
    with ready(data, state) as api:
        assert api.get(QUEUE, headers=ANALYST).raise_for_status().json() == [blocked]
        finished = (
            api.post(endpoint, headers=MANAGER, json={"retry": True}).raise_for_status().json()
        )
        assert api.get(QUEUE, headers=ANALYST).raise_for_status().json() == []
        inherited = (
            api.post(
                "/agents/supervisor",
                headers=FOREIGN,
                json={"question": "My laptop is slow", "thread_id": "handoff-smoke"},
            )
            .raise_for_status()
            .json()
        )
    assert inherited["specialist"] == "diagnostics"
    assert inherited["status"] == "suggested_fixes"
    assert "KB-1054" in {row["document_id"] for row in inherited["citations"]}
    assert blocked["correlation_id"] == finished["correlation_id"] == plan["id"]
    assert blocked["status"] == "needs_evidence" and blocked["destination"] == "analyst"
    assert finished["status"] == "ready" and finished["destination"] == "onboarding-lead"

    def stable(payload):
        # The ID is unique per verification database. Record equality above.
        return {key: value for key, value in payload.items() if key != "correlation_id"}

    return {
        "mode": "live-loopback-onboarding-handoffs",
        "blocked_handoff": stable(blocked),
        "completed_handoff": stable(finished),
        "correlation_preserved": True,
        "survived_restart": True,
        "foreign_plan_status": 404,
        "manager_queue_status": 403,
        "client_evidence_status": 422,
        "queue_after_retry": 0,
        "inherited_diagnostic_article": "KB-1054",
        "paid_calls": 0,
    }


def run_check(data: Path):
    if os.getenv("COPILOT_ANSWER_MODE", "extractive") != "extractive":
        raise ValueError("The local handoff check requires extractive answers")
    with TemporaryDirectory(prefix="copilot-handoff-") as directory:
        report = verify(data, Path(directory) / "handoffs.sqlite3")
    path = Path(os.getenv("COHORT_REPORT_DIR", "reports/integrated/agents")) / "handoff-verify.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    output = json.dumps(report, indent=2) + "\n"
    path.write_text(output, encoding="utf-8")
    print(output, end="")
    return 0
