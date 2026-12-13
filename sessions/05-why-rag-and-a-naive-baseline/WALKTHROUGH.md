# Session 05 walkthrough: Why RAG and a naive baseline

Screenshots show macOS; on Windows, run the PowerShell version of each command. The output is the same.

You build the simplest retrieval baseline: fixed-size chunks, a TF-IDF index over 20 knowledge-base articles and an extractive answer with citations. Later sessions measure their improvements against it.

**Before you start:** do [Session 00](../00-software-installation/RUNBOOK-MACOS.md) once. In a terminal at the repository root, run `source .venv/bin/activate`. Every command below runs from the repository root.

**How to read this page:** each step gives the commands to type, a screenshot of what came back and the result to check. The screenshots are rendered from the real terminal output of a run on macOS with Python 3.12 on 13 December 2026. Long output is trimmed to its last lines and marked `…`. No paid model provider is called in this session.

Steps 1–5 follow this session's [RUNBOOK.md](RUNBOOK.md). [STEPS_TO_FOLLOW.md](STEPS_TO_FOLLOW.md) has the full checklist and exit criteria.

## Step 1: Run the finished example

**macOS (Terminal)**
```bash
python scripts/session.py run 5
python scripts/session.py test 5
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py run 5
& $py scripts/session.py test 5
```

![Terminal: Finished example: cited Mac VPN answer and 33 tests](walkthrough/1-finished.png)

The Mac VPN question is answered from **KB-1017**, with `abstained: false`, `chunk_strategy: fixed` and `document_count: 20`. The test command reports **33 passed**.

## Step 2: Inspect the output

**macOS (Terminal)**
```bash
ls fixtures/rag-baseline/kb
python -m json.tool reports/cohort/session-05/solution/rag-demo.json
```

**Windows (PowerShell)**
```powershell
Get-ChildItem fixtures/rag-baseline/kb
Get-Content reports/cohort/session-05/solution/rag-demo.json -Raw | ConvertFrom-Json | ConvertTo-Json -Depth 6
```

![Terminal: The 20-article fixture and the cited answer](walkthrough/2-inspect.png)

The fixture holds 20 Markdown articles. The answer is the text of KB-1017, *Install and set up SecureTunnel VPN on macOS*, and it contains no Windows steps. `bare_model_comparison` says no paid provider was called.

## Step 3: Run the tests on the untouched starter

**macOS (Terminal)**
```bash
python scripts/session.py test 5 --variant starter --previous-only
python scripts/session.py test 5 --variant starter
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 5 --variant starter --previous-only
& $py scripts/session.py test 5 --variant starter
```

![Terminal: Inherited tests pass; 5 new tests fail](walkthrough/3-starter.png)

The first command checks what you carried forward and should report **28 passed**. **5 failed, 28 passed.** The new tests in `test_rag_baseline.py` fail because `VectorRag.__init__` and the chunking function are TODOs. A failing starter is expected: these tests define what you build in Step 4.

## Step 4: Write the code

Open `sessions/05-why-rag-and-a-naive-baseline/starter/src/copilot/` and make these changes in order. Rerun the Step 3 test command after each one.

| Order | File | Change |
| --- | --- | --- |
| 1 | `rag/chunking.py` | Make fixed chunks that keep each chunk's source identity and metadata. |
| 2 | `rag/service.py` | Fit TF-IDF on the documents, score the query and build an answer with citations from the retrieved chunks. |
| 3 | `rag/cli.py (new)` | Wire the baseline experiment and write the report. |
| 4 | `cli.py` | Register the retrieval subcommands. |

To compare a file with the reference, run:

**macOS (Terminal)**
```bash
git diff --no-index -- sessions/05-why-rag-and-a-naive-baseline/starter/src/copilot/rag/chunking.py sessions/05-why-rag-and-a-naive-baseline/solution/src/copilot/rag/chunking.py
```

**Windows (PowerShell)**
```powershell
git diff --no-index -- sessions/05-why-rag-and-a-naive-baseline/starter/src/copilot/rag/chunking.py sessions/05-why-rag-and-a-naive-baseline/solution/src/copilot/rag/chunking.py
```

For this walkthrough the reference changes from `solution/` were applied to the starter (3 files changed, 110 insertions, 5 deletions, plus the new rag/cli.py). They were reverted afterwards, so the starter in the repository is still the version with TODOs.

![Terminal: Files changed in the starter](walkthrough/4-code.png)

## Step 5: Run your code and check the result

**macOS (Terminal)**
```bash
python scripts/session.py test 5 --variant starter
python scripts/session.py run 5 --variant starter
python -m copilot rag-demo
ruff check . && ruff format --check .
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 5 --variant starter
& $py scripts/session.py run 5 --variant starter
& $py -m copilot rag-demo
& $py -m ruff check .; if ($?) { & $py -m ruff format --check . }
```

![Terminal: Starter passes; integrated rag-demo and lint](walkthrough/5-after.png)

The starter reports **33 passed** and cites KB-1017 through a `fixed` chunk. The integrated app answers the same question from the full 150-document corpus with `recursive` chunks and still cites **KB-1017**.

## Finish the session

1. **Deliberate failure exercise:** Ask a company-policy question the corpus cannot answer. Compare confident, unsupported output with explicit abstention. Record what failed and what you changed in [evidence.md](evidence.md).
2. **Evidence to record:** The frozen 20-question dataset, the retrieved IDs and a clearly labelled baseline report. Record the values you observed, not target values.
3. **Commit** only this session's changes and evidence. Never commit `.env`, runtime databases or tokens.

### Checklist

- [ ] Step 1: the finished example runs and its tests pass
- [ ] Step 3: the starter fails only on this session's new tests
- [ ] Step 5: the starter passes, its run matches the reference, and `ruff` passes
- [ ] The deliberate failure exercise and `evidence.md` are complete
