# Session 05 — A small RAG baseline

Retrieve evidence from a small KB fixture and produce a cited extract. Keep this as the baseline for later retrieval comparisons.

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

**For this session.** Use the bundled `fixtures/rag-baseline` corpus. No model endpoint is needed.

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
python scripts/session.py run 5
python scripts/session.py test 5
python -m json.tool reports/cohort/session-05/solution/rag-demo.json
python scripts/session.py test 5 --variant starter --previous-only
```

**Windows (PowerShell)**
```powershell
$py = '.\.venv\Scripts\python.exe'
& $py --version
& $py scripts/session.py run 5
& $py scripts/session.py test 5
Get-Content reports/cohort/session-05/solution/rag-demo.json -Raw | ConvertFrom-Json | ConvertTo-Json -Depth 6
& $py scripts/session.py test 5 --variant starter --previous-only
```

Before editing, run the first command below to see the expected starter
failure for this lesson. After Step 4, rerun it and continue once it passes.

**macOS (Terminal)**
```bash
python scripts/session.py test 5 --variant starter
python scripts/session.py run 5 --variant starter
python -m copilot rag-demo
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 5 --variant starter
& $py scripts/session.py run 5 --variant starter
& $py -m copilot rag-demo
```

Use Steps 2 and 5 below to identify the output to inspect. The optional
PowerShell inspection commands display selected fields from the same output.

## 2. Run the finished example

The first command runs the completed lesson. The second checks it with
pytest. Wait for the PowerShell prompt before moving to the next command.

**macOS (Terminal)**
```bash
python scripts/session.py run 5
python scripts/session.py test 5
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py run 5
& $py scripts/session.py test 5
```

Inspect the output:

**macOS (Terminal)**
```bash
find 'fixtures/rag-baseline/kb' -maxdepth 1 -type f -exec basename {} \; | head -n 5
python -c 'import json, sys; r=json.load(open(sys.argv[1], encoding="utf-8-sig")); pick=lambda item: {key: item.get(key) for key in ["mode", "chunk_strategy", "document_count", "answer"]}; v=r; print(json.dumps([pick(item) for item in v] if isinstance(v, list) else pick(v), indent=2))' 'reports/cohort/session-05/solution/rag-demo.json'
python -c 'import json, sys; r=json.load(open(sys.argv[1], encoding="utf-8-sig")); pick=lambda item: {key: item.get(key) for key in ["document_id"]}; v=r["citations"]; print(json.dumps([pick(item) for item in v] if isinstance(v, list) else pick(v), indent=2))' 'reports/cohort/session-05/solution/rag-demo.json'
```

**Windows (PowerShell)**
```powershell
$r = Get-Content 'reports/cohort/session-05/solution/rag-demo.json' -Raw | ConvertFrom-Json
Get-ChildItem 'fixtures/rag-baseline/kb' -File | Select-Object -First 5 Name
$r | Select-Object mode, chunk_strategy, document_count, answer
$r.citations | Select-Object document_id
```

Inspect the 20-document fixture, the answer, and the cited document ID.

**Observed example.** The local baseline returned `document_count: 20`, `abstained: false` and citation `KB-1017` for the Mac VPN question.

## 3. Run the learner's tests

**macOS (Terminal)**
```bash
python scripts/session.py test 5 --variant starter --previous-only
python scripts/session.py test 5 --variant starter
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py test 5 --variant starter --previous-only
& $py scripts/session.py test 5 --variant starter
```

The first command checks the inherited baseline. It should pass before you edit. The final command checks new learner behavior. A new acceptance check should
fail on the untouched starter. Open the first failing test named by PowerShell
under the starter's `tests` folder and look at its input and expected result.
This session's new test files are [test_rag_baseline.py](starter/tests/test_rag_baseline.py).

## 4. Write the code

In the VS Code Explorer, open `sessions/05-why-rag-and-a-naive-baseline/starter/src/copilot`.
The paths below are relative to that folder. Create files marked **new** in the
starter tree. Save with **Ctrl+S** after each change and rerun the final command
from Step 3. Use the reference links to compare one function at a time.

| Order | File | Change to make |
| --- | --- | --- |
| 1 | [rag/chunking.py](starter/src/copilot/rag/chunking.py) · [reference](solution/src/copilot/rag/chunking.py) | Implement fixed chunks and retain each chunk's source identity and metadata. |
| 2 | [rag/service.py](starter/src/copilot/rag/service.py) · [reference](solution/src/copilot/rag/service.py) | Fit the lexical representation on the baseline documents, score the query, and assemble an answer with citations from retrieved chunks. |
| 3 | `rag/cli.py` **new** · [reference](solution/src/copilot/rag/cli.py) | Wire the baseline experiment and write the structured report. |
| 4 | [cli.py](starter/src/copilot/cli.py) · [reference](solution/src/copilot/cli.py) | Register the retrieval subcommands. |

Bring forward your results from the [previous session](../04-inference-parameters-and-the-first-llm-call/RUNBOOK.md) and confirm the inherited tests pass in Step 3.

Follow the changed lines in the first reference file with this command from
the repository root. For the remaining rows, substitute their file paths.
Use `/dev/null` for a new file with no starter copy. Git exits with code 1
when it finds differences.

```text
git diff --no-index -- "sessions/05-why-rag-and-a-naive-baseline/starter/src/copilot/rag/chunking.py" "sessions/05-why-rag-and-a-naive-baseline/solution/src/copilot/rag/chunking.py"
```

The [runnable reference script](reference.py) also accompanies this lesson.

Follow the [numbered lab instructions](STEPS_TO_FOLLOW.md) for the deliberate
failure exercise and full exit criteria.

## 5. Run your code and check the result

**macOS (Terminal)**
```bash
python scripts/session.py test 5 --variant starter
python scripts/session.py run 5 --variant starter
ls -l 'reports/cohort/session-05/starter/rag-demo.json'
git status --short
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py test 5 --variant starter
& $py scripts/session.py run 5 --variant starter
Get-Item 'reports/cohort/session-05/starter/rag-demo.json'
git status --short
```

The learner tests and run should both succeed. Open a cited article and show the passage that supports the Mac VPN answer. Save the commands and
observed results in [evidence.md](evidence.md).

To compare with the root application, run:

**macOS (Terminal)**
```bash
python -m copilot rag-demo
```

**Windows (PowerShell)**
```powershell
& $py -m copilot rag-demo
```

The `--variant starter` command above runs your learner code. This comparison
runs the integrated application from the repository root.
