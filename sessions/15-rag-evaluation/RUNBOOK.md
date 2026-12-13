# Session 15 — RAG evaluation

Compare the baseline and expanded pipeline on fixed development and held-out questions using reviewed evidence labels.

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

**For this session.** Use the reviewed evaluation file shipped in the checkout. Keep case IDs and splits stable.

**macOS (Terminal)**
```bash
ls -l evals/rag_session15_reviewed.jsonl
```

**Windows (PowerShell)**
```powershell
Get-Item evals/rag_session15_reviewed.jsonl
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
ls evals/rag_session15_reviewed.jsonl
python scripts/session.py run 15
python scripts/session.py test 15
python -m json.tool reports/cohort/session-15/solution/rag-evaluate.json
python scripts/session.py test 15 --variant starter --previous-only
```

**Windows (PowerShell)**
```powershell
$py = '.\.venv\Scripts\python.exe'
& $py --version
Get-Item evals/rag_session15_reviewed.jsonl
& $py scripts/session.py run 15
& $py scripts/session.py test 15
Get-Content reports/cohort/session-15/solution/rag-evaluate.json -Raw | ConvertFrom-Json | ConvertTo-Json -Depth 6
& $py scripts/session.py test 15 --variant starter --previous-only
```

Before editing, run the first command below to see the expected starter
failure for this lesson. After Step 4, rerun it and continue once it passes.

**macOS (Terminal)**
```bash
python scripts/session.py test 15 --variant starter
python scripts/session.py run 15 --variant starter
python -m copilot rag-evaluate
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 15 --variant starter
& $py scripts/session.py run 15 --variant starter
& $py -m copilot rag-evaluate
```

Use Steps 2 and 5 below to identify the output to inspect. The PowerShell
inspection commands display selected fields from the same output.

## 2. Run the finished example

The first command runs the completed lesson. The second checks it with
pytest. Wait for the PowerShell prompt before moving to the next command.

**macOS (Terminal)**
```bash
python scripts/session.py run 15
python scripts/session.py test 15
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py run 15
& $py scripts/session.py test 15
```

Inspect the output:

**macOS (Terminal)**
```bash
python -c 'import json, sys; r=json.load(open(sys.argv[1], encoding="utf-8-sig")); print(json.dumps(r["dataset"], indent=2))' 'reports/cohort/session-15/solution/rag-evaluate.json'
python -c 'import json, sys; r=json.load(open(sys.argv[1], encoding="utf-8-sig")); print(json.dumps(r["splits"], indent=2))' 'reports/cohort/session-15/solution/rag-evaluate.json'
python -c 'import json, sys; r=json.load(open(sys.argv[1], encoding="utf-8-sig")); print(json.dumps(r["failure_examples"][:2], indent=2))' 'reports/cohort/session-15/solution/rag-evaluate.json'
```

**Windows (PowerShell)**
```powershell
$r = Get-Content 'reports/cohort/session-15/solution/rag-evaluate.json' -Raw | ConvertFrom-Json
$r.dataset | ConvertTo-Json -Depth 4
$r.splits | ConvertTo-Json -Depth 5
$r.failure_examples | Select-Object -First 2 | ConvertTo-Json -Depth 5
```

Look for Recall@5, context precision, faithfulness and relevance for both splits. Check source coverage when interpreting a difference.

**Observed example.** The archived local evaluation reported 100 reviewed cases, including 10 unanswerable cases, and `provider_calls: 0`.

## 3. Run the learner's tests

**macOS (Terminal)**
```bash
python scripts/session.py test 15 --variant starter --previous-only
python scripts/session.py test 15 --variant starter
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py test 15 --variant starter --previous-only
& $py scripts/session.py test 15 --variant starter
```

The first command checks the inherited baseline. It should pass before you edit. The final command checks new learner behavior. A new acceptance check should
fail on the untouched starter. Open the first failing test named by PowerShell
under the starter's `tests` folder and look at its input and expected result.
This session's new test files are [test_rag_evaluation.py](starter/tests/test_rag_evaluation.py).

## 4. Write the code

In the VS Code Explorer, open `sessions/15-rag-evaluation/starter/src/copilot`.
The paths below are relative to that folder. Create files marked **new** in the
starter tree. Save with **Ctrl+S** after each change and rerun the final command
from Step 3. Use the reference links to compare one function at a time.

| Order | File | Change to make |
| --- | --- | --- |
| 1 | [rag/loaders.py](starter/src/copilot/rag/loaders.py) · [reference](solution/src/copilot/rag/loaders.py) | Preserve permission and platform metadata consistently across pipelines. |
| 2 | `rag/evaluation.py` **new** · [reference](solution/src/copilot/rag/evaluation.py) | Load and validate cases with their split, relevant sources and reference evidence. Distinguish answerable cases from abstention cases. |
| 3 | `rag/evaluation.py` **new** · [reference](solution/src/copilot/rag/evaluation.py) | Score cases, aggregate by split, calculate paired uncertainty, and save failure examples. |

Bring forward your results from the [previous session](../14-grounded-prompting-with-citations/RUNBOOK.md)
and confirm the inherited tests pass in Step 3.

Follow the changed lines in the first reference file with this command from
the repository root. For the remaining rows, substitute their file paths.
Use `/dev/null` for a new file with no starter copy. Git exits with code 1
when it finds differences.

```text
git diff --no-index -- "sessions/15-rag-evaluation/starter/src/copilot/rag/loaders.py" "sessions/15-rag-evaluation/solution/src/copilot/rag/loaders.py"
```

The [runnable reference script](reference.py) also accompanies this lesson.

Follow the [numbered lab instructions](STEPS_TO_FOLLOW.md) for the deliberate
failure exercise and full exit criteria.

## 5. Run your code and check the result

**macOS (Terminal)**
```bash
python scripts/session.py test 15 --variant starter
python scripts/session.py run 15 --variant starter
ls -l 'reports/cohort/session-15/starter/rag-evaluate.json'
git status --short
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py test 15 --variant starter
& $py scripts/session.py run 15 --variant starter
Get-Item 'reports/cohort/session-15/starter/rag-evaluate.json'
git status --short
```

The learner tests and run should both succeed. Explain one observed failure using its expected source and retrieved output. Use the lesson's reviewed-copy workflow for formal label changes. Save the commands and
observed results in [evidence.md](evidence.md).

To compare with the root application, run:

**macOS (Terminal)**
```bash
python -m copilot rag-evaluate
```

**Windows (PowerShell)**
```powershell
& $py -m copilot rag-evaluate
```

The `--variant starter` command above runs your learner code. This comparison
runs the integrated application from the repository root.
