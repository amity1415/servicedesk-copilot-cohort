"""Open a native SDK session with a host-selected process identity."""

import sys
from contextlib import asynccontextmanager
from datetime import timedelta
from pathlib import Path
from typing import TextIO


@asynccontextmanager
async def _session(module: str, environment: dict[str, str], stderr: TextIO):
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    parameters = StdioServerParameters(
        command=sys.executable,
        args=["-m", module],
        env={"PYTHONPATH": str(Path(__file__).resolve().parents[2]), **environment},
    )
    async with (
        stdio_client(parameters, errlog=stderr) as (read, write),
        ClientSession(read, write, read_timeout_seconds=timedelta(seconds=15)) as session,
    ):
        initialized = await session.initialize()
        yield session, initialized


def ticketing_session(
    actor: str,
    data: Path,
    state: Path,
    url: str,
    api_key: str,
    *,
    stderr: TextIO,
):
    return _session(
        "copilot.mcp_servers.ticketing",
        {
            "COPILOT_ACTOR": actor,
            "COPILOT_DATA_DIR": str(data.resolve()),
            "COPILOT_MCP_STATE": str(state.resolve()),
            "COPILOT_TICKETING_BASE_URL": url,
            "COPILOT_TICKETING_API_KEY": api_key,
        },
        stderr,
    )


def documents_session(actor: str, data: Path, *, stderr: TextIO):
    return _session(
        "copilot.mcp_servers.documents",
        {
            "COPILOT_ACTOR": actor,
            "COPILOT_DATA_DIR": str(data.resolve()),
            "COPILOT_ANSWER_MODE": "extractive",
            "COPILOT_RETRIEVAL_BACKEND": "tfidf",
        },
        stderr,
    )


def assets_session(actor: str, data: Path, database_url: str, *, stderr: TextIO):
    return _session(
        "copilot.mcp_servers.assets",
        {
            "COPILOT_ACTOR": actor,
            "COPILOT_DATA_DIR": str(data.resolve()),
            "COPILOT_ASSETS_DATABASE_URL": database_url,
        },
        stderr,
    )
