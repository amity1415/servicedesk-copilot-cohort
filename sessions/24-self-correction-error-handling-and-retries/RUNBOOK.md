# Session 24 coding runbook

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

The committed employee and ticket seed files. The runner starts the ticketing mock and Copilot on temporary loopback ports. You do not need to start Docker, PostgreSQL or a paid model.

## 2. Verify the previous session and run the supplied reference

**macOS (Terminal)**
```bash
python scripts/session.py test 24 --variant starter --previous-only
python scripts/session.py test 24 --variant starter
python sessions/24-self-correction-error-handling-and-retries/reference.py
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 24 --variant starter --previous-only
& $py scripts/session.py test 24 --variant starter
& $py sessions/24-self-correction-error-handling-and-retries/reference.py
```

The inherited checks pass on a fresh starter. Its full test run should fail
only the new exercise in `test_ticket_retry_budget.py`. The reference runs the complete
cumulative solution and prints a line starting with
`Ticket fault matrix verified`. It writes
`reports/cohort/session-24/solution/retry-verify.json`.

## 3. Implement the starter line by line

Open [the starter function](starter/src/copilot/tools/ticket_retry.py) and locate
`retry_after`. Use [the completed source](solution/src/copilot/tools/ticket_retry.py)
to compare your implementation after trying each step.
The [acceptance test](starter/tests/test_ticket_retry_budget.py) shows the observable contract.

1. Open `retry_after`. Return zero when there is no header so ordinary backoff still applies.
2. For an ASCII decimal header of at most nine digits, return the delay in seconds as an integer.
3. Otherwise parse the standard HTTP date. Ignore dates without a time zone and convert valid dates to seconds relative to the current UTC time. Clamp past dates to zero.
4. Catch malformed or out-of-range dates and return zero. Keep the existing comparison between the remaining deadline and the larger of the backoff and server delay.
5. Trace how `persist_intent` records a stable key and payload fingerprint before the first write. Verify that both attempts use the same key after a committed timeout and that changed retry arguments are rejected.

To see the exact code lines that change from starter to solution, run this
command from the repository root. Git exits with status 1 when it finds
differences.

**macOS (Terminal)**
```bash
git diff --no-index -- "sessions/24-self-correction-error-handling-and-retries/starter/src/copilot/tools/ticket_retry.py" "sessions/24-self-correction-error-handling-and-retries/solution/src/copilot/tools/ticket_retry.py"
```

**Windows (PowerShell)**
```powershell
git diff --no-index -- "sessions/24-self-correction-error-handling-and-retries/starter/src/copilot/tools/ticket_retry.py" "sessions/24-self-correction-error-handling-and-retries/solution/src/copilot/tools/ticket_retry.py"
```

## 4. Run and complete the session

After saving your learner changes, run:

**macOS (Terminal)**
```bash
python scripts/session.py test 24 --variant starter
python scripts/session.py run 24 --variant starter
python scripts/session.py test 24
python -m copilot retry-verify
python -m pytest
python -m ruff check .
python -m ruff format --check .
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 24 --variant starter
& $py scripts/session.py run 24 --variant starter
& $py scripts/session.py test 24
& $py -m copilot retry-verify
& $py -m pytest
& $py -m ruff check .
& $py -m ruff format --check .
```

The learner test suite now passes. Read `reports/cohort/session-24/starter/retry-verify.json`
for your run, and `reports/integrated/agents/retry-verify.json` for the
integrated run. Confirm the previous workflow still works and compare the
observations rather than filenames, timings or process identifiers.

### What successful output looks like

Selected fields from the recorded [runtime evidence](verification/runtime-gate.json):

```json
{
  "persisted_new_tickets": 1,
  "attempts": 2,
  "idempotent_replay_response": true,
  "duplicates": 0
}
```

The report also records three attempts before escalating on 503, one attempt before escalating on 429, and both Session 23 reflection citations.

Record your commands, observed output, and outstanding checks in
[evidence.md](evidence.md) before moving on. The [completion policy](../../docs/SESSION_COMPLETION_POLICY.md)
covers the formal instructor gate. The published checkpoint already contains
the instructor's verification record.
