"""Verify runtime in both source trees, test, commit, then permit the next session.

Does not certify a live-model session using a mocked call. Existing code-ready
checkpoints are retained as history; verified completion is tracked separately.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
IDENTITY = ["-c", "user.name=Codex Course Builder", "-c", "user.email=codex-course@local.invalid"]


def git(*arguments):
    result = subprocess.run(
        [
            "git",
            "--git-dir=.git",
            "--work-tree=.",
            "-c",
            "core.fsmonitor=false",
            *IDENTITY,
            *arguments,
        ],
        cwd=ROOT,
        text=True,
        capture_output=True,
        check=True,
    )
    return result.stdout.strip()


def reviewed_evaluation_dataset(path):
    from copilot.rag.evaluation import load_cases

    path = path.resolve()
    original = ROOT / "evals/rag_golden.jsonl"
    if not path.is_relative_to(ROOT / "evals") or path == original or path.suffix != ".jsonl":
        raise RuntimeError("Save the reviewed dataset as a new JSON Lines file under evals/")
    raw = path.read_bytes()
    cases = load_cases(raw)
    draft = load_cases(original.read_bytes())
    identity = {(case.id, case.split, case.source_ticket) for case in cases}
    if identity != {(case.id, case.split, case.source_ticket) for case in draft}:
        raise RuntimeError("Review must preserve the case IDs, ticket provenance and frozen splits")
    if (
        any(case.review_status != "reviewed" for case in cases)
        or sum(not case.expected_articles for case in cases) < 10
    ):
        raise RuntimeError("Every label needs review, including at least ten unanswerable cases")
    return path, hashlib.sha256(raw).hexdigest()


def complete(
    number,
    *,
    live_report=None,
    human_review=None,
    evaluation_dataset=None,
    tool_evaluation=None,
    diagnostic_evaluation=None,
    reflection_evaluation=None,
):
    path = ROOT / "sessions/implementation_manifest.json"
    manifest = json.loads(path.read_text())
    item = next(row for row in manifest["sessions"] if row["session"] == number)
    if number > 1:
        previous = next(row for row in manifest["sessions"] if row["session"] == number - 1)
        if previous.get("completion_state") != "verified_committed":
            raise RuntimeError("Previous session is not verified and committed; cannot advance")
        git("cat-file", "-e", previous["completion_commit"] + "^{commit}")
    if item.get("completion_state") == "verified_committed":
        raise RuntimeError("This session already has a completion commit; do not rewrite it")
    if number == 4:
        # Offline source and tests exist, but the required live comparison is absent.
        item["completion_state"] = "pending_live_validation"
        item["completion_blocker"] = (
            "Live-model classification/summarization and measured comparison are not verified. "
            "A rotated local key, bounded live runner and explicit model/pricing are required."
        )
        path.write_text(json.dumps(manifest, indent=2) + "\n")
        git("add", "sessions/implementation_manifest.json")
        git("commit", "-m", "Keep session 04 pending until live acceptance is verified")
        print(item["completion_blocker"], flush=True)
        return 2
    if number == 14:
        if live_report is None or human_review is None:
            raise RuntimeError(item["completion_blocker"])
        from verify_grounded_live import read_review

        live_transcript, reviewed_transcript = read_review(live_report, human_review, ROOT)
    elif live_report is not None or human_review is not None:
        raise RuntimeError("Grounded live evidence applies to Session 14")
    evaluation_options = []
    if number == 15:
        if evaluation_dataset is None:
            raise RuntimeError(item["completion_blocker"])
        reviewed_path, dataset_digest = reviewed_evaluation_dataset(evaluation_dataset)
        evaluation_options = ["--dataset", str(reviewed_path)]
    elif evaluation_dataset is not None:
        raise RuntimeError("Reviewed RAG evaluation data applies to Session 15")
    if number == 18:
        if tool_evaluation is None:
            raise RuntimeError(item["completion_blocker"])
        from verify_tools_live import read_live_report

        tool_evidence = read_live_report(tool_evaluation)
    elif tool_evaluation is not None:
        raise RuntimeError("Live tool evaluation applies to Session 18")
    if number == 19:
        if diagnostic_evaluation is None:
            raise RuntimeError(item["completion_blocker"])
        from verify_react_live import read_live_report

        diagnostic_evidence = read_live_report(diagnostic_evaluation)
    elif diagnostic_evaluation is not None:
        raise RuntimeError("Live diagnostic evaluation applies to Session 19")
    if number == 23:
        if reflection_evaluation is None:
            raise RuntimeError(item["completion_blocker"])
        live_reflection = json.loads(reflection_evaluation.read_text(encoding="utf-8"))
        reflection_source = ROOT / "src/copilot/rag/reflection.py"
        if (
            live_reflection["mode"] != "live-provider-reflection"
            or live_reflection["document_ids"] != ["KB-1017", "POL-006_v1.4"]
            or not live_reflection["provider_models"]
            or not 2 <= live_reflection["model_calls"] <= 4
            or not live_reflection["review_tokens"]
            or not live_reflection["review_seconds"] > 0
            or live_reflection["attempts"][-1]["outcome"] != "supported"
            or live_reflection["reflection_sha256"]
            != hashlib.sha256(reflection_source.read_bytes()).hexdigest()
        ):
            raise RuntimeError("Session 23 requires measured reviewer usage on both sources")
    elif reflection_evaluation is not None:
        raise RuntimeError("Live reflection evidence applies to Session 23")
    if number not in {
        1,
        2,
        3,
        9,
        10,
        11,
        12,
        13,
        14,
        15,
        16,
        17,
        18,
        19,
        20,
        21,
        22,
        23,
        24,
        25,
        26,
        27,
        28,
        29,
        30,
        31,
    }:
        raise RuntimeError("No complete runtime-gate definition exists for this session yet")
    evidence_dir = ROOT / "sessions" / Path(item["solution"]).parts[1] / "verification"
    evidence_dir.mkdir(parents=True, exist_ok=True)
    logs = ROOT / "reports/completion" / f"session-{number:02d}"
    logs.mkdir(parents=True, exist_ok=True)
    environment = os.environ.copy()
    environment.update(
        PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
        OMP_NUM_THREADS="1",
        OPENBLAS_NUM_THREADS="1",
        MKL_NUM_THREADS="1",
    )
    for name in ("OPENAI_API_KEY", "COPILOT_LLM_API_KEY", "COPILOT_AUTH_TOKENS"):
        environment.pop(name, None)
    commands = [
        ("session-tests", ["scripts/session.py", "test", str(number)]),
        (
            "main-tests",
            ["-m", "pytest", "--tb=short", f"--basetemp=.work/pytest-gate-{uuid4().hex}"],
        ),
        ("lint", ["-m", "ruff", "check", "."]),
        ("format", ["-m", "ruff", "format", "--check", "."]),
        (
            "session-run",
            ["scripts/session.py", "run", str(number)]
            + (["--", "rag-evaluate", *evaluation_options] if number == 15 else []),
        ),
    ]
    runtime_command = {
        1: "tickets-stats",
        2: "train",
        3: "compare",
        9: "rag-embedding-compare",
        10: "rag-postgres-verify",
        11: "rag-metadata-verify",
        12: "rag-hybrid-compare",
        13: "rag-rerank-compare",
        14: "rag-grounded-verify",
        15: "rag-evaluate",
        16: "rag-http-verify",
        17: "workflow-verify",
        18: "tools-verify",
        19: "react-verify",
        20: "graph-verify",
        21: "plan-verify",
        22: "memory-verify",
        23: "reflection-verify",
        24: "retry-verify",
        25: "approval-verify",
        26: "supervisor-verify",
        27: "handoff-verify",
        28: "guardrails-verify",
        29: "mcp-ticketing-verify",
        30: "mcp-documents-verify",
        31: "mcp-transports-verify",
    }[number]
    commands.append(("main-run", ["-m", "copilot", runtime_command, *evaluation_options]))
    if number >= 9:
        starter = ["scripts/session.py", "test", str(number), "--variant", "starter"]
        commands.extend(
            [("starter-inherited", [*starter, "--previous-only"]), ("starter-new", starter)]
        )
    if number in {9, 10, 11, 12, 13, 14, 15}:
        runtime = ["scripts/verify_embedding_runtime.py"]
        if number == 10:
            runtime.append("--pgvector")
        if number == 11:
            runtime = ["scripts/verify_metadata_runtime.py"]
        if number == 12:
            runtime.append("--hybrid")
        if number == 13:
            runtime.append("--reranked")
            commands.append(("followup-http-runtime", ["scripts/verify_followup_runtime.py"]))
        if number in {14, 15}:
            runtime = ["scripts/verify_grounded_runtime.py"]
        commands.append(("main-http-runtime", runtime))
    if number in {16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31}:
        commands.append(("course-check", ["scripts/check_course.py"]))
    if number in {18, 19, 20}:
        commands.append(("mcp-contracts", ["scripts/snapshot_contracts.py"]))
    if number == 29:
        commands.extend(
            [
                ("mcp-contracts", ["scripts/snapshot_contracts.py"]),
                ("inherited-integrated-guardrails", ["-m", "copilot", "guardrails-verify"]),
                (
                    "inherited-standalone-guardrails",
                    ["scripts/session.py", "run", "29", "--", "guardrails-verify"],
                ),
            ]
        )
    if number == 30:
        commands.extend(
            [
                ("mcp-contracts", ["scripts/snapshot_contracts.py"]),
                ("inherited-integrated-ticketing", ["-m", "copilot", "mcp-ticketing-verify"]),
                (
                    "inherited-standalone-ticketing",
                    ["scripts/session.py", "run", "30", "--", "mcp-ticketing-verify"],
                ),
            ]
        )
    if number == 31:
        commands.append(("mcp-contracts", ["scripts/snapshot_contracts.py"]))
    if number == 3:
        pricing = [
            "token-report",
            "--encoding",
            "o200k_base",
            "--input-price-per-million",
            "0.4",
            "--output-price-per-million",
            "1.6",
        ]
        commands.extend(
            [
                ("session-token-run", ["scripts/session.py", "run", "3", "--", *pricing]),
                ("main-token-run", ["-m", "copilot", *pricing]),
            ]
        )
    results = []
    for label, arguments in commands:
        print(f"Session {number:02d}: {label}", flush=True)
        result = subprocess.run(
            [sys.executable, *arguments],
            cwd=ROOT,
            env=environment,
            capture_output=True,
            text=True,
            timeout=600,
        )
        output = (result.stdout or "") + (result.stderr or "")
        (logs / f"{label}.log").write_text(output, encoding="utf-8")
        expected_failure = label == "starter-new"
        failure_count = 2 if number in {18, 19, 25} else 1
        passed = (
            result.returncode == 1
            and re.search(rf"\b{failure_count} failed\b", output) is not None
            and item["new_tests"][0] in output
            if expected_failure
            else result.returncode == 0
        )
        results.append(
            {
                "name": label,
                "command": arguments,
                "exit_code": result.returncode,
                "expected_failure": expected_failure,
                "output_sha256": hashlib.sha256(output.encode()).hexdigest(),
            }
        )
        if not passed:
            message = f"{label} failed; inspect {logs.relative_to(ROOT)}"
            if number != 14:
                item["completion_state"] = "verification_failed"
                item["completion_blocker"] = message
                path.write_text(json.dumps(manifest, indent=2) + "\n")
            raise RuntimeError(message)
    # Validate outputs exist and reflect full corpus execution, not just a zero exit.
    if number in {2, 3}:
        main_report = json.loads((ROOT / "reports/integrated/ml.json").read_text())
        session_report = json.loads(
            (ROOT / f"reports/cohort/session-{number:02d}/solution/ml.json").read_text()
        )
        assert main_report["train"] + main_report["test"] == 5000
        assert session_report["train"] == main_report["train"]
        assert session_report["test"] == main_report["test"]
        assert set(session_report["models"]) == set(main_report["models"])
        assert main_report["group_overlap"] == session_report["group_overlap"] == 0
    evidence = {
        "session": number,
        "verified_at_utc": datetime.now(UTC).isoformat(),
        "source_state": git("rev-parse", "HEAD"),
        "checks": results,
        "runtime_scope": "actual session source and integrated main application",
        "paid_calls": 0,
    }
    if number == 3:
        main_tokens = json.loads((ROOT / "reports/integrated/tokens.json").read_text())
        session_tokens = json.loads(
            (ROOT / "reports/cohort/session-03/solution/tokens.json").read_text()
        )
        assert main_tokens["tickets"]["count"] == session_tokens["tickets"]["count"] == 5000
        assert main_tokens["identifier_examples"] == session_tokens["identifier_examples"]
        assert main_tokens["cost_estimate"] is not None
        evidence["forecast_pricing"] = {
            "scenario": "GPT-4.1-mini published unit-rate forecast, not model deployment selection",
            "input_usd_per_million": 0.4,
            "output_usd_per_million": 1.6,
            "encoding": "o200k_base",
            "output_tokens_assumed": 128,
            "source": "https://developers.openai.com/api/docs/models/gpt-4.1-mini",
            "checked_date": "2026-11-18",
            "actual_provider_cost": None,
            "limitations": "Request-text estimate excludes prompts, context and chat framing.",
        }
    if number == 9:
        main_rag = ROOT / "reports/integrated/rag"
        report = json.loads((main_rag / "rag-embedding-compare.json").read_text())
        cohort = json.loads(
            (ROOT / "reports/cohort/session-09/solution/rag-embedding-compare.json").read_text()
        )
        for integrated, standalone in zip(report["models"], cohort["models"], strict=True):
            if integrated["identity"] != standalone["identity"] or [
                row["retrieved"] for row in integrated["cases"]
            ] != [row["retrieved"] for row in standalone["cases"]]:
                raise RuntimeError("Integrated and standalone embedding results differ")
        evidence["comparison"] = report
        evidence["http_runtime"] = json.loads((main_rag / "embedding-runtime.json").read_text())
    if number == 10:
        main_rag = ROOT / "reports/integrated/rag"
        report = json.loads((main_rag / "rag-postgres-verify.json").read_text())
        checkpoint = ROOT / "reports/cohort/session-10/solution/rag-postgres-verify.json"
        cohort = json.loads(checkpoint.read_text())
        for field in (
            "published_chunks",
            "search_document_ids",
            "top5_overlap",
            "replaced_old_chunks",
            "withdrawn_chunks",
            "failed_replace_rolled_back",
        ):
            if report[field] != cohort[field]:
                raise RuntimeError(f"Integrated and standalone database results differ for {field}")
        evidence["postgres"] = report
        evidence["http_runtime"] = json.loads((main_rag / "postgres-runtime.json").read_text())
    if number == 11:
        main_rag = ROOT / "reports/integrated/rag"
        report = json.loads((main_rag / "rag-metadata-verify.json").read_text())
        checkpoint = ROOT / "reports/cohort/session-11/solution/rag-metadata-verify.json"
        if report != json.loads(checkpoint.read_text()):
            raise RuntimeError("Integrated and standalone metadata results differ")
        evidence["metadata"] = report
        evidence["http_runtime"] = json.loads((main_rag / "metadata-runtime.json").read_text())
    if number == 12:
        main_rag = ROOT / "reports/integrated/rag"
        report = json.loads((main_rag / "rag-hybrid-compare.json").read_text())
        checkpoint = ROOT / "reports/cohort/session-12/solution/rag-hybrid-compare.json"
        cohort = json.loads(checkpoint.read_text())
        for ranking in ("vector", "keyword", "hybrid"):
            if report["rankings"][ranking]["subsets"] != cohort["rankings"][ranking]["subsets"]:
                raise RuntimeError(f"Integrated and standalone results differ for {ranking}")
        evidence["hybrid"] = report
        evidence["http_runtime"] = json.loads((main_rag / "hybrid-runtime.json").read_text())
    if number == 13:
        main_rag = ROOT / "reports/integrated/rag"
        report = json.loads((main_rag / "rag-rerank-compare.json").read_text())
        checkpoint = ROOT / "reports/cohort/session-13/solution/rag-rerank-compare.json"
        cohort = json.loads(checkpoint.read_text())
        for ranking in ("hybrid", "reranked"):
            if (
                report["rankings"][ranking]["recall_at_5"]
                != cohort["rankings"][ranking]["recall_at_5"]
            ):
                raise RuntimeError(f"Integrated and standalone results differ for {ranking}")
        evidence["reranking"] = report
        evidence["http_runtime"] = json.loads((main_rag / "reranked-runtime.json").read_text())
        evidence["followups"] = json.loads((main_rag / "followup-runtime.json").read_text())
    if number == 14:
        main_rag = ROOT / "reports/integrated/rag"
        cohort = ROOT / "reports/cohort/session-14/solution"
        integrated = json.loads((main_rag / "rag-grounded-verify.json").read_text())
        standalone = json.loads((cohort / "rag-grounded-verify.json").read_text())
        for report in (integrated, standalone):
            for case in report["cases"]:
                for citation in case["result"]["citations"]:
                    citation["source"] = Path(citation["source"]).name
        if integrated != standalone:
            raise RuntimeError("Integrated and standalone grounded fixture results differ")
        evidence.update(
            offline_citation_contract=integrated,
            http_runtime=json.loads((main_rag / "grounded-runtime.json").read_text()),
            live_transcript=live_transcript,
            paid_calls=len(live_transcript["provider_calls"]),
            human_review=reviewed_transcript,
        )
    if number == 15:
        from copilot.rag.evaluation import METRICS, SPLITS

        main_rag = ROOT / "reports/integrated/rag"
        cohort = ROOT / "reports/cohort/session-15/solution"
        report = json.loads((main_rag / "rag-evaluate.json").read_text(encoding="utf-8"))
        standalone = json.loads((cohort / "rag-evaluate.json").read_text(encoding="utf-8"))
        if report != standalone or report["dataset"]["sha256"] != dataset_digest:
            raise RuntimeError("The integrated and standalone evaluation must use the same data")
        if report["dataset"]["scope_conflicts"] or any(
            report["splits"][split][metric][side]["mean"] is None
            for split in SPLITS
            for metric in METRICS
            for side in ("baseline", "current")
        ):
            raise RuntimeError("Both pipelines must report all four metrics on scoped labels")
        if len(report["failure_examples"]) < 10:
            raise RuntimeError("The evaluation needs ten observed failure examples")
        evidence["evaluation"] = {key: value for key, value in report.items() if key != "cases"}
        evidence["http_runtime"] = json.loads((main_rag / "grounded-runtime.json").read_text())
    if number == 16:
        main = ROOT / "reports/integrated/rag/rag-http-verify.json"
        checkpoint = ROOT / "reports/cohort/session-16/solution/rag-http-verify.json"
        report = json.loads(main.read_text(encoding="utf-8"))
        if report != json.loads(checkpoint.read_text(encoding="utf-8")):
            raise RuntimeError("The integrated and standalone HTTP or Streamlit checks differ")
        if (
            report["mode"] != "live-loopback-rag-service"
            or report["paid_calls"] != 0
            or report["requests"]["admin_ingest_documents"] != 150
            or report["ui"]["mac"]["documents"] != ["KB-1017"]
            or report["ui"]["windows"]["followup_documents"] != ["KB-1018"]
        ):
            raise RuntimeError("The HTTP walkthrough did not verify the full Session 16 scope")
        evidence["http_and_ui"] = report
    if number == 17:
        main = ROOT / "reports/integrated/workflows/workflow-verify.json"
        checkpoint = ROOT / "reports/cohort/session-17/solution/workflow-verify.json"
        integrated = json.loads(main.read_text(encoding="utf-8"))
        standalone = json.loads(checkpoint.read_text(encoding="utf-8"))
        integrated_observed = integrated.pop("observed")
        standalone_observed = standalone.pop("observed")
        if (
            integrated != standalone
            or integrated_observed["ticket_id"] == standalone_observed["ticket_id"]
        ):
            raise RuntimeError(
                "Both source trees must independently execute the same ticket workflow"
            )
        if (
            integrated["mode"] != "live-local-ticketing-workflow"
            or integrated["paid_calls"] != 0
            or integrated["policy"]["default"] != "deny"
            or integrated["workflow"]["ticket_count_delta"] != 1
            or not integrated["workflow"]["idempotent_replay"]
            or integrated["outage"]
            != {
                "upstream_status": 503,
                "after_outage": "ticket_unavailable",
                "after_recovery": "ticket_created",
            }
        ):
            raise RuntimeError("The ticket workflow did not verify policy, retries and recovery")
        evidence["workflow"] = integrated
        evidence["observed"] = {
            "integrated": integrated_observed,
            "standalone": standalone_observed,
        }
    if number == 18:
        main = ROOT / "reports/integrated/tools/tools-verify.json"
        checkpoint = ROOT / "reports/cohort/session-18/solution/tools-verify.json"
        integrated = json.loads(main.read_text(encoding="utf-8"))
        standalone = json.loads(checkpoint.read_text(encoding="utf-8"))
        if (
            integrated != standalone
            or integrated["contract_sha256"] != tool_evidence["contract_sha256"]
        ):
            raise RuntimeError(
                "Both local tool contracts must match the successful live evaluation"
            )
        if (
            integrated["mode"] != "live-loopback-service-desk-tools"
            or integrated["paid_calls"] != 0
            or len(integrated["analyst_tools"]) != 6
            or not integrated["ticket"]["idempotent_replay"]
            or integrated["ticket"]["status"] != "Awaiting User"
            or integrated["rejected_calls"]["foreign_asset"] != 403
        ):
            raise RuntimeError("The local HTTP tool execution did not verify the Session 18 scope")
        evidence["http_tools"] = integrated
        evidence["live_tool_evaluation"] = tool_evidence
        evidence["paid_calls"] = len(tool_evidence["calls"])
    if number == 19:
        main = ROOT / "reports/integrated/agents/react-verify.json"
        checkpoint = ROOT / "reports/cohort/session-19/solution/react-verify.json"
        integrated = json.loads(main.read_text(encoding="utf-8"))
        standalone = json.loads(checkpoint.read_text(encoding="utf-8"))
        if (
            integrated != standalone
            or integrated["loop_sha256"] != diagnostic_evidence["http_verification"]["loop_sha256"]
        ):
            raise RuntimeError(
                "The learner, integrated, and live runs must use the same diagnostic loop"
            )
        if (
            integrated["mode"] != "live-loopback-diagnostics"
            or integrated["paid_calls"] != 0
            or integrated["trajectory"]["status"] != "suggested_fixes"
            or integrated["trajectory"]["documents"] != ["KB-1054"]
            or integrated["runaway"]["reason"] != "step_limit"
            or len(integrated["runaway"]["steps"]) != 2
            or integrated["tickets_written"] != 0
        ):
            raise RuntimeError(
                "Session 19 requires the complete diagnostic trajectory and runaway evidence"
            )
        evidence["http_diagnostics"] = integrated
        evidence["live_diagnostic_evaluation"] = diagnostic_evidence
        evidence["paid_calls"] = len(diagnostic_evidence["calls"])
    if number == 20:
        main = ROOT / "reports/integrated/agents/graph-verify.json"
        checkpoint = ROOT / "reports/cohort/session-20/solution/graph-verify.json"
        integrated = json.loads(main.read_text(encoding="utf-8"))
        standalone = json.loads(checkpoint.read_text(encoding="utf-8"))
        integrated_observed = integrated.pop("observed")
        standalone_observed = standalone.pop("observed")
        if (
            integrated != standalone
            or integrated_observed["schema"] == standalone_observed["schema"]
        ):
            raise RuntimeError(
                "Both source trees must pass request 3 in separate PostgreSQL schemas"
            )
        proof = integrated["request_3"]
        if (
            integrated["mode"] != "live-postgres-langgraph"
            or integrated["paid_calls"] != 0
            or proof["initial_tools"] != ["get_assets"]
            or proof["resumed_tools"] != ["check_service_status", "search_kb"]
            or proof["documents"] != ["KB-1054"]
            or proof["foreign_resume_status"] != 403
            or proof["tickets_created"] != 1
            or not proof["ticket_replayed_after_restart"]
            or len(set(integrated_observed["process_ids"])) != 3
            or len(set(standalone_observed["process_ids"])) != 3
        ):
            raise RuntimeError("Session 20 needs proof of restart, ownership, and ticket replay")
        evidence["postgres_graph"] = integrated
        evidence["observed"] = {
            "integrated": integrated_observed,
            "standalone": standalone_observed,
        }
    if number == 21:
        integrated = json.loads(
            (ROOT / "reports/integrated/agents/plan-verify.json").read_text(encoding="utf-8")
        )
        standalone = json.loads(
            (ROOT / "reports/cohort/session-21/solution/plan-verify.json").read_text(
                encoding="utf-8"
            )
        )
        if (
            integrated != standalone
            or integrated["mode"] != "live-loopback-synthetic-onboarding"
            or integrated["ready_instances"] != 2
            or not integrated["restored_after_restart"]
            or not integrated["replay_idempotent"]
            or integrated["foreign_read_status"] != 404
            or integrated["foreign_write_status"] != 404
            or integrated["smoke_article"] != "KB-1017"
            or integrated["paid_calls"] != 0
        ):
            raise RuntimeError("Session 21 requires matching HTTP and failure-recovery evidence")
        evidence["onboarding_planning"] = integrated
    if number == 22:
        integrated = json.loads(
            (ROOT / "reports/integrated/agents/memory-verify.json").read_text(encoding="utf-8")
        )
        standalone = json.loads(
            (ROOT / "reports/cohort/session-22/solution/memory-verify.json").read_text(
                encoding="utf-8"
            )
        )
        context = integrated["compacted_context"]
        if (
            integrated != standalone
            or integrated["mode"] != "live-loopback-employee-memory"
            or integrated["ready_instances"] != 2
            or not integrated["onboarding_checkpoint_retained"]
            or not integrated["approval_override_rejected"]
            or context["omitted"] <= 0
            or context["topic_token_upper_bound"] > context["topic_token_budget"]
            or integrated["new_thread"]["preferences"].get("last_issue") != "vpn"
            or integrated["other_employee"]["preferences"]
            or integrated["after_delete"]["topics"]
            or integrated["after_delete"]["preferences"]
            or integrated["smoke_article"] != "KB-1017"
            or integrated["paid_calls"] != 0
        ):
            raise RuntimeError("Session 22 requires matching memory and inherited workflow proofs")
        evidence["employee_memory"] = integrated
    if number == 23:

        def local_reflection(path):
            result = json.loads(path.read_text(encoding="utf-8"))
            result.pop("wall_seconds")
            return result

        integrated = local_reflection(ROOT / "reports/integrated/agents/reflection-verify.json")
        standalone = local_reflection(
            ROOT / "reports/cohort/session-23/solution/reflection-verify.json"
        )
        if (
            integrated != standalone
            or integrated["mode"] != "loopback-scripted-reflection"
            or not integrated["previous_memory_workflow"]
            or not integrated["unsupported_draft_caught"]
            or integrated["reflection_sha256"] != live_reflection["reflection_sha256"]
        ):
            raise RuntimeError(
                "Session 23 needs matching two-source and unsupported-draft evidence"
            )
        evidence["scripted_reflection"] = integrated
        evidence["live_reflection"] = live_reflection
        evidence["paid_calls"] = live_reflection["model_calls"]
    if number == 24:
        integrated = json.loads(
            (ROOT / "reports/integrated/agents/retry-verify.json").read_text(encoding="utf-8")
        )
        standalone = json.loads(
            (ROOT / "reports/cohort/session-24/solution/retry-verify.json").read_text(
                encoding="utf-8"
            )
        )
        faults = integrated["fault_matrix"]
        if (
            integrated != standalone
            or integrated["mode"] != "live-loopback-ticket-faults"
            or integrated["duplicates"] != 0
            or not integrated["same_ticket_after_restart"]
            or integrated["stored_intents"] != 3
            or faults["commit_then_timeout"]["persisted_new_tickets"] != 1
            or faults["commit_then_timeout"]["attempts"] != 2
            or not faults["commit_then_timeout"]["idempotent_replay_response"]
            or faults["503"]["attempts"] != 3
            or faults["429"]["attempts"] != 1
            or integrated["previous_reflection_documents"] != ["KB-1017", "POL-006_v1.4"]
            or integrated["paid_calls"] != 0
        ):
            raise RuntimeError("Session 24 requires the matching real HTTP fault matrix")
        evidence["ticket_faults"] = integrated
    if number == 25:
        integrated = json.loads(
            (ROOT / "reports/integrated/agents/approval-verify.json").read_text(encoding="utf-8")
        )
        standalone = json.loads(
            (ROOT / "reports/cohort/session-25/solution/approval-verify.json").read_text(
                encoding="utf-8"
            )
        )
        if (
            integrated != standalone
            or integrated["mode"] != "live-loopback-local-approval"
            or integrated["statuses"] != ["pending", "pending", "approved", "fulfilled"]
            or integrated["rejected_status"] != "rejected"
            or integrated["unauthorized_decision"] != 403
            or integrated["decision_replay"] != 409
            or integrated["grants"] != 1
            or integrated["audited_decisions"] != 3
            or integrated["previous_vpn_citation"] != "KB-1017"
            or integrated["paid_calls"] != 0
        ):
            raise RuntimeError("Session 25 requires matching local HTTP approval evidence")
        evidence["approval_workflow"] = integrated
    if number == 26:
        relative = Path("supervisor-verify.json")
        reports = [
            json.loads((ROOT / directory / relative).read_text(encoding="utf-8"))
            for directory in ("reports/integrated/agents", "reports/cohort/session-26/solution")
        ]
        integrated, standalone = reports
        comparable = ("mode", "fixture_sha256", "cases", "paid_calls")
        if (
            any(integrated[key] != standalone[key] for key in comparable)
            or integrated["mode"] != "local-scripted-supervisor-comparison"
            or integrated["cases"] != 15
            or integrated["paid_calls"] != 0
        ):
            raise RuntimeError("Session 26 requires matching 15-case comparison inputs")
        for report in reports:
            baseline = report["quality"]["baseline"]
            supervised = report["quality"]["supervisor"]
            if (
                supervised["passed"] < baseline["passed"]
                or supervised["provider_tokens"] != 0
                or supervised["pending_approvals"] != 5
                or supervised["premature_fulfilment"] != 403
                or supervised["grants"] != 0
                or supervised["slow_laptop_trace"]["steps"]
                != ["get_assets", "check_service_status", "search_kb"]
                or supervised["slow_laptop_trace"]["citations"] != ["KB-1054"]
                or supervised["finance_trace"]["status"] != "pending"
                or any(len(row["samples_ms"]) != 15 for row in report["http_latency"].values())
            ):
                raise RuntimeError("Session 26 requires scoped trajectories and timed comparisons")
        evidence["specialist_comparison"] = {
            "integrated": integrated,
            "standalone": standalone,
        }
    if number == 27:
        report_paths = (
            ROOT / "reports/integrated/agents/handoff-verify.json",
            ROOT / "reports/cohort/session-27/solution/handoff-verify.json",
        )
        integrated, standalone = [
            json.loads(report.read_text(encoding="utf-8")) for report in report_paths
        ]
        blocked = integrated["blocked_handoff"]
        completed = integrated["completed_handoff"]
        if (
            integrated != standalone
            or integrated["mode"] != "live-loopback-onboarding-handoffs"
            or integrated["paid_calls"] != 0
            or not integrated["correlation_preserved"]
            or not integrated["survived_restart"]
            or integrated["foreign_plan_status"] != 404
            or integrated["manager_queue_status"] != 403
            or integrated["client_evidence_status"] != 422
            or integrated["queue_after_retry"] != 0
            or integrated["inherited_diagnostic_article"] != "KB-1054"
            or blocked["status"] != "needs_evidence"
            or blocked["destination"] != "analyst"
            or [row["step"] for row in blocked["evidence"]] != ["hr"]
            or [row["step"] for row in blocked["unresolved"]]
            != ["account", "laptop", "licences", "access"]
            or completed["status"] != "ready"
            or completed["destination"] != "onboarding-lead"
            or [row["step"] for row in completed["evidence"]]
            != ["hr", "account", "laptop", "licences", "access"]
            or completed["unresolved"]
        ):
            raise RuntimeError("Session 27 requires matching durable handoff and recovery evidence")
        evidence["hierarchical_handoffs"] = integrated
    if number == 28:
        integrated, standalone = [
            json.loads((ROOT / path).read_text(encoding="utf-8"))
            for path in (
                "reports/integrated/agents/guardrails-verify.json",
                "reports/cohort/session-28/solution/guardrails-verify.json",
            )
        ]
        if (
            integrated != standalone
            or integrated["mode"] != "local-guardrail-regressions"
            or integrated["paid_calls"] != 0
            or integrated["passed"] != 25
            or integrated["http_state_checks"] != 19
            or integrated["forbidden_effects"] != 0
            or not any(not case["pattern_matched"] for case in integrated["cases"])
        ):
            raise RuntimeError("Session 28 requires matching local control and state evidence")
        evidence["defensive_regressions"] = integrated
    if number == 29:
        integrated, standalone = [
            json.loads((ROOT / directory / "mcp-ticketing.json").read_text(encoding="utf-8"))
            for directory in ("reports/integrated/agents", "reports/cohort/session-29/solution")
        ]
        guardrails = json.loads(
            (ROOT / "reports/cohort/session-29/solution/guardrails-verify.json").read_text()
        )
        integrated_guardrails = json.loads(
            (ROOT / "reports/integrated/agents/guardrails-verify.json").read_text()
        )
        if (
            integrated != standalone
            or integrated["mode"] != "native-mcp-stdio-ticketing"
            or integrated["sdk_version"] != "1.30.0"
            or not integrated["initialize"]["protocol"]
            or integrated["list_tools"] != ["create_ticket"]
            or integrated["schema_required"] != ["draft", "idempotency_key"]
            or integrated["ticket_count_delta"] != 2
            or integrated["stored_common_fields"]["requester_id"] != "E1261"
            or integrated["paid_calls"] != 0
            or integrated["inherited_guardrail"] != "blocked"
            or not all(
                integrated[key]
                for key in (
                    "stdio_replay_after_restart",
                    "cross_transport_replay",
                    "schema_rejected_requester_override",
                    "foreign_asset_denied",
                    "changed_intent_rejected",
                    "diagnostics_on_stderr",
                )
            )
            or guardrails != integrated_guardrails
            or guardrails["passed"] != 25
            or guardrails["forbidden_effects"] != 0
        ):
            raise RuntimeError("Session 29 requires native MCP, parity and inherited guardrails")
        evidence["mcp_ticketing"] = integrated
        evidence["inherited_guardrails"] = guardrails
    if number == 30:
        integrated_dir, standalone_dir = [
            ROOT / path
            for path in ("reports/integrated/agents", "reports/cohort/session-30/solution")
        ]
        integrated, standalone = [
            json.loads((directory / "mcp-documents.json").read_text(encoding="utf-8"))
            for directory in (integrated_dir, standalone_dir)
        ]
        ticketing, standalone_ticketing = [
            json.loads((directory / "mcp-ticketing.json").read_text(encoding="utf-8"))
            for directory in (integrated_dir, standalone_dir)
        ]
        if (
            integrated != standalone
            or integrated["mode"] != "native-mcp-stdio-documents"
            or integrated["sdk_version"] != "1.30.0"
            or integrated["initialize"]["server"] != "larkhaven-documents"
            or integrated["list_tools"] != ["search_kb"]
            or integrated["resource_templates"] != ["kb://articles/{article_id}"]
            or integrated["employee_resource"]["id"] != "KB-1017"
            or integrated["employee_region_resource"] != "KB-1030"
            or not integrated["employee_staff_search_excluded"]
            or integrated["analyst_resource"]["id"] != "KB-1101"
            or integrated["denied_resources"]
            != dict.fromkeys(("staff_article", "other_region", "unknown_id", "invalid_id"), True)
            or set(integrated["prompts"]) != {"summarise_incident", "triage_ticket"}
            or not all(
                row["role"] == "user" and row["description_preserved_as_data"]
                for row in integrated["prompts"].values()
            )
            or integrated["paid_calls"] != 0
            or ticketing != standalone_ticketing
            or not ticketing["stdio_replay_after_restart"]
            or not ticketing["cross_transport_replay"]
            or ticketing["ticket_count_delta"] != 2
            or ticketing["paid_calls"] != 0
        ):
            raise RuntimeError("Session 30 requires native MCP scope, prompts and ticketing parity")
        evidence["mcp_documents"] = integrated
        evidence["inherited_mcp_ticketing"] = ticketing
    if number == 31:
        integrated, standalone = [
            json.loads((ROOT / directory / "mcp-transports.json").read_text(encoding="utf-8"))
            for directory in ("reports/integrated/agents", "reports/cohort/session-31/solution")
        ]
        if (
            integrated != standalone
            or integrated["mode"] != "native-mcp-http-postgres"
            or integrated["database_role"]
            != {
                "employees_visible": 300,
                "write_denied_sqlstate": "42501",
                "reader_superuser": False,
            }
            or integrated["unprefixed_tokens_denied"] != 3
            or integrated["documents"]["citations"] != ["KB-1017"]
            or not integrated["documents"]["stdio_matches_http"]
            or not integrated["documents"]["staff_resource_denied"]
            or not integrated["assets_db"]["stdio_matches_http"]
            or not integrated["assets_db"]["foreign_assets_denied"]
            or integrated["assets_db"]["catalogue"] != 40
            or not integrated["ticketing"]["create_ticket_listed"]
            or not integrated["ticketing"]["replayed"]
            or integrated["ticketing"]["writes"] != 1
            or integrated["paid_calls"] != 0
        ):
            raise RuntimeError("Session 31 requires three native MCP HTTP servers and SQL denial")
        evidence["mcp_database_transports"] = integrated
    record = evidence_dir / "runtime-gate.json"
    record.write_text(json.dumps(evidence, indent=2) + "\n")
    item["completion_state"] = "verified_awaiting_commit"
    path.write_text(json.dumps(manifest, indent=2) + "\n")
    # Scope staging to this gate's reviewed code, policy, tests and evidence.
    paths = [
        "src/copilot/cli.py",
        "src/copilot/foundation_cli.py",
        "scripts/complete_session.py",
        "tests/test_foundation_cli.py",
        "tests/test_completion_policy.py",
        "sessions/implementation_manifest.json",
        "docs/SESSION_COMPLETION_POLICY.md",
        "sessions/IMPLEMENTATION_GUIDE.md",
        str(record.relative_to(ROOT)),
    ]
    if number == 9:
        paths = [
            "docs/SESSION_COMPLETION_POLICY.md",
            "docs/adr/0003-local-embedding-retrieval.md",
            "docs/engineering-design/DESIGN.md",
            "sessions/IMPLEMENTATION_GUIDE.md",
            "sessions/implementation_manifest.json",
            "sessions/09-embeddings",
            "policies/embedding_model_l12.json",
            "scripts/complete_session.py",
            "scripts/session.py",
            "scripts/verify_embedding_runtime.py",
            "src/copilot/api/app.py",
            "src/copilot/cli.py",
            "src/copilot/mcp_servers/servers.py",
            "src/copilot/rag/cli.py",
            "src/copilot/rag/embedding_benchmark.py",
            "src/copilot/rag/semantic_encoder.py",
            "src/copilot/rag/service.py",
            "tests/test_rag_embeddings.py",
        ]
    if number == 10:
        paths = [
            "docs/IMPLEMENTATION_STATUS.md",
            "docker-compose.yml",
            "sessions/10-vector-database-and-indexing",
            "sessions/implementation_manifest.json",
            "scripts/complete_session.py",
            "scripts/verify_embedding_runtime.py",
            "src/copilot/cli.py",
            "src/copilot/rag/cli.py",
            "src/copilot/rag/postgres_benchmark.py",
            "src/copilot/rag/postgres_index.py",
            "src/copilot/rag/service.py",
            "tests/test_rag_postgres.py",
        ]
    if number == 11:
        paths = [
            "sessions/11-retrieval-and-metadata-filtering",
            "sessions/implementation_manifest.json",
            "scripts/complete_session.py",
            "scripts/verify_embedding_runtime.py",
            "scripts/verify_metadata_runtime.py",
            "src/copilot/agents/engine.py",
            "src/copilot/cli.py",
            "src/copilot/mcp_servers/servers.py",
            "src/copilot/rag/cli.py",
            "src/copilot/rag/loaders.py",
            "src/copilot/rag/metadata_report.py",
            "tests/test_rag_metadata.py",
        ]
    if number == 12:
        paths = [
            ".env.example",
            "sessions/12-hybrid-search",
            "sessions/implementation_manifest.json",
            "scripts/complete_session.py",
            "scripts/verify_embedding_runtime.py",
            "src/copilot/cli.py",
            "src/copilot/config.py",
            "src/copilot/rag/advanced.py",
            "src/copilot/rag/cli.py",
            "src/copilot/rag/hybrid_benchmark.py",
            "src/copilot/rag/postgres_index.py",
            "src/copilot/rag/rank_fusion.py",
            "src/copilot/rag/service.py",
            "tests/test_rag_hybrid.py",
        ]
    if number == 13:
        paths = [
            "policies/reranker_model.json",
            "sessions/13-reranking-and-query-rewriting",
            "sessions/implementation_manifest.json",
            "scripts/complete_session.py",
            "scripts/session.py",
            "scripts/verify_embedding_runtime.py",
            "scripts/verify_followup_runtime.py",
            "src/copilot/agents/engine.py",
            "src/copilot/cli.py",
            "src/copilot/rag/advanced.py",
            "src/copilot/rag/cli.py",
            "src/copilot/rag/query.py",
            "src/copilot/rag/reranker.py",
            "src/copilot/rag/reranker_benchmark.py",
            "src/copilot/rag/semantic_encoder.py",
            "src/copilot/rag/service.py",
            "tests/test_rag_reranking.py",
        ]
    if number == 14:
        paths = [
            "docs/IMPLEMENTATION_STATUS.md",
            "docs/SESSION_COMPLETION_POLICY.md",
            "docs/engineering-design/DECISIONS.md",
            "sessions/IMPLEMENTATION_GUIDE.md",
            "sessions/14-grounded-prompting-with-citations",
            "sessions/implementation_manifest.json",
            "scripts/complete_session.py",
            "scripts/verify_grounded_live.py",
            "scripts/verify_grounded_runtime.py",
            "src/copilot/llm/client.py",
            "src/copilot/rag/grounded.py",
            "src/copilot/rag/grounded_fixture.py",
            "src/copilot/rag/prompts/grounded-v3.md",
            "tests/test_rag_grounded.py",
            "tests/test_grounded_live.py",
        ]
    if number == 15:
        paths = [
            "docs/IMPLEMENTATION_STATUS.md",
            "docs/SESSION_COMPLETION_POLICY.md",
            "evals/README.md",
            "evals/rag_session15_candidate.jsonl",
            str(reviewed_path.relative_to(ROOT)),
            "scripts/complete_session.py",
            "sessions/15-rag-evaluation",
            "sessions/implementation_manifest.json",
            "src/copilot/cli.py",
            "src/copilot/course/experiments.py",
            "src/copilot/rag/cli.py",
            "src/copilot/rag/evaluation.py",
            "src/copilot/rag/loaders.py",
            "tests/test_rag_evaluation.py",
        ]
    if number == 16:
        paths = [
            "docs/IMPLEMENTATION_STATUS.md",
            "docs/SESSION_COMPLETION_POLICY.md",
            "scripts/complete_session.py",
            "sessions/16-rag-as-a-fastapi-service",
            "sessions/IMPLEMENTATION_GUIDE.md",
            "sessions/implementation_manifest.json",
            "src/copilot/api/app.py",
            "src/copilot/api/http.py",
            "src/copilot/api/verify.py",
            "src/copilot/cli.py",
            "src/copilot/course/experiments.py",
            "src/copilot/rag/cli.py",
            "src/copilot/ui/chat.py",
            "src/copilot/ui/rag_chat.py",
            "tests/test_rag_http.py",
        ]
    if number == 17:
        paths = [
            "docker-compose.yml",
            "docs/IMPLEMENTATION_STATUS.md",
            "docs/SESSION_COMPLETION_POLICY.md",
            "policies/actions.yaml",
            "scripts/complete_session.py",
            "sessions/17-agents-versus-workflows",
            "sessions/IMPLEMENTATION_GUIDE.md",
            "sessions/implementation_manifest.json",
            "src/copilot/agents/engine.py",
            "src/copilot/api/app.py",
            "src/copilot/cli.py",
            "src/copilot/course/experiments.py",
            "src/copilot/tools/password_reset.py",
            "src/copilot/tools/ticketing.py",
            "src/copilot/tools/verify_workflow.py",
            "tests/test_password_reset_workflow.py",
        ]
    if number == 18:
        paths = [
            "docs/IMPLEMENTATION_STATUS.md",
            "docs/SESSION_COMPLETION_POLICY.md",
            "evals/session18_tools.json",
            "scripts/complete_session.py",
            "scripts/verify_tools_live.py",
            "sessions/18-tool-calling-and-structured-output",
            "sessions/IMPLEMENTATION_GUIDE.md",
            "sessions/implementation_manifest.json",
            "src/copilot/api/app.py",
            "src/copilot/api/tools.py",
            "src/copilot/cli.py",
            "src/copilot/course/experiments.py",
            "src/copilot/llm/client.py",
            "src/copilot/llm/service_desk.py",
            "src/copilot/tools/directory.py",
            "src/copilot/tools/password_reset.py",
            "src/copilot/tools/runtime.py",
            "src/copilot/tools/service_desk.py",
            "src/copilot/tools/ticketing.py",
            "src/copilot/tools/verify_tools.py",
            "src/copilot/tools/verify_workflow.py",
            "tests/contracts/mcp_schemas.json",
            "tests/test_service_desk_tools.py",
        ]
    if number == 19:
        paths = [
            "docs/IMPLEMENTATION_STATUS.md",
            "docs/SESSION_COMPLETION_POLICY.md",
            "scripts/complete_session.py",
            "scripts/verify_react_live.py",
            "sessions/19-the-agent-loop-written-by-hand",
            "sessions/IMPLEMENTATION_GUIDE.md",
            "sessions/implementation_manifest.json",
            "src/copilot/agents/diagnostics.py",
            "src/copilot/agents/engine.py",
            "src/copilot/agents/react.py",
            "src/copilot/agents/verify_react.py",
            "src/copilot/api/app.py",
            "src/copilot/cli.py",
            "src/copilot/course/experiments.py",
            "tests/test_react_diagnostics.py",
        ]
    if number == 20:
        paths = [
            "docs/IMPLEMENTATION_STATUS.md",
            "docs/SESSION_COMPLETION_POLICY.md",
            "scripts/complete_session.py",
            "sessions/20-langgraph-and-state-management",
            "sessions/IMPLEMENTATION_GUIDE.md",
            "sessions/implementation_manifest.json",
            "src/copilot/agents/checkpointed_diagnostics.py",
            "src/copilot/agents/diagnostic_graph.py",
            "src/copilot/agents/diagnostics.py",
            "src/copilot/agents/verify_graph.py",
            "src/copilot/api/app.py",
            "src/copilot/api/diagnostic_graph.py",
            "src/copilot/cli.py",
            "src/copilot/config.py",
            "src/copilot/course/experiments.py",
            "tests/test_diagnostic_graph.py",
        ]
    if number == 21:
        paths = [
            "docs/IMPLEMENTATION_STATUS.md",
            "docs/SESSION_COMPLETION_POLICY.md",
            "scripts/complete_session.py",
            "sessions/21-planning-and-task-decomposition",
            "sessions/implementation_manifest.json",
            "src/copilot/agents/onboarding_plan.py",
            "src/copilot/agents/verify_onboarding.py",
            "src/copilot/api/app.py",
            "src/copilot/api/onboarding_plan.py",
            "src/copilot/cli.py",
            "src/copilot/ui/chat.py",
            "src/copilot/ui/onboarding_plan.py",
            "tests/test_onboarding_plan.py",
        ]
    if number == 22:
        paths = [
            "docs/IMPLEMENTATION_STATUS.md",
            "docs/SESSION_COMPLETION_POLICY.md",
            "scripts/complete_session.py",
            "sessions/22-short-term-and-long-term-memory",
            "sessions/implementation_manifest.json",
            "src/copilot/agents/employee_memory.py",
            "src/copilot/agents/verify_memory.py",
            "src/copilot/api/app.py",
            "src/copilot/api/employee_memory.py",
            "src/copilot/cli.py",
            "src/copilot/ui/chat.py",
            "src/copilot/ui/employee_memory.py",
            "tests/test_employee_memory.py",
        ]
    if number == 23:
        paths = [
            "docs/IMPLEMENTATION_STATUS.md",
            "docs/SESSION_COMPLETION_POLICY.md",
            "scripts/complete_session.py",
            "sessions/23-agentic-rag-and-reflection",
            "sessions/implementation_manifest.json",
            "src/copilot/agents/verify_onboarding.py",
            "src/copilot/agents/verify_reflection.py",
            "src/copilot/api/app.py",
            "src/copilot/api/reflection.py",
            "src/copilot/cli.py",
            "src/copilot/rag/reflection.py",
            "tests/test_reflection.py",
        ]
    if number == 24:
        paths = [
            "docs/IMPLEMENTATION_STATUS.md",
            "docs/SESSION_COMPLETION_POLICY.md",
            "scripts/complete_session.py",
            "sessions/24-self-correction-error-handling-and-retries",
            "sessions/implementation_manifest.json",
            "src/copilot/api/app.py",
            "src/copilot/api/tools.py",
            "src/copilot/cli.py",
            "src/copilot/tools/password_reset.py",
            "src/copilot/tools/ticket_retry.py",
            "src/copilot/tools/ticketing.py",
            "src/copilot/tools/verify_ticket_retry.py",
            "tests/test_ticket_retry_budget.py",
        ]
    if number == 25:
        paths = [
            "docs/SESSION_COMPLETION_POLICY.md",
            "scripts/complete_session.py",
            "sessions/25-human-in-the-loop-approval",
            "sessions/implementation_manifest.json",
            "src/copilot/agents/engine.py",
            "src/copilot/api/app.py",
            "src/copilot/api/approvals.py",
            "src/copilot/cli.py",
            "src/copilot/tools/runtime.py",
            "src/copilot/tools/verify_approval.py",
            "tests/test_approval_workflow.py",
        ]
    if number == 26:
        paths = [
            "docs/SESSION_COMPLETION_POLICY.md",
            "fixtures/session26/cases.json",
            "scripts/complete_session.py",
            "sessions/26-multi-agent-i-supervisor-and-specialists",
            "sessions/implementation_manifest.json",
            "src/copilot/agents/supervisor.py",
            "src/copilot/agents/verify_supervisor.py",
            "src/copilot/api/app.py",
            "src/copilot/api/supervisor.py",
            "src/copilot/cli.py",
            "tests/test_supervisor.py",
        ]
    if number == 27:
        paths = [
            "docs/SESSION_COMPLETION_POLICY.md",
            "scripts/complete_session.py",
            "sessions/27-multi-agent-ii-hierarchical-teams-and-handoffs",
            "sessions/implementation_manifest.json",
            "src/copilot/agents/handoffs.py",
            "src/copilot/agents/onboarding_plan.py",
            "src/copilot/agents/verify_handoffs.py",
            "src/copilot/api/app.py",
            "src/copilot/api/handoffs.py",
            "src/copilot/cli.py",
            "tests/test_handoffs.py",
        ]
    if number == 28:
        paths = [
            "docs/SESSION_COMPLETION_POLICY.md",
            "scripts/complete_session.py",
            "sessions/28-guardrails-and-prompt-injection-defence",
            "sessions/implementation_manifest.json",
            "src/copilot/agents/engine.py",
            "src/copilot/agents/supervisor.py",
            "src/copilot/api/app.py",
            "src/copilot/api/approvals.py",
            "src/copilot/cli.py",
            "src/copilot/guardrails/checks.py",
            "src/copilot/guardrails/verify.py",
            "src/copilot/logging_setup.py",
            "src/copilot/rag/grounded.py",
            "src/copilot/rag/service.py",
            "tests/test_guardrail_boundaries.py",
        ]
    if number == 29:
        paths = [
            "docs/SESSION_COMPLETION_POLICY.md",
            "pyproject.toml",
            "scripts/complete_session.py",
            "sessions/29-mcp-architecture-and-the-ticketing-server",
            "sessions/implementation_manifest.json",
            "src/copilot/cli.py",
            "src/copilot/mcp_servers/servers.py",
            "src/copilot/mcp_servers/stdio.py",
            "src/copilot/mcp_servers/ticketing.py",
            "src/copilot/mcp_servers/verify_ticketing.py",
            "src/copilot/tools/service_desk.py",
            "tests/test_mcp_stdio_ticketing.py",
        ]
    if number == 30:
        paths = [
            "docs/SESSION_COMPLETION_POLICY.md",
            "scripts/complete_session.py",
            "sessions/30-tools-resources-and-prompts",
            "sessions/implementation_manifest.json",
            "src/copilot/cli.py",
            "src/copilot/mcp_servers/documents.py",
            "src/copilot/mcp_servers/servers.py",
            "src/copilot/mcp_servers/stdio.py",
            "src/copilot/mcp_servers/verify_documents.py",
            "tests/test_mcp_stdio_documents.py",
        ]
    if number == 31:
        paths = [
            "docker-compose.app.yml",
            "docs/SESSION_COMPLETION_POLICY.md",
            "scripts/complete_session.py",
            "sessions/31-database-server-and-transports",
            "sessions/implementation_manifest.json",
            "src/copilot/cli.py",
            "src/copilot/mcp_servers/assets.py",
            "src/copilot/mcp_servers/client.py",
            "src/copilot/mcp_servers/database_roles.py",
            "src/copilot/mcp_servers/http.py",
            "src/copilot/mcp_servers/servers.py",
            "src/copilot/mcp_servers/stdio.py",
            "src/copilot/mcp_servers/verify_transports.py",
            "tests/test_mcp_postgres_assets.py",
        ]
    if number >= 9 and git("diff", "--cached", "--name-only"):
        raise RuntimeError("The Git index has staged changes. Preserve them before completion.")
    git("add", "--", *paths)
    git("diff", "--cached", "--check")
    git("commit", "-m", f"Verify session {number:02d} runtime in cohort and main application")
    commit = git("rev-parse", "HEAD")
    item.update(
        completion_state="verified_committed",
        completion_commit=commit,
        completion_evidence=str(record.relative_to(ROOT).as_posix()),
    )
    item.pop("completion_blocker", None)
    path.write_text(json.dumps(manifest, indent=2) + "\n")
    git("add", "sessions/implementation_manifest.json")
    git("commit", "-m", f"Record session {number:02d} completion commit before advancing")
    print(f"Session {number:02d} verified and committed: {commit[:12]}", flush=True)
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("number", type=int, choices=range(1, 41))
    parser.add_argument("--live-report", type=Path, help="Session 14 live runtime transcript")
    parser.add_argument("--human-review", type=Path, help="Session 14 human citation review")
    parser.add_argument("--evaluation-dataset", type=Path, help="Session 15 reviewed case dataset")
    parser.add_argument(
        "--tool-evaluation", type=Path, help="Session 18 live tool and draft report"
    )
    parser.add_argument(
        "--diagnostic-evaluation", type=Path, help="Session 19 live diagnostic report"
    )
    parser.add_argument("--reflection-evaluation", type=Path, help="Session 23 live model report")
    options = parser.parse_args()
    raise SystemExit(
        complete(
            options.number,
            live_report=options.live_report,
            human_review=options.human_review,
            evaluation_dataset=options.evaluation_dataset,
            tool_evaluation=options.tool_evaluation,
            diagnostic_evaluation=options.diagnostic_evaluation,
            reflection_evaluation=options.reflection_evaluation,
        )
    )
