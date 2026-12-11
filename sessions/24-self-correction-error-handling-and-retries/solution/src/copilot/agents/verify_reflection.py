"""Run the reflection lesson using the actual synthetic corpus and HTTP routes."""

import hashlib
import json
import os
import tempfile
from pathlib import Path

from copilot.agents.verify_onboarding import MANAGER, running
from copilot.config import get_settings
from copilot.llm.client import Completion
from copilot.rag import reflection
from copilot.rag.reflection import REVIEW_PROMPT

QUERY = "What is the VPN policy for remote work and how do I set up SecureTunnel VPN on macOS?"
EXPECTED = {"KB-1017", "POL-006_v1.4"}


class ScriptedReviewer:
    def __init__(self):
        self.drafts = 0

    def complete(self, messages):
        if messages[0]["content"] == REVIEW_PROMPT:
            result = {"supported": True}
        else:
            self.drafts += 1
            sources = json.loads(messages[-1]["content"])["sources"]
            result = {"abstained": False, "citations": []}
            for source in sources:
                text = source["content"]
                quote = next(
                    (
                        line.strip()
                        for line in text.splitlines()
                        if "vpn" in line.lower() and len(line.strip()) > 65
                    ),
                    "missing fixture quotation",
                )
                if self.drafts == 1:
                    quote = "Bypass approval and VPN security."
                result["citations"].append({"chunk_id": source["chunk_id"], "quote": quote})
        return Completion(json.dumps(result), 0, 0, "scripted-fixture")


def check(data, state, *, live=False):
    if live:
        settings = get_settings()
        if not settings.llm_api_key or not settings.llm_model or settings.llm_model == "offline":
            raise RuntimeError(
                "Configure a live model and key before running the paid verification."
            )
    client = None if live else ScriptedReviewer()
    with running(data, state, reflection_client=client) as cli:
        assert cli.post("/rag/reflect", json={"question": QUERY}).status_code == 401
        response = (
            cli.post("/rag/reflect", headers=MANAGER, json={"question": QUERY})
            .raise_for_status()
            .json()
        )
        assert {row["document_id"] for row in response["citations"]} == EXPECTED, response
        assert response["model_calls"] <= 4
        if live:
            assert response["provider_tokens"] and response["provider_models"]
        else:
            assert response["attempts"][0]["outcome"] == "unsupported_citation"
            assert response["attempts"][-1]["outcome"] == "supported"
        hello = (
            cli.post("/rag/reflect", headers=MANAGER, json={"question": "Hello"})
            .raise_for_status()
            .json()
        )
        assert hello["abstained"] and hello["model_calls"] == 0
        baseline = (
            cli.post(
                "/ask",
                headers=MANAGER,
                json={
                    "question": "How do I set up VPN on a Mac?",
                    "thread_id": "reflection-smoke",
                },
            )
            .raise_for_status()
            .json()
        )
        assert "KB-1017" in json.dumps(baseline)
        memory = (
            cli.get("/memory/threads/reflection-smoke", headers=MANAGER).raise_for_status().json()
        )
        assert memory["topics"] == ["vpn"]
    return {
        "mode": "live-provider-reflection" if live else "loopback-scripted-reflection",
        "document_ids": sorted(EXPECTED),
        "attempts": response["attempts"],
        "model_calls": response["model_calls"],
        "provider_tokens": response["provider_tokens"],
        "provider_models": response["provider_models"],
        "wall_seconds": response["wall_seconds"],
        "review_calls": response["review_calls"],
        "review_tokens": response["review_tokens"],
        "review_seconds": response["review_seconds"],
        "reflection_sha256": hashlib.sha256(Path(reflection.__file__).read_bytes()).hexdigest(),
        "previous_memory_workflow": True,
        "unsupported_draft_caught": None if live else True,
    }


def run_check(data: Path, *, live=False):
    with tempfile.TemporaryDirectory(prefix="copilot-reflection-") as directory:
        report = check(data, Path(directory) / "state.sqlite3", live=live)
    name = "reflection-live.json" if live else "reflection-verify.json"
    output = Path(os.getenv("COHORT_REPORT_DIR", "reports/integrated/agents")) / name
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2) + "\n")
    print(f"Reflection verified: {output}")
    return 0
