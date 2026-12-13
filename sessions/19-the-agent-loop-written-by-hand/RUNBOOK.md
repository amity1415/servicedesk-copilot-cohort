# Session 19 — Hand-written diagnostic loop

Implement decision, allowed action, and observation. Stop on an answer or an explicit escalation when the budget is exhausted.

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

**For this session.** The loopback verifier uses scripted decisions. The paid comparison is a separate exercise.

### macOS terminal

Open the checkout in VS Code. In a terminal at the repository root, follow the
[macOS installation steps](../00-software-installation/RUNBOOK-MACOS.md) if
you still need to create the environment. Run these commands to prepare the
lesson, check the finished example and verify the inherited baseline.

**macOS (Terminal)**
```bash
source .venv/bin/activate
python --version
python scripts/session.py run 19
python scripts/session.py test 19
python -m json.tool reports/cohort/session-19/solution/react-verify.json
python scripts/session.py test 19 --variant starter --previous-only
```

**Windows (PowerShell)**
```powershell
$py = '.\.venv\Scripts\python.exe'
& $py --version
& $py scripts/session.py run 19
& $py scripts/session.py test 19
Get-Content reports/cohort/session-19/solution/react-verify.json -Raw | ConvertFrom-Json | ConvertTo-Json -Depth 6
& $py scripts/session.py test 19 --variant starter --previous-only
```

Before editing, run the first command below to see the expected starter
failure for this lesson. After Step 4, rerun it and continue once it passes.

**macOS (Terminal)**
```bash
python scripts/session.py test 19 --variant starter
python scripts/session.py run 19 --variant starter
python -m copilot react-verify
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 19 --variant starter
& $py scripts/session.py run 19 --variant starter
& $py -m copilot react-verify
```

Use Steps 2 and 5 below to identify the output to inspect. The PowerShell
inspection commands display selected fields from the same output.

## 2. Run the finished example

The first command runs the completed lesson. The second checks it with
pytest. Wait for the PowerShell prompt before moving to the next command.

**macOS (Terminal)**
```bash
python scripts/session.py run 19
python scripts/session.py test 19
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py run 19
& $py scripts/session.py test 19
```

Inspect the output:

**macOS (Terminal)**
```bash
python -c 'import json, sys; r=json.load(open(sys.argv[1], encoding="utf-8-sig")); print(json.dumps(r["trajectory"], indent=2))' 'reports/cohort/session-19/solution/react-verify.json'
python -c 'import json, sys; r=json.load(open(sys.argv[1], encoding="utf-8-sig")); print(json.dumps(r["runaway"], indent=2))' 'reports/cohort/session-19/solution/react-verify.json'
python -c 'import json, sys; r=json.load(open(sys.argv[1], encoding="utf-8-sig")); pick=lambda item: {key: item.get(key) for key in ["tickets_written", "paid_calls"]}; v=r; print(json.dumps([pick(item) for item in v] if isinstance(v, list) else pick(v), indent=2))' 'reports/cohort/session-19/solution/react-verify.json'
```

**Windows (PowerShell)**
```powershell
$r = Get-Content 'reports/cohort/session-19/solution/react-verify.json' -Raw | ConvertFrom-Json
$r.trajectory | ConvertTo-Json -Depth 6
$r.runaway | ConvertTo-Json -Depth 6
$r | Select-Object tickets_written, paid_calls
```

The normal path reads the device, incident and KB, then cites `KB-1054`. The repeated-decision fixture stops at the step limit.

**Observed example.** The archived loopback diagnostic returned `trajectory.status: suggested_fixes` and `tickets_written: 0`.

## 3. Run the learner's tests

**macOS (Terminal)**
```bash
python scripts/session.py test 19 --variant starter --previous-only
python scripts/session.py test 19 --variant starter
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py test 19 --variant starter --previous-only
& $py scripts/session.py test 19 --variant starter
```

The first command checks the inherited baseline. It should pass before you edit. The final command checks new learner behavior. A new acceptance check should
fail on the untouched starter. Open the first failing test named by PowerShell
under the starter's `tests` folder and look at its input and expected result.
This session's new test files are [test_react_diagnostics.py](starter/tests/test_react_diagnostics.py).

## 4. Write the code

In the VS Code Explorer, open `sessions/19-the-agent-loop-written-by-hand/starter/src/copilot`.
The paths below are relative to that folder. Create files marked **new** in the
starter tree. Save with **Ctrl+S** after each change and rerun the final command
from Step 3. Use the reference links to compare one function at a time.

| Order | File | Change to make |
| --- | --- | --- |
| 1 | `agents/react.py` **new** · [reference](solution/src/copilot/agents/react.py) | Implement the loop, tool allow-list, argument validation and step budget. |
| 2 | `agents/diagnostics.py` **new** · [reference](solution/src/copilot/agents/diagnostics.py) | Wire asset, incident and KB lookups, and preserve observations in the result. |
| 3 | [api/app.py](starter/src/copilot/api/app.py) · [reference](solution/src/copilot/api/app.py) | Invoke the diagnostic loop from the authenticated slow-laptop route. |
| 4 | `agents/verify_react.py` **new** · [reference](solution/src/copilot/agents/verify_react.py) | Exercise the expected trajectory and the repeated-decision escalation. |

Bring forward your results from the [previous session](../18-tool-calling-and-structured-output/RUNBOOK.md)
and confirm the inherited tests pass in Step 3.

Follow the changed lines in the first reference file with this command from
the repository root. For the remaining rows, substitute their file paths.
Use `/dev/null` for a new file with no starter copy. Git exits with code 1
when it finds differences.

```text
git diff --no-index -- "/dev/null" "sessions/19-the-agent-loop-written-by-hand/solution/src/copilot/agents/react.py"
```

The [runnable reference script](reference.py) also accompanies this lesson.

Follow the [numbered lab instructions](STEPS_TO_FOLLOW.md) for the deliberate
failure exercise and full exit criteria.

## 5. Run your code and check the result

**macOS (Terminal)**
```bash
python scripts/session.py test 19 --variant starter
python scripts/session.py run 19 --variant starter
ls -l 'reports/cohort/session-19/starter/react-verify.json'
git status --short
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py test 19 --variant starter
& $py scripts/session.py run 19 --variant starter
Get-Item 'reports/cohort/session-19/starter/react-verify.json'
git status --short
```

The learner tests and run should both succeed. Read the tool trace in order and check that the runaway case writes zero tickets. Save the commands and
observed results in [evidence.md](evidence.md).

To compare with the root application, run:

**macOS (Terminal)**
```bash
python -m copilot react-verify
```

**Windows (PowerShell)**
```powershell
& $py -m copilot react-verify
```

The `--variant starter` command above runs your learner code. This comparison
runs the integrated application from the repository root.

## Run the live exercise when authorized

Set up the provider credential as described in the [lesson](README.md).
Use a fresh report path for each run:

**macOS (Terminal)**
```bash
printf '%s: ' 'Instructor-approved maximum spend in USD'
read -r budget
run="$(uuidgen | tr -d -)"
python scripts/verify_react_live.py --max-spend-usd $budget --out "reports/session19-live/$run.json"
```

**Windows (PowerShell)**
```powershell
$budget = Read-Host 'Instructor-approved maximum spend in USD'
$run = [guid]::NewGuid().ToString('N')
& $py scripts/verify_react_live.py --max-spend-usd $budget --out "reports/session19-live/$run.json"
```
