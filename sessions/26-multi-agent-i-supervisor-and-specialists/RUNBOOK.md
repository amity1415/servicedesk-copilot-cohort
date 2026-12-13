# Session 26 — Supervisor and specialists

Build on [Session 25](../25-human-in-the-loop-approval/RUNBOOK.md). Compare the
existing `/ask` workflow with three scoped specialists through authenticated
HTTP. The lab uses synthetic seed data, direct transport, TF-IDF retrieval,
and extractive answers. It runs on loopback and needs no API key or Docker.

## 1. Set up the workspace and run the finished example

Open the repository root in VS Code. Use the matching installation guide on
a fresh checkout. The comparison starts and stops two isolated local APIs.

**macOS (Terminal)**
```bash
ls pyproject.toml
source .venv/bin/activate
python --version
export COPILOT_ANSWER_MODE=extractive
export COPILOT_RETRIEVAL_BACKEND=tfidf
export COPILOT_TRANSPORT=direct
python scripts/session.py run 26
python scripts/session.py test 26
python -m json.tool reports/cohort/session-26/solution/supervisor-verify.json
```

**Windows (PowerShell)**
```powershell
Get-Item pyproject.toml
$py = '.\.venv\Scripts\python.exe'
& $py --version
$env:COPILOT_ANSWER_MODE = 'extractive'
$env:COPILOT_RETRIEVAL_BACKEND = 'tfidf'
$env:COPILOT_TRANSPORT = 'direct'
& $py scripts/session.py run 26
& $py scripts/session.py test 26
Get-Content reports/cohort/session-26/solution/supervisor-verify.json
```

[Installation](../00-software-installation/RUNBOOK-WINDOWS.md) · [Installation](../00-software-installation/RUNBOOK-MACOS.md)

The [standalone reference launcher](reference.py) runs the same cumulative
solution.

## 2. Confirm inherited behavior and reproduce the starter failure

**macOS (Terminal)**
```bash
python scripts/session.py test 26 --variant starter --previous-only
python scripts/session.py test 26 --variant starter
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py test 26 --variant starter --previous-only
& $py scripts/session.py test 26 --variant starter
```

The inherited tests include the real Session 25 approval lifecycle and
final-seat race. The [new test](starter/tests/test_supervisor.py) fails with
HTTP 404 because the cumulative starter has no supervisor route.

## 3. Implement the lab in the starter tree

| Order | Reference | Code to implement |
| --- | --- | --- |
| 1 | [Existing dispatcher](starter/src/copilot/agents/react.py) | Read `ALLOWLISTS` and trace `run_loop` from decision validation through its capability check. A proposal is denied before its callable can execute. Keep this check when wiring the new roles. |
| 2 | [Supervisor](solution/src/copilot/agents/supervisor.py) | Build `_dispatch` with a single actor-bound tool and a bounded loop. In `supervise`, route finance access to existing approval intake, slow-laptop questions to the read-only diagnostic workflow, and article questions to authenticated search with OS scope. Return the specialist name and observed result. |
| 3 | [HTTP route](solution/src/copilot/api/supervisor.py) and [guard](solution/src/copilot/guardrails/checks.py) | Add the typed route, use the authenticated identity, and require direct transport for the local approval store. Reuse the project guard and the standard HTTP response builder. |
| 4 | [Starter app](starter/src/copilot/api/app.py) · [Solution app](solution/src/copilot/api/app.py) | Wire the route to the same directory, tools, and approval store as `/ask`. Keep the baseline route available for comparison. |
| 5 | [Verifier](solution/src/copilot/agents/verify_supervisor.py) and [CLI](solution/src/copilot/cli.py) | Compare both routes on the supplied frozen cases. Measure request latency, score the observed status and citation, and inspect approval state and grants. Add the `supervisor-verify` command. |

Use this command from either shell to follow the API wiring line by line.
Git exits with code 1 when it finds differences. For new files, follow the
linked source in order and rerun the test from Step 2 after wiring the route.

```text
git diff --no-index -- sessions/26-multi-agent-i-supervisor-and-specialists/starter/src/copilot/api/app.py sessions/26-multi-agent-i-supervisor-and-specialists/solution/src/copilot/api/app.py
```

## 4. Run the learner implementation and compare the integrated app

**macOS (Terminal)**
```bash
python scripts/session.py test 26 --variant starter
python scripts/session.py run 26 --variant starter
python -m copilot supervisor-verify
python -m json.tool reports/cohort/session-26/starter/supervisor-verify.json
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py test 26 --variant starter
& $py scripts/session.py run 26 --variant starter
& $py -m copilot supervisor-verify
Get-Content reports/cohort/session-26/starter/supervisor-verify.json
```

The integrated report is at `reports/integrated/agents/supervisor-verify.json`.
The observed exercise covered 15 cases. Both routes scored 14, missing
`s26-05`, a short Mac VPN query. The laptop trace returned `KB-1054` after
three read calls. FinSight returned five pending requests, HTTP 403 on early
fulfilment, and zero grants. Both routes used zero provider tokens. Median
latency varies by machine and is recorded with all 15 samples per route.

Read the [comparison decision record](COMPARISON_ADR.md). Record your
observations in [evidence.md](evidence.md), including the blocked diagnostic
write and any quality differences, before continuing to Session 27.
