# Session 11 — Metadata and permission filtering

Scope retrieval by device platform, geography, audience and current effective policy before ranking.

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

**For this session.** Use the supplied KB and policy register. Prepare the CPU model for later retrieval checks.

**macOS (Terminal)**
```bash
python -m pip install -e ".[rag-local]"
python -m copilot rag-model-prepare
```

**Windows (PowerShell)**
```powershell
& $py -m pip install -e ".[rag-local]"
& $py -m copilot rag-model-prepare
```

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
python -m pip install -e ".[rag-local]"
python -m copilot rag-model-prepare
python scripts/session.py run 11
python scripts/session.py test 11
python -m json.tool reports/cohort/session-11/solution/rag-metadata-verify.json
python scripts/session.py test 11 --variant starter --previous-only
```

**Windows (PowerShell)**
```powershell
$py = '.\.venv\Scripts\python.exe'
& $py --version
& $py -m pip install -e ".[rag-local]"
& $py -m copilot rag-model-prepare
& $py scripts/session.py run 11
& $py scripts/session.py test 11
Get-Content reports/cohort/session-11/solution/rag-metadata-verify.json -Raw | ConvertFrom-Json | ConvertTo-Json -Depth 6
& $py scripts/session.py test 11 --variant starter --previous-only
```

Before editing, run the first command below to see the expected starter
failure for this lesson. After Step 4, rerun it and continue once it passes.

**macOS (Terminal)**
```bash
python scripts/session.py test 11 --variant starter
python scripts/session.py run 11 --variant starter
python -m copilot rag-metadata-verify
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 11 --variant starter
& $py scripts/session.py run 11 --variant starter
& $py -m copilot rag-metadata-verify
```

Use Steps 2 and 5 below to identify the output to inspect. The optional
PowerShell inspection commands display selected fields from the same output.

## 2. Run the finished example

The first command runs the completed lesson. The second checks it with
pytest. Wait for the PowerShell prompt before moving to the next command.

**macOS (Terminal)**
```bash
python scripts/session.py run 11
python scripts/session.py test 11
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py run 11
& $py scripts/session.py test 11
```

Inspect the output:

**macOS (Terminal)**
```bash
head -n 4 data/policies/register.csv
python -c 'import json, sys; r=json.load(open(sys.argv[1], encoding="utf-8-sig")); print(json.dumps(r["scopes"], indent=2))' 'reports/cohort/session-11/solution/rag-metadata-verify.json'
```

**Windows (PowerShell)**
```powershell
$r = Get-Content 'reports/cohort/session-11/solution/rag-metadata-verify.json' -Raw | ConvertFrom-Json
Get-Content data/policies/register.csv -TotalCount 4
$r.scopes | ConvertTo-Json -Depth 6
```

Compare allowed and excluded sources for the same question. The policy register governs which policy versions are current.

**Observed example.** The archived metadata check reported `documents: 150` and included `KB-1017` in the `employee-macos` scope.

## 3. Run the learner's tests

**macOS (Terminal)**
```bash
python scripts/session.py test 11 --variant starter --previous-only
python scripts/session.py test 11 --variant starter
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py test 11 --variant starter --previous-only
& $py scripts/session.py test 11 --variant starter
```

The first command checks the inherited baseline. It should pass before you edit. The final command checks new learner behavior. A new acceptance check should
fail on the untouched starter. Open the first failing test named by PowerShell
under the starter's `tests` folder and look at its input and expected result.
This session's new test files are [test_rag_metadata.py](starter/tests/test_rag_metadata.py).

## 4. Write the code

In the VS Code Explorer, open `sessions/11-retrieval-and-metadata-filtering/starter/src/copilot`.
The paths below are relative to that folder. Create files marked **new** in the
starter tree. Save with **Ctrl+S** after each change and rerun the final command
from Step 3. Use the reference links to compare one function at a time.

| Order | File | Change to make |
| --- | --- | --- |
| 1 | [rag/loaders.py](starter/src/copilot/rag/loaders.py) · [reference](solution/src/copilot/rag/loaders.py) | Normalize OS and region, parse audience, and check policy status and effective dates. |
| 2 | `rag/metadata_report.py` **new** · [reference](solution/src/copilot/rag/metadata_report.py) | Run scoped queries for an employee and an analyst and record the included and excluded documents. |
| 3 | [rag/cli.py](starter/src/copilot/rag/cli.py) · [reference](solution/src/copilot/rag/cli.py) | Expose the verifier and output scope details for review. |

For additional wiring, see [cli.py](solution/src/copilot/cli.py).

Bring forward your results from the [previous session](../10-vector-database-and-indexing/RUNBOOK.md) and confirm the inherited tests pass in Step 3.

Follow the changed lines in the first reference file with this command from
the repository root. For the remaining rows, substitute their file paths.
Use `/dev/null` for a new file with no starter copy. Git exits with code 1
when it finds differences.

```text
git diff --no-index -- "sessions/11-retrieval-and-metadata-filtering/starter/src/copilot/rag/loaders.py" "sessions/11-retrieval-and-metadata-filtering/solution/src/copilot/rag/loaders.py"
```

The [runnable reference script](reference.py) also accompanies this lesson.

Follow the [numbered lab instructions](STEPS_TO_FOLLOW.md) for the deliberate
failure exercise and full exit criteria.

## 5. Run your code and check the result

**macOS (Terminal)**
```bash
python scripts/session.py test 11 --variant starter
python scripts/session.py run 11 --variant starter
ls -l 'reports/cohort/session-11/starter/rag-metadata-verify.json'
git status --short
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py test 11 --variant starter
& $py scripts/session.py run 11 --variant starter
Get-Item 'reports/cohort/session-11/starter/rag-metadata-verify.json'
git status --short
```

The learner tests and run should both succeed. Show one correct platform-specific hit and one staff-only or superseded source that was excluded. Save the commands and
observed results in [evidence.md](evidence.md).

To compare with the root application, run:

**macOS (Terminal)**
```bash
python -m copilot rag-metadata-verify
```

**Windows (PowerShell)**
```powershell
& $py -m copilot rag-metadata-verify
```

The `--variant starter` command above runs your learner code. This comparison
runs the integrated application from the repository root.
