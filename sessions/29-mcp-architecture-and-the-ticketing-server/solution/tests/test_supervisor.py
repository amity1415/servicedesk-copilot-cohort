import os
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from copilot.api.app import create_app

DATA = Path(os.environ.get("COHORT_DATA_DIR", "data"))
PATH = "/agents/supervisor"


def test_diagnostics_cannot_dispatch_ticket_creation(tmp_path):
    def propose_write(_query, _events):
        return {"tool": "create_ticket", "arguments": {}}

    app = create_app(
        DATA, tmp_path / "state.sqlite3", {"employee": "E1166"}, diagnostic_decision=propose_write
    )
    request = {"question": "My laptop is slow", "thread_id": "supervised-laptop"}
    with (
        TestClient(app) as api,
        patch("copilot.tools.service_desk.ServiceDeskTools.execute") as run,
    ):
        assert api.post(PATH, json=request).status_code == 401
        response = api.post(PATH, json=request, headers={"Authorization": "Bearer employee"})
        response.raise_for_status()
        report = response.json()
        assert report["specialist"] == "diagnostics"
        assert report["status"] == "blocked"
        assert report["events"] == [
            {"step": 0, "tool": "create_ticket", "arguments": {}, "outcome": "denied"}
        ]
        run.assert_not_called()
