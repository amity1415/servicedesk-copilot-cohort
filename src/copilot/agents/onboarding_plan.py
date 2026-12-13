"""Persist and execute the synthetic onboarding dependency plan."""

import csv
import json
import sqlite3
from contextlib import contextmanager
from datetime import date
from uuid import uuid4

from copilot.agents.planning import Step, validate
from copilot.tools.directory import Directory

DEPENDENCIES = {
    "hr": [],
    "account": ["hr"],
    "laptop": ["account"],
    "licences": ["account"],
    "access": ["account", "licences"],
}


class OnboardingPlanner:
    def __init__(self, state, data, provision_account=None):
        self.state = state
        self.directory = Directory(data)
        state.parent.mkdir(parents=True, exist_ok=True)
        self.provision_account = provision_account or (
            lambda candidate: {"work_item": f"{candidate}-account"}
        )
        with self.connect() as db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS onboarding_plans (
                    id TEXT PRIMARY KEY, owner TEXT NOT NULL, candidate TEXT NOT NULL,
                    start_date TEXT NOT NULL, payload TEXT NOT NULL,
                    UNIQUE(owner, candidate, start_date)
                )
            """)

    @contextmanager
    def connect(self):
        db = sqlite3.connect(self.state, timeout=30)
        db.row_factory = sqlite3.Row
        try:
            with db:
                yield db
        finally:
            db.close()

    def candidate(self, actor, candidate_id, start_date):
        records = json.loads((self.directory.data / "hr/pending_joiners.json").read_text())
        candidate = next((row for row in records if row["candidate_id"] == candidate_id), None)
        if candidate is None or candidate["manager_id"] != actor:
            raise PermissionError("Onboarding plans are scoped to the hiring manager.")
        if date.fromisoformat(start_date).isoformat() != start_date:
            raise ValueError("Use an explicit YYYY-MM-DD start date.")
        if candidate["start_date"] != start_date:
            raise ValueError("Start date does not match the HR record.")
        return candidate

    def create(self, actor, candidate_id, start_date):
        self.candidate(actor, candidate_id, start_date)
        steps = {
            step: {"depends_on": dependencies, "status": "pending", "attempts": 0, "evidence": {}}
            for step, dependencies in DEPENDENCIES.items()
        }
        validate([Step(step, dependencies) for step, dependencies in DEPENDENCIES.items()])
        plan = {
            "id": uuid4().hex,
            "candidate_id": candidate_id,
            "start_date": start_date,
            "status": "pending",
            "steps": steps,
            "trace": [],
        }
        with self.connect() as db:
            db.execute(
                "INSERT OR IGNORE INTO onboarding_plans VALUES (?,?,?,?,?)",
                (plan["id"], actor, candidate_id, start_date, json.dumps(plan)),
            )
            row = db.execute(
                "SELECT payload FROM onboarding_plans "
                "WHERE owner=? AND candidate=? AND start_date=?",
                (actor, candidate_id, start_date),
            ).fetchone()
            return json.loads(row["payload"])

    @staticmethod
    def scoped_plan(db, actor, plan_id):
        row = db.execute(
            "SELECT payload FROM onboarding_plans WHERE id=? AND owner=?", (plan_id, actor)
        ).fetchone()
        if row is None:
            raise KeyError("Onboarding plan not found.")
        return json.loads(row["payload"])

    def load(self, actor, plan_id):
        with self.connect() as db:
            return self.scoped_plan(db, actor, plan_id)

    def profile(self, candidate):
        data = self.directory.data / "db/csv"
        with (data / "role_profiles.csv").open(encoding="utf-8", newline="") as stream:
            profile = next(
                (r for r in csv.DictReader(stream) if r["profile_id"] == candidate["role_profile"]),
                None,
            )
        if profile is None or profile["laptop_type"] != candidate["laptop_type"]:
            raise ValueError("HR and role profile data disagree on the device.")
        with (data / "role_profile_apps.csv").open(encoding="utf-8", newline="") as stream:
            apps = sorted(
                {
                    row["app_id"]
                    for row in csv.DictReader(stream)
                    if row["profile_id"] == profile["profile_id"]
                }
            )
        catalogue = {row["app_id"]: row for row in self.directory.rows("software_catalogue")}
        if not apps or not all(app in catalogue for app in apps):
            raise ValueError("Role profile software is incomplete.")
        return profile["laptop_type"], apps

    def run_step(self, step, candidate):
        if step == "hr":
            if candidate["peoplehub_record"] != "complete" or candidate["missing_fields"]:
                raise ValueError("HR prerequisites are incomplete.")
            return {"source": "seeded HR record", "verified": True}
        candidate_id = candidate["candidate_id"]
        laptop, apps = self.profile(candidate)
        if step == "account":
            return self.provision_account(candidate_id)
        if step == "laptop":
            return {"work_item": f"{candidate_id}-laptop", "device_type": laptop}
        if step == "licences":
            return {"work_item": f"{candidate_id}-licences", "application_ids": apps}
        return {"work_item": f"{candidate_id}-access", "authorization": "manual review required"}

    def advance(self, actor, plan_id, *, retry=False, on_advance=None):
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            plan = self.scoped_plan(db, actor, plan_id)
            candidate = self.candidate(actor, plan["candidate_id"], plan["start_date"])
            steps, trace = plan["steps"], plan["trace"]
            if retry:
                if (
                    steps["account"]["status"] != "failed"
                    or steps["account"]["attempts"] != 1
                    or not steps["account"]["evidence"].get("retryable")
                ):
                    raise ValueError("No account retry is available.")
                trace.append({"event": "replan", "step": "account", "budget_remaining": 1})
                for entry in steps.values():
                    if entry["status"] in {"failed", "blocked"}:
                        entry["status"] = "pending"
            for step, entry in steps.items():
                if entry["status"] != "pending":
                    continue
                if any(steps[parent]["status"] != "completed" for parent in entry["depends_on"]):
                    entry["status"] = "blocked"
                    trace.append({"event": "blocked", "step": step})
                    continue
                entry["attempts"] += 1
                try:
                    entry["evidence"] = self.run_step(step, candidate)
                except TimeoutError:
                    entry.update(
                        status="failed",
                        evidence={"reason": "temporary account failure", "retryable": True},
                    )
                except ValueError as error:
                    entry.update(status="failed", evidence={"reason": str(error)})
                else:
                    entry["status"] = "completed"
                trace.append({"event": entry["status"], "step": step})
            plan["status"] = (
                "complete"
                if all(entry["status"] == "completed" for entry in steps.values())
                else "blocked"
            )
            db.execute(
                "UPDATE onboarding_plans SET payload=? WHERE id=?", (json.dumps(plan), plan_id)
            )
            if on_advance is not None:
                on_advance(db, plan)
            return plan
