# Session 07 — Fixed and recursive chunking

Compare fixed-size windows with text-aware splitting at paragraphs and procedural steps.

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

**For this session.** Use the local teaching corpus prepared in the ingestion lesson.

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
python scripts/session.py run 7
python scripts/session.py test 7
python -m json.tool reports/cohort/session-07/solution/rag-chunks.json
python scripts/session.py test 7 --variant starter --previous-only
```

**Windows (PowerShell)**
```powershell
$py = '.\.venv\Scripts\python.exe'
& $py --version
& $py scripts/session.py run 7
& $py scripts/session.py test 7
Get-Content reports/cohort/session-07/solution/rag-chunks.json -Raw | ConvertFrom-Json | ConvertTo-Json -Depth 6
& $py scripts/session.py test 7 --variant starter --previous-only
```

Before editing, run the first command below to see the expected starter
failure for this lesson. After Step 4, rerun it and continue once it passes.

**macOS (Terminal)**
```bash
python scripts/session.py test 7 --variant starter
python scripts/session.py run 7 --variant starter
python -m copilot rag-chunks
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 7 --variant starter
& $py scripts/session.py run 7 --variant starter
& $py -m copilot rag-chunks
```

Use Steps 2 and 5 below to identify the output to inspect. The optional
PowerShell inspection commands display selected fields from the same output.

## 2. Run the finished example

The first command runs the completed lesson. The second checks it with
pytest. Wait for the PowerShell prompt before moving to the next command.

**macOS (Terminal)**
```bash
python scripts/session.py run 7
python scripts/session.py test 7
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py run 7
& $py scripts/session.py test 7
```

Inspect the output:

**macOS (Terminal)**
```bash
python -c 'import json, sys; r=json.load(open(sys.argv[1], encoding="utf-8-sig")); pick=lambda item: {key: item.get(key) for key in ["documents", "chunks", "strategy"]}; v=r; print(json.dumps([pick(item) for item in v] if isinstance(v, list) else pick(v), indent=2))' 'reports/cohort/session-07/solution/rag-chunks.json'
python scripts/session.py run 7 -- rag-chunks --strategy fixed
head -n 1 'reports/cohort/session-07/solution/chunks.jsonl'
python scripts/session.py run 7 -- rag-chunks --strategy recursive
head -n 1 'reports/cohort/session-07/solution/chunks.jsonl'
```

**Windows (PowerShell)**
```powershell
$r = Get-Content 'reports/cohort/session-07/solution/rag-chunks.json' -Raw | ConvertFrom-Json
$r | Select-Object documents, chunks, strategy
& $py scripts/session.py run 7 -- rag-chunks --strategy fixed
Get-Content 'reports/cohort/session-07/solution/chunks.jsonl' -TotalCount 1
& $py scripts/session.py run 7 -- rag-chunks --strategy recursive
Get-Content 'reports/cohort/session-07/solution/chunks.jsonl' -TotalCount 1
```

Each strategy rewrites the same chunks inspection file. Read or save the first output before running the second strategy.

**Observed example.** The local chunking report recorded `documents: 150`, `chunks: 209` and `strategy: recursive`.

## 3. Run the learner's tests

**macOS (Terminal)**
```bash
python scripts/session.py test 7 --variant starter --previous-only
python scripts/session.py test 7 --variant starter
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py test 7 --variant starter --previous-only
& $py scripts/session.py test 7 --variant starter
```

The first command checks the inherited baseline. It should pass before you edit. The final command checks new learner behavior. A new acceptance check should
fail on the untouched starter. Open the first failing test named by PowerShell
under the starter's `tests` folder and look at its input and expected result.
This session's new test files are [test_rag_recursive.py](starter/tests/test_rag_recursive.py).

## 4. Write the code

In the VS Code Explorer, open `sessions/07-chunking-i-fixed-and-recursive/starter/src/copilot`.
The paths below are relative to that folder. Create files marked **new** in the
starter tree. Save with **Ctrl+S** after each change and rerun the final command
from Step 3. Use the reference links to compare one function at a time.

| Order | File | Change to make |
| --- | --- | --- |
| 1 | [rag/chunking.py](starter/src/copilot/rag/chunking.py) · [reference](solution/src/copilot/rag/chunking.py) | Implement fixed windows, validate size and overlap, and retain stable source IDs. |
| 2 | [rag/chunking.py](starter/src/copilot/rag/chunking.py) · [reference](solution/src/copilot/rag/chunking.py) | Prefer text boundaries for the recursive strategy. Keep an oversized numbered step intact. |
| 3 | [cli.py](starter/src/copilot/cli.py) · [reference](solution/src/copilot/cli.py) | Expose the strategy switch and write the chunk inspection records. |

Bring forward your results from the [previous session](../06-document-ingestion-and-parsing/RUNBOOK.md) and confirm the inherited tests pass in Step 3.

Follow the changed lines in the first reference file with this command from
the repository root. For the remaining rows, substitute their file paths.
Use `/dev/null` for a new file with no starter copy. Git exits with code 1
when it finds differences.

```text
git diff --no-index -- "sessions/07-chunking-i-fixed-and-recursive/starter/src/copilot/rag/chunking.py" "sessions/07-chunking-i-fixed-and-recursive/solution/src/copilot/rag/chunking.py"
```

The [runnable reference script](reference.py) also accompanies this lesson.

Follow the [numbered lab instructions](STEPS_TO_FOLLOW.md) for the deliberate
failure exercise and full exit criteria.

## 5. Run your code and check the result

**macOS (Terminal)**
```bash
python scripts/session.py test 7 --variant starter
python scripts/session.py run 7 --variant starter
ls -l 'reports/cohort/session-07/starter/rag-chunks.json'
git status --short
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py test 7 --variant starter
& $py scripts/session.py run 7 --variant starter
Get-Item 'reports/cohort/session-07/starter/rag-chunks.json'
git status --short
```

The learner tests and run should both succeed. Compare a long troubleshooting article under both strategies. Record how the boundaries change the context a reader receives. Save the commands and
observed results in [evidence.md](evidence.md).

To compare with the root application, run:

**macOS (Terminal)**
```bash
python -m copilot rag-chunks
```

**Windows (PowerShell)**
```powershell
& $py -m copilot rag-chunks
```

The `--variant starter` command above runs your learner code. This comparison
runs the integrated application from the repository root.
