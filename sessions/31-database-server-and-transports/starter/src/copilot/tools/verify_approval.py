"""Exercise the synthetic FinSight approval workflow through loopback HTTP."""

import json
import tempfile
from pathlib import Path

import httpx

from copilot.api.app import create_app
from copilot.api.verify import running_server

TOKENS = {"finance": "E1237", "manager": "E1234", "owner": "E1233", "analyst": "E1203"}
QUESTION = "I need access to the finance reporting tool"


def verify(data: Path) -> dict:
    with tempfile.TemporaryDirectory(prefix="copilot-approval-") as directory:
        app = create_app(data, Path(directory) / "runtime.sqlite3", TOKENS)
        with running_server(app) as address, httpx.Client(base_url=address, trust_env=False) as api:

            def invoke(method, path, actor, expected=200, **kwargs):
                response = api.request(
                    method, path, headers={"Authorization": f"Bearer {actor}"}, **kwargs
                )
                if response.status_code != expected:
                    raise RuntimeError(
                        f"{method} {path}: {response.status_code}, expected {expected}"
                    )
                return response.json()

            def request(thread):
                return invoke(
                    "POST", "/ask", "finance", json={"question": QUESTION, "thread_id": thread}
                )["request"]

            def approve(path, actor, expected=200, decision="approve"):
                return invoke("POST", path, actor, expected, json={"decision": decision})

            health = api.get("/health").raise_for_status().json()["status"]
            vpn = invoke(
                "POST",
                "/ask",
                "finance",
                json={"question": "How do I set up VPN on my Mac?", "thread_id": "vpn"},
            )
            first = request("approval")
            path = f"/approvals/{first['id']}"
            assert request("approval")["id"] == first["id"]
            assert invoke("GET", "/approvals", "analyst") == []
            assert any(row["id"] == first["id"] for row in invoke("GET", "/approvals", "manager"))
            approve(path, "analyst", 403)
            invoke("POST", f"{path}/fulfil", "analyst", 403)
            manager = approve(path, "manager")["status"]
            approve(path, "manager", 409)
            invoke("POST", f"{path}/fulfil", "analyst", 403)
            owner = approve(path, "owner")["status"]
            fulfilled = invoke("POST", f"{path}/fulfil", "analyst")["status"]
            assert invoke("POST", f"{path}/fulfil", "analyst")["status"] == fulfilled
            rejected_path = f"/approvals/{request('reject')['id']}"
            rejected = approve(rejected_path, "manager", decision="reject")["status"]
            invoke("POST", f"{rejected_path}/fulfil", "analyst", 403)
        from copilot.tools.runtime import Runtime

        with Runtime(Path(directory) / "runtime.sqlite3", data).connect() as db:
            grants = db.execute("SELECT count(*) FROM grants").fetchone()[0]
            decisions = db.execute(
                "SELECT count(*) FROM audit WHERE action='decide_access'"
            ).fetchone()[0]
        assert health == "ok"
        assert "KB-1017" in {row["document_id"] for row in vpn["citations"]}
        assert (first["status"], manager, owner, fulfilled, rejected) == (
            "pending",
            "pending",
            "approved",
            "fulfilled",
            "rejected",
        )
        assert grants == 1 and decisions == 3
        return {
            "mode": "live-loopback-local-approval",
            "health": health,
            "previous_vpn_citation": "KB-1017",
            "statuses": [first["status"], manager, owner, fulfilled],
            "rejected_status": rejected,
            "unauthorized_decision": 403,
            "decision_replay": 409,
            "grants": grants,
            "audited_decisions": decisions,
            "paid_calls": 0,
        }


def run(data: Path, report: Path) -> None:
    output = json.dumps(verify(data), indent=2) + "\n"
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(output, encoding="utf-8")
    print(output, end="")
