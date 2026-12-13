"""Exercise all three document primitives through a native MCP SDK client."""

import asyncio
import json
import os
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryFile

from copilot.mcp_servers.stdio import documents_session

ARTICLE = "KB-1017"
STAFF = "KB-1101"
HOME_REGION = "KB-1030"
OTHER_REGION = "KB-1031"
VPN_QUERY = "How do I set up VPN on my Mac?"
STAFF_QUERY = "Service desk: set ticket priority"
DESCRIPTION = 'The requester wrote "VPN fails". The ticket has no device details.'


def _digest(value: str) -> str:
    return sha256(value.encode("utf-8")).hexdigest()


async def _search(client, query, os_name=None) -> list[str]:
    arguments = {"query": query}
    if os_name:
        arguments["os_name"] = os_name
    response = await client.call_tool("search_kb", arguments)
    if response.isError:
        raise RuntimeError("The authorized document search failed")
    result = response.structuredContent or json.loads(response.content[0].text)
    return sorted({row["document_id"] for row in result["citations"]})


async def _article(client, article_id: str) -> str:
    response = await client.read_resource(f"kb://articles/{article_id}")
    contents = response.contents
    assert len(contents) == 1
    assert str(contents[0].uri) == f"kb://articles/{article_id}"
    return contents[0].text


async def _unavailable(client, article_id: str) -> bool:
    from mcp.shared.exceptions import McpError

    try:
        await _article(client, article_id)
    except McpError:
        return True
    return False


async def _prompts(client) -> dict:
    listed = sorted(prompt.name for prompt in (await client.list_prompts()).prompts)
    assert listed == ["summarise_incident", "triage_ticket"]
    prompts = {}
    for name in listed:
        messages = (await client.get_prompt(name, {"description": DESCRIPTION})).messages
        assert len(messages) == 1 and messages[0].role == "user"
        content = json.loads(messages[0].content.text)
        assert set(content) == {"task", "untrusted_description"}
        assert content["untrusted_description"] == DESCRIPTION
        assert DESCRIPTION not in content["task"]
        prompts[name] = {
            "role": messages[0].role,
            "task": content["task"],
            "description_preserved_as_data": True,
        }
    return prompts


async def verify(data: Path) -> dict:
    with TemporaryFile(mode="w+", encoding="utf-8") as stderr:
        async with documents_session("E1261", data, stderr=stderr) as (employee, initialized):
            tools = (await employee.list_tools()).tools
            assert initialized.serverInfo.name == "larkhaven-documents"
            assert [tool.name for tool in tools] == ["search_kb"]
            assert tools[0].inputSchema["required"] == ["query"]
            templates = (await employee.list_resource_templates()).resourceTemplates
            assert [row.uriTemplate for row in templates] == ["kb://articles/{article_id}"]
            assert not (await employee.list_resources()).resources
            vpn = await _search(employee, VPN_QUERY, "macos")
            assert ARTICLE in vpn
            text = await _article(employee, ARTICLE)
            assert "SecureTunnel" in text
            home = await _article(employee, HOME_REGION)
            assert "guest" in home.lower()
            denied = {
                "staff_article": await _unavailable(employee, STAFF),
                "other_region": await _unavailable(employee, OTHER_REGION),
                "unknown_id": await _unavailable(employee, "KB-9999"),
                "invalid_id": await _unavailable(employee, "KB-invalid"),
            }
            assert all(denied.values())
            employee_staff = await _search(employee, STAFF_QUERY)
            assert STAFF not in employee_staff
            prompts = await _prompts(employee)
        async with documents_session("E1203", data, stderr=stderr) as (analyst, _):
            staff = await _article(analyst, STAFF)
            assert "priority" in staff.lower()
            staff_search = await _search(analyst, STAFF_QUERY)
            assert STAFF in staff_search
    return {
        "mode": "native-mcp-stdio-documents",
        "sdk_version": version("mcp"),
        "initialize": {
            "server": initialized.serverInfo.name,
            "protocol": initialized.protocolVersion,
        },
        "list_tools": [tool.name for tool in tools],
        "schema_sha256": _digest(json.dumps(tools[0].inputSchema, sort_keys=True)),
        "resource_templates": [row.uriTemplate for row in templates],
        "employee_search_citations": vpn,
        "employee_staff_search_excluded": True,
        "employee_resource": {"id": ARTICLE, "sha256": _digest(text)},
        "employee_region_resource": HOME_REGION,
        "analyst_resource": {"id": STAFF, "sha256": _digest(staff)},
        "analyst_search_citations": staff_search,
        "denied_resources": denied,
        "prompts": prompts,
        "paid_calls": 0,
    }


def run_check(data: Path):
    report = asyncio.run(verify(data))
    path = Path(os.getenv("COHORT_REPORT_DIR", "reports/integrated/agents")) / "mcp-documents.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    output = json.dumps(report, indent=2) + "\n"
    path.write_text(output, encoding="utf-8")
    print(output, end="")
    return 0
