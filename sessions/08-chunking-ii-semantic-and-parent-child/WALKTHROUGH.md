# Session 08 walkthrough: Chunking II: semantic and parent-child

Screenshots show macOS; on Windows, run the PowerShell version of each command. The output is the same.

You add two more chunking strategies. Semantic chunking splits where neighbouring paragraphs change topic, measured with a small local encoder. Parent-child keeps small chunks for search and maps each back to its larger parent section. Then you benchmark all four strategies on the same 20 questions.

**Before you start:** do [Session 00](../00-software-installation/RUNBOOK-MACOS.md) once. In a terminal at the repository root, run `source .venv/bin/activate`. Every command below runs from the repository root.

**How to read this page:** each step gives the commands to type, a screenshot of what came back and the result to check. The screenshots are rendered from the real terminal output of a run on macOS with Python 3.12 on 13 December 2026. Long output is trimmed to its last lines and marked `…`. No paid model provider is called in this session.

Steps 1–5 follow this session's [RUNBOOK.md](RUNBOOK.md). [STEPS_TO_FOLLOW.md](STEPS_TO_FOLLOW.md) has the full checklist and exit criteria.

## Step 0: Prepare this session's dependencies

**macOS (Terminal)**
```bash
python -m pip install -e ".[rag-local]"
python -m copilot rag-model-prepare
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py -m pip install -e ".[rag-local]"
& $py -m copilot rag-model-prepare
```

![Terminal: Install the local extra and prepare the encoder](walkthrough/0-prepare.png)

This installs the local ONNX runtime and downloads the pinned encoder from Hugging Face once. Later runs use the cached copy. No API key is needed.

## Step 1: Run the finished example

**macOS (Terminal)**
```bash
python scripts/session.py run 8
python scripts/session.py test 8
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py run 8
& $py scripts/session.py test 8
```

![Terminal: Finished example: four strategies and 45 tests](walkthrough/1-finished.png)

The run benchmarks `fixed`, `recursive`, `semantic` and `parent-child`. The test command reports **45 passed**.

## Step 2: Inspect the output

**macOS (Terminal)**
```bash
python -m json.tool reports/cohort/session-08/solution/rag-benchmark.json
```

**Windows (PowerShell)**
```powershell
Get-Content reports/cohort/session-08/solution/rag-benchmark.json -Raw | ConvertFrom-Json | ConvertTo-Json -Depth 6
```

![Terminal: Chunks, recall and time per strategy](walkthrough/2-inspect.png)

The screenshot pulls the summary out with `python -c`.

| Strategy | Chunks | Recall@5 | Time |
| --- | --- | --- | --- |
| fixed | 237 | 0.80 | 0.42 s |
| recursive | 209 | 0.80 | 0.03 s |
| semantic | 1,763 | 0.75 | 6.38 s |
| parent-child | 764 | 0.75 | 0.04 s |

On these 20 questions, neither new strategy beats recursive, and semantic chunking takes about 200 times longer. Read this with `label_status: draft, requires instructor review`: the question labels are not yet reviewed, so `release_gate_passed` is `false`.

## Step 3: Run the tests on the untouched starter

**macOS (Terminal)**
```bash
python scripts/session.py test 8 --variant starter --previous-only
python scripts/session.py test 8 --variant starter
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 8 --variant starter --previous-only
& $py scripts/session.py test 8 --variant starter
```

![Terminal: Inherited tests pass; 2 new tests fail](walkthrough/3-starter.png)

The first command checks what you carried forward and should report **42 passed**. **2 failed, 43 passed.** The new tests check that semantic boundaries come from encoder similarity and that parent-child returns only the matching section as the parent. A failing starter is expected: these tests define what you build in Step 4.

## Step 4: Write the code

Open `sessions/08-chunking-ii-semantic-and-parent-child/starter/src/copilot/` and make these changes in order. Rerun the Step 3 test command after each one.

| Order | File | Change |
| --- | --- | --- |
| 1 | `rag/semantic_encoder.py (new)` | Load the pinned encoder and encode paragraph units. |
| 2 | `rag/chunking.py` | Split at topic changes using adjacent-paragraph similarity; keep parent references in child chunks. |
| 3 | `rag/chunking.py` | Check that several children from one source can map back to the same parent. |
| 4 | `cli.py` | Compare the four strategies on the same questions without double-counting a source. |

To compare a file with the reference, run:

**macOS (Terminal)**
```bash
git diff --no-index -- /dev/null sessions/08-chunking-ii-semantic-and-parent-child/solution/src/copilot/rag/semantic_encoder.py
```

**Windows (PowerShell)**
```powershell
git diff --no-index -- /dev/null sessions/08-chunking-ii-semantic-and-parent-child/solution/src/copilot/rag/semantic_encoder.py
```

For this walkthrough the reference changes from `solution/` were applied to the starter (2 files changed, 36 insertions, 4 deletions, plus the new rag/semantic_encoder.py). They were reverted afterwards, so the starter in the repository is still the version with TODOs.

![Terminal: Files changed in the starter](walkthrough/4-code.png)

## Step 5: Run your code and check the result

**macOS (Terminal)**
```bash
python scripts/session.py test 8 --variant starter
python scripts/session.py run 8 --variant starter
python -m copilot rag-benchmark
ruff check . && ruff format --check .
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 8 --variant starter
& $py scripts/session.py run 8 --variant starter
& $py -m copilot rag-benchmark
& $py -m ruff check .; if ($?) { & $py -m ruff format --check . }
```

![Terminal: Starter passes; integrated rag-benchmark and lint](walkthrough/5-after.png)

The starter reports **45 passed** and benchmarks the same four strategies. The integrated app's `rag-benchmark` does the same.

## Finish the session

1. **Deliberate failure exercise:** Choose a threshold that creates tiny chunks and show the effect on redundant retrieved text and on the token budget. Also pick one retrieval hit, follow its child-to-parent link and judge whether the extra context helps. Record what failed and what you changed in [evidence.md](evidence.md).
2. **Evidence to record:** The four-strategy table with its label status, and one child-to-parent example. Record the values you observed, not target values.
3. **Commit** only this session's changes and evidence. Never commit `.env`, runtime databases or tokens.

### Checklist

- [ ] Step 1: the finished example runs and its tests pass
- [ ] Step 3: the starter fails only on this session's new tests
- [ ] Step 5: the starter passes, its run matches the reference, and `ruff` passes
- [ ] The deliberate failure exercise and `evidence.md` are complete
