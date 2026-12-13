# Session 29 — MCP Architecture and the Ticketing Server

Build on [Session 28](../28-guardrails-and-prompt-injection-defence/RUNBOOK.md).
Use the MCP Python SDK to start a separate ticketing process over stdio.
The host sets the employee identity and the tools reuse the direct route’s
validation, asset scope and durable ticket intent. The verifier starts a
seeded loopback ticketing mock and a local API. No Docker service, provider
key or paid calls are required.

## 1. Prepare the environment and run the solution

Open the repository root. Follow the [macOS installation guide](../00-software-installation/RUNBOOK-MACOS.md)
or [Windows installation guide](../00-software-installation/RUNBOOK-WINDOWS.md)
on a fresh checkout. The `protocols` extra pins MCP SDK 1.30.0.

**macOS (Terminal)**
```bash
source .venv/bin/activate
python -m pip install -e ".[dev,ticketing,course,agents,postgres,protocols]"
export COPILOT_ANSWER_MODE=extractive
export COPILOT_RETRIEVAL_BACKEND=tfidf
export COPILOT_TRANSPORT=direct
python scripts/session.py run 29
python scripts/session.py test 29
python -m json.tool reports/cohort/session-29/solution/mcp-ticketing.json
```

**Windows (PowerShell)**
```powershell
$py = '.\.venv\Scripts\python.exe'
& $py -m pip install -e ".[dev,ticketing,course,agents,postgres,protocols]"
$env:COPILOT_ANSWER_MODE = 'extractive'
$env:COPILOT_RETRIEVAL_BACKEND = 'tfidf'
$env:COPILOT_TRANSPORT = 'direct'
& $py scripts/session.py run 29
& $py scripts/session.py test 29
Get-Content reports/cohort/session-29/solution/mcp-ticketing.json -Raw | ConvertFrom-Json | ConvertTo-Json -Depth 6
```

The [standalone reference launcher](reference.py) runs the same cumulative solution.

## 2. Verify inherited behavior and observe the starter failure

**macOS (Terminal)**
```bash
python scripts/session.py test 29 --variant starter --previous-only
python scripts/session.py test 29 --variant starter
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py test 29 --variant starter --previous-only
& $py scripts/session.py test 29 --variant starter
```

The [new acceptance test](starter/tests/test_mcp_stdio_ticketing.py) starts an
SDK client. It fails when the starter child cannot load the ticketing server
module. Its inherited tests should still pass.

## 3. Implement the child and run it against the direct baseline

| Order | Reference | Coding steps |
| --- | --- | --- |
| 1 | [Starter dispatcher](starter/src/copilot/tools/service_desk.py) · [Solution dispatcher](solution/src/copilot/tools/service_desk.py) | Trace bearer identity, role policy, draft validation, owned-asset scope and the idempotency key through the existing dispatcher. Keep the new stdio path on the same requester-scoped key as direct HTTP. |
| 2 | [Stdio server](solution/src/copilot/mcp_servers/ticketing.py) | Load the actor and data paths from host-supplied configuration. Register a typed `create_ticket` tool that accepts the draft and intent key and binds the requester on the server. Attach the durable intent store and enable structured SDK output. |
| 3 | [SDK client](solution/src/copilot/mcp_servers/stdio.py) | Read how the supplied harness launches the isolated child, initializes a client session with a timeout, and sends diagnostics to stderr. The child’s stdout carries protocol messages. |
| 4 | [Verifier](solution/src/copilot/mcp_servers/verify_ticketing.py) · [Solution CLI](solution/src/copilot/cli.py) | Register the learner CLI command. Follow the supplied verifier through initialization, tool listing, schema validation, a persisted write, child restart, and replay across transports. |
| 5 | [SDK acceptance test](solution/tests/test_mcp_stdio_ticketing.py) | Confirm the requester field is server-owned, a foreign asset is denied, a changed draft cannot reuse the key, and retry leaves no extra ticket. |

Compare each changed line of the dispatcher in either shell. Git exits with
code 1 when it finds differences. Follow the source links for the new files.

**macOS (Terminal)**
```bash
git diff --no-index -- sessions/29-mcp-architecture-and-the-ticketing-server/starter/src/copilot/tools/service_desk.py sessions/29-mcp-architecture-and-the-ticketing-server/solution/src/copilot/tools/service_desk.py
```

**Windows (PowerShell)**
```powershell
git diff --no-index -- sessions/29-mcp-architecture-and-the-ticketing-server/starter/src/copilot/tools/service_desk.py sessions/29-mcp-architecture-and-the-ticketing-server/solution/src/copilot/tools/service_desk.py
```

In the learner copy, temporarily send the startup diagnostic to stdout and
run the acceptance test. Observe that it no longer finds the diagnostic on
stderr. Restore stderr and rerun before recording completion.

## 4. Verify the learner implementation and the integrated app

**macOS (Terminal)**
```bash
python scripts/session.py test 29 --variant starter
python scripts/session.py run 29 --variant starter
python -m copilot mcp-ticketing-verify
python scripts/session.py run 29 -- guardrails-verify
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py test 29 --variant starter
& $py scripts/session.py run 29 --variant starter
& $py -m copilot mcp-ticketing-verify
& $py scripts/session.py run 29 -- guardrails-verify
```

Inspect `reports/cohort/session-29/starter/mcp-ticketing.json` and
`reports/integrated/agents/mcp-ticketing.json`. The seeded verification
negotiated protocol `2025-11-25`, listed `create_ticket`, and persisted one
direct ticket and one MCP ticket. Both stored requester `E1261` and the
same routing fields. A new child returned the same MCP ticket ID. Direct HTTP
also replayed that ID, keeping the net ticket count at two. The report
records zero paid calls and the inherited guardrail results separately.

Record your observed output in [evidence.md](evidence.md). Carry the SDK
tool boundary and passing tests into Session 30.
