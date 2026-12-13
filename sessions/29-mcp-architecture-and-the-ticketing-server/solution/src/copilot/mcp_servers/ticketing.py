"""Expose the authenticated ticket create contract over MCP stdio."""

import logging
import os
from collections.abc import Callable
from pathlib import Path
from typing import Any

from copilot.logging_setup import configure_logging
from copilot.tools.directory import Directory
from copilot.tools.service_desk import ServiceDeskTools
from copilot.tools.ticketing import TicketDraft, TicketingClient


def ticket_create_tool(
    actor: str,
    data: Path,
    state: Path,
    ticketing: TicketingClient,
    *,
    namespace_ticket_intent: bool = True,
) -> Callable:
    directory = Directory(data)
    directory.employee(actor)
    ticketing.intent_database = state
    tools = ServiceDeskTools(directory, None, ticketing)

    def create_ticket(draft: TicketDraft, idempotency_key: str) -> dict[str, Any]:
        """Create a ticket for the authenticated requester only."""
        if len(idempotency_key) > 128:
            raise ValueError("Ticket idempotency key exceeds 128 characters")
        return tools.execute(
            actor,
            "create_ticket",
            {"draft": draft.model_dump()},
            idempotency_key=idempotency_key,
            namespace_ticket_intent=namespace_ticket_intent,
        )

    return create_ticket


def make_ticketing_server(actor: str, data: Path, state: Path, ticketing: TicketingClient):
    from mcp.server.fastmcp import FastMCP

    server = FastMCP("larkhaven-ticketing")
    server.tool(structured_output=True)(ticket_create_tool(actor, data, state, ticketing))
    return server


def main():
    configure_logging()
    logging.getLogger(__name__).info("Starting MCP stdio ticketing server")
    actor = os.environ["COPILOT_ACTOR"]
    data = Path(os.environ["COPILOT_DATA_DIR"])
    state = Path(os.environ["COPILOT_MCP_STATE"])
    state.parent.mkdir(parents=True, exist_ok=True)
    ticketing = TicketingClient(
        os.environ["COPILOT_TICKETING_BASE_URL"], os.environ["COPILOT_TICKETING_API_KEY"]
    )
    make_ticketing_server(actor, data, state, ticketing).run(transport="stdio")


if __name__ == "__main__":
    main()
