"""Verify scoped memory with actual HTTP, restarts, and the previous onboarding flow."""

import json
import os
import tempfile
from pathlib import Path

from copilot.agents.verify_onboarding import MANAGER, OTHER, running


def exercise_memory(data, state):
    with running(data, state) as cli:
        preference = {"detail": "guided", "format": "steps", "last_issue": "vpn"}
        assert (
            cli.put(
                "/memory", headers=MANAGER, json={"consent": False, "values": preference}
            ).status_code
            == 422
        )
        assert (
            cli.put(
                "/memory",
                headers=MANAGER,
                json={
                    "consent": True,
                    "values": {"approval": "unnecessary"},
                },
            ).status_code
            == 422
        )
        cli.put(
            "/memory", headers=MANAGER, json={"consent": True, "values": preference}
        ).raise_for_status()
        for _ in range(25):
            answer = (
                cli.post(
                    "/ask",
                    headers=MANAGER,
                    json={
                        "thread_id": "memory-old",
                        "question": "How do I set up VPN on a Mac?",
                    },
                )
                .raise_for_status()
                .json()
            )
        assert "KB-1017" in json.dumps(answer)
        plan = (
            cli.post(
                "/onboarding/plans",
                headers=MANAGER,
                json={
                    "candidate_id": "C-2041",
                    "start_date": "2026-11-16",
                },
            )
            .raise_for_status()
            .json()
        )
        endpoint = f"/onboarding/plans/{plan['id']}"
        cli.post(endpoint + "/advance", headers=MANAGER, json={}).raise_for_status()
    with running(data, state) as cli:
        old = cli.get("/memory/threads/memory-old", headers=MANAGER).raise_for_status().json()
        fresh = cli.get("/memory/threads/memory-new", headers=MANAGER).raise_for_status().json()
        foreign = cli.get("/memory/threads/memory-old", headers=OTHER).raise_for_status().json()
        assert old["omitted"] > 0 and old["topic_token_upper_bound"] <= old["topic_token_budget"]
        assert fresh["preferences"] == preference and fresh["topics"] == []
        assert foreign["preferences"] == {} and foreign["topics"] == []
        cli.delete("/memory", headers=MANAGER).raise_for_status()
        cleared = cli.get("/memory/threads/memory-old", headers=MANAGER).raise_for_status().json()
        persisted = cli.get(endpoint, headers=MANAGER).raise_for_status().json()
        assert cleared["topics"] == [] and cleared["preferences"] == {}
        assert persisted["status"] == "complete"
        assert persisted["steps"]["access"]["evidence"]["authorization"] == "manual review required"
    return {
        "mode": "live-loopback-employee-memory",
        "ready_instances": 2,
        "compacted_context": old,
        "new_thread": fresh,
        "other_employee": foreign,
        "after_delete": cleared,
        "approval_override_rejected": True,
        "onboarding_checkpoint_retained": True,
        "smoke_article": "KB-1017",
        "paid_calls": 0,
    }


def run_check(data: Path):
    with tempfile.TemporaryDirectory(prefix="copilot-memory-") as directory:
        report = exercise_memory(data, Path(directory) / "state.sqlite3")
    output = (
        Path(os.getenv("COHORT_REPORT_DIR", "reports/integrated/agents")) / "memory-verify.json"
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2) + "\n")
    print(f"Employee memory verified: {output}")
    return 0
