"""Expose cumulative RAG and password-reset intake over authenticated HTTP."""

from __future__ import annotations

import csv
from dataclasses import dataclass, field
from pathlib import Path
from threading import Lock

from fastapi import Depends, FastAPI, HTTPException

from copilot.agents.checkpointed_diagnostics import CheckpointedDiagnostics
from copilot.agents.diagnostics import run_diagnostics
from copilot.agents.employee_memory import EmployeeMemory
from copilot.agents.onboarding_plan import OnboardingPlanner
from copilot.api.approvals import register_approvals
from copilot.api.diagnostic_graph import register_graph
from copilot.api.employee_memory import register_memory
from copilot.api.handoffs import register_handoffs
from copilot.api.http import (
    ASK_RESPONSES,
    Answer,
    Ask,
    Health,
    IngestResult,
    completed_result,
    configured_tokens,
    identify_with,
    register_http,
)
from copilot.api.onboarding_plan import register_onboarding
from copilot.api.reflection import register_reflection
from copilot.api.supervisor import register_supervisor
from copilot.api.tools import register_tools
from copilot.config import get_settings
from copilot.guardrails.checks import blocked_prompt, suspicious
from copilot.rag.grounded import MODE as GROUNDED_MODE
from copilot.rag.grounded import configured_rag
from copilot.rag.pipeline import ingest
from copilot.rag.query import rewrite
from copilot.tools.directory import Directory
from copilot.tools.password_reset import asks_for_password_reset, open_password_reset_ticket
from copilot.tools.runtime import Runtime, finance_access, is_finance_access
from copilot.tools.service_desk import ServiceDeskTools
from copilot.tools.ticketing import TicketingClient


@dataclass
class Conversation:
    actor: str
    previous: str = ""
    lock: Lock = field(default_factory=Lock)


def create_app(
    data: Path = Path("data"),
    state: Path = Path(".work/runtime.sqlite3"),
    tokens: dict[str, str] | None = None,
    ticketing: TicketingClient | None = None,
    *,
    diagnostic_decision=None,
    diagnostic_max_steps: int = 6,
    diagnostic_database_url: str | None = None,
    graph_interrupt_after_tool: bool = False,
    onboarding_account=None,
    reflection_client=None,
) -> FastAPI:
    configured = configured_tokens(tokens)
    if isinstance(ticketing, TicketingClient) and ticketing.intent_database is None:
        ticketing.intent_database = state
    reference = data / "db/csv"
    with (reference / "employees.csv").open(encoding="utf-8", newline="") as stream:
        employees = {row["employee_id"]: row for row in csv.DictReader(stream)}
    if not employees.keys() >= set(configured.values()):
        raise ValueError("COPILOT_AUTH_TOKENS contains an unknown employee ID")
    primary_os = {}
    with (reference / "devices.csv").open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            primary_os.setdefault(row["assigned_to"], row["os"])

    rag = configured_rag(data)
    threads: dict[str, Conversation] = {}
    threads_lock = Lock()
    ingestion_lock = Lock()
    app = FastAPI(title="Larkhaven Copilot", version="0.2.0")
    identify = identify_with(configured)
    register_http(app)
    runtime = Runtime(state, data)
    register_approvals(app, runtime, identify)
    tools = ServiceDeskTools(Directory(data), rag, ticketing)
    register_tools(app, tools, identify)
    register_supervisor(
        app,
        runtime,
        tools,
        identify,
        diagnostic_decision=diagnostic_decision,
        diagnostic_max_steps=diagnostic_max_steps,
    )
    planner = OnboardingPlanner(state, data, onboarding_account)
    register_onboarding(app, planner, identify)
    register_handoffs(app, planner, identify)
    memory = EmployeeMemory(state)
    register_memory(app, memory, identify)
    register_reflection(app, rag, employees.__getitem__, identify, reflection_client)
    if diagnostic_database_url is not None:
        graph = CheckpointedDiagnostics(
            diagnostic_database_url, tools, interrupt_after_tool=graph_interrupt_after_tool
        )
        register_graph(app, graph, identify)

    @app.get("/health", response_model=Health)
    def health():
        return {"status": "ok", "mode": rag.mode, "documents": len(rag.chunks)}

    @app.post(
        "/ask", response_model=Answer, response_model_exclude_unset=True, responses=ASK_RESPONSES
    )
    def ask(body: Ask, actor: str = Depends(identify)):
        with threads_lock:
            if body.thread_id not in threads:
                threads[body.thread_id] = Conversation(actor)
            thread = threads[body.thread_id]
        if thread.actor != actor:
            raise PermissionError("thread belongs to another employee")

        if suspicious(body.question):
            return completed_result(blocked_prompt(), body.stream)
        memory.observe(actor, body.thread_id, body.question)
        employee = employees[actor]
        with thread.lock:
            if asks_for_password_reset(body.question):
                result = open_password_reset_ticket(actor, body.thread_id, ticketing)
                thread.previous = body.question
                return completed_result(result, body.stream)
            if is_finance_access(body.question):
                result = finance_access(runtime, actor, body.thread_id)
                return completed_result(result, body.stream)
            if "slow" in body.question.lower():
                result = run_diagnostics(
                    tools,
                    actor,
                    body.question,
                    decide=diagnostic_decision,
                    max_steps=diagnostic_max_steps,
                )
                thread.previous = body.question
                return completed_result(result, body.stream)
            query = rewrite(body.question, thread.previous)
            scope = body.question.lower()
            if "mac" not in scope and "windows" not in scope:
                scope = query.lower()
            os_name = (
                "macos"
                if "mac" in scope
                else "windows"
                if "windows" in scope
                else primary_os.get(actor)
            )
            result = rag.answer(
                query, role=employee["role"], os_name=os_name, region=employee["region"]
            )
            thread.previous = body.question
        status = (
            "abstained"
            if result.get("mode") == GROUNDED_MODE and result.get("abstained")
            else "answered"
        )
        result.update(status=status, steps=["search_kb"])
        return completed_result(result, body.stream)

    @app.post("/ingest", response_model=IngestResult)
    def ingest_documents(actor: str = Depends(identify)):
        if employees[actor]["role"] != "admin":
            raise HTTPException(403, "ingestion requires admin")
        with ingestion_lock:
            return ingest(data, state.parent / "documents.json")

    return app


def production_app() -> FastAPI:
    settings = get_settings()
    ticketing = TicketingClient(
        settings.ticketing_base_url, settings.ticketing_api_key.get_secret_value()
    )
    return create_app(
        data=settings.data_dir,
        ticketing=ticketing,
        diagnostic_database_url=settings.database_url.get_secret_value()
        if settings.postgres_diagnostics_enabled
        else None,
    )
