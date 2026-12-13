"""Run the same native SDK across three local Streamable HTTP servers."""

import asyncio
import json
import os
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory, TemporaryFile

import httpx

from copilot.api.verify import running_server
from copilot.config import get_settings
from copilot.mcp_servers.client import http_session
from copilot.mcp_servers.database_roles import check_reader, temporary_reader
from copilot.mcp_servers.http import create_app
from copilot.mcp_servers.stdio import assets_session, documents_session
from copilot.mcp_servers.verify_ticketing import ACTOR, DRAFT, KEY
from copilot.tools.verify_workflow import count_tickets, seeded_ticketing

TOKEN = "course-session-31"
VPN = "How do I set up VPN on my Mac?"


async def _call(client, tool, args):
    result = await client.call_tool(tool, args)
    if result.isError:
        raise AssertionError(f"Expected successful {tool} response")
    return result.structuredContent or json.loads(result.content[0].text)


async def _read_transports(data, urls, tickets, reader):
    from mcp.shared.exceptions import McpError

    with TemporaryFile(mode="w+", encoding="utf-8") as stderr:
        async with documents_session(ACTOR, data, stderr=stderr) as (stdio, _):
            stdio_docs = await _call(stdio, "search_kb", {"query": VPN, "os_name": "macos"})
        async with assets_session(ACTOR, data, reader, stderr=stderr) as (stdio, _):
            stdio_employee = await _call(stdio, "get_employee", {})
            stdio_assets = await _call(stdio, "get_assets", {"employee_id": ACTOR})
    before = count_tickets(tickets)
    async with http_session(urls["documents"], TOKEN) as client:
        document_tools = [tool.name for tool in (await client.list_tools()).tools]
        document = await _call(client, "search_kb", {"query": VPN, "os_name": "macos"})
        assert document == stdio_docs
        resource = await client.read_resource("kb://articles/KB-1017")
        assert "SecureTunnel" in resource.contents[0].text
        try:
            await client.read_resource("kb://articles/KB-1101")
        except McpError:
            pass
        else:
            raise AssertionError("The employee could read the staff article")
    async with http_session(urls["assets_db"], TOKEN) as client:
        asset_tools = sorted(tool.name for tool in (await client.list_tools()).tools)
        employee = await _call(client, "get_employee", {})
        owned = (await _call(client, "get_assets", {"employee_id": ACTOR}))["rows"]
        denied = await client.call_tool("get_assets", {"employee_id": "E1166"})
        incidents = (await _call(client, "check_service_status", {}))["rows"]
        catalogue = (await _call(client, "get_software_catalogue", {}))["rows"]
        licences = await _call(client, "check_licences", {"app_id": "APP-020"})
        assert employee["employee_id"] == ACTOR and owned
        assert employee == stdio_employee and owned == stdio_assets["rows"]
        assert denied.isError and all(row["assigned_to"] == ACTOR for row in owned)
        assert incidents and all(row["region"].lower() in {"emea", "global"} for row in incidents)
        assert len(owned) <= 100 and len(incidents) <= 100 and len(catalogue) == 40
        assert licences["app_id"] == "APP-020" and isinstance(licences["seed_used"], int)
        assert "execute_sql" not in asset_tools
    assert count_tickets(tickets) == before
    async with http_session(urls["ticketing"], TOKEN) as client:
        ticket_tools = [tool.name for tool in (await client.list_tools()).tools]
        args = {"draft": DRAFT, "idempotency_key": "session-31-http"}
        opened = await _call(client, "create_ticket", args)
        assert await _call(client, "create_ticket", args) == opened
    stored = tickets.get(f"/tickets/{opened['ticket_id']}").raise_for_status().json()
    assert stored["requester_id"] == ACTOR and count_tickets(tickets) == before + 1
    documents = sorted({row["document_id"] for row in document["citations"]})
    assert documents == ["KB-1017"]
    return {
        "documents": {
            "tools": document_tools,
            "citations": documents,
            "stdio_matches_http": True,
            "staff_resource_denied": True,
        },
        "assets_db": {
            "tools": asset_tools,
            "employee": ACTOR,
            "own_assets": len(owned),
            "stdio_matches_http": True,
            "foreign_assets_denied": True,
            "incidents": len(incidents),
            "catalogue": len(catalogue),
            "licence": licences,
        },
        "ticketing": {
            "create_ticket_listed": "create_ticket" in ticket_tools,
            "requester": stored["requester_id"],
            "writes": 1,
            "replayed": True,
        },
    }


def verify(data: Path, state: Path, admin_url: str) -> dict:
    data = data.resolve()
    with temporary_reader(admin_url) as reader, ExitStack() as servers:
        denial = check_reader(reader)
        if denial["employees_visible"] != 300:
            raise AssertionError("The PostgreSQL directory must contain the 300 course employees")
        ticket_url = servers.enter_context(running_server(seeded_ticketing(data, KEY)))
        tickets = servers.enter_context(
            httpx.Client(base_url=ticket_url, headers={"X-API-Key": KEY}, trust_env=False)
        )
        urls = {}
        from unittest.mock import patch

        with patch.dict(
            os.environ, {"COPILOT_TICKETING_BASE_URL": ticket_url, "COPILOT_TICKETING_API_KEY": KEY}
        ):
            for name in ("documents", "assets_db", "ticketing"):
                app = create_app(name, {TOKEN: ACTOR}, data, state, assets_database_url=reader)
                urls[name] = servers.enter_context(running_server(app)) + "/mcp"
            for url in urls.values():
                denied = httpx.post(
                    url, headers={"Authorization": TOKEN}, trust_env=False, timeout=5
                )
                assert denied.status_code == 401
            report = asyncio.run(_read_transports(data, urls, tickets, reader))
    return {
        "mode": "native-mcp-http-postgres",
        "database_role": denial,
        "unprefixed_tokens_denied": 3,
        **report,
        "paid_calls": 0,
    }


def run_check(data: Path):
    if os.getenv("COPILOT_ANSWER_MODE", "extractive") != "extractive":
        raise ValueError("The local transport lab requires extractive answers")
    with TemporaryDirectory(prefix="copilot-mcp-http-") as directory:
        report = verify(
            data, Path(directory) / "state.sqlite3", get_settings().database_url.get_secret_value()
        )
    path = Path(os.getenv("COHORT_REPORT_DIR", "reports/integrated/agents")) / "mcp-transports.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    output = json.dumps(report, indent=2) + "\n"
    path.write_text(output, encoding="utf-8")
    print(output, end="")
    return 0
