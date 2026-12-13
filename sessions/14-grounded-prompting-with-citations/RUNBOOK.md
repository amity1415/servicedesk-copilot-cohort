# Session 14 — Grounded answering and citations

Use a structured prompt to select evidence, validate citations and passages, and abstain when evidence is missing.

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

**For this session.** Use the offline verifier first. The separate live run requires an approved model and spending limit.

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
python scripts/session.py run 14
python scripts/session.py test 14
python -m json.tool reports/cohort/session-14/solution/rag-grounded-verify.json
python scripts/session.py test 14 --variant starter --previous-only
```

**Windows (PowerShell)**
```powershell
$py = '.\.venv\Scripts\python.exe'
& $py --version
& $py scripts/session.py run 14
& $py scripts/session.py test 14
Get-Content reports/cohort/session-14/solution/rag-grounded-verify.json -Raw | ConvertFrom-Json | ConvertTo-Json -Depth 6
& $py scripts/session.py test 14 --variant starter --previous-only
```

Before editing, run the first command below to see the expected starter
failure for this lesson. After Step 4, rerun it and continue once it passes.

**macOS (Terminal)**
```bash
python scripts/session.py test 14 --variant starter
python scripts/session.py run 14 --variant starter
python -m copilot rag-grounded-verify
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 14 --variant starter
& $py scripts/session.py run 14 --variant starter
& $py -m copilot rag-grounded-verify
```

Use Steps 2 and 5 below to identify the output to inspect. The optional
PowerShell inspection commands display selected fields from the same output.

## 2. Run the finished example

The first command runs the completed lesson. The second checks it with
pytest. Wait for the PowerShell prompt before moving to the next command.

**macOS (Terminal)**
```bash
python scripts/session.py run 14
python scripts/session.py test 14
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py run 14
& $py scripts/session.py test 14
```

Inspect the output:

**macOS (Terminal)**
```bash
python -c 'import json, sys; r=json.load(open(sys.argv[1], encoding="utf-8-sig")); pick=lambda item: {key: item.get(key) for key in ["mode", "live_generation_verified", "human_review_completed"]}; v=r; print(json.dumps([pick(item) for item in v] if isinstance(v, list) else pick(v), indent=2))' 'reports/cohort/session-14/solution/rag-grounded-verify.json'
python -c 'import json, sys; r=json.load(open(sys.argv[1], encoding="utf-8-sig")); print(json.dumps(r["cases"], indent=2))' 'reports/cohort/session-14/solution/rag-grounded-verify.json'
```

**Windows (PowerShell)**
```powershell
$r = Get-Content 'reports/cohort/session-14/solution/rag-grounded-verify.json' -Raw | ConvertFrom-Json
$r | Select-Object mode, live_generation_verified, human_review_completed
$r.cases | ConvertTo-Json -Depth 5
```

Inspect both VPN citation outcomes and the unknown-policy abstention. Record whether the report covers a fixture or live generation.

**Observed example.** The archived offline fixture cited `KB-1017` for Mac VPN and returned `abstained: true` for the unsupported policy.

## 3. Run the learner's tests

**macOS (Terminal)**
```bash
python scripts/session.py test 14 --variant starter --previous-only
python scripts/session.py test 14 --variant starter
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py test 14 --variant starter --previous-only
& $py scripts/session.py test 14 --variant starter
```

The first command checks the inherited baseline. It should pass before you edit. The final command checks new learner behavior. A new acceptance check should
fail on the untouched starter. Open the first failing test named by PowerShell
under the starter's `tests` folder and look at its input and expected result.
This session's new test files are [test_rag_grounded.py](starter/tests/test_rag_grounded.py).

## 4. Write the code

In the VS Code Explorer, open `sessions/14-grounded-prompting-with-citations/starter/src/copilot`.
The paths below are relative to that folder. Create files marked **new** in the
starter tree. Save with **Ctrl+S** after each change and rerun the final command
from Step 3. Use the reference links to compare one function at a time.

| Order | File | Change to make |
| --- | --- | --- |
| 1 | `rag/prompts/grounded-v3.md` **new** · [reference](solution/src/copilot/rag/prompts/grounded-v3.md) | Version the prompt, delimit retrieved source content, and ask for a structured evidence response. |
| 2 | `rag/grounded.py` **new** · [reference](solution/src/copilot/rag/grounded.py) | Validate the output shape, retrieved IDs and supported excerpts. Abstain when validation fails or evidence is insufficient. |
| 3 | `rag/grounded_fixture.py` **new** · [reference](solution/src/copilot/rag/grounded_fixture.py) | Cover Mac VPN, Windows 809 and an unknown policy with controlled responses. |
| 4 | [llm/client.py](starter/src/copilot/llm/client.py) · [reference](solution/src/copilot/llm/client.py) | Apply the approved request settings and bounded model behavior. |

For additional wiring, see [config.py](solution/src/copilot/config.py), [rag/pipeline.py](solution/src/copilot/rag/pipeline.py), [rag/prompts/grounded-v2.md](solution/src/copilot/rag/prompts/grounded-v2.md), [cli.py](solution/src/copilot/cli.py), [rag/cli.py](solution/src/copilot/rag/cli.py).

Bring forward your results from the [previous session](../13-reranking-and-query-rewriting/RUNBOOK.md) and confirm the inherited tests pass in Step 3.

Follow the changed lines in the first reference file with this command from
the repository root. For the remaining rows, substitute their file paths.
Use `/dev/null` for a new file with no starter copy. Git exits with code 1
when it finds differences.

```text
git diff --no-index -- "/dev/null" "sessions/14-grounded-prompting-with-citations/solution/src/copilot/rag/prompts/grounded-v3.md"
```

The [runnable reference script](reference.py) also accompanies this lesson.

Follow the [numbered lab instructions](STEPS_TO_FOLLOW.md) for the deliberate
failure exercise and full exit criteria.

## 5. Run your code and check the result

**macOS (Terminal)**
```bash
python scripts/session.py test 14 --variant starter
python scripts/session.py run 14 --variant starter
ls -l 'reports/cohort/session-14/starter/rag-grounded-verify.json'
git status --short
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py test 14 --variant starter
& $py scripts/session.py run 14 --variant starter
Get-Item 'reports/cohort/session-14/starter/rag-grounded-verify.json'
git status --short
```

The learner tests and run should both succeed. Open each cited passage and check that it supports the answer. A valid citation ID alone does not prove support. Save the commands and
observed results in [evidence.md](evidence.md).

To compare with the root application, run:

**macOS (Terminal)**
```bash
python -m copilot rag-grounded-verify
```

**Windows (PowerShell)**
```powershell
& $py -m copilot rag-grounded-verify
```

The `--variant starter` command above runs your learner code. This comparison
runs the integrated application from the repository root.

## Run the live citation lab when authorized

The instructor supplies the model ID, per-request input ceiling, spend cap,
and provider rates. Use the provider key configuration in the lesson. Run
this from the same checkout used to collect evidence:

**macOS (Terminal)**
```bash
printf '%s: ' 'Approved model ID'
read -r model
printf '%s: ' 'Maximum input tokens per request'
read -r maxTokens
printf '%s: ' 'Approved maximum spend in USD'
read -r budget
printf '%s: ' 'Approved input USD per million'
read -r inputRate
printf '%s: ' 'Approved output USD per million'
read -r outputRate
python scripts/verify_grounded_live.py --live --model $model --max-input-tokens $maxTokens --max-spend-usd $budget --input-usd-per-million $inputRate --output-usd-per-million $outputRate
```

**Windows (PowerShell)**
```powershell
$model = Read-Host 'Approved model ID'
$maxTokens = Read-Host 'Maximum input tokens per request'
$budget = Read-Host 'Approved maximum spend in USD'
$inputRate = Read-Host 'Approved input USD per million'
$outputRate = Read-Host 'Approved output USD per million'
& $py scripts/verify_grounded_live.py --live --model $model --max-input-tokens $maxTokens --max-spend-usd $budget --input-usd-per-million $inputRate --output-usd-per-million $outputRate
```

Open the printed transcript and review paths. Follow the [lesson](README.md)
for the human evidence review and formal gate.
