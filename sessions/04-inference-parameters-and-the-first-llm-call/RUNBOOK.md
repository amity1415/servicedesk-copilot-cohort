# Session 04 — First model call and inference settings

Build a bounded model client and validate its response with a typed classification schema.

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

**For this session.** Run the supplied offline HTTP fixture first. A live comparison requires approved provider access and budget.

### macOS terminal

Open the checkout in VS Code. In a terminal at the repository root, follow the
[macOS installation steps](../00-software-installation/RUNBOOK-MACOS.md) if
you still need to create the environment. Run these commands to prepare the
lesson, check the finished example and verify the inherited baseline (when
applicable).

**macOS (Terminal)**
```bash
source .venv/bin/activate
python --version
python scripts/session.py run 4
python scripts/session.py test 4
python -m json.tool reports/cohort/session-04/solution/llm-smoke.json
python scripts/session.py test 4 --variant starter --previous-only
```

**Windows (PowerShell)**
```powershell
$py = '.\.venv\Scripts\python.exe'
& $py --version
& $py scripts/session.py run 4
& $py scripts/session.py test 4
Get-Content reports/cohort/session-04/solution/llm-smoke.json -Raw | ConvertFrom-Json | ConvertTo-Json -Depth 6
& $py scripts/session.py test 4 --variant starter --previous-only
```

Before editing, run the first command below to see the expected starter
failure for this lesson. After Step 4, rerun it and continue once it passes.

**macOS (Terminal)**
```bash
python scripts/session.py test 4 --variant starter
python scripts/session.py run 4 --variant starter
python -m copilot llm-smoke
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 4 --variant starter
& $py scripts/session.py run 4 --variant starter
& $py -m copilot llm-smoke
```

Use Steps 2 and 5 below to identify the output to inspect. The optional
PowerShell inspection commands display selected fields from the same output.

## 2. Run the finished example

The first command runs the completed lesson. The second checks it with
pytest. Wait for the PowerShell prompt before moving to the next command.

**macOS (Terminal)**
```bash
python scripts/session.py run 4
python scripts/session.py test 4
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py run 4
& $py scripts/session.py test 4
```

Inspect the output:

**macOS (Terminal)**
```bash
python -c 'import json, sys; r=json.load(open(sys.argv[1], encoding="utf-8-sig")); pick=lambda item: {key: item.get(key) for key in ["mode", "paid_calls", "accuracy", "cost", "live_comparison"]}; v=r; print(json.dumps([pick(item) for item in v] if isinstance(v, list) else pick(v), indent=2))' 'reports/cohort/session-04/solution/llm-smoke.json'
python -c 'import json, sys; r=json.load(open(sys.argv[1], encoding="utf-8-sig")); print(json.dumps(r["classification"], indent=2))' 'reports/cohort/session-04/solution/llm-smoke.json'
```

**Windows (PowerShell)**
```powershell
$r = Get-Content 'reports/cohort/session-04/solution/llm-smoke.json' -Raw | ConvertFrom-Json
$r | Select-Object mode, paid_calls, accuracy, cost, live_comparison
$r.classification | ConvertTo-Json -Depth 5
```

The fixture produces structured classification with zero paid calls. Live accuracy and cost remain unmeasured.

**Observed example.** The local HTTP fixture returned `mode: offline_schema_fixture`, `paid_calls: 0`, and a `P3` Hardware & Devices classification.

## 3. Run the learner's tests

**macOS (Terminal)**
```bash
python scripts/session.py test 4 --variant starter --previous-only
python scripts/session.py test 4 --variant starter
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py test 4 --variant starter --previous-only
& $py scripts/session.py test 4 --variant starter
```

The first command checks the inherited baseline. It should pass before you edit. The final command checks new learner behavior. A new acceptance check should
fail on the untouched starter. Open the first failing test named by PowerShell
under the starter's `tests` folder and look at its input and expected result.
This session's new test files are [test_inference.py](starter/tests/test_inference.py).

## 4. Write the code

In the VS Code Explorer, open `sessions/04-inference-parameters-and-the-first-llm-call/starter/src/copilot`.
The paths below are relative to that folder. Create files marked **new** in the
starter tree. Save with **Ctrl+S** after each change and rerun the final command
from Step 3. Use the reference links to compare one function at a time.

| Order | File | Change to make |
| --- | --- | --- |
| 1 | [llm/client.py](starter/src/copilot/llm/client.py) · [reference](solution/src/copilot/llm/client.py) | Read endpoint and model from settings. Set a timeout, retry transient responses within a limit, and record usage and elapsed time. |
| 2 | [llm/classify.py](starter/src/copilot/llm/classify.py) · [reference](solution/src/copilot/llm/classify.py) | Validate the result and permit at most one repair attempt on schema failure. |
| 3 | [cli.py](starter/src/copilot/cli.py) · [reference](solution/src/copilot/cli.py) | Connect the smoke command to the declared offline response fixture. |

Bring forward your results from the [previous session](../03-neural-networks-transformers-and-tokenization/RUNBOOK.md) and confirm the inherited tests pass in Step 3.

Follow the changed lines in the first reference file with this command from
the repository root. For the remaining rows, substitute their file paths.
Use `/dev/null` for a new file with no starter copy. Git exits with code 1
when it finds differences.

```text
git diff --no-index -- "sessions/04-inference-parameters-and-the-first-llm-call/starter/src/copilot/llm/client.py" "sessions/04-inference-parameters-and-the-first-llm-call/solution/src/copilot/llm/client.py"
```

The [runnable reference script](reference.py) also accompanies this lesson.

Follow the [numbered lab instructions](STEPS_TO_FOLLOW.md) for the deliberate
failure exercise and full exit criteria.

## 5. Run your code and check the result

**macOS (Terminal)**
```bash
python scripts/session.py test 4 --variant starter
python scripts/session.py run 4 --variant starter
ls -l 'reports/cohort/session-04/starter/llm-smoke.json'
git status --short
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py test 4 --variant starter
& $py scripts/session.py run 4 --variant starter
Get-Item 'reports/cohort/session-04/starter/llm-smoke.json'
git status --short
```

The learner tests and run should both succeed. Compare the temporary failure fixture and the 401 test. Confirm the permanent authorization failure sends one request. Save the commands and
observed results in [evidence.md](evidence.md).

To compare with the root application, run:

**macOS (Terminal)**
```bash
python -m copilot llm-smoke
```

**Windows (PowerShell)**
```powershell
& $py -m copilot llm-smoke
```

The `--variant starter` command above runs your learner code. This comparison
runs the integrated application from the repository root.

## Live provider exercise

The supplied command uses an HTTP fixture. For the separate live exercise,
use the provider and model approved by the instructor, then follow the
[lesson's experiment and evidence requirements](README.md). Record the
configured model, sample, latency, usage, and pricing together.
