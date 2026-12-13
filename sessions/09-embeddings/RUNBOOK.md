# Session 09 — Embeddings and cache

Generate normalized text vectors, reuse cached embeddings, and compare two CPU encoders on the same questions.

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

**For this session.** Install `rag-local`, then prepare both models.

**macOS (Terminal)**
```bash
python -m pip install -e ".[rag-local]"
python -m copilot rag-model-prepare
python -m copilot rag-embedding-model-prepare
```

**Windows (PowerShell)**
```powershell
& $py -m pip install -e ".[rag-local]"
& $py -m copilot rag-model-prepare
& $py -m copilot rag-embedding-model-prepare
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
python -m copilot rag-embedding-model-prepare
python scripts/session.py run 9
python scripts/session.py test 9
python -m json.tool reports/cohort/session-09/solution/rag-embedding-compare.json
python scripts/session.py test 9 --variant starter --previous-only
```

**Windows (PowerShell)**
```powershell
$py = '.\.venv\Scripts\python.exe'
& $py --version
& $py -m pip install -e ".[rag-local]"
& $py -m copilot rag-model-prepare
& $py -m copilot rag-embedding-model-prepare
& $py scripts/session.py run 9
& $py scripts/session.py test 9
Get-Content reports/cohort/session-09/solution/rag-embedding-compare.json -Raw | ConvertFrom-Json | ConvertTo-Json -Depth 6
& $py scripts/session.py test 9 --variant starter --previous-only
```

Before editing, run the first command below to see the expected starter
failure for this lesson. After Step 4, rerun it and continue once it passes.

**macOS (Terminal)**
```bash
python scripts/session.py test 9 --variant starter
python scripts/session.py run 9 --variant starter
python -m copilot rag-embedding-compare
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 9 --variant starter
& $py scripts/session.py run 9 --variant starter
& $py -m copilot rag-embedding-compare
```

Use Steps 2 and 5 below to identify the output to inspect. The optional
PowerShell inspection commands display selected fields from the same output.

## 2. Run the finished example

The first command runs the completed lesson. The second checks it with
pytest. Wait for the PowerShell prompt before moving to the next command.

**macOS (Terminal)**
```bash
python scripts/session.py run 9
python scripts/session.py test 9
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py run 9
& $py scripts/session.py test 9
```

Inspect the output:

**macOS (Terminal)**
```bash
python -c 'import json, sys; r=json.load(open(sys.argv[1], encoding="utf-8-sig")); pick=lambda item: {key: item.get(key) for key in ["mode", "hardware", "question_count", "label_status"]}; v=r; print(json.dumps([pick(item) for item in v] if isinstance(v, list) else pick(v), indent=2))' 'reports/cohort/session-09/solution/rag-embedding-compare.json'
python -c 'import json, sys; r=json.load(open(sys.argv[1], encoding="utf-8-sig")); print(json.dumps(r["models"], indent=2))' 'reports/cohort/session-09/solution/rag-embedding-compare.json'
```

**Windows (PowerShell)**
```powershell
$r = Get-Content 'reports/cohort/session-09/solution/rag-embedding-compare.json' -Raw | ConvertFrom-Json
$r | Select-Object mode, hardware, question_count, label_status
$r.models | ConvertTo-Json -Depth 5
```

Inspect model identity and retrieval measurements. Compare an exact-code query as well as a paraphrase.

**Observed example.** The archived local comparison reported `mode: local-neural-retrieval-comparison` and `question_count: 20`.

## 3. Run the learner's tests

**macOS (Terminal)**
```bash
python scripts/session.py test 9 --variant starter --previous-only
python scripts/session.py test 9 --variant starter
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py test 9 --variant starter --previous-only
& $py scripts/session.py test 9 --variant starter
```

The first command checks the inherited baseline. It should pass before you edit. The final command checks new learner behavior. A new acceptance check should
fail on the untouched starter. Open the first failing test named by PowerShell
under the starter's `tests` folder and look at its input and expected result.
This session's new test files are [test_rag_embeddings.py](starter/tests/test_rag_embeddings.py).

## 4. Write the code

In the VS Code Explorer, open `sessions/09-embeddings/starter/src/copilot`.
The paths below are relative to that folder. Create files marked **new** in the
starter tree. Save with **Ctrl+S** after each change and rerun the final command
from Step 3. Use the reference links to compare one function at a time.

| Order | File | Change to make |
| --- | --- | --- |
| 1 | [rag/semantic_encoder.py](starter/src/copilot/rag/semantic_encoder.py) · [reference](solution/src/copilot/rag/semantic_encoder.py) | Encode batches, normalize vectors, and key the embedding cache by input and model identity. |
| 2 | [rag/service.py](starter/src/copilot/rag/service.py) · [reference](solution/src/copilot/rag/service.py) | Embed chunks and queries with compatible settings and score only the permitted candidates. |
| 3 | `rag/embedding_benchmark.py` **new** · [reference](solution/src/copilot/rag/embedding_benchmark.py) | Compare model quality, timing, and cache behavior against the same questions. |
| 4 | [rag/cli.py](starter/src/copilot/rag/cli.py) · [reference](solution/src/copilot/rag/cli.py) | Expose model preparation and comparison. |

For additional wiring, see [cli.py](solution/src/copilot/cli.py).

Bring forward your results from the [previous session](../08-chunking-ii-semantic-and-parent-child/RUNBOOK.md) and confirm the inherited tests pass in Step 3.

Follow the changed lines in the first reference file with this command from
the repository root. For the remaining rows, substitute their file paths.
Use `/dev/null` for a new file with no starter copy. Git exits with code 1
when it finds differences.

```text
git diff --no-index -- "sessions/09-embeddings/starter/src/copilot/rag/semantic_encoder.py" "sessions/09-embeddings/solution/src/copilot/rag/semantic_encoder.py"
```

The [runnable reference script](reference.py) also accompanies this lesson.

Follow the [numbered lab instructions](STEPS_TO_FOLLOW.md) for the deliberate
failure exercise and full exit criteria.

## 5. Run your code and check the result

**macOS (Terminal)**
```bash
python scripts/session.py test 9 --variant starter
python scripts/session.py run 9 --variant starter
ls -l 'reports/cohort/session-09/starter/rag-embedding-compare.json'
git status --short
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py test 9 --variant starter
& $py scripts/session.py run 9 --variant starter
Get-Item 'reports/cohort/session-09/starter/rag-embedding-compare.json'
git status --short
```

The learner tests and run should both succeed. Compare the first run with a repeat. Record whether unchanged input reused its cached embedding. Save the commands and
observed results in [evidence.md](evidence.md).

To compare with the root application, run:

**macOS (Terminal)**
```bash
python -m copilot rag-embedding-compare
```

**Windows (PowerShell)**
```powershell
& $py -m copilot rag-embedding-compare
```

The `--variant starter` command above runs your learner code. This comparison
runs the integrated application from the repository root.
