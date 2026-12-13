# Session 22 coding runbook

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

The Session 21 onboarding API and the seeded repository data. The runner starts its own loopback API and SQLite state. Its memory and consent checks require no model key.

## 2. Verify the previous session and run the supplied reference

**macOS (Terminal)**
```bash
python scripts/session.py test 22 --variant starter --previous-only
python scripts/session.py test 22 --variant starter
python sessions/22-short-term-and-long-term-memory/reference.py
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 22 --variant starter --previous-only
& $py scripts/session.py test 22 --variant starter
& $py sessions/22-short-term-and-long-term-memory/reference.py
```

The inherited checks pass on a fresh starter. Its full test run should fail
only the new exercise in `test_employee_memory.py`. The reference runs the complete
cumulative solution and prints a line starting with
`Employee memory verified`. It writes
`reports/cohort/session-22/solution/memory-verify.json`.

## 3. Implement the starter line by line

Open [the starter function](starter/src/copilot/agents/employee_memory.py) and locate
`EmployeeMemory.observe`. Use [the completed source](solution/src/copilot/agents/employee_memory.py)
to compare your implementation after trying each step.
The [acceptance test](starter/tests/test_employee_memory.py) shows the observable contract.

1. In `observe`, derive one canonical topic from the question using the existing vocabulary. Keep the topic or `other` and discard the original question from this store.
2. Open a transaction, run `BEGIN IMMEDIATE`, and load the existing row using both employee and thread. Decode the stored topics and the omitted count or start with an empty history.
3. Append the topic. While the ASCII representation exceeds `CONTEXT_BUDGET`, remove the oldest topic and increment the omitted count. The byte length is a conservative upper bound for token count.
4. Upsert the JSON topic history using the employee and thread composite key. Check that a second employee with the same thread name gets an empty history.
5. Trace the existing consent, recall and delete routes. Verify that a new thread recalls the approved VPN preference while memory deletion leaves the completed onboarding plan available.

To see the exact code lines that change from starter to solution, run this
command from the repository root. Git exits with status 1 when it finds
differences.

**macOS (Terminal)**
```bash
git diff --no-index -- "sessions/22-short-term-and-long-term-memory/starter/src/copilot/agents/employee_memory.py" "sessions/22-short-term-and-long-term-memory/solution/src/copilot/agents/employee_memory.py"
```

**Windows (PowerShell)**
```powershell
git diff --no-index -- "sessions/22-short-term-and-long-term-memory/starter/src/copilot/agents/employee_memory.py" "sessions/22-short-term-and-long-term-memory/solution/src/copilot/agents/employee_memory.py"
```

## 4. Run and complete the session

After saving your learner changes, run:

**macOS (Terminal)**
```bash
python scripts/session.py test 22 --variant starter
python scripts/session.py run 22 --variant starter
python scripts/session.py test 22
python -m copilot memory-verify
python -m pytest
python -m ruff check .
python -m ruff format --check .
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 22 --variant starter
& $py scripts/session.py run 22 --variant starter
& $py scripts/session.py test 22
& $py -m copilot memory-verify
& $py -m pytest
& $py -m ruff check .
& $py -m ruff format --check .
```

The learner test suite now passes. Read `reports/cohort/session-22/starter/memory-verify.json`
for your run, and `reports/integrated/agents/memory-verify.json` for the
integrated run. Confirm the previous workflow still works and compare the
observations rather than filenames, timings or process identifiers.

### What successful output looks like

Selected fields from the recorded [runtime evidence](verification/runtime-gate.json):

```json
{
  "topic_token_upper_bound": 95,
  "topic_token_budget": 96,
  "approval_override_rejected": true,
  "onboarding_checkpoint_retained": true
}
```

After 25 VPN turns, one topic is omitted. A new thread recalls the consented VPN issue. Deletion returns an empty memory view and preserves onboarding.

Record your commands, observed output, and outstanding checks in
[evidence.md](evidence.md) before moving on. The [completion policy](../../docs/SESSION_COMPLETION_POLICY.md)
covers the formal instructor gate. The published checkpoint already contains
the instructor's verification record.
