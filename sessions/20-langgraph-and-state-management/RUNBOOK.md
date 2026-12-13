# Session 20 — LangGraph checkpoint and resume

Convert the diagnostic loop into a graph with PostgreSQL checkpoints. Resume it after restart and prove safe ticket replay.

## 1. Open the project and prepare PowerShell

In VS Code, choose **File → Open Folder** and select the repository. Choose
**Terminal → New Terminal** and use PowerShell. Paste one command at a time.
Keep the terminal at the repository root, even when editing session files.

**macOS (Terminal)**
```bash
pwd
ls -l pyproject.toml
source .venv/bin/activate
python --version
```

**Windows (PowerShell)**
```powershell
Get-Location
Get-Item pyproject.toml
$py = '.\.venv\Scripts\python.exe'
& $py --version
```

If the last command cannot find Python, follow the
[beginner installation walkthrough](../../docs/BEGINNER_RUNBOOK.md#1-set-up-the-learner-checkout).
Set `$py` again whenever you open a new terminal.

**For this session.** Install `agents,postgres` and start the database. The verifier starts separate API processes with isolated checkpoint state.

**macOS (Terminal)**
```bash
python -m pip install -e ".[agents,postgres]"
docker compose up -d --wait db
docker compose exec -T db pg_isready -U copilot -d copilot
```

**Windows (PowerShell)**
```powershell
& $py -m pip install -e ".[agents,postgres]"
docker compose up -d --wait db
docker compose exec -T db pg_isready -U copilot -d copilot
```

### macOS terminal

Open the checkout in VS Code. In a terminal at the repository root, follow the
[macOS installation steps](../00-software-installation/RUNBOOK-MACOS.md) if
you still need to create the environment. Run these commands to prepare the
lesson, check the finished example and verify the inherited baseline.

**macOS (Terminal)**
```bash
source .venv/bin/activate
python --version
python -m pip install -e ".[agents,postgres]"
docker compose up -d --wait db
docker compose exec -T db pg_isready -U copilot -d copilot
python scripts/session.py run 20
python scripts/session.py test 20
python -m json.tool reports/cohort/session-20/solution/graph-verify.json
python scripts/session.py test 20 --variant starter --previous-only
```

**Windows (PowerShell)**
```powershell
$py = '.\.venv\Scripts\python.exe'
& $py --version
& $py -m pip install -e ".[agents,postgres]"
docker compose up -d --wait db
docker compose exec -T db pg_isready -U copilot -d copilot
& $py scripts/session.py run 20
& $py scripts/session.py test 20
Get-Content reports/cohort/session-20/solution/graph-verify.json -Raw | ConvertFrom-Json | ConvertTo-Json -Depth 6
& $py scripts/session.py test 20 --variant starter --previous-only
```

Before editing, run the first command below to see the expected starter
failure for this lesson. After Step 4, rerun it and continue once it passes.

**macOS (Terminal)**
```bash
python scripts/session.py test 20 --variant starter
python scripts/session.py run 20 --variant starter
python -m copilot graph-verify
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 20 --variant starter
& $py scripts/session.py run 20 --variant starter
& $py -m copilot graph-verify
```

Use Steps 2 and 5 below to identify the output to inspect. The PowerShell
inspection commands display selected fields from the same output.

## 2. Run the finished example

The first command runs the completed lesson. The second checks it with
pytest. Wait for the PowerShell prompt before moving to the next command.

**macOS (Terminal)**
```bash
python scripts/session.py run 20
python scripts/session.py test 20
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py run 20
& $py scripts/session.py test 20
```

Inspect the output:

**macOS (Terminal)**
```bash
python -c 'import json, sys; r=json.load(open(sys.argv[1], encoding="utf-8-sig")); print(json.dumps(r["request_3"], indent=2))' 'reports/cohort/session-20/solution/graph-verify.json'
python -c 'import json, sys; r=json.load(open(sys.argv[1], encoding="utf-8-sig")); pick=lambda item: {key: item.get(key) for key in ["schema", "process_ids"]}; v=r["observed"]; print(json.dumps([pick(item) for item in v] if isinstance(v, list) else pick(v), indent=2))' 'reports/cohort/session-20/solution/graph-verify.json'
```

**Windows (PowerShell)**
```powershell
$r = Get-Content 'reports/cohort/session-20/solution/graph-verify.json' -Raw | ConvertFrom-Json
$r.request_3 | ConvertTo-Json -Depth 6
$r.observed | Select-Object schema, process_ids
```

The first process pauses after `get_assets`. A different employee receives 403. The owner resumes with `check_service_status` and `search_kb`, and repeated ticket creation returns the same ticket.

**Observed example.** The archived PostgreSQL graph result reported `initial_tools: ["get_assets"]` and `foreign_resume_status: 403`.

## 3. Run the learner's tests

**macOS (Terminal)**
```bash
python scripts/session.py test 20 --variant starter --previous-only
python scripts/session.py test 20 --variant starter
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py test 20 --variant starter --previous-only
& $py scripts/session.py test 20 --variant starter
```

The first command checks the inherited baseline. It should pass before you edit. The final command checks new learner behavior. A new acceptance check should
fail on the untouched starter. Open the first failing test named by PowerShell
under the starter's `tests` folder and look at its input and expected result.
This session's new test files are [test_diagnostic_graph.py](starter/tests/test_diagnostic_graph.py).

## 4. Write the code

In the VS Code Explorer, open `sessions/20-langgraph-and-state-management/starter/src/copilot`.
The paths below are relative to that folder. Create files marked **new** in the
starter tree. Save with **Ctrl+S** after each change and rerun the final command
from Step 3. Use the reference links to compare one function at a time.

| Order | File | Change to make |
| --- | --- | --- |
| 1 | `agents/diagnostic_graph.py` **new** · [reference](solution/src/copilot/agents/diagnostic_graph.py) | Define typed graph state, decision and tool nodes, and conditional routing. |
| 2 | `agents/checkpointed_diagnostics.py` **new** · [reference](solution/src/copilot/agents/checkpointed_diagnostics.py) | Bind the PostgreSQL checkpoint to the thread owner and resume from its saved point. |
| 3 | `api/diagnostic_graph.py` **new** · [reference](solution/src/copilot/api/diagnostic_graph.py) | Expose the authenticated streaming and resume endpoint. |
| 4 | `agents/verify_graph.py` **new** · [reference](solution/src/copilot/agents/verify_graph.py) | Verify checkpoint persistence across separate API processes, owner-only resume, and single-ticket replay. |

For additional wiring, see [agents/diagnostics.py](solution/src/copilot/agents/diagnostics.py), [api/app.py](solution/src/copilot/api/app.py), [config.py](solution/src/copilot/config.py).

Bring forward your results from the [previous session](../19-the-agent-loop-written-by-hand/RUNBOOK.md)
and confirm the inherited tests pass in Step 3.

Follow the changed lines in the first reference file with this command from
the repository root. For the remaining rows, substitute their file paths.
Use `/dev/null` for a new file with no starter copy. Git exits with code 1
when it finds differences.

```text
git diff --no-index -- "/dev/null" "sessions/20-langgraph-and-state-management/solution/src/copilot/agents/diagnostic_graph.py"
```

The [runnable reference script](reference.py) also accompanies this lesson.

Follow the [numbered lab instructions](STEPS_TO_FOLLOW.md) for the deliberate
failure exercise and full exit criteria.

## 5. Run your code and check the result

**macOS (Terminal)**
```bash
python scripts/session.py test 20 --variant starter
python scripts/session.py run 20 --variant starter
ls -l 'reports/cohort/session-20/starter/graph-verify.json'
git status --short
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py test 20 --variant starter
& $py scripts/session.py run 20 --variant starter
Get-Item 'reports/cohort/session-20/starter/graph-verify.json'
git status --short
```

The learner tests and run should both succeed. Record the process IDs and initial and resumed tool sequences. Check the persisted ticket count. The verifier steps carry out the restart. Save the commands and
observed results in [evidence.md](evidence.md).

To compare with the root application, run:

**macOS (Terminal)**
```bash
python -m copilot graph-verify
```

**Windows (PowerShell)**
```powershell
& $py -m copilot graph-verify
```

The `--variant starter` command above runs your learner code. This comparison
runs the integrated application from the repository root.
