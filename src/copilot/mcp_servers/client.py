"""Run authenticated SDK sessions over MCP Streamable HTTP."""

from contextlib import asynccontextmanager
from datetime import timedelta

import httpx


@asynccontextmanager
async def http_session(url: str, bearer: str, httpx_client_factory=None):
    from mcp import ClientSession
    from mcp.client.streamable_http import streamable_http_client

    factory = httpx_client_factory or httpx.AsyncClient
    async with (
        factory(
            headers={"Authorization": f"Bearer {bearer}"},
            timeout=httpx.Timeout(30, read=300),
            auth=None,
        ) as http,
        streamable_http_client(url, http_client=http) as (read, write, _),
        ClientSession(read, write, read_timeout_seconds=timedelta(seconds=30)) as session,
    ):
        await session.initialize()
        yield session


async def call(url: str, bearer: str, tool: str, arguments: dict):
    async with http_session(url, bearer) as session:
        return await session.call_tool(tool, arguments)
