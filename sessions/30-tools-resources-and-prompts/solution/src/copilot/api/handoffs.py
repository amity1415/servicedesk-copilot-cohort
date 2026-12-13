"""Authenticated onboarding lead and analyst queue endpoints."""

from fastapi import Depends, HTTPException
from pydantic import ConfigDict

from copilot.agents.handoffs import Handoff, Handoffs
from copilot.api.onboarding_plan import AdvanceInput


class HandoffInput(AdvanceInput):
    model_config = ConfigDict(extra="forbid")


def register_handoffs(app, planner, identify):
    handoffs = Handoffs(planner)

    @app.post("/onboarding/plans/{plan_id}/handoff", response_model=Handoff)
    def advance_handoff(plan_id: str, body: HandoffInput, actor: str = Depends(identify)):
        try:
            return handoffs.advance(actor, plan_id, retry=body.retry)
        except KeyError as error:
            raise HTTPException(404, "Onboarding plan not found.") from error
        except ValueError as error:
            raise HTTPException(409, str(error)) from error

    @app.get("/onboarding/analyst-queue", response_model=list[Handoff])
    def analyst_queue(actor: str = Depends(identify)):
        return handoffs.pending(actor)
