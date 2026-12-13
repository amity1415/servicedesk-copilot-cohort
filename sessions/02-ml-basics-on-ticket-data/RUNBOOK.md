# Session 02 — Ticket classification and clustering

Train category and priority classifiers and inspect groups of similar tickets. TF-IDF turns words into numbers, logistic regression predicts labels, and k-means groups examples.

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

**For this session.** Use the `course` extra and the supplied historical ticket data.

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
python scripts/session.py run 2
python scripts/session.py test 2
python -m json.tool reports/cohort/session-02/solution/ml.json
python scripts/session.py test 2 --variant starter --previous-only
```

**Windows (PowerShell)**
```powershell
$py = '.\.venv\Scripts\python.exe'
& $py --version
& $py scripts/session.py run 2
& $py scripts/session.py test 2
Get-Content reports/cohort/session-02/solution/ml.json -Raw | ConvertFrom-Json | ConvertTo-Json -Depth 6
& $py scripts/session.py test 2 --variant starter --previous-only
```

Before editing, run the first command below to see the expected starter
failure for this lesson. After Step 4, rerun it and continue once it passes.

**macOS (Terminal)**
```bash
python scripts/session.py test 2 --variant starter
python scripts/session.py run 2 --variant starter
python -m copilot train
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 2 --variant starter
& $py scripts/session.py run 2 --variant starter
& $py -m copilot train
```

Use Steps 2 and 5 below to identify the output to inspect. The optional
PowerShell inspection commands display selected fields from the same output.

## 2. Run the finished example

The first command runs the completed lesson. The second checks it with
pytest. Wait for the PowerShell prompt before moving to the next command.

**macOS (Terminal)**
```bash
python scripts/session.py run 2
python scripts/session.py test 2
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py run 2
& $py scripts/session.py test 2
```

Inspect the output:

**macOS (Terminal)**
```bash
python -c 'import json, sys; r=json.load(open(sys.argv[1], encoding="utf-8-sig")); pick=lambda item: {key: item.get(key) for key in ["train", "test", "group_overlap", "feature_fields"]}; v=r; print(json.dumps([pick(item) for item in v] if isinstance(v, list) else pick(v), indent=2))' 'reports/cohort/session-02/solution/ml.json'
python -c 'import json, sys; r=json.load(open(sys.argv[1], encoding="utf-8-sig")); print(json.dumps(r["models"]["category:logistic"]["weakest_class"], indent=2))' 'reports/cohort/session-02/solution/ml.json'
python -c 'import json, sys; r=json.load(open(sys.argv[1], encoding="utf-8-sig")); print(json.dumps(r["models"]["priority:logistic"]["weakest_class"], indent=2))' 'reports/cohort/session-02/solution/ml.json'
python -c 'import json, sys; r=json.load(open(sys.argv[1], encoding="utf-8-sig")); print(json.dumps(r["models"]["category:logistic"]["metrics"]["macro avg"], indent=2))' 'reports/cohort/session-02/solution/ml.json'
```

**Windows (PowerShell)**
```powershell
$r = Get-Content 'reports/cohort/session-02/solution/ml.json' -Raw | ConvertFrom-Json
$r | Select-Object train, test, group_overlap, feature_fields
$r.models.'category:logistic'.weakest_class
$r.models.'priority:logistic'.weakest_class
$r.models.'category:logistic'.metrics.'macro avg'
```

The verified split has 3,894 training and 1,106 held-out tickets with zero group overlap. The reference passes 21 tests. Security and P1 were the weakest classes in the training run.

**Observed example.** The local report recorded `train: 3894` and `test: 1106`, with category and priority logistic models.

## 3. Run the learner's tests

**macOS (Terminal)**
```bash
python scripts/session.py test 2 --variant starter --previous-only
python scripts/session.py test 2 --variant starter
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py test 2 --variant starter --previous-only
& $py scripts/session.py test 2 --variant starter
```

The first command checks the inherited baseline. It should pass before you edit. The final command checks new learner behavior. A new acceptance check should
fail on the untouched starter. Open the first failing test named by PowerShell
under the starter's `tests` folder and look at its input and expected result.
This session's new test files are [test_ml.py](starter/tests/test_ml.py).

## 4. Write the code

In the VS Code Explorer, open `sessions/02-ml-basics-on-ticket-data/starter/src/copilot`.
The paths below are relative to that folder. Create files marked **new** in the
starter tree. Save with **Ctrl+S** after each change and rerun the final command
from Step 3. Use the reference links to compare one function at a time.

| Order | File | Change to make |
| --- | --- | --- |
| 1 | [ml/train.py](starter/src/copilot/ml/train.py) · [reference](solution/src/copilot/ml/train.py) | Implement `read_examples` and `request_text`. Use only short description and description as input text. Category and priority are output labels. |
| 2 | [ml/train.py](starter/src/copilot/ml/train.py) · [reference](solution/src/copilot/ml/train.py) | Implement `split_examples`. Keep each normalized short-description group entirely in training or entirely in the test set. |
| 3 | [ml/train.py](starter/src/copilot/ml/train.py) · [reference](solution/src/copilot/ml/train.py) | Implement `features`. Fit TF-IDF on the training text, then use the fitted object to transform the held-out text. |
| 4 | [ml/train.py](starter/src/copilot/ml/train.py) · [reference](solution/src/copilot/ml/train.py) | Train both models, save metrics and labelled confusion matrices, and add training cluster terms. |
| 5 | [cli.py](starter/src/copilot/cli.py) · [reference](solution/src/copilot/cli.py) | Connect `train` to the training function and print its report path. |

Bring forward your results from the [previous session](../01-kickoff-and-project-setup/RUNBOOK.md) and confirm the inherited tests pass in Step 3.

Follow the changed lines in the first reference file with this command from
the repository root. For the remaining rows, substitute their file paths.
Use `/dev/null` for a new file with no starter copy. Git exits with code 1
when it finds differences.

```text
git diff --no-index -- "sessions/02-ml-basics-on-ticket-data/starter/src/copilot/ml/train.py" "sessions/02-ml-basics-on-ticket-data/solution/src/copilot/ml/train.py"
```

The [runnable reference script](reference.py) also accompanies this lesson.

Follow the [numbered lab instructions](STEPS_TO_FOLLOW.md) for the deliberate
failure exercise and full exit criteria.

## 5. Run your code and check the result

**macOS (Terminal)**
```bash
python scripts/session.py test 2 --variant starter
python scripts/session.py run 2 --variant starter
ls -l 'reports/cohort/session-02/starter/ml.json'
git status --short
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py test 2 --variant starter
& $py scripts/session.py run 2 --variant starter
Get-Item 'reports/cohort/session-02/starter/ml.json'
git status --short
```

The learner tests and run should both succeed. Find one misclassification in the confusion matrix. Explain why the rare-class result matters even when overall accuracy looks good. Save the commands and
observed results in [evidence.md](evidence.md).

To compare with the root application, run:

**macOS (Terminal)**
```bash
python -m copilot train
```

**Windows (PowerShell)**
```powershell
& $py -m copilot train
```

The `--variant starter` command above runs your learner code. This comparison
runs the integrated application from the repository root.
