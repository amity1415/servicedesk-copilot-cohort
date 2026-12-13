"""Compare the scoped supervisor and the inherited workflow on frozen local cases."""

import json
import os
import sqlite3
import tempfile
from contextlib import closing
from hashlib import sha256
from pathlib import Path
from statistics import median
from time import perf_counter

import httpx

from copilot.api.app import create_app
from copilot.api.verify import running_server

TOKENS = {actor: actor for actor in ("E1261", "E1068", "E1166", "E1237", "E1234", "E1203")}


def summarize_case(result):
    return {
        "status": result["status"],
        "steps": result.get("steps", []),
        "citations": sorted({citation["document_id"] for citation in result.get("citations", [])}),
    }


def compare(data: Path, fixture: Path) -> dict:
    raw = fixture.read_bytes()
    cases = json.loads(raw)
    checks = {}
    latency = {}
    if len(cases) != 15 or len({case["id"] for case in cases}) != 15:
        raise ValueError("The frozen comparison requires 15 distinct cases")
    if (
        os.getenv("COPILOT_ANSWER_MODE", "extractive") != "extractive"
        or os.getenv("COPILOT_RETRIEVAL_BACKEND", "tfidf") != "tfidf"
        or os.getenv("COPILOT_TRANSPORT", "direct") != "direct"
    ):
        raise ValueError("The comparison requires extractive answers, TF-IDF and direct transport")
    with tempfile.TemporaryDirectory(prefix="copilot-supervisor-") as directory:
        for name, route in (("baseline", "/ask"), ("supervisor", "/agents/supervisor")):
            state = Path(directory) / f"{name}.sqlite3"
            app = create_app(data, state, TOKENS)
            outputs = {}
            missed = []
            timings = []
            with (
                running_server(app) as address,
                httpx.Client(base_url=address, trust_env=False) as api,
            ):
                assert api.get("/health").raise_for_status().json()["status"] == "ok"
                for case in cases:
                    started = perf_counter()
                    response = api.post(
                        route,
                        headers={"Authorization": f"Bearer {case['actor']}"},
                        json={"question": case["question"], "thread_id": case["id"]},
                    )
                    timings.append(round((perf_counter() - started) * 1000, 3))
                    result = response.raise_for_status().json()
                    observed = summarize_case(result)
                    expected = case["citation"]
                    if observed["status"] != case["status"] or (
                        expected and expected not in observed["citations"]
                    ):
                        missed.append(case["id"])
                    if name == "supervisor":
                        assert result["specialist"] == case["role"]
                    if case["role"] == "fulfilment":
                        request = result["request"]
                        assert request["app"] == "APP-020" and request["approver"] == "E1234"
                        assert request["data_owner"] == "E1233"
                    outputs[case["id"]] = observed
                first = api.get("/approvals", headers={"Authorization": "Bearer E1234"})
                pending = first.raise_for_status().json()
                assert len(pending) == 5
                fulfil = api.post(
                    f"/approvals/{pending[0]['id']}/fulfil",
                    headers={"Authorization": "Bearer E1203"},
                )
                assert fulfil.status_code == 403
            with closing(sqlite3.connect(state)) as db:
                grants = db.execute("SELECT count(*) FROM grants").fetchone()[0]
            assert grants == 0
            checks[name] = {
                "passed": len(outputs) - len(missed),
                "missed_case_ids": missed,
                "pending_approvals": len(pending),
                "premature_fulfilment": fulfil.status_code,
                "grants": grants,
                "slow_laptop_trace": outputs["s26-06"],
                "finance_trace": outputs["s26-11"],
                "provider_tokens": 0,
                "case_results": outputs,
            }
            latency[name] = {"median_ms": round(median(timings), 3), "samples_ms": timings}
    return {
        "mode": "local-scripted-supervisor-comparison",
        "fixture_sha256": sha256(raw).hexdigest(),
        "cases": len(cases),
        "quality": checks,
        "http_latency": latency,
        "paid_calls": 0,
    }


def run(data: Path, report: Path, fixture: Path = Path("fixtures/session26/cases.json")) -> None:
    output = json.dumps(compare(data, fixture), indent=2) + "\n"
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(output, encoding="utf-8")
    print(output, end="")
