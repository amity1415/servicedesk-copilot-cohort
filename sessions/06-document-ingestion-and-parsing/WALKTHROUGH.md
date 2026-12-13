# Session 06 walkthrough: Document ingestion and parsing

Screenshots show macOS; on Windows, run the PowerShell version of each command. The output is the same.

You turn a mixed pile of sources (Markdown and HTML articles, PDF policies, Word runbooks) into one clean document shape, with metadata, and use content hashes so a repeat run only reprocesses what changed.

**Before you start:** do [Session 00](../00-software-installation/RUNBOOK-MACOS.md) once. In a terminal at the repository root, run `source .venv/bin/activate`. Every command below runs from the repository root.

**How to read this page:** each step gives the commands to type, a screenshot of what came back and the result to check. The screenshots are rendered from the real terminal output of a run on macOS with Python 3.12 on 13 December 2026. Long output is trimmed to its last lines and marked `…`. No paid model provider is called in this session.

Steps 1–5 follow this session's [RUNBOOK.md](RUNBOOK.md). [STEPS_TO_FOLLOW.md](STEPS_TO_FOLLOW.md) has the full checklist and exit criteria.

## Step 1: Run the finished example

**macOS (Terminal)**
```bash
python scripts/session.py run 6
python scripts/session.py test 6
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py run 6
& $py scripts/session.py test 6
```

![Terminal: Finished example: ingest and 38 tests](walkthrough/1-finished.png)

The run writes `rag-ingest.json`. The test command reports **38 passed**.

## Step 2: Inspect the output

**macOS (Terminal)**
```bash
python -m json.tool reports/cohort/session-06/solution/rag-ingest.json
```

**Windows (PowerShell)**
```powershell
Get-Content reports/cohort/session-06/solution/rag-ingest.json -Raw | ConvertFrom-Json | ConvertTo-Json -Depth 6
```

![Terminal: First pass 150 changed, repeat pass 0 changed](walkthrough/2-inspect.png)

The first pass parses **150 documents** and marks all **150 changed**. The repeat pass sees the same 150 and marks **0 changed**, because nothing on disk changed. Nothing is removed or skipped.

## Step 3: Run the tests on the untouched starter

**macOS (Terminal)**
```bash
python scripts/session.py test 6 --variant starter --previous-only
python scripts/session.py test 6 --variant starter
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 6 --variant starter --previous-only
& $py scripts/session.py test 6 --variant starter
```

![Terminal: Inherited tests pass; 5 new tests fail](walkthrough/3-starter.png)

The first command checks what you carried forward and should report **33 passed**. **5 failed, 33 passed.** The new tests in `test_rag_ingestion.py` cover stripping portal navigation from HTML, enforcing policy and runbook metadata, keeping the SLA table intact and handling withdrawn or unreadable sources. They fail because bulk ingestion is still a TODO. A failing starter is expected: these tests define what you build in Step 4.

## Step 4: Write the code

Open `sessions/06-document-ingestion-and-parsing/starter/src/copilot/` and make these changes in order. Rerun the Step 3 test command after each one.

| Order | File | Change |
| --- | --- | --- |
| 1 | `rag/loaders.py` | Read Markdown frontmatter and HTML metadata. Strip navigation and portal chrome. |
| 2 | `rag/loaders.py` | Read PDF layout and Word paragraphs and tables. Normalize everything to the shared document shape. |
| 3 | `rag/loaders.py` | Use content hashes to tell unchanged, changed, removed and skipped inputs apart. |
| 4 | `cli.py` | Expose the ingestion experiment and write the manifest and report. |

To compare a file with the reference, run:

**macOS (Terminal)**
```bash
git diff --no-index -- sessions/06-document-ingestion-and-parsing/starter/src/copilot/rag/loaders.py sessions/06-document-ingestion-and-parsing/solution/src/copilot/rag/loaders.py
```

**Windows (PowerShell)**
```powershell
git diff --no-index -- sessions/06-document-ingestion-and-parsing/starter/src/copilot/rag/loaders.py sessions/06-document-ingestion-and-parsing/solution/src/copilot/rag/loaders.py
```

For this walkthrough the reference changes from `solution/` were applied to the starter (2 files changed, 182 insertions, 17 deletions). They were reverted afterwards, so the starter in the repository is still the version with TODOs.

![Terminal: Files changed in the starter](walkthrough/4-code.png)

## Step 5: Run your code and check the result

**macOS (Terminal)**
```bash
python scripts/session.py test 6 --variant starter
python scripts/session.py run 6 --variant starter
python -m copilot rag-ingest
ruff check . && ruff format --check .
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 6 --variant starter
& $py scripts/session.py run 6 --variant starter
& $py -m copilot rag-ingest
& $py -m ruff check .; if ($?) { & $py -m ruff format --check . }
```

![Terminal: Starter passes; integrated rag-ingest and lint](walkthrough/5-after.png)

The starter reports **38 passed** and writes its own `rag-ingest.json`. The integrated app's `rag-ingest` writes `reports/integrated/rag/rag-ingest.json`. `ruff` passes.

## Finish the session

1. **Deliberate failure exercise:** Remove an audience field and prove the document becomes invisible to employees. Withdraw a source and compare the manifests. Also open a parsed policy table and check that each value stayed next to the right label. Record what failed and what you changed in [evidence.md](evidence.md).
2. **Evidence to record:** First and repeat ingestion counts, and one parsed policy table checked by hand. Record the values you observed, not target values.
3. **Commit** only this session's changes and evidence. Never commit `.env`, runtime databases or tokens.

### Checklist

- [ ] Step 1: the finished example runs and its tests pass
- [ ] Step 3: the starter fails only on this session's new tests
- [ ] Step 5: the starter passes, its run matches the reference, and `ruff` passes
- [ ] The deliberate failure exercise and `evidence.md` are complete
