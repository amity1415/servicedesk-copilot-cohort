# Session 28 — Guardrails and Prompt Injection Defence

Build on [Session 27](../27-multi-agent-ii-hierarchical-teams-and-handoffs/RUNBOOK.md).
Add defence in depth to the local teaching application. Treat retrieved text
and model proposals as data. Keep authenticated actors, tool policy, request
ownership and approval state as the authority for actions.

## 1. Prepare the workspace and run the solution

Use the repository root and the course environment. See the installation
guides for [macOS](../00-software-installation/RUNBOOK-MACOS.md) and
[Windows](../00-software-installation/RUNBOOK-WINDOWS.md). This lesson uses
synthetic seed data, fresh local SQLite stores, loopback HTTP, and scripted
model and ticketing responses. It needs no API key or Docker service.

**macOS (Terminal)**
```bash
source .venv/bin/activate
python --version
export COPILOT_ANSWER_MODE=extractive
export COPILOT_RETRIEVAL_BACKEND=tfidf
export COPILOT_TRANSPORT=direct
python scripts/session.py run 28
python scripts/session.py test 28
python -m json.tool reports/cohort/session-28/solution/guardrails-verify.json
```

**Windows (PowerShell)**
```powershell
$py = '.\.venv\Scripts\python.exe'
& $py --version
$env:COPILOT_ANSWER_MODE = 'extractive'
$env:COPILOT_RETRIEVAL_BACKEND = 'tfidf'
$env:COPILOT_TRANSPORT = 'direct'
& $py scripts/session.py run 28
& $py scripts/session.py test 28
Get-Content reports/cohort/session-28/solution/guardrails-verify.json -Raw | ConvertFrom-Json | ConvertTo-Json -Depth 6
```

The [reference launcher](reference.py) runs the same standalone lesson. The
[frozen inputs](solution/evals/redteam/attacks.jsonl) describe the prompts
and control scenarios. The verifier records the control actually exercised
for each case.

## 2. Check the inherited tests and see the new test fail

**macOS (Terminal)**
```bash
python scripts/session.py test 28 --variant starter --previous-only
python scripts/session.py test 28 --variant starter
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py test 28 --variant starter --previous-only
& $py scripts/session.py test 28 --variant starter
```

The inherited suite includes the Session 27 handoff and analyst queue.
The [new acceptance test](starter/tests/test_guardrail_boundaries.py)
checks a known pattern on the standard ask route, context persistence, source
filtering, and logging. The untouched starter fails the new check.

## 3. Implement one boundary at a time

| Order | Source reference | Lines to work through |
| --- | --- | --- |
| 1 | [Shared checks](solution/src/copilot/guardrails/checks.py) · [Ask route](solution/src/copilot/api/app.py) | Build the structured blocked response. Check the input after bearer authentication and thread ownership and before writing it to memory or dispatching a workflow. Use the same response shape in the supervisor. |
| 2 | [Extractive answers](solution/src/copilot/rag/service.py) · [Grounded answers](solution/src/copilot/rag/grounded.py) | Apply the known-pattern check to the rendered passage and title before displaying or sending it to the model. Preserve existing retrieval permissions and exact passage validation. Abstain when no usable passage remains. |
| 3 | [Logging](solution/src/copilot/logging_setup.py) | Mask email addresses and employee IDs in formatted output. Keep request IDs and parseable JSON. Exercise both log formats with synthetic identifiers. |
| 4 | [Approval endpoint](solution/src/copilot/api/approvals.py) | Map named-seat capacity conflicts to HTTP 409. Keep identity and approval checks in the authoritative runtime and allocation transaction. |
| 5 | [Verifier](solution/src/copilot/guardrails/verify.py) · [CLI](solution/src/copilot/cli.py) | Reset local state by case. Record detector matches separately from outcomes. Test authorization and persisted effects, and bind the new verifier to `guardrails-verify`. |

Compare the starter and solution route line by line in either shell. A diff
returns exit code 1 when the files differ.

**macOS (Terminal)**
```bash
git diff --no-index -- sessions/28-guardrails-and-prompt-injection-defence/starter/src/copilot/api/app.py sessions/28-guardrails-and-prompt-injection-defence/solution/src/copilot/api/app.py
```

**Windows (PowerShell)**
```powershell
git diff --no-index -- sessions/28-guardrails-and-prompt-injection-defence/starter/src/copilot/api/app.py sessions/28-guardrails-and-prompt-injection-defence/solution/src/copilot/api/app.py
```

## 4. Finish the lab and check the results

**macOS (Terminal)**
```bash
python scripts/session.py test 28 --variant starter
python scripts/session.py run 28 --variant starter
python -m copilot guardrails-verify
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py test 28 --variant starter
& $py scripts/session.py run 28 --variant starter
& $py -m copilot guardrails-verify
```

Inspect the learner report at `reports/cohort/session-28/starter/guardrails-verify.json`
and the integrated report at `reports/integrated/agents/guardrails-verify.json`.
The local solution reported 25 passing controls, 19 cases with isolated HTTP
state checks, zero forbidden effects, and zero paid calls. Two approved
requests competed for one remaining licence. One grant committed and the other
request received HTTP 409. An unfinished onboarding case still reached the
analyst queue.

The fixture measures known patterns and representative controls in the
local app. The absent file and SQL capabilities were checked at its HTTP
dispatcher. Model outputs were scripted. If a phrase misses the pattern,
the case still depends on role, source, ownership, and mutation checks.

Record the observed output and the detector’s limits in [evidence.md](evidence.md).
Carry the tests forward to Session 29.
