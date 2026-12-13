"""Authenticated approval routes shared with the cumulative course."""

import os

from fastapi import Depends, HTTPException
from pydantic import BaseModel


class Decision(BaseModel):
    decision: str


def register_approvals(app, runtime, identify, remote_tools=None):
    @app.get("/approvals")
    def approvals(actor: str = Depends(identify)):
        with runtime.connect() as db:
            return [
                dict(r)
                for r in db.execute(
                    "SELECT * FROM requests WHERE (approver=? OR data_owner=?) "
                    "AND status='pending'",
                    (actor, actor),
                )
            ]

    @app.post("/approvals/{request_id}")
    def decide(request_id: int, body: Decision, actor: str = Depends(identify)):
        try:
            if remote_tools is not None and os.getenv("COPILOT_TRANSPORT", "direct") == "mcp":
                return remote_tools(actor).call(
                    "ticketing",
                    "decide_access",
                    {"request_id": request_id, "decision": body.decision},
                )
            return runtime.decide(actor, request_id, body.decision)
        except (KeyError, ValueError) as exc:
            raise HTTPException(409, str(exc)) from exc

    @app.post("/approvals/{request_id}/fulfil")
    def fulfil(request_id: int, actor: str = Depends(identify)):
        if remote_tools is not None and os.getenv("COPILOT_TRANSPORT", "direct") == "mcp":
            return remote_tools(actor).call(
                "ticketing", "fulfil_access", {"request_id": request_id}
            )
        try:
            return runtime.fulfil(actor, request_id)
        except ValueError as exc:
            raise HTTPException(409, str(exc)) from exc
