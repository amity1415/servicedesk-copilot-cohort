# Session 09 walkthrough: Embeddings

Screenshots show macOS; on Windows, run the PowerShell version of each command. The output is the same.

You replace TF-IDF with neural embeddings for retrieval. You compare two local sentence-transformer models on the same questions and cache each vector by input and model identity, so unchanged text is never embedded twice.

**Before you start:** do [Session 00](../00-software-installation/RUNBOOK-MACOS.md) once. In a terminal at the repository root, run `source .venv/bin/activate`. Every command below runs from the repository root.

**How to read this page:** each step gives the commands to type, a screenshot of what came back and the result to check. The screenshots are rendered from the real terminal output of a run on macOS with Python 3.12 on 13 December 2026. Long output is trimmed to its last lines and marked `…`. No paid model provider is called in this session.

Steps 1–5 follow this session's [RUNBOOK.md](RUNBOOK.md). [STEPS_TO_FOLLOW.md](STEPS_TO_FOLLOW.md) has the full checklist and exit criteria.

## Step 0: Prepare this session's dependencies

**macOS (Terminal)**
```bash
python -m pip install -e ".[rag-local]"
python -m copilot rag-model-prepare
python -m copilot rag-embedding-model-prepare
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py -m pip install -e ".[rag-local]"
& $py -m copilot rag-model-prepare
& $py -m copilot rag-embedding-model-prepare
```

![Terminal: Prepare both local embedding models](walkthrough/0-prepare.png)

The second command downloads the larger comparison model once. Both models run on the CPU through ONNX.

## Step 1: Run the finished example

**macOS (Terminal)**
```bash
python scripts/session.py run 9
python scripts/session.py test 9
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py run 9
& $py scripts/session.py test 9
```

![Terminal: Finished example: embedding comparison and 46 tests](walkthrough/1-finished.png)

The run writes the embedding comparison. The test command reports **46 passed**. This is the slowest session so far, at about a minute in total.

## Step 2: Inspect the output

**macOS (Terminal)**
```bash
python -m json.tool reports/cohort/session-09/solution/rag-embedding-compare.json
```

**Windows (PowerShell)**
```powershell
Get-Content reports/cohort/session-09/solution/rag-embedding-compare.json -Raw | ConvertFrom-Json | ConvertTo-Json -Depth 6
```

![Terminal: Two models: recall, time and cache misses](walkthrough/2-inspect.png)

The screenshot pulls the summary out with `python -c`.

| Model | Dimensions | Recall@5 | Index time | First-run misses | Repeat misses |
| --- | --- | --- | --- | --- | --- |
| all-MiniLM-L6-v2 | 384 | 0.85 | 5.5 s | 226 | 0 |
| all-MiniLM-L12-v2 | 384 | 0.85 | 10.0 s | 226 | 0 |

Both models beat the 0.80 recall of TF-IDF from session 08. The larger model takes twice as long and finds nothing more. On the repeat pass every vector comes from the cache (0 misses). The labels are still a draft that needs instructor review.

## Step 3: Run the tests on the untouched starter

**macOS (Terminal)**
```bash
python scripts/session.py test 9 --variant starter --previous-only
python scripts/session.py test 9 --variant starter
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 9 --variant starter --previous-only
& $py scripts/session.py test 9 --variant starter
```

![Terminal: Inherited tests pass; 1 new test fails](walkthrough/3-starter.png)

The first command checks what you carried forward and should report **45 passed**. **1 failed, 45 passed.** The new test checks that neural retrieval still finds exact error codes and respects visibility filters. It fails because `VectorRag` does not accept a `retrieval_encoder` yet. A failing starter is expected: these tests define what you build in Step 4.

## Step 4: Write the code

Open `sessions/09-embeddings/starter/src/copilot/` and make these changes in order. Rerun the Step 3 test command after each one.

| Order | File | Change |
| --- | --- | --- |
| 1 | `rag/semantic_encoder.py` | Encode batches, normalize vectors and key the cache by input and model identity. |
| 2 | `rag/service.py` | Embed chunks and queries with matching settings and score only permitted candidates. |
| 3 | `rag/embedding_benchmark.py (new)` | Compare quality, timing and cache behaviour on the same questions. |
| 4 | `rag/cli.py` | Expose model preparation and comparison. For more wiring, see `cli.py` in `solution/`. |

To compare a file with the reference, run:

**macOS (Terminal)**
```bash
git diff --no-index -- sessions/09-embeddings/starter/src/copilot/rag/semantic_encoder.py sessions/09-embeddings/solution/src/copilot/rag/semantic_encoder.py
```

**Windows (PowerShell)**
```powershell
git diff --no-index -- sessions/09-embeddings/starter/src/copilot/rag/semantic_encoder.py sessions/09-embeddings/solution/src/copilot/rag/semantic_encoder.py
```

For this walkthrough the reference changes from `solution/` were applied to the starter (4 files changed, 79 insertions, 22 deletions, plus the new rag/embedding_benchmark.py). They were reverted afterwards, so the starter in the repository is still the version with TODOs.

![Terminal: Files changed in the starter](walkthrough/4-code.png)

## Step 5: Run your code and check the result

**macOS (Terminal)**
```bash
python scripts/session.py test 9 --variant starter
python scripts/session.py run 9 --variant starter
python -m copilot rag-embedding-compare
ruff check . && ruff format --check .
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 9 --variant starter
& $py scripts/session.py run 9 --variant starter
& $py -m copilot rag-embedding-compare
& $py -m ruff check .; if ($?) { & $py -m ruff format --check . }
```

![Terminal: Starter passes; integrated comparison and lint](walkthrough/5-after.png)

The starter reports **46 passed** and produces the same comparison. The integrated app reports `mode: local-neural-retrieval-comparison`.

## Finish the session

1. **Deliberate failure exercise:** Change the model name while keeping the text the same, and prove the cache cannot return the previous model's vectors. Also compare an exact-code query with a paraphrase. Record what failed and what you changed in [evidence.md](evidence.md).
2. **Evidence to record:** Model identity, recall, timing and whether unchanged input reused its cached embedding. Record the values you observed, not target values.
3. **Commit** only this session's changes and evidence. Never commit `.env`, runtime databases or tokens.

### Checklist

- [ ] Step 1: the finished example runs and its tests pass
- [ ] Step 3: the starter fails only on this session's new tests
- [ ] Step 5: the starter passes, its run matches the reference, and `ruff` passes
- [ ] The deliberate failure exercise and `evidence.md` are complete
