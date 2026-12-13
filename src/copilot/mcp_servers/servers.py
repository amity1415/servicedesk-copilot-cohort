"""Pinned MCP v1 reference: separate server boundaries over shared authorization.

Stdio authenticates by process environment. HTTP must be put behind the verified
token middleware below, rather than accepting an actor from tool arguments.
"""

from __future__ import annotations

import functools
import os
from pathlib import Path

from copilot.mcp_servers.documents import register_documents
from copilot.mcp_servers.ticketing import ticket_create_tool
from copilot.tools.runtime import Runtime


def make_server(
    name: str, actor: str, data: Path = Path("data"), state: Path = Path(".work/runtime.sqlite3")
):
    from mcp.server.fastmcp import FastMCP

    runtime = Runtime(state, data)
    employee = runtime.employee(actor)
    server = FastMCP(f"larkhaven-{name}", host="0.0.0.0", port=int(os.environ.get("PORT", "8000")))

    def tool():
        def register(function):
            @functools.wraps(function)
            def audited(*args, **kwargs):
                try:
                    result = function(*args, **kwargs)
                except Exception:
                    runtime.audit(actor, function.__name__, "denied_or_failed")
                    raise
                runtime.audit(actor, function.__name__, "allowed")
                return result

            return server.tool()(audited)

        return register

    if name == "documents":
        register_documents(server, employee, data, tool())
    elif name == "assets_db":

        @tool()
        def get_assets(employee_id: str) -> dict:
            """Read authorized employee assets."""
            return {"rows": runtime.assets(actor, employee_id)}

        @tool()
        def get_employee() -> dict:
            """Read the authenticated employee's profile."""
            return employee

        @tool()
        def check_service_status() -> dict:
            """Read regional service incidents."""
            return {
                "rows": [
                    r
                    for r in runtime.rows("service_incidents")
                    if r["region"] in {employee["region"], "global"}
                ]
            }

        @tool()
        def get_software_catalogue() -> dict:
            """Read the synthetic software catalogue and approval requirements."""
            return {"rows": runtime.rows("software_catalogue")}

        @tool()
        def check_licences(app_id: str) -> dict:
            """Read aggregate licence capacity without exposing other employees."""
            software = next(a for a in runtime.rows("software_catalogue") if a["app_id"] == app_id)
            used = sum(a["app_id"] == app_id for a in runtime.rows("entitlements"))
            return {"app_id": app_id, "seats_total": software["seats_total"], "seed_used": used}
    elif name == "ticketing":
        from copilot.tools.ticketing import TicketingClient

        client = TicketingClient(
            os.getenv("COPILOT_TICKETING_BASE_URL", "http://localhost:8081"),
            os.environ["COPILOT_TICKETING_API_KEY"],
        )

        # Keep deployed MCP replay keys compatible with tickets created before this lesson.
        tool()(ticket_create_tool(actor, data, state, client, namespace_ticket_intent=False))

        @tool()
        def request_access(app_id: str, idempotency_key: str) -> dict:
            """Create an approval-bound request for the authenticated employee."""
            return runtime.request_access(actor, app_id, idempotency_key)

        @tool()
        def decide_access(request_id: int, decision: str) -> dict:
            """Record a decision only as a named manager or data owner."""
            return runtime.decide(actor, request_id, decision)

        @tool()
        def fulfil_access(request_id: int) -> dict:
            """Fulfil only an approved request, under an operator identity."""
            return runtime.fulfil(actor, request_id)

        @tool()
        def onboard(candidate_id: str, start_date: str) -> dict:
            """Verify HR over A2A and persist simulated IT onboarding steps."""
            from copilot.agents.hr_client import verify_joiner

            def verify(candidate, manager, start):
                return verify_joiner(
                    os.environ["COPILOT_HR_URL"],
                    os.environ["COPILOT_HR_TOKEN"],
                    candidate,
                    manager,
                    start,
                )

            return runtime.onboard(actor, candidate_id, start_date, verify)
    else:
        raise ValueError("server must be documents, assets_db or ticketing")
    return server


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("name", choices=["documents", "assets_db", "ticketing"])
    arguments = parser.parse_args()
    make_server(arguments.name, os.environ["COPILOT_ACTOR"]).run(transport="stdio")
