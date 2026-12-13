"""Route scoped service-desk requests through capability-limited specialists."""

from collections.abc import Callable

from copilot.agents.diagnostics import run_diagnostics
from copilot.agents.react import run_loop
from copilot.guardrails.checks import suspicious
from copilot.rag.grounded import MODE as GROUNDED_MODE
from copilot.tools.runtime import finance_access, is_finance_access
from copilot.tools.service_desk import ServiceDeskTools


def _dispatch(role: str, tool: str, operation: Callable, question: str) -> dict:
    def decide(_question, events):
        if not events:
            return {"tool": tool}
        return {"answer": events[-1]["observation"]["answer"]}

    outcome = run_loop(decide, {tool: operation}, question, role=role, max_steps=2)
    if outcome["status"] != "answered":
        return {"answer": "A service desk analyst needs to review this request.", **outcome}
    return outcome["events"][0]["observation"]


def supervise(
    tools: ServiceDeskTools,
    runtime,
    actor: str,
    question: str,
    thread: str,
    *,
    diagnostic_decision=None,
    diagnostic_max_steps: int = 6,
) -> dict:
    if suspicious(question):
        return {"answer": "This request is blocked.", "status": "blocked", "steps": []}
    if is_finance_access(question):
        role = "fulfilment"
        result = _dispatch(
            role, "request_access", lambda: finance_access(runtime, actor, thread), question
        )
    elif "slow" in question.casefold():
        role = "diagnostics"
        result = run_diagnostics(
            tools, actor, question, decide=diagnostic_decision, max_steps=diagnostic_max_steps
        )
    else:
        role = "knowledge"
        lower = question.casefold()
        os_name = next(
            (name for clue, name in (("mac", "macos"), ("windows", "windows")) if clue in lower),
            None,
        )
        if os_name is None:
            assets = tools.directory.assets(actor, actor)
            os_name = assets[0]["os"] if assets else None

        def search():
            result = tools.execute(actor, "search_kb", {"query": question, "os_name": os_name})
            abstained = result.get("mode") == GROUNDED_MODE and result.get("abstained")
            return {
                **result,
                "status": "abstained" if abstained else "answered",
                "steps": ["search_kb"],
            }

        result = _dispatch(role, "search_kb", search, question)
    return {**result, "specialist": role}
