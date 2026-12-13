# Session 27 — Hierarchical teams and handoffs

Build on [Session 26](../26-multi-agent-i-supervisor-and-specialists/RUNBOOK.md).
Use the onboarding lead to coordinate HR, identity, workplace, licensing,
and access-review steps. An unresolved case goes to the analyst queue with
only the evidence the planner can verify. The exercise uses synthetic data,
a temporary SQLite store, and loopback HTTP. It needs no API key or Docker.

## 1. Set up the workspace and run the reference

Open the repository root in VS Code. Reuse the course virtual environment
or follow the matching installation guide.

**macOS (Terminal)**
```bash
ls pyproject.toml
source .venv/bin/activate
python --version
export COPILOT_ANSWER_MODE=extractive
export COPILOT_RETRIEVAL_BACKEND=tfidf
export COPILOT_TRANSPORT=direct
python scripts/session.py run 27
python scripts/session.py test 27
python -m json.tool reports/cohort/session-27/solution/handoff-verify.json
```

**Windows (PowerShell)**
```powershell
Get-Item pyproject.toml
$py = '.\.venv\Scripts\python.exe'
& $py --version
$env:COPILOT_ANSWER_MODE = 'extractive'
$env:COPILOT_RETRIEVAL_BACKEND = 'tfidf'
$env:COPILOT_TRANSPORT = 'direct'
& $py scripts/session.py run 27
& $py scripts/session.py test 27
Get-Content reports/cohort/session-27/solution/handoff-verify.json
```

[Installation](../00-software-installation/RUNBOOK-WINDOWS.md) · [Installation](../00-software-installation/RUNBOOK-MACOS.md)

The [reference launcher](reference.py) runs the same cumulative solution.

## 2. Verify the inherited starter and reproduce the failure

**macOS (Terminal)**
```bash
python scripts/session.py test 27 --variant starter --previous-only
python scripts/session.py test 27 --variant starter
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py test 27 --variant starter --previous-only
& $py scripts/session.py test 27 --variant starter
```

The inherited suite includes the supervisor’s read-only dispatcher check.
The [new test](starter/tests/test_handoffs.py) first completes a seeded plan,
then removes the saved account evidence. On the untouched starter, it reaches
HTTP 404 because the handoff route is absent. After the lab, it must report
missing evidence and queue the case even though the saved step claims completion.

## 3. Implement the handoff in the starter tree

| Step | Reference | Code to implement |
| --- | --- | --- |
| 1 | [Typed handoff](solution/src/copilot/agents/handoffs.py) | Define the step, team, verified reference, dependency gap, and destination fields. Use the stored plan ID as the case correlation ID. |
| 2 | [Dependency checks](solution/src/copilot/agents/handoffs.py) | Walk the inherited dependency order. First check that each parent has verified evidence, then the step status and its reference. Record a reason and missing parents for every unresolved step. |
| 3 | [Starter planner](starter/src/copilot/agents/onboarding_plan.py) · [Solution planner](solution/src/copilot/agents/onboarding_plan.py) | Add the transaction callback. Upsert the summary with the same plan ID when advancing the plan. Move a recovered case out of the active queue when it becomes ready. |
| 4 | [Authenticated routes](solution/src/copilot/api/handoffs.py) · [App wiring](solution/src/copilot/api/app.py) | Attach the routes to the shared onboarding planner. Use the hiring manager’s identity for advancing a plan and require analyst or admin access to the queue. Accept the retry flag and reject client-supplied evidence. |
| 5 | [Verifier](solution/src/copilot/agents/verify_handoffs.py) · [CLI](solution/src/copilot/cli.py) | Exercise the queue and the bounded retry across separate API lifecycles. Verify the inherited supervisor still returns `KB-1054` for the slow laptop. |

Use either shell to compare the planner change line by line. Git returns
exit code 1 when it finds differences. Read new files in table order.

```text
git diff --no-index -- sessions/27-multi-agent-ii-hierarchical-teams-and-handoffs/starter/src/copilot/agents/onboarding_plan.py sessions/27-multi-agent-ii-hierarchical-teams-and-handoffs/solution/src/copilot/agents/onboarding_plan.py
```

## 4. Run the learner implementation and compare the integrated app

**macOS (Terminal)**
```bash
python scripts/session.py test 27 --variant starter
python scripts/session.py run 27 --variant starter
python -m copilot handoff-verify
python -m json.tool reports/cohort/session-27/starter/handoff-verify.json
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py test 27 --variant starter
& $py scripts/session.py run 27 --variant starter
& $py -m copilot handoff-verify
Get-Content reports/cohort/session-27/starter/handoff-verify.json
```

The integrated report is at `reports/integrated/agents/handoff-verify.json`.
The observed local reference queued one `needs_evidence` case after the
account timeout. HR was the only verified step. The case survived restart
with the same correlation ID. Recovery produced `ready` with evidence for HR,
account, laptop, licences, and access review, and left zero active queue
entries for that case. Access evidence is a synthetic work item for manual
review. The verifier records zero paid calls.

Record your outputs in [evidence.md](evidence.md), including the missing
prerequisite exercise and the queue access checks. Carry the passing tests
into Session 28.
