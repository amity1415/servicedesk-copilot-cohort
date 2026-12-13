import os
from pathlib import Path

import pytest

from copilot.mcp_servers.verify_ticketing import verify

DATA = Path(os.environ.get("COHORT_DATA_DIR", "data"))


def test_sdk_stdio_replays_ticket_with_authenticated_requester(tmp_path):
    pytest.importorskip("mcp")
    result = verify(DATA, tmp_path / "state.sqlite3")
    assert result["stored_common_fields"]["requester_id"] == "E1261"
    assert result["stdio_replay_after_restart"]
    assert result["cross_transport_replay"]
    assert result["ticket_count_delta"] == 2
