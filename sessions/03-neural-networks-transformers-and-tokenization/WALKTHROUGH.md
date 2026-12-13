# Session 03 walkthrough: Neural networks, transformers and tokenization

Screenshots show macOS; on Windows, run the PowerShell version of each command. The output is the same.

You add a small neural network (MLP) next to the session 02 logistic regression on the same split, then measure how a named tokenizer splits tickets, articles and identifiers.

**Before you start:** do [Session 00](../00-software-installation/RUNBOOK-MACOS.md) once. In a terminal at the repository root, run `source .venv/bin/activate`. Every command below runs from the repository root.

**How to read this page:** each step gives the commands to type, a screenshot of what came back and the result to check. The screenshots are rendered from the real terminal output of a run on macOS with Python 3.12 on 13 December 2026. Long output is trimmed to its last lines and marked `…`. No paid model provider is called in this session.

Steps 1–5 follow this session's [RUNBOOK.md](RUNBOOK.md). [STEPS_TO_FOLLOW.md](STEPS_TO_FOLLOW.md) has the full checklist and exit criteria.

## Step 1: Run the finished example

**macOS (Terminal)**
```bash
python scripts/session.py run 3
python scripts/session.py test 3
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py run 3
& $py scripts/session.py test 3
```

![Terminal: Finished example: four models and 24 tests](walkthrough/1-finished.png)

The report now holds four models: logistic and MLP for both category and priority. The test command reports **24 passed**.

## Step 2: Inspect the output

**macOS (Terminal)**
```bash
python scripts/session.py run 3 -- token-report
python -m json.tool reports/cohort/session-03/solution/ml.json
python -m json.tool reports/cohort/session-03/solution/tokens.json
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py run 3 -- token-report
Get-Content reports/cohort/session-03/solution/ml.json -Raw | ConvertFrom-Json | ConvertTo-Json -Depth 6
Get-Content reports/cohort/session-03/solution/tokens.json -Raw | ConvertFrom-Json | ConvertTo-Json -Depth 6
```

![Terminal: Model comparison and token report](walkthrough/2-inspect.png)

The screenshot pulls the key fields out with `python -c`.

| Model | Macro F1 | Time |
| --- | --- | --- |
| category: logistic | 0.845 | 0.15 s |
| category: MLP | 0.851 | 0.62 s |
| priority: logistic | 0.292 | 0.08 s |
| priority: MLP | 0.225 | 0.47 s |

The MLP gains under one point on category, costs about four times the training time and does **worse** on priority. The tokenizer is `cl100k_base`. Tickets average 31 tokens (95th percentile 50). Articles average 559 (95th percentile 1,053). Identifiers break into odd pieces: `KB-1018` becomes `KB` `-` `101` `8`. Cost stays `not measured` because no prices were given.

## Step 3: Run the tests on the untouched starter

**macOS (Terminal)**
```bash
python scripts/session.py test 3 --variant starter --previous-only
python scripts/session.py test 3 --variant starter
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 3 --variant starter --previous-only
& $py scripts/session.py test 3 --variant starter
```

![Terminal: Inherited tests pass; 3 new tests fail](walkthrough/3-starter.png)

The first command checks what you carried forward and should report **21 passed**. **3 failed, 21 passed.** The inherited tests pass. The new tests fail because `measure` is a TODO and `train()` has no `neural` option yet. A failing starter is expected: these tests define what you build in Step 4.

## Step 4: Write the code

Open `sessions/03-neural-networks-transformers-and-tokenization/starter/src/copilot/` and make these changes in order. Rerun the Step 3 test command after each one.

| Order | File | Change |
| --- | --- | --- |
| 1 | `ml/train.py` | Add the MLP next to logistic regression, keeping the same split and inputs. Save macro F1 and elapsed time. |
| 2 | `ml/token_report.py` | Use a named encoding, count tokens in tickets and articles, and show the identifier examples. |
| 3 | `ml/token_report.py` | Accept input and output prices; keep the estimate unknown when they are missing. |
| 4 | `cli.py` | Wire `compare` and `token-report`. |

To compare a file with the reference, run:

**macOS (Terminal)**
```bash
git diff --no-index -- sessions/03-neural-networks-transformers-and-tokenization/starter/src/copilot/ml/train.py sessions/03-neural-networks-transformers-and-tokenization/solution/src/copilot/ml/train.py
```

**Windows (PowerShell)**
```powershell
git diff --no-index -- sessions/03-neural-networks-transformers-and-tokenization/starter/src/copilot/ml/train.py sessions/03-neural-networks-transformers-and-tokenization/solution/src/copilot/ml/train.py
```

For this walkthrough the reference changes from `solution/` were applied to the starter (3 files changed, 115 insertions, 5 deletions). They were reverted afterwards, so the starter in the repository is still the version with TODOs.

![Terminal: Files changed in the starter](walkthrough/4-code.png)

## Step 5: Run your code and check the result

**macOS (Terminal)**
```bash
python scripts/session.py test 3 --variant starter
python scripts/session.py run 3 --variant starter
python -m copilot compare
ruff check . && ruff format --check .
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 3 --variant starter
& $py scripts/session.py run 3 --variant starter
& $py -m copilot compare
& $py -m ruff check .; if ($?) { & $py -m ruff format --check . }
```

![Terminal: Starter passes; integrated compare and lint](walkthrough/5-after.png)

The starter reports **24 passed** and produces the same four models. The integrated app's `compare` writes the four-model report.

## Finish the session

1. **Deliberate failure exercise:** Change the random seed and compare stability. Explain why better training accuracy can make the grouped holdout worse. Record what failed and what you changed in [evidence.md](evidence.md).
2. **Evidence to record:** The comparison report, the token distribution and a cost estimate that states the model, encoding, prices and assumed output length. Record the values you observed, not target values.
3. **Commit** only this session's changes and evidence. Never commit `.env`, runtime databases or tokens.

### Checklist

- [ ] Step 1: the finished example runs and its tests pass
- [ ] Step 3: the starter fails only on this session's new tests
- [ ] Step 5: the starter passes, its run matches the reference, and `ruff` passes
- [ ] The deliberate failure exercise and `evidence.md` are complete
