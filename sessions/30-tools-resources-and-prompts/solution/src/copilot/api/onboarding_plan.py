"""Authenticated routes for the Session 21 synthetic onboarding plan."""

from fastapi import Depends, HTTPException
from pydantic import BaseModel


class PlanInput(BaseModel):
    candidate_id: str
    start_date: str


class AdvanceInput(BaseModel):
    retry: bool = False


def register_onboarding(app, planner, identify):
    @app.post("/onboarding/plans")
    def create(body: PlanInput, actor: str = Depends(identify)):
        try:
            return planner.create(actor, body.candidate_id, body.start_date)
        except PermissionError as error:
            raise HTTPException(403, str(error)) from error
        except ValueError as error:
            raise HTTPException(422, str(error)) from error

    @app.get("/onboarding/plans/{plan_id}")
    def read(plan_id: str, actor: str = Depends(identify)):
        try:
            return planner.load(actor, plan_id)
        except KeyError as error:
            raise HTTPException(404, "Onboarding plan not found.") from error

    @app.post("/onboarding/plans/{plan_id}/advance")
    def advance(plan_id: str, body: AdvanceInput, actor: str = Depends(identify)):
        try:
            return planner.advance(actor, plan_id, retry=body.retry)
        except KeyError as error:
            raise HTTPException(404, "Onboarding plan not found.") from error
        except PermissionError as error:
            raise HTTPException(403, str(error)) from error
        except ValueError as error:
            raise HTTPException(409, str(error)) from error
