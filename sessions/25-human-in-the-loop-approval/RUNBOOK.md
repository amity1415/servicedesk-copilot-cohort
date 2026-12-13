# Session 25 — Human-in-the-loop approval

Build the FinSight access workflow on the [Session 24 solution](../24-self-correction-error-handling-and-retries/RUNBOOK.md). The local exercise uses the supplied synthetic directory and a fresh SQLite database. It needs no API key, Docker service, or paid model call.

## 1. Set up the workspace and run the finished example

Open the repository root in VS Code. Use the matching installation guide for a new checkout. The commands select the local extractive backend for the inherited VPN smoke test and the direct adapter for approvals.

**macOS (Terminal)**
```bash
ls pyproject.toml
source .venv/bin/activate
python --version
export COPILOT_ANSWER_MODE=extractive
export COPILOT_RETRIEVAL_BACKEND=tfidf
export COPILOT_TRANSPORT=direct
python scripts/session.py run 25
python scripts/session.py test 25
python -m json.tool reports/cohort/session-25/solution/approval-verify.json
```

**Windows (PowerShell)**
```powershell
Get-Item pyproject.toml
$py = '.\.venv\Scripts\python.exe'
& $py --version
$env:COPILOT_ANSWER_MODE = 'extractive'
$env:COPILOT_RETRIEVAL_BACKEND = 'tfidf'
$env:COPILOT_TRANSPORT = 'direct'
& $py scripts/session.py run 25
& $py scripts/session.py test 25
Get-Content reports/cohort/session-25/solution/approval-verify.json
```

[Windows setup](../00-software-installation/RUNBOOK-WINDOWS.md) · [macOS setup](../00-software-installation/RUNBOOK-MACOS.md)

The [standalone reference launcher](reference.py) runs the same cumulative solution.

## 2. Confirm the inherited baseline and reproduce the starter failure

**macOS (Terminal)**
```bash
python scripts/session.py test 25 --variant starter --previous-only
python scripts/session.py test 25 --variant starter
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py test 25 --variant starter --previous-only
& $py scripts/session.py test 25 --variant starter
```

The inherited suite includes Session 24’s retry tests and should pass. The new [approval tests](starter/tests/test_approval_workflow.py) fail because the starter lacks FinSight intake and persistence.

## 3. Implement one behavior at a time

Edit the `starter` tree. Follow the reference files in this order.

| Step | Reference | Lines and behavior to work through |
| --- | --- | --- |
| 1 | [Approval storage](solution/src/copilot/tools/runtime.py) | Create the request, decision, grant, and audit tables. Bind the idempotency key to the employee and application. Derive the manager and data owner from the seeded data. |
| 2 | [Decision and fulfilment](solution/src/copilot/tools/runtime.py) | Validate the named approver before writing the decision. Keep the first approval pending, reject on either approver’s rejection, and finalize only when both required approvals exist. Recheck the decision records and named-seat capacity under one write transaction before committing the grant and status. |
| 3 | [HTTP routes](solution/src/copilot/api/approvals.py) | Scope the pending list by approver, take identity from bearer authentication, let the runtime reject unauthorized actors, and return a conflict for a repeated decision. |
| 4 | [Starter API](starter/src/copilot/api/app.py) · [Reference API](solution/src/copilot/api/app.py) | Construct the runtime from the app's data and state paths. Register approval routes after HTTP middleware. Dispatch the FinSight intake before diagnostic and retrieval handling. |
| 5 | [Starter CLI](starter/src/copilot/cli.py) · [Reference CLI](solution/src/copilot/cli.py) | Register `approval-verify` and call the supplied verifier with the course data and report paths. |

Run the following from the repository root in either shell to inspect the changed lines in a file already in the starter. Git returns exit code 1 when it finds changes. For new files in Steps 1 and 3, read the linked solution in order and use the test assertions to check the contracts.

```text
git diff --no-index -- sessions/25-human-in-the-loop-approval/starter/src/copilot/api/app.py sessions/25-human-in-the-loop-approval/solution/src/copilot/api/app.py
```

## 4. Run the learner implementation and compare the integrated app

**macOS (Terminal)**
```bash
python scripts/session.py test 25 --variant starter
python scripts/session.py run 25 --variant starter
python -m copilot approval-verify
python -m json.tool reports/cohort/session-25/starter/approval-verify.json
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py test 25 --variant starter
& $py scripts/session.py run 25 --variant starter
& $py -m copilot approval-verify
Get-Content reports/cohort/session-25/starter/approval-verify.json
```

The integrated report is at `reports/integrated/agents/approval-verify.json`. Both solution runs observed the following output.

```json
{
  "statuses": ["pending", "pending", "approved", "fulfilled"],
  "rejected_status": "rejected",
  "unauthorized_decision": 403,
  "decision_replay": 409,
  "grants": 1,
  "audited_decisions": 3,
  "previous_vpn_citation": "KB-1017",
  "paid_calls": 0
}
```

The concurrency test expects one successful claim, one capacity conflict, and one grant. Record results in [evidence.md](evidence.md), then carry the implementation into Session 26. See the [completion policy](../../docs/SESSION_COMPLETION_POLICY.md) for the instructor gate.
