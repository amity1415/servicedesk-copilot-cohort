# Session 02 walkthrough: ML basics on ticket data

Screenshots show macOS; on Windows, run the PowerShell version of each command. The output is the same.

You train category and priority classifiers with TF-IDF and logistic regression on a grouped holdout split, then look at where they are weakest.

**Before you start:** do [Session 00](../00-software-installation/RUNBOOK-MACOS.md) once. In a terminal at the repository root, run `source .venv/bin/activate`. Every command below runs from the repository root.

**How to read this page:** each step gives the commands to type, a screenshot of what came back and the result to check. The screenshots are rendered from the real terminal output of a run on macOS with Python 3.12 on 13 December 2026. Long output is trimmed to its last lines and marked `…`. No paid model provider is called in this session.

Steps 1–5 follow this session's [RUNBOOK.md](RUNBOOK.md). [STEPS_TO_FOLLOW.md](STEPS_TO_FOLLOW.md) has the full checklist and exit criteria.

## Step 1: Run the finished example

**macOS (Terminal)**
```bash
python scripts/session.py run 2
python scripts/session.py test 2
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py run 2
& $py scripts/session.py test 2
```

![Terminal: Finished example: grouped split and 21 tests](walkthrough/1-finished.png)

The report has **3,894 training** and **1,106 held-out** tickets. The test command reports **21 passed**.

## Step 2: Inspect the output

**macOS (Terminal)**
```bash
python -m json.tool reports/cohort/session-02/solution/ml.json
```

**Windows (PowerShell)**
```powershell
Get-Content reports/cohort/session-02/solution/ml.json -Raw | ConvertFrom-Json | ConvertTo-Json -Depth 6
```

![Terminal: Split, input fields and weakest classes](walkthrough/2-inspect.png)

The screenshot uses a short `python -c` to pull out the key fields. Group overlap is **0**, so no ticket template appears on both sides of the split. The only input fields are `short_description` and `description`. Category macro F1 is **0.845**, with **Security** the weakest class. Priority macro F1 is only **0.292**, with **P1** the weakest: there are 20 P1 tickets in 5,000.

## Step 3: Run the tests on the untouched starter

**macOS (Terminal)**
```bash
python scripts/session.py test 2 --variant starter --previous-only
python scripts/session.py test 2 --variant starter
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 2 --variant starter --previous-only
& $py scripts/session.py test 2 --variant starter
```

![Terminal: Inherited tests pass; 4 new tests fail](walkthrough/3-starter.png)

The first command checks what you carried forward and should report **17 passed**. **4 failed, 17 passed.** The inherited session 01 tests still pass. The four new tests in `test_ml.py` fail on TODOs in `ml/train.py`. A failing starter is expected: these tests define what you build in Step 4.

## Step 4: Write the code

Open `sessions/02-ml-basics-on-ticket-data/starter/src/copilot/` and make these changes in order. Rerun the Step 3 test command after each one.

| Order | File | Change |
| --- | --- | --- |
| 1 | `ml/train.py` | `read_examples` and `request_text`: use only the short description and description as input. Category and priority are labels. |
| 2 | `ml/train.py` | `split_examples`: keep each normalized short-description group entirely in training or entirely in test. |
| 3 | `ml/train.py` | `features`: fit TF-IDF on training text only, then transform the held-out text with it. |
| 4 | `ml/train.py` | Train both models; save metrics, labelled confusion matrices and cluster terms. |
| 5 | `cli.py` | Connect `train` to the training function and print the report path. |

To compare a file with the reference, run:

**macOS (Terminal)**
```bash
git diff --no-index -- sessions/02-ml-basics-on-ticket-data/starter/src/copilot/ml/train.py sessions/02-ml-basics-on-ticket-data/solution/src/copilot/ml/train.py
```

**Windows (PowerShell)**
```powershell
git diff --no-index -- sessions/02-ml-basics-on-ticket-data/starter/src/copilot/ml/train.py sessions/02-ml-basics-on-ticket-data/solution/src/copilot/ml/train.py
```

For this walkthrough the reference changes from `solution/` were applied to the starter (3 files changed, 89 insertions, 16 deletions). They were reverted afterwards, so the starter in the repository is still the version with TODOs.

![Terminal: Files changed in the starter](walkthrough/4-code.png)

## Step 5: Run your code and check the result

**macOS (Terminal)**
```bash
python scripts/session.py test 2 --variant starter
python scripts/session.py run 2 --variant starter
python -m copilot train
ruff check . && ruff format --check .
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 2 --variant starter
& $py scripts/session.py run 2 --variant starter
& $py -m copilot train
& $py -m ruff check .; if ($?) { & $py -m ruff format --check . }
```

![Terminal: Starter passes; integrated train and lint](walkthrough/5-after.png)

The starter reports **21 passed**, and its run gives the same 3,894 / 1,106 split. The integrated app writes `reports/integrated/ml.json` with 1,106 test rows.

## Finish the session

1. **Deliberate failure exercise:** Compare a random split with the grouped holdout. Inspect ten errors in the weakest class before deciding the cause. Record what failed and what you changed in [evidence.md](evidence.md).
2. **Evidence to record:** Category and priority precision, recall, macro F1, support and confusion matrices, plus an error analysis of the weakest class. Record the values you observed, not target values.
3. **Commit** only this session's changes and evidence. Never commit `.env`, runtime databases or tokens.

### Checklist

- [ ] Step 1: the finished example runs and its tests pass
- [ ] Step 3: the starter fails only on this session's new tests
- [ ] Step 5: the starter passes, its run matches the reference, and `ruff` passes
- [ ] The deliberate failure exercise and `evidence.md` are complete
