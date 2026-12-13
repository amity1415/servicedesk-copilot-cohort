"""Bound ticket creation attempts and preserve identity across ambiguous writes."""

import hashlib
import json
import math
import sqlite3
import time
from contextlib import closing
from dataclasses import dataclass
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime

import httpx

RETRYABLE_STATUS = {429, 502, 503, 504}


@dataclass(frozen=True)
class RetryBudget:
    attempts: int = 3
    deadline_s: float = 12
    request_timeout_s: float = 5
    backoff_s: float = 0.1

    def __post_init__(self):
        if not 1 <= self.attempts <= 3 or not all(
            math.isfinite(item) and item > 0
            for item in (self.deadline_s, self.request_timeout_s, self.backoff_s)
        ):
            raise ValueError("Invalid ticket retry budget")


class TicketIntentConflict(ValueError):
    """A durable idempotency key cannot be used for a different payload."""


class TicketRetryExhausted(httpx.HTTPError):
    def __init__(self, category, attempts, write_may_have_committed):
        super().__init__("Ticket retry budget exhausted; escalation required")
        self.details = {
            "category": category,
            "attempts": attempts,
            "write_may_have_committed": write_may_have_committed,
            "next_action": "escalate",
        }


def persist_intent(database, key, body):
    if not isinstance(key, str) or not key.strip() or len(key) > 128:
        raise ValueError("A stable ticket idempotency key is required.")
    if database is None:
        return
    fingerprint = hashlib.sha256(
        json.dumps(body, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    database.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(database, timeout=5)) as db, db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS ticket_intents (
                key TEXT PRIMARY KEY, payload_sha256 TEXT NOT NULL
            )
        """)
        db.execute("INSERT OR IGNORE INTO ticket_intents VALUES (?,?)", (key, fingerprint))
        if db.execute(
            "SELECT payload_sha256 FROM ticket_intents WHERE key=?", (key,)
        ).fetchone() != (fingerprint,):
            raise TicketIntentConflict("Retry arguments differ from the original ticket intent.")


def retry_after(header):
    if not header:
        return 0
    if header.isascii() and header.isdecimal() and len(header) <= 9:
        return int(header)
    try:
        timestamp = parsedate_to_datetime(header)
        if timestamp.tzinfo is None:
            return 0
        return max(0, (timestamp - datetime.now(UTC)).total_seconds())
    except (TypeError, ValueError, OverflowError):
        return 0


def create_ticket_with_retry(client, body, headers, budget):
    deadline = time.monotonic() + budget.deadline_s
    attempted = 0
    uncertain = False
    category = "deadline"
    for attempt in range(budget.attempts):
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            break
        attempted += 1
        wait = budget.backoff_s * 2**attempt
        try:
            response = client.post(
                "/tickets",
                json=body,
                headers=headers,
                timeout=min(budget.request_timeout_s, remaining),
            )
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as error:
            status = error.response.status_code
            if status not in RETRYABLE_STATUS:
                if uncertain:
                    raise TicketRetryExhausted("retry_rejected", attempted, True) from error
                raise
            category = "rate_limited" if status == 429 else "transient_http"
            uncertain |= status in {502, 504}
            wait = max(wait, retry_after(error.response.headers.get("Retry-After")))
        except (httpx.TimeoutException, httpx.NetworkError):
            category = "transport"
            uncertain = True
        if attempted == budget.attempts or time.monotonic() + wait >= deadline:
            break
        time.sleep(wait)
    raise TicketRetryExhausted(category, attempted, uncertain)
