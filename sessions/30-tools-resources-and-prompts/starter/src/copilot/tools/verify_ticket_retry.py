"""Prove recovery from real faults in the local ticketing HTTP mock."""

import json
import os
import sqlite3
import tempfile
from contextlib import closing, contextmanager
from pathlib import Path

import httpx

from copilot.agents.verify_reflection import EXPECTED, QUERY, ScriptedReviewer
from copilot.api.app import create_app
from copilot.api.verify import running_server
from copilot.tools.ticket_retry import RetryBudget
from copilot.tools.ticketing import TicketingClient
from copilot.tools.verify_workflow import RESET_QUESTION, count_tickets, seeded_ticketing

KEY = "course-fault-fixture"
BEARER = {"Authorization": "Bearer course-retry"}
BUDGET = RetryBudget(attempts=3, deadline_s=2, request_timeout_s=0.25, backoff_s=0.04)


@contextmanager
def copilot(data, state, ticket_url):
    app = create_app(
        data,
        state,
        {"course-retry": "E1062"},
        ticketing=TicketingClient(ticket_url, KEY, retry_budget=BUDGET),
        reflection_client=ScriptedReviewer(),
    )
    with (
        running_server(app) as address,
        httpx.Client(
            base_url=address,
            headers=BEARER,
            timeout=10,
            trust_env=False,
        ) as client,
    ):
        assert client.get("/health").raise_for_status().json()["status"] == "ok"
        yield client


def ask(client, thread):
    return (
        client.post("/ask", json={"question": RESET_QUESTION, "thread_id": thread})
        .raise_for_status()
        .json()
    )


def exercise(data, state):
    mock = seeded_ticketing(data, KEY)
    received_keys = []
    replayed_responses = []

    @mock.middleware("http")
    async def record_create(request, call_next):
        is_create = request.method == "POST" and request.url.path == "/tickets"
        if is_create:
            received_keys.append(request.headers.get("Idempotency-Key"))
        response = await call_next(request)
        if is_create and response.headers.get("Idempotent-Replay") == "true":
            replayed_responses.append(response.status_code)
        return response

    with (
        running_server(mock) as address,
        httpx.Client(
            base_url=address,
            headers={"X-API-Key": KEY},
            timeout=5,
            trust_env=False,
        ) as tickets,
    ):
        baseline = count_tickets(tickets)
        with copilot(data, state, address) as api:
            inherited = api.post("/rag/reflect", json={"question": QUERY}).raise_for_status().json()
            assert {row["document_id"] for row in inherited["citations"]} == EXPECTED
            assert count_tickets(tickets) == baseline

            # Seed 1 produces a timeout on the first call and no fault on the second.
            tickets.put(
                "/admin/faults",
                json={"seed": 1, "timeout_rate": 0.5, "timeout_seconds": 0.65},
            ).raise_for_status()
            recovered = ask(api, "commit-then-timeout")
            assert recovered["status"] == "ticket_created"
            assert len(received_keys) == 2 and received_keys[0] == received_keys[1]
            assert replayed_responses == [200]
            assert count_tickets(tickets) == baseline + 1
            ticket_id = recovered["ticket"]["ticket_id"]
            tickets.delete("/admin/faults").raise_for_status()
        with copilot(data, state, address) as api:
            repeated = ask(api, "commit-then-timeout")
            assert repeated["ticket"]["ticket_id"] == ticket_id
            tickets.put("/admin/faults", json={"error_rate": 1}).raise_for_status()
            unavailable = ask(api, "unavailable")
            assert unavailable["tool_error"] == {
                "category": "transient_http",
                "attempts": 3,
                "write_may_have_committed": False,
                "next_action": "escalate",
            }
            tickets.put("/admin/faults", json={"rate_limit_per_minute": 1}).raise_for_status()
            tickets.get("/assignment-groups").raise_for_status()
            limited = ask(api, "rate-limited")
            assert limited["tool_error"] == {
                "category": "rate_limited",
                "attempts": 1,
                "write_may_have_committed": False,
                "next_action": "escalate",
            }
        tickets.delete("/admin/faults").raise_for_status()
        assert (
            tickets.get(f"/tickets/{ticket_id}").raise_for_status().json()["requester_id"]
            == "E1062"
        )
        delta = count_tickets(tickets) - baseline
        assert delta == 1
    with closing(sqlite3.connect(state)) as db:
        intents = db.execute("SELECT COUNT(*) FROM ticket_intents").fetchone()[0]
    assert intents == 3
    return {
        "mode": "live-loopback-ticket-faults",
        "fault_matrix": {
            "commit_then_timeout": {
                "status": recovered["status"],
                "persisted_new_tickets": delta,
                "attempts": 2,
                "idempotent_replay_response": True,
            },
            "503": unavailable["tool_error"],
            "429": limited["tool_error"],
        },
        "same_ticket_after_restart": True,
        "duplicates": 0,
        "stored_intents": intents,
        "previous_reflection_documents": sorted(EXPECTED),
        "paid_calls": 0,
    }


def run_check(data: Path):
    with tempfile.TemporaryDirectory(prefix="copilot-ticket-faults-") as directory:
        report = exercise(data, Path(directory) / "state.sqlite3")
    output = Path(os.getenv("COHORT_REPORT_DIR", "reports/integrated/agents")) / "retry-verify.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2) + "\n")
    print(f"Ticket fault matrix verified: {output}")
    return 0
