import httpx
import pytest

from copilot.tools.ticket_retry import RetryBudget, TicketRetryExhausted
from copilot.tools.ticketing import TicketDraft, TicketingClient


def test_rate_limited_retry_respects_deadline_and_stable_intent(tmp_path):
    seen = []

    def respond(request):
        seen.append(request.headers["Idempotency-Key"])
        return httpx.Response(429, headers={"Retry-After": "30"})

    ticketing = TicketingClient(
        "http://ticketing.invalid",
        "test-only",
        transport=httpx.MockTransport(respond),
        retry_budget=RetryBudget(deadline_s=1, backoff_s=0.01),
    )
    ticketing.intent_database = tmp_path / "state.sqlite3"
    draft = TicketDraft(
        category="Access & Identity",
        priority="P3",
        summary="Password reset request",
        steps_tried=["Requested assistance"],
        asset="not applicable",
        assignment_group="Identity & Access",
    )
    with pytest.raises(TicketRetryExhausted) as failure:
        ticketing.create("E1062", draft, "stable-key")
    assert failure.value.details["attempts"] == 1
    assert failure.value.details["category"] == "rate_limited"
    assert seen == ["stable-key"]
    with pytest.raises(ValueError, match="Retry arguments"):
        ticketing.create("E1062", draft.model_copy(update={"summary": "Changed"}), "stable-key")
    assert seen == ["stable-key"]
