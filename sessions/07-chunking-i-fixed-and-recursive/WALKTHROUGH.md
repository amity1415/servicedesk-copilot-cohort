# Session 07 walkthrough: Chunking I: fixed and recursive

Screenshots show macOS; on Windows, run the PowerShell version of each command. The output is the same.

You split documents into chunks two ways: fixed-size windows, and recursive splitting that prefers headings, paragraphs and list items as boundaries and keeps a numbered step in one piece.

**Before you start:** do [Session 00](../00-software-installation/RUNBOOK-MACOS.md) once. In a terminal at the repository root, run `source .venv/bin/activate`. Every command below runs from the repository root.

**How to read this page:** each step gives the commands to type, a screenshot of what came back and the result to check. The screenshots are rendered from the real terminal output of a run on macOS with Python 3.12 on 13 December 2026. Long output is trimmed to its last lines and marked `…`. No paid model provider is called in this session.

Steps 1–5 follow this session's [RUNBOOK.md](RUNBOOK.md). [STEPS_TO_FOLLOW.md](STEPS_TO_FOLLOW.md) has the full checklist and exit criteria.

## Step 1: Run the finished example

**macOS (Terminal)**
```bash
python scripts/session.py run 7
python scripts/session.py test 7
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py run 7
& $py scripts/session.py test 7
```

![Terminal: Finished example: chunk report and 42 tests](walkthrough/1-finished.png)

The run writes `rag-chunks.json`. The test command reports **42 passed**.

## Step 2: Inspect the output

**macOS (Terminal)**
```bash
python -m json.tool reports/cohort/session-07/solution/rag-chunks.json
python scripts/session.py run 7 -- rag-chunks --strategy fixed
head -1 reports/cohort/session-07/solution/chunks.jsonl
python scripts/session.py run 7 -- rag-chunks --strategy recursive
head -1 reports/cohort/session-07/solution/chunks.jsonl
```

**Windows (PowerShell)**
```powershell
Get-Content reports/cohort/session-07/solution/rag-chunks.json -Raw | ConvertFrom-Json | ConvertTo-Json -Depth 6
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py run 7 -- rag-chunks --strategy fixed
Get-Content reports/cohort/session-07/solution/chunks.jsonl -TotalCount 1
& $py scripts/session.py run 7 -- rag-chunks --strategy recursive
Get-Content reports/cohort/session-07/solution/chunks.jsonl -TotalCount 1
```

![Terminal: 150 documents, 209 chunks; first chunk under each strategy](walkthrough/2-inspect.png)

The default run uses the recursive strategy: **150 documents** become **209 chunks**. Both strategies write the same `chunks.jsonl` file, so read the first chunk before switching. Each chunk ID records the document, the strategy and a content hash, such as `KB-1001:fixed:…` and `KB-1001:recursive:…`. The screenshot cuts each chunk to 600 characters.

## Step 3: Run the tests on the untouched starter

**macOS (Terminal)**
```bash
python scripts/session.py test 7 --variant starter --previous-only
python scripts/session.py test 7 --variant starter
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 7 --variant starter --previous-only
& $py scripts/session.py test 7 --variant starter
```

![Terminal: Inherited tests pass; 3 new tests fail](walkthrough/3-starter.png)

The first command checks what you carried forward and should report **38 passed**. **3 failed, 39 passed.** The new tests check that troubleshooting steps stay whole, that chunk IDs are repeatable and that a heading is never left alone at the end of a chunk. They fail with `This session implements fixed windows only`. A failing starter is expected: these tests define what you build in Step 4.

## Step 4: Write the code

Open `sessions/07-chunking-i-fixed-and-recursive/starter/src/copilot/` and make these changes in order. Rerun the Step 3 test command after each one.

| Order | File | Change |
| --- | --- | --- |
| 1 | `rag/chunking.py` | Fixed windows: validate size and overlap and keep stable source IDs. |
| 2 | `rag/chunking.py` | Recursive: prefer text boundaries and keep an oversized numbered step intact. |
| 3 | `cli.py` | Expose the `--strategy` switch and write the chunk inspection records. |

To compare a file with the reference, run:

**macOS (Terminal)**
```bash
git diff --no-index -- sessions/07-chunking-i-fixed-and-recursive/starter/src/copilot/rag/chunking.py sessions/07-chunking-i-fixed-and-recursive/solution/src/copilot/rag/chunking.py
```

**Windows (PowerShell)**
```powershell
git diff --no-index -- sessions/07-chunking-i-fixed-and-recursive/starter/src/copilot/rag/chunking.py sessions/07-chunking-i-fixed-and-recursive/solution/src/copilot/rag/chunking.py
```

For this walkthrough the reference changes from `solution/` were applied to the starter (2 files changed, 63 insertions, 21 deletions). They were reverted afterwards, so the starter in the repository is still the version with TODOs.

![Terminal: Files changed in the starter](walkthrough/4-code.png)

## Step 5: Run your code and check the result

**macOS (Terminal)**
```bash
python scripts/session.py test 7 --variant starter
python scripts/session.py run 7 --variant starter
python -m copilot rag-chunks
ruff check . && ruff format --check .
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 7 --variant starter
& $py scripts/session.py run 7 --variant starter
& $py -m copilot rag-chunks
& $py -m ruff check .; if ($?) { & $py -m ruff format --check . }
```

![Terminal: Starter passes; integrated rag-chunks and lint](walkthrough/5-after.png)

The starter reports **42 passed** and writes its chunk report. The integrated app's `rag-chunks` writes `reports/integrated/rag/rag-chunks.json`.

## Finish the session

1. **Deliberate failure exercise:** Create a step longer than the target size and document the tradeoff you chose, instead of silently truncating it. Also chunk one long troubleshooting article both ways and compare where the boundaries fall. Record what failed and what you changed in [evidence.md](evidence.md).
2. **Evidence to record:** Chunk counts per strategy and how the boundaries change the context a reader receives. Record the values you observed, not target values.
3. **Commit** only this session's changes and evidence. Never commit `.env`, runtime databases or tokens.

### Checklist

- [ ] Step 1: the finished example runs and its tests pass
- [ ] Step 3: the starter fails only on this session's new tests
- [ ] Step 5: the starter passes, its run matches the reference, and `ruff` passes
- [ ] The deliberate failure exercise and `evidence.md` are complete
