import asyncio
import os
from pathlib import Path

import pytest

from copilot.mcp_servers.verify_documents import verify

DATA = Path(os.environ.get("COHORT_DATA_DIR", "data"))


def test_document_primitives_preserve_employee_and_analyst_visibility():
    pytest.importorskip("mcp")
    report = asyncio.run(verify(DATA))
    assert report["employee_resource"]["id"] == "KB-1017"
    assert report["analyst_resource"]["id"] == "KB-1101"
    assert all(report["denied_resources"].values())
