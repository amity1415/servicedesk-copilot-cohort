"""Cumulative course CLI; this source belongs to the selected session."""

import argparse
import json
from pathlib import Path

from copilot.config import get_settings
from copilot.logging_setup import configure_logging
from copilot.tickets import COUNTABLE_FIELDS, count_by, load_tickets


def main(argv=None):
    parser = argparse.ArgumentParser(prog="copilot")
    commands = parser.add_subparsers(dest="command", required=True)
    stats = commands.add_parser("tickets-stats")
    stats.add_argument("--by", default="category", choices=COUNTABLE_FIELDS)
    stats.add_argument("--path", type=Path)
    commands.add_parser("train")
    commands.add_parser("compare")
    token_parser = commands.add_parser("token-report")
    token_parser.add_argument("--encoding", default="cl100k_base")
    token_parser.add_argument("--input-price-per-million", type=float)
    token_parser.add_argument("--output-price-per-million", type=float)
    commands.add_parser("llm-smoke")
    commands.add_parser(
        "workflow-verify", help="verify the password-reset workflow on local services"
    )
    commands.add_parser("tools-verify", help="verify the typed tools on local HTTP services")
    commands.add_parser("react-verify", help="verify the bounded laptop diagnostic loop")
    commands.add_parser("mcp-transports-verify", help="verify MCP HTTP and PostgreSQL permissions")
    commands.add_parser("mcp-documents-verify", help="verify MCP tools, resources and prompts")
    commands.add_parser("mcp-ticketing-verify", help="verify native stdio ticketing over MCP")
    commands.add_parser("guardrails-verify", help="run local defensive boundary checks")
    commands.add_parser("handoff-verify", help="verify onboarding handoff and analyst queue")
    commands.add_parser("supervisor-verify", help="compare specialist and baseline workflows")
    commands.add_parser("approval-verify", help="verify FinSight approvals over loopback HTTP")
    commands.add_parser("retry-verify", help="verify bounded ticket retries over loopback HTTP")
    reflection = commands.add_parser("reflection-verify", help="verify bounded RAG reflection")
    reflection.add_argument("--live", action="store_true", help="use the configured paid model")
    commands.add_parser("memory-verify", help="verify scoped memory over loopback HTTP")
    commands.add_parser("plan-verify", help="verify onboarding plan recovery over loopback HTTP")
    commands.add_parser("graph-verify", help="verify a diagnostic restart using PostgreSQL")
    serve = commands.add_parser("serve", help="start the authenticated RAG service")
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=8082)
    from copilot.rag.cli import register

    register(commands, stage=16)

    args = parser.parse_args(argv)
    settings = get_settings()
    configure_logging(settings.log_level, settings.log_format)

    from copilot.rag.cli import execute

    rag_result = execute(args, settings, stage=16)
    if rag_result is not None:
        return rag_result
    if args.command == "workflow-verify":
        from copilot.tools.verify_workflow import run_check

        return run_check(settings)
    if args.command == "tools-verify":
        from copilot.tools.verify_tools import run_check as run_tools_check

        return run_tools_check(settings.data_dir)
    if args.command == "react-verify":
        from copilot.agents.verify_react import run_check as run_react_check

        return run_react_check(settings.data_dir)
    if args.command == "mcp-transports-verify":
        from copilot.mcp_servers.verify_transports import run_check

        return run_check(settings.data_dir)
    if args.command == "mcp-documents-verify":
        from copilot.mcp_servers.verify_documents import run_check

        return run_check(settings.data_dir)
    if args.command == "mcp-ticketing-verify":
        from copilot.mcp_servers.verify_ticketing import run_check

        return run_check(settings.data_dir)
    if args.command == "guardrails-verify":
        from copilot.guardrails.verify import run_check

        return run_check(settings.data_dir)
    if args.command == "handoff-verify":
        from copilot.agents.verify_handoffs import run_check

        return run_check(settings.data_dir)
    if args.command == "supervisor-verify":
        import os

        from copilot.agents.verify_supervisor import run

        run(
            settings.data_dir,
            Path(os.environ.get("COHORT_REPORT_DIR", "reports")) / "supervisor-verify.json",
        )
        return 0
    if args.command == "approval-verify":
        import os

        from copilot.tools.verify_approval import run

        run(
            settings.data_dir,
            Path(os.environ.get("COHORT_REPORT_DIR", "reports")) / "approval-verify.json",
        )
        return 0
    if args.command == "retry-verify":
        from copilot.tools.verify_ticket_retry import run_check

        return run_check(settings.data_dir)
    if args.command == "reflection-verify":
        from copilot.agents.verify_reflection import run_check

        return run_check(settings.data_dir, live=args.live)
    if args.command == "memory-verify":
        from copilot.agents.verify_memory import run_check

        return run_check(settings.data_dir)
    if args.command == "plan-verify":
        from copilot.agents.verify_onboarding import run_check

        return run_check(settings.data_dir)
    if args.command == "graph-verify":
        from copilot.agents.verify_graph import run_check as run_graph_check

        return run_graph_check(settings)
    if args.command == "tickets-stats":
        try:
            rows = load_tickets(args.path)
        except FileNotFoundError:
            import logging

            logging.getLogger(__name__).error("ticket export missing; run python -m datagen")
            return 1
        counts = count_by(rows, args.by)
        total = sum(counts.values())
        print(f"{total} tickets by {args.by}")
        for label, count in counts.most_common():
            print(f"  {label}: {count}")
        return 0
    reports = Path(os.getenv("COHORT_REPORT_DIR", "reports"))
    if args.command in ("train", "compare"):
        from copilot.ml.train import train

        result = train(settings.data_dir, reports, neural=args.command == "compare")
        print(
            json.dumps(
                {
                    "report": str(reports / "ml.json"),
                    "train": result["train"],
                    "test": result["test"],
                    "models": list(result["models"]),
                }
            )
        )
        return 0
    if args.command == "token-report":
        from copilot.ml.token_report import measure

        result = measure(
            settings.data_dir,
            reports,
            encoding_name=args.encoding,
            input_price_per_million=args.input_price_per_million,
            output_price_per_million=args.output_price_per_million,
        )
        print(
            json.dumps(
                {
                    "report": str(reports / "tokens.json"),
                    "encoding": result["encoding"],
                    "cost_status": result["cost_status"],
                }
            )
        )
        return 0
    if args.command == "llm-smoke":
        import httpx

        from copilot.llm.classify import classify
        from copilot.llm.client import ModelClient

        def handle(request):
            text = json.dumps(
                {"category": "Hardware & Devices", "priority": "P3", "summary": "Laptop is slow"}
            )
            return httpx.Response(
                200,
                json={"choices": [{"message": {"content": text}}], "usage": {"total_tokens": 20}},
            )

        client = ModelClient("fixture", api_key="fixture", transport=httpx.MockTransport(handle))
        result = classify(client, "My laptop is slow")
        output = {
            "mode": "offline_schema_fixture",
            "paid_calls": 0,
            "classification": result.model_dump(),
            "accuracy": None,
            "cost": None,
            "live_comparison": "requires approved provider, model and budget; not measured",
        }
        reports.mkdir(parents=True, exist_ok=True)
        (reports / "llm-smoke.json").write_text(json.dumps(output, indent=2))
        print(json.dumps(output))
        return 0
    if args.command == "serve":
        import uvicorn

        if not 1 <= args.port <= 65535:
            parser.error("--port must be between 1 and 65535")
        uvicorn.run("copilot.api.app:production_app", factory=True, host=args.host, port=args.port)
        return 0
    parser.error("unknown command")
    return 2
