from pathlib import Path

from copilot.agents.verify_reflection import EXPECTED, QUERY, ScriptedReviewer
from copilot.rag.reflection import reflect
from copilot.rag.service import VectorRag


def test_policy_and_procedure_reflection_retries_unsupported_draft():
    import os

    root = Path(__file__).parents[1]
    data = Path(os.getenv("COHORT_DATA_DIR", str(root / "data")))
    result = reflect(
        VectorRag.configured(data), QUERY, "employee", "macos", "EMEA", ScriptedReviewer()
    )
    assert {row["document_id"] for row in result["citations"]} == EXPECTED
    assert [row["outcome"] for row in result["attempts"]] == ["unsupported_citation", "supported"]
    assert result["model_calls"] == 3
    assert "Bypass" not in result["answer"]
