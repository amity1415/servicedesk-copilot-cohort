"""Keep bounded, structured conversation context apart from workflow checkpoints."""

import json
import re
import sqlite3
from contextlib import closing

TOPICS = ("vpn", "password", "laptop", "ticket", "onboarding", "access", "licence", "wifi")
PREFERENCES = {
    "detail": {"concise", "guided"},
    "format": {"steps", "summary"},
    "last_issue": set(TOPICS),
}
CONTEXT_BUDGET = 96


class EmployeeMemory:
    def __init__(self, path):
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)
        with closing(self.connect()) as db, db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS employee_preferences (
                    employee TEXT PRIMARY KEY, data TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS thread_context (
                    employee TEXT NOT NULL, thread TEXT NOT NULL, topics TEXT NOT NULL,
                    omitted INTEGER NOT NULL, PRIMARY KEY(employee,thread)
                );
            """)

    def connect(self):
        return sqlite3.connect(self.path, timeout=30)

    def observe(self, employee, thread, question):
        words = set(re.findall(r"[a-z]+", question.casefold()))
        topic = next((name for name in TOPICS if name in words), "other")
        with closing(self.connect()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            existing = db.execute(
                "SELECT topics,omitted FROM thread_context WHERE employee=? AND thread=?",
                (employee, thread),
            ).fetchone()
            topics, omitted = (json.loads(existing[0]), existing[1]) if existing else ([], 0)
            topics.append(topic)
            # ASCII byte count is a conservative upper bound for a byte-based BPE tokenizer.
            while len(" ".join(topics).encode("ascii")) > CONTEXT_BUDGET:
                topics.pop(0)
                omitted += 1
            db.execute(
                "INSERT INTO thread_context VALUES (?,?,?,?) "
                "ON CONFLICT(employee,thread) DO UPDATE SET "
                "topics=excluded.topics, omitted=excluded.omitted",
                (employee, thread, json.dumps(topics), omitted),
            )

    def preferences(self, employee, values=None):
        with closing(self.connect()) as db, db:
            if values is not None:
                if not values or any(
                    key not in PREFERENCES
                    or not isinstance(value, str)
                    or value not in PREFERENCES[key]
                    for key, value in values.items()
                ):
                    raise ValueError(
                        "Only approved preferences and issue topics may be remembered."
                    )
                db.execute(
                    "INSERT INTO employee_preferences VALUES (?,?) "
                    "ON CONFLICT(employee) DO UPDATE SET data=excluded.data",
                    (employee, json.dumps(values)),
                )
            row = db.execute(
                "SELECT data FROM employee_preferences WHERE employee=?", (employee,)
            ).fetchone()
        return json.loads(row[0]) if row else {}

    def context(self, employee, thread):
        with closing(self.connect()) as db:
            row = db.execute(
                "SELECT topics,omitted FROM thread_context WHERE employee=? AND thread=?",
                (employee, thread),
            ).fetchone()
            saved = db.execute(
                "SELECT data FROM employee_preferences WHERE employee=?", (employee,)
            ).fetchone()
        topics, omitted = (json.loads(row[0]), row[1]) if row else ([], 0)
        return {
            "topics": topics,
            "omitted": omitted,
            "topic_token_upper_bound": len(" ".join(topics).encode("ascii")),
            "topic_token_budget": CONTEXT_BUDGET,
            "preferences": json.loads(saved[0]) if saved else {},
        }

    def delete(self, employee):
        with closing(self.connect()) as db, db:
            db.execute("DELETE FROM employee_preferences WHERE employee=?", (employee,))
            db.execute("DELETE FROM thread_context WHERE employee=?", (employee,))
