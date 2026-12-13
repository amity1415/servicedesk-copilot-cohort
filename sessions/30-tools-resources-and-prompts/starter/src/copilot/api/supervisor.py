"""Expose the scoped supervisor alongside the single-workflow baseline."""

import os

from fastapi import Depends, HTTPException

from copilot.agents.supervisor import supervise
from copilot.api.http import ASK_RESPONSES, Answer, Ask, completed_result


def register_supervisor(
    app, runtime, tools, identify, *, diagnostic_decision=None, diagnostic_max_steps=6
):
    @app.post(
        "/agents/supervisor",
        response_model=Answer,
        response_model_exclude_unset=True,
        responses=ASK_RESPONSES,
    )
    def ask_specialist(body: Ask, actor: str = Depends(identify)):
        if os.getenv("COPILOT_TRANSPORT", "direct") != "direct":
            raise HTTPException(503, "The specialist lab requires direct transport")
        result = supervise(
            tools,
            runtime,
            actor,
            body.question,
            body.thread_id,
            diagnostic_decision=diagnostic_decision,
            diagnostic_max_steps=diagnostic_max_steps,
        )
        return completed_result(result, body.stream)
