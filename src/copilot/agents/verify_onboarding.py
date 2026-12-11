"""Exercise planning on two real loopback API lifecycles using the seeded data."""

import json
import os
import socket
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path
from threading import Thread

import httpx
import uvicorn

from copilot.api.app import create_app

MANAGER = {"Authorization": "Bearer course-manager-21"}
OTHER = {"Authorization": "Bearer course-other-21"}


@contextmanager
def running(data, state, account=None, **app_options):
    app = create_app(
        data,
        state,
        {"course-manager-21": "E1062", "course-other-21": "E1166"},
        onboarding_account=account,
        **app_options,
    )
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
        server = uvicorn.Server(uvicorn.Config(app, log_level="warning"))
        thread = Thread(target=server.run, kwargs={"sockets": [listener]}, daemon=True)
        thread.start()
        try:
            with httpx.Client(
                base_url=f"http://127.0.0.1:{port}", timeout=10, trust_env=False
            ) as cli:
                deadline = time.monotonic() + 15
                while time.monotonic() < deadline:
                    try:
                        if cli.get("/health").raise_for_status().json()["status"] == "ok":
                            break
                    except httpx.HTTPError:
                        if not thread.is_alive():
                            raise RuntimeError("Planning API failed to start.") from None
                        time.sleep(0.05)
                else:
                    raise RuntimeError("Planning API did not become ready.")
                yield cli
        finally:
            server.should_exit = True
            thread.join(timeout=10)
            if thread.is_alive():
                raise RuntimeError("Planning API did not stop.")


def fail_account(_candidate):
    raise TimeoutError("Injected synthetic provisioning outage")


def exercise(data, state):
    request = {"candidate_id": "C-2041", "start_date": "2026-11-16"}
    with running(data, state, fail_account) as cli:
        plan = (
            cli.post("/onboarding/plans", headers=MANAGER, json=request).raise_for_status().json()
        )
        endpoint = f"/onboarding/plans/{plan['id']}"
        foreign = cli.get(endpoint, headers=OTHER).status_code
        forbidden = cli.post(endpoint + "/advance", headers=OTHER, json={}).status_code
        failed = cli.post(endpoint + "/advance", headers=MANAGER, json={}).raise_for_status().json()
        assert foreign == forbidden == 404
        assert failed["status"] == "blocked"
        assert failed["steps"]["account"]["status"] == "failed"
        assert all(
            failed["steps"][step]["status"] == "blocked" and not failed["steps"][step]["evidence"]
            for step in ("laptop", "licences", "access")
        )
    with running(data, state) as cli:
        restored = cli.get(endpoint, headers=MANAGER).raise_for_status().json()
        assert restored == failed
        finished = (
            cli.post(endpoint + "/advance", headers=MANAGER, json={"retry": True})
            .raise_for_status()
            .json()
        )
        replay = (
            cli.post("/onboarding/plans", headers=MANAGER, json=request).raise_for_status().json()
        )
        assert replay == finished and finished["status"] == "complete"
        assert finished["steps"]["hr"]["attempts"] == 1
        assert finished["steps"]["account"]["attempts"] == 2
        expected = ["hr", "account", "laptop", "licences", "access"]
        assert [row["step"] for row in finished["trace"] if row["event"] == "completed"] == expected
        assert (
            cli.post(endpoint + "/advance", headers=MANAGER, json={"retry": True}).status_code
            == 409
        )
        smoke = (
            cli.post(
                "/ask",
                headers=OTHER,
                json={"question": "How do I set up VPN on a Mac?", "thread_id": "plan-vpn-smoke"},
            )
            .raise_for_status()
            .json()
        )
        assert "KB-1017" in json.dumps(smoke)
    return {
        "mode": "live-loopback-synthetic-onboarding",
        "candidate": request,
        "ready_instances": 2,
        "restored_after_restart": True,
        "foreign_read_status": foreign,
        "foreign_write_status": forbidden,
        "replay_idempotent": True,
        "failed_trace": failed["trace"],
        "completed_trace": finished["trace"],
        "steps": finished["steps"],
        "smoke_article": "KB-1017",
        "paid_calls": 0,
    }


def run_check(data: Path):
    with tempfile.TemporaryDirectory(prefix="copilot-plan-") as directory:
        report = exercise(data, Path(directory) / "plans.sqlite3")
    output = Path(os.getenv("COHORT_REPORT_DIR", "reports/integrated/agents")) / "plan-verify.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2) + "\n")
    print(f"Onboarding plan verified: {output}")
    return 0
