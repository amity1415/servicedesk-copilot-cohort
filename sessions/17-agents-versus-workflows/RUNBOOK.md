# Session 17 — Fixed password-reset workflow

Create and read back a help-desk ticket through a deterministic workflow, with a stable retry key and explicit risk rules.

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

**For this session.** Start Docker, the PostgreSQL directory seed, and the ticketing mock. The verifier uses separate fault-test state.

**macOS (Terminal)**
```bash
python -m pip install -e ".[postgres]"
docker compose up -d --wait db ticketing
docker compose exec -T db pg_isready -U copilot -d copilot
curl --fail --silent --show-error http://127.0.0.1:8081/health
```

**Windows (PowerShell)**
```powershell
& $py -m pip install -e ".[postgres]"
docker compose up -d --wait db ticketing
docker compose exec -T db pg_isready -U copilot -d copilot
Invoke-RestMethod http://127.0.0.1:8081/health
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
python -m pip install -e ".[postgres]"
docker compose up -d --wait db ticketing
docker compose exec -T db pg_isready -U copilot -d copilot
curl --fail --silent --show-error http://127.0.0.1:8081/health
python scripts/session.py run 17
python scripts/session.py test 17
python -m json.tool reports/cohort/session-17/solution/workflow-verify.json
python scripts/session.py test 17 --variant starter --previous-only
```

**Windows (PowerShell)**
```powershell
$py = '.\.venv\Scripts\python.exe'
& $py --version
& $py -m pip install -e ".[postgres]"
docker compose up -d --wait db ticketing
docker compose exec -T db pg_isready -U copilot -d copilot
Invoke-RestMethod http://127.0.0.1:8081/health
& $py scripts/session.py run 17
& $py scripts/session.py test 17
Get-Content reports/cohort/session-17/solution/workflow-verify.json -Raw | ConvertFrom-Json | ConvertTo-Json -Depth 6
& $py scripts/session.py test 17 --variant starter --previous-only
```

Before editing, run the first command below to see the expected starter
failure for this lesson. After Step 4, rerun it and continue once it passes.

**macOS (Terminal)**
```bash
python scripts/session.py test 17 --variant starter
python scripts/session.py run 17 --variant starter
python -m copilot workflow-verify
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 17 --variant starter
& $py scripts/session.py run 17 --variant starter
& $py -m copilot workflow-verify
```

Use Steps 2 and 5 below to identify the output to inspect. The PowerShell
inspection commands display selected fields from the same output.

## 2. Run the finished example

The first command runs the completed lesson. The second checks it with
pytest. Wait for the PowerShell prompt before moving to the next command.

**macOS (Terminal)**
```bash
python scripts/session.py run 17
python scripts/session.py test 17
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py run 17
& $py scripts/session.py test 17
```

Inspect the output:

**macOS (Terminal)**
```bash
python -c 'import json, sys; r=json.load(open(sys.argv[1], encoding="utf-8-sig")); print(json.dumps(r["directory"], indent=2))' 'reports/cohort/session-17/solution/workflow-verify.json'
python -c 'import json, sys; r=json.load(open(sys.argv[1], encoding="utf-8-sig")); print(json.dumps(r["workflow"], indent=2))' 'reports/cohort/session-17/solution/workflow-verify.json'
python -c 'import json, sys; r=json.load(open(sys.argv[1], encoding="utf-8-sig")); print(json.dumps(r["outage"], indent=2))' 'reports/cohort/session-17/solution/workflow-verify.json'
```

**Windows (PowerShell)**
```powershell
$r = Get-Content 'reports/cohort/session-17/solution/workflow-verify.json' -Raw | ConvertFrom-Json
$r.directory | ConvertTo-Json -Depth 4
$r.workflow | ConvertTo-Json -Depth 5
$r.outage | ConvertTo-Json -Depth 5
```

The verified path reads back the ticket, repeats the same request, and recovers after a temporary 503.

**Observed example.** The archived local workflow reported `ticket_count_delta: 1` and `idempotent_replay: true`.

## 3. Run the learner's tests

**macOS (Terminal)**
```bash
python scripts/session.py test 17 --variant starter --previous-only
python scripts/session.py test 17 --variant starter
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py test 17 --variant starter --previous-only
& $py scripts/session.py test 17 --variant starter
```

The first command checks the inherited baseline. It should pass before you edit. The final command checks new learner behavior. A new acceptance check should
fail on the untouched starter. Open the first failing test named by PowerShell
under the starter's `tests` folder and look at its input and expected result.
This session's new test files are [test_password_reset_workflow.py](starter/tests/test_password_reset_workflow.py).

## 4. Write the code

In the VS Code Explorer, open `sessions/17-agents-versus-workflows/starter/src/copilot`.
The paths below are relative to that folder. Create files marked **new** in the
starter tree. Save with **Ctrl+S** after each change and rerun the final command
from Step 3. Use the reference links to compare one function at a time.

| Order | File | Change to make |
| --- | --- | --- |
| 1 | `tools/ticketing.py` **new** · [reference](solution/src/copilot/tools/ticketing.py) | Send the validated draft over HTTP using a stable idempotency key. |
| 2 | `tools/password_reset.py` **new** · [reference](solution/src/copilot/tools/password_reset.py) | Build the fixed password-reset intake and route the draft under the documented risk rules. |
| 3 | [api/app.py](starter/src/copilot/api/app.py) · [reference](solution/src/copilot/api/app.py) | Route authenticated reset requests to the workflow and retain the thread context. |
| 4 | `tools/verify_workflow.py` **new** · [reference](solution/src/copilot/tools/verify_workflow.py) | Read back the ticket and test replay and a temporary service failure using isolated state. |

Bring forward your results from the [previous session](../16-rag-as-a-fastapi-service/RUNBOOK.md)
and confirm the inherited tests pass in Step 3.

Follow the changed lines in the first reference file with this command from
the repository root. For the remaining rows, substitute their file paths.
Use `/dev/null` for a new file with no starter copy. Git exits with code 1
when it finds differences.

```text
git diff --no-index -- "/dev/null" "sessions/17-agents-versus-workflows/solution/src/copilot/tools/ticketing.py"
```

The [runnable reference script](reference.py) also accompanies this lesson.

Follow the [numbered lab instructions](STEPS_TO_FOLLOW.md) for the deliberate
failure exercise and full exit criteria.

## 5. Run your code and check the result

**macOS (Terminal)**
```bash
python scripts/session.py test 17 --variant starter
python scripts/session.py run 17 --variant starter
ls -l 'reports/cohort/session-17/starter/workflow-verify.json'
git status --short
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py test 17 --variant starter
& $py scripts/session.py run 17 --variant starter
Get-Item 'reports/cohort/session-17/starter/workflow-verify.json'
git status --short
```

The learner tests and run should both succeed. Record the ticket ID before and after replay. Verify both refer to the same persisted ticket. Save the commands and
observed results in [evidence.md](evidence.md).

To compare with the root application, run:

**macOS (Terminal)**
```bash
python -m copilot workflow-verify
```

**Windows (PowerShell)**
```powershell
& $py -m copilot workflow-verify
```

The `--variant starter` command above runs your learner code. This comparison
runs the integrated application from the repository root.
