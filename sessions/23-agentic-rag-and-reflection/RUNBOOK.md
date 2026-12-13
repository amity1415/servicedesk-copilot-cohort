# Session 23 coding runbook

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

The committed knowledge base and policy PDFs. Local checks use a scripted provider. For live acceptance only, configure your own model and API key in the root ignored `.env` and agree a usage budget.

## 2. Verify the previous session and run the supplied reference

**macOS (Terminal)**
```bash
python scripts/session.py test 23 --variant starter --previous-only
python scripts/session.py test 23 --variant starter
python sessions/23-agentic-rag-and-reflection/reference.py
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 23 --variant starter --previous-only
& $py scripts/session.py test 23 --variant starter
& $py sessions/23-agentic-rag-and-reflection/reference.py
```

The inherited checks pass on a fresh starter. Its full test run should fail
only the new exercise in `test_reflection.py`. The reference runs the complete
cumulative solution and prints a line starting with
`Reflection verified`. It writes
`reports/cohort/session-23/solution/reflection-verify.json`.

## 3. Implement the starter line by line

Open [the starter function](starter/src/copilot/rag/reflection.py) and locate
`reflect`. Use [the completed source](solution/src/copilot/rag/reflection.py)
to compare your implementation after trying each step.
The [acceptance test](starter/tests/test_reflection.py) shows the observable contract.

1. In `reflect`, start the timer, wrap the client in `MeteredClient`, and build the scope from the authenticated role, OS and region. Keep a trace for each attempt.
2. Write a small result builder that attaches the trace, call counts, provider usage and review latency. For a request that does not ask for a policy, abstain without a model call.
3. Loop over the original query and one expanded query. Call `search_pair` to retrieve a procedure and its current authorized policy. Record insufficient evidence when a complete pair cannot be found.
4. Run `select_passages` on the authorized pair. Reject unsupported quotes and any answer that does not cite both documents. Send only a supported extractive draft to the reviewer.
5. Return an accepted answer with its trace, or abstain when the second attempt fails. Verify that the deliberate unsupported first attempt is rejected and that the Session 22 memory route still records the VPN topic.

To see the exact code lines that change from starter to solution, run this
command from the repository root. Git exits with status 1 when it finds
differences.

**macOS (Terminal)**
```bash
git diff --no-index -- "sessions/23-agentic-rag-and-reflection/starter/src/copilot/rag/reflection.py" "sessions/23-agentic-rag-and-reflection/solution/src/copilot/rag/reflection.py"
```

**Windows (PowerShell)**
```powershell
git diff --no-index -- "sessions/23-agentic-rag-and-reflection/starter/src/copilot/rag/reflection.py" "sessions/23-agentic-rag-and-reflection/solution/src/copilot/rag/reflection.py"
```

## 4. Run and complete the session

After saving your learner changes, run:

**macOS (Terminal)**
```bash
python scripts/session.py test 23 --variant starter
python scripts/session.py run 23 --variant starter
python scripts/session.py test 23
python -m copilot reflection-verify
python -m pytest
python -m ruff check .
python -m ruff format --check .
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 23 --variant starter
& $py scripts/session.py run 23 --variant starter
& $py scripts/session.py test 23
& $py -m copilot reflection-verify
& $py -m pytest
& $py -m ruff check .
& $py -m ruff format --check .
```

The learner test suite now passes. Read `reports/cohort/session-23/starter/reflection-verify.json`
for your run, and `reports/integrated/agents/reflection-verify.json` for the
integrated run. Confirm the previous workflow still works and compare the
observations rather than filenames, timings or process identifiers.

### What successful output looks like

Selected fields from the recorded [runtime evidence](verification/runtime-gate.json):

```json
{
  "document_ids": ["KB-1017", "POL-006_v1.4"],
  "model_calls": 3,
  "unsupported_draft_caught": true,
  "previous_memory_workflow": true
}
```

The scripted case records unsupported citation followed by supported. The archived live case recorded two calls and 1,442 provider tokens. Live token counts and latency can vary.

### Separate live model check

From the repository root, confirm the provider and model in the ignored `.env`
and agree a usage budget. Then run the bounded verifier:

**macOS (Terminal)**
```bash
python -m copilot reflection-verify --live
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py -m copilot reflection-verify --live
```

Inspect `reports/integrated/agents/reflection-live.json` for both documents,
provider usage and reviewer latency. The scripted report cannot satisfy this
live check. The repository already records the instructor's verified live run.

Record your commands, observed output, and outstanding checks in
[evidence.md](evidence.md) before moving on. The [completion policy](../../docs/SESSION_COMPLETION_POLICY.md)
covers the formal instructor gate. The published checkpoint already contains
the instructor's verification record.
