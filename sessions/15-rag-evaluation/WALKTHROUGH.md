# Session 15 walkthrough: RAG evaluation

Screenshots show macOS; on Windows, run the PowerShell version of each command. The output is the same.

You evaluate the whole RAG pipeline on 100 reviewed cases, split into development and held-out sets. You compare the session 05 baseline with the current pipeline on four metrics, with paired bootstrap confidence intervals and saved failure examples.

**Before you start:** do [Session 00](../00-software-installation/RUNBOOK-MACOS.md) once. In a terminal at the repository root, run `source .venv/bin/activate`. Every command below runs from the repository root.

**How to read this page:** each step gives the commands to type, a screenshot of what came back and the result to check. The screenshots are rendered from the real terminal output of a run on macOS with Python 3.12 on 13 December 2026. Long output is trimmed to its last lines and marked `…`. No paid model provider is called in this session.

Steps 1–5 follow this session's [RUNBOOK.md](RUNBOOK.md). [STEPS_TO_FOLLOW.md](STEPS_TO_FOLLOW.md) has the full checklist and exit criteria.

## Step 0: Prepare this session's dependencies

**macOS (Terminal)**
```bash
ls evals/rag_session15_reviewed.jsonl
wc -l < evals/rag_session15_reviewed.jsonl
```

**Windows (PowerShell)**
```powershell
Get-Item evals/rag_session15_reviewed.jsonl
(Get-Content evals/rag_session15_reviewed.jsonl | Measure-Object -Line).Lines
```

![Terminal: The 100-case reviewed dataset](walkthrough/0-prepare.png)

The reviewed dataset has 100 cases, one per line.

## Step 1: Run the finished example

**macOS (Terminal)**
```bash
python scripts/session.py run 15
python scripts/session.py test 15
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py run 15
& $py scripts/session.py test 15
```

![Terminal: Finished example: evaluation report and 52 tests](walkthrough/1-finished.png)

The run prints the full evaluation report (trimmed in the screenshot). The test command reports **52 passed**.

## Step 2: Inspect the output

**macOS (Terminal)**
```bash
python -m json.tool reports/cohort/session-15/solution/rag-evaluate.json
```

**Windows (PowerShell)**
```powershell
Get-Content reports/cohort/session-15/solution/rag-evaluate.json -Raw | ConvertFrom-Json | ConvertTo-Json -Depth 6
```

![Terminal: Metrics per split with paired confidence intervals](walkthrough/2-inspect.png)

The screenshot turns the report into a table with `python -c`. There are **100 reviewed cases**, **10 of them unanswerable**, and **0 provider calls**.

| Split | Metric | Baseline | Current | Change | 95% CI |
| --- | --- | --- | --- | --- | --- |
| development | Recall@5 | 0.27 | 0.70 | +0.43 | 0.32 to 0.57 |
| development | answer relevance | 0.22 | 0.47 | +0.25 | 0.12 to 0.40 |
| held-out | Recall@5 | 0.00 | 0.77 | +0.77 | 0.60 to 0.90 |
| held-out | answer relevance | 0.03 | 0.45 | +0.42 | 0.28 to 0.57 |

Faithfulness is 1.00 on both sides, because both pipelines quote their sources word for word. Be careful with the held-out jump: the baseline only has the 20-article session 05 corpus, which contains none of the held-out articles. Most of that gain is source coverage, not better retrieval, which is the point of this session's failure exercise. The first saved failure, `rag-001`, is a retrieval miss on the current pipeline.

## Step 3: Run the tests on the untouched starter

**macOS (Terminal)**
```bash
python scripts/session.py test 15 --variant starter --previous-only
python scripts/session.py test 15 --variant starter
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 15 --variant starter --previous-only
& $py scripts/session.py test 15 --variant starter
```

![Terminal: Inherited tests pass; 1 new test fails](walkthrough/3-starter.png)

The first command checks what you carried forward and should report **51 passed**. **1 failed, 51 passed.** The new test is the evaluation contract. It fails because `copilot.rag.evaluation` does not exist yet. A failing starter is expected: these tests define what you build in Step 4.

## Step 4: Write the code

Open `sessions/15-rag-evaluation/starter/src/copilot/` and make these changes in order. Rerun the Step 3 test command after each one.

| Order | File | Change |
| --- | --- | --- |
| 1 | `rag/loaders.py` | Keep permission and platform metadata consistent across both pipelines. |
| 2 | `rag/evaluation.py (new)` | Load and validate cases with their split, relevant sources and reference evidence; separate answerable from abstention cases. |
| 3 | `rag/evaluation.py (new)` | Score cases, aggregate by split, compute paired uncertainty and save failure examples. |

To compare a file with the reference, run:

**macOS (Terminal)**
```bash
git diff --no-index -- sessions/15-rag-evaluation/starter/src/copilot/rag/loaders.py sessions/15-rag-evaluation/solution/src/copilot/rag/loaders.py
```

**Windows (PowerShell)**
```powershell
git diff --no-index -- sessions/15-rag-evaluation/starter/src/copilot/rag/loaders.py sessions/15-rag-evaluation/solution/src/copilot/rag/loaders.py
```

For this walkthrough the reference changes from `solution/` were applied to the starter (1 file changed, 7 insertions, 1 deletion, plus the new rag/evaluation.py). They were reverted afterwards, so the starter in the repository is still the version with TODOs.

![Terminal: Files changed in the starter](walkthrough/4-code.png)

## Step 5: Run your code and check the result

**macOS (Terminal)**
```bash
python scripts/session.py test 15 --variant starter
python scripts/session.py run 15 --variant starter
python -m copilot rag-evaluate
ruff check . && ruff format --check .
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 15 --variant starter
& $py scripts/session.py run 15 --variant starter
& $py -m copilot rag-evaluate
& $py -m ruff check .; if ($?) { & $py -m ruff format --check . }
```

![Terminal: Starter passes; integrated evaluation and lint](walkthrough/5-after.png)

The starter reports **52 passed** and produces the same numbers, ending with the held-out answer-relevance change of +0.425 (95% CI 0.275 to 0.575). The integrated app's `rag-evaluate` matches.

## Finish the session

1. **Deliberate failure exercise:** Run the preserved draft file with `--dataset evals/rag_golden.jsonl` and inspect the flagged mobile cases. Before reading any paired change, compare the two pipelines' held-out source coverage. Credit retrieval quality only where both pipelines can reach the relevant sources. Keep a regression test for platform filtering. Record what failed and what you changed in [evidence.md](evidence.md).
2. **Evidence to record:** The reviewed dataset, the per-split metrics with confidence intervals and an explanation of one observed failure. Record the values you observed, not target values.
3. **Commit** only this session's changes and evidence. Never commit `.env`, runtime databases or tokens.

### Checklist

- [ ] Step 1: the finished example runs and its tests pass
- [ ] Step 3: the starter fails only on this session's new tests
- [ ] Step 5: the starter passes, its run matches the reference, and `ruff` passes
- [ ] The deliberate failure exercise and `evidence.md` are complete
