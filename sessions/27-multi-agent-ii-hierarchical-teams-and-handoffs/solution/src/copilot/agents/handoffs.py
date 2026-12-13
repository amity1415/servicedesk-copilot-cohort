"""Build and persist typed onboarding handoffs from authoritative planner evidence."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from copilot.agents.onboarding_plan import DEPENDENCIES, OnboardingPlanner

StepName = Literal["hr", "account", "laptop", "licences", "access"]
TEAM = {
    "hr": "hr",
    "account": "identity",
    "laptop": "workplace",
    "licences": "licensing",
    "access": "access-review",
}


class StepEvidence(BaseModel):
    model_config = ConfigDict(extra="forbid")
    step: StepName
    team: Literal["hr", "identity", "workplace", "licensing", "access-review"]
    reference: str = Field(min_length=1)


class UnresolvedStep(BaseModel):
    model_config = ConfigDict(extra="forbid")
    step: StepName
    reason: Literal["missing_prerequisite", "missing_evidence", "step_incomplete"]
    waiting_for: list[StepName]


class Handoff(BaseModel):
    model_config = ConfigDict(extra="forbid")
    correlation_id: str
    candidate_id: str
    destination: Literal["analyst", "onboarding-lead"]
    status: Literal["needs_evidence", "ready"]
    evidence: list[StepEvidence]
    unresolved: list[UnresolvedStep]


def summarize(plan: dict) -> Handoff:
    verified = {}
    unresolved = []
    for step, parents in DEPENDENCIES.items():
        row = plan["steps"].get(step, {})
        evidence = row.get("evidence", {})
        missing = [parent for parent in parents if parent not in verified]
        ref = (
            "seeded HR record"
            if step == "hr" and evidence.get("verified") is True
            else evidence.get("work_item")
            if step != "hr"
            else None
        )
        if missing:
            reason = "missing_prerequisite"
        elif row.get("status") != "completed":
            reason = "step_incomplete"
        elif not isinstance(ref, str) or not ref.strip():
            reason = "missing_evidence"
        else:
            verified[step] = StepEvidence(step=step, team=TEAM[step], reference=ref)
            continue
        unresolved.append(UnresolvedStep(step=step, reason=reason, waiting_for=missing))
    return Handoff(
        correlation_id=plan["id"],
        candidate_id=plan["candidate_id"],
        destination="analyst" if unresolved else "onboarding-lead",
        status="needs_evidence" if unresolved else "ready",
        evidence=list(verified.values()),
        unresolved=unresolved,
    )


class Handoffs:
    def __init__(self, planner: OnboardingPlanner):
        self.planner = planner
        with planner.connect() as db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS onboarding_handoffs (
                    correlation_id TEXT PRIMARY KEY, status TEXT NOT NULL, summary TEXT NOT NULL
                )
            """)

    def advance(self, actor: str, plan_id: str, *, retry: bool = False) -> Handoff:
        def persist(db, plan):
            result = summarize(plan)
            db.execute(
                "INSERT INTO onboarding_handoffs VALUES (?,?,?) "
                "ON CONFLICT(correlation_id) DO UPDATE SET "
                "status=excluded.status, summary=excluded.summary",
                (result.correlation_id, result.status, result.model_dump_json()),
            )

        plan = self.planner.advance(actor, plan_id, retry=retry, on_advance=persist)
        return summarize(plan)

    def pending(self, actor: str) -> list[Handoff]:
        if self.planner.directory.employee(actor)["role"] not in {"analyst", "admin"}:
            raise PermissionError("The onboarding queue requires an operator role.")
        with self.planner.connect() as db:
            return [
                Handoff.model_validate_json(row["summary"])
                for row in db.execute(
                    "SELECT summary FROM onboarding_handoffs "
                    "WHERE status='needs_evidence' ORDER BY correlation_id"
                )
            ]
