# Session 21 coding runbook

Read the [lesson](README.md), [dataset guide](PROBLEM_STATEMENT_AND_DATASET.md)
and [completion policy](../../docs/SESSION_COMPLETION_POLICY.md).

## 1. Prepare the environment

Start in the repository root. Use Python 3.12 and install any missing software
using the [Windows or macOS setup index](../SETUP.md). Reuse your previous
session's environment if it already has the dependencies below.

**macOS (Terminal)**
```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev,ticketing,course,postgres,agents,protocols,telemetry,rag-local]"
python --version
```

**Windows (PowerShell)**
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev,ticketing,course,postgres,agents,protocols,telemetry,rag-local]"
python --version
```

The committed HR joiners, role profiles and catalogue. The verifier starts two local API instances in sequence and uses a temporary SQLite database. It needs no external HR service, PostgreSQL instance or model key.

## 2. Verify the previous session and run the supplied reference

**macOS (Terminal)**
```bash
python scripts/session.py test 21 --variant starter --previous-only
python scripts/session.py test 21 --variant starter
python sessions/21-planning-and-task-decomposition/reference.py
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 21 --variant starter --previous-only
& $py scripts/session.py test 21 --variant starter
& $py sessions/21-planning-and-task-decomposition/reference.py
```

The inherited checks pass on a fresh starter. Its full test run should fail
only the new exercise in `test_onboarding_plan.py`. The reference runs the complete
cumulative solution and prints a line starting with
`Onboarding plan verified`. It writes
`reports/cohort/session-21/solution/plan-verify.json`.

## 3. Implement the starter line by line

Open [the starter function](starter/src/copilot/agents/onboarding_plan.py) and locate
`OnboardingPlanner.advance`. Use [the completed source](solution/src/copilot/agents/onboarding_plan.py)
to compare your implementation after trying each step.
The [acceptance test](starter/tests/test_onboarding_plan.py) shows the observable contract.

1. Open `OnboardingPlanner.advance`. Start a transaction with `BEGIN IMMEDIATE`, then load the employee-scoped plan and recheck the candidate and start date. This serializes duplicate requests before either can change state.
2. Handle an explicit retry before the traversal. Allow it only when the account step failed once with retryable evidence. Append the replan event and reset failed or blocked steps to pending. Keep completed HR work.
3. Inside the step loop, skip any status other than pending. Check every prerequisite before invoking the handler. Write a blocked event and continue if any prerequisite is incomplete.
4. Increment the attempt counter immediately before `run_step`. Record evidence for successful steps. Turn the injected timeout into a retryable account failure and retain ordinary validation errors as failures.
5. Set the plan status by inspecting all five steps. Persist the updated plan and event trace inside the transaction and return the result. Confirm that reopening the same request reuses its stored plan.

To see the exact code lines that change from starter to solution, run this
command from the repository root. Git exits with status 1 when it finds
differences.

**macOS (Terminal)**
```bash
git diff --no-index -- "sessions/21-planning-and-task-decomposition/starter/src/copilot/agents/onboarding_plan.py" "sessions/21-planning-and-task-decomposition/solution/src/copilot/agents/onboarding_plan.py"
```

**Windows (PowerShell)**
```powershell
git diff --no-index -- "sessions/21-planning-and-task-decomposition/starter/src/copilot/agents/onboarding_plan.py" "sessions/21-planning-and-task-decomposition/solution/src/copilot/agents/onboarding_plan.py"
```

## 4. Run and complete the session

After saving your learner changes, run:

**macOS (Terminal)**
```bash
python scripts/session.py test 21 --variant starter
python scripts/session.py run 21 --variant starter
python scripts/session.py test 21
python -m copilot plan-verify
python -m pytest
python -m ruff check .
python -m ruff format --check .
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 21 --variant starter
& $py scripts/session.py run 21 --variant starter
& $py scripts/session.py test 21
& $py -m copilot plan-verify
& $py -m pytest
& $py -m ruff check .
& $py -m ruff format --check .
```

The learner test suite now passes. Read `reports/cohort/session-21/starter/plan-verify.json`
for your run, and `reports/integrated/agents/plan-verify.json` for the
integrated run. Confirm the previous workflow still works and compare the
observations rather than filenames, timings or process identifiers.

### What successful output looks like

Selected fields from the recorded [runtime evidence](verification/runtime-gate.json):

```json
{
  "ready_instances": 2,
  "restored_after_restart": true,
  "foreign_read_status": 404,
  "replay_idempotent": true
}
```

The failed trace marks laptop, licences and access blocked. The recovered trace records a single account retry. HR remains at one attempt.

Record your commands, observed output, and outstanding checks in
[evidence.md](evidence.md) before moving on. The [completion policy](../../docs/SESSION_COMPLETION_POLICY.md)
covers the formal instructor gate. The published checkpoint already contains
the instructor's verification record.
