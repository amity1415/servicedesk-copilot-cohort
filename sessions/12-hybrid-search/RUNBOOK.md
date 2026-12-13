# Session 12 — Hybrid search

Fuse PostgreSQL keyword ranks with dense vector ranks. Exact matching is useful for identifiers such as Windows error 809.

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

**For this session.** Reuse the PostgreSQL and encoder setup from Session 10.

**macOS (Terminal)**
```bash
python -m pip install -e ".[rag-local,postgres]"
docker compose up -d --wait db
docker compose exec -T db pg_isready -U copilot -d copilot
python -m copilot rag-model-prepare
```

**Windows (PowerShell)**
```powershell
& $py -m pip install -e ".[rag-local,postgres]"
docker compose up -d --wait db
docker compose exec -T db pg_isready -U copilot -d copilot
& $py -m copilot rag-model-prepare
```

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
python -m pip install -e ".[rag-local,postgres]"
docker compose up -d --wait db
docker compose exec -T db pg_isready -U copilot -d copilot
python -m copilot rag-model-prepare
python scripts/session.py run 12
python scripts/session.py test 12
python -m json.tool reports/cohort/session-12/solution/rag-hybrid-compare.json
python scripts/session.py test 12 --variant starter --previous-only
```

**Windows (PowerShell)**
```powershell
$py = '.\.venv\Scripts\python.exe'
& $py --version
& $py -m pip install -e ".[rag-local,postgres]"
docker compose up -d --wait db
docker compose exec -T db pg_isready -U copilot -d copilot
& $py -m copilot rag-model-prepare
& $py scripts/session.py run 12
& $py scripts/session.py test 12
Get-Content reports/cohort/session-12/solution/rag-hybrid-compare.json -Raw | ConvertFrom-Json | ConvertTo-Json -Depth 6
& $py scripts/session.py test 12 --variant starter --previous-only
```

Before editing, run the first command below to see the expected starter
failure for this lesson. After Step 4, rerun it and continue once it passes.

**macOS (Terminal)**
```bash
python scripts/session.py test 12 --variant starter
python scripts/session.py run 12 --variant starter
python -m copilot rag-hybrid-compare
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 12 --variant starter
& $py scripts/session.py run 12 --variant starter
& $py -m copilot rag-hybrid-compare
```

Use Steps 2 and 5 below to identify the output to inspect. The optional
PowerShell inspection commands display selected fields from the same output.

## 2. Run the finished example

The first command runs the completed lesson. The second checks it with
pytest. Wait for the PowerShell prompt before moving to the next command.

**macOS (Terminal)**
```bash
python scripts/session.py run 12
python scripts/session.py test 12
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py run 12
& $py scripts/session.py test 12
```

Inspect the output:

**macOS (Terminal)**
```bash
python -c 'import json, sys; r=json.load(open(sys.argv[1], encoding="utf-8-sig")); pick=lambda item: {key: item.get(key) for key in ["mode", "label_status", "question_count"]}; v=r; print(json.dumps([pick(item) for item in v] if isinstance(v, list) else pick(v), indent=2))' 'reports/cohort/session-12/solution/rag-hybrid-compare.json'
python -c 'import json, sys; r=json.load(open(sys.argv[1], encoding="utf-8-sig")); print(json.dumps(r["rankings"], indent=2))' 'reports/cohort/session-12/solution/rag-hybrid-compare.json'
```

**Windows (PowerShell)**
```powershell
$r = Get-Content 'reports/cohort/session-12/solution/rag-hybrid-compare.json' -Raw | ConvertFrom-Json
$r | Select-Object mode, label_status, question_count
$r.rankings | ConvertTo-Json -Depth 5
```

Compare vector-only, keyword-only and combined rankings on literal and paraphrased queries.

**Observed example.** The archived local hybrid comparison reported `question_count: 20`. The vector baseline had `recall_at_5: 0.4` on the five draft code cases.

## 3. Run the learner's tests

**macOS (Terminal)**
```bash
python scripts/session.py test 12 --variant starter --previous-only
python scripts/session.py test 12 --variant starter
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py test 12 --variant starter --previous-only
& $py scripts/session.py test 12 --variant starter
```

The first command checks the inherited baseline. It should pass before you edit. The final command checks new learner behavior. A new acceptance check should
fail on the untouched starter. Open the first failing test named by PowerShell
under the starter's `tests` folder and look at its input and expected result.
This session's new test files are [test_rag_hybrid.py](starter/tests/test_rag_hybrid.py).

## 4. Write the code

In the VS Code Explorer, open `sessions/12-hybrid-search/starter/src/copilot`.
The paths below are relative to that folder. Create files marked **new** in the
starter tree. Save with **Ctrl+S** after each change and rerun the final command
from Step 3. Use the reference links to compare one function at a time.

| Order | File | Change to make |
| --- | --- | --- |
| 1 | [rag/postgres_index.py](starter/src/copilot/rag/postgres_index.py) · [reference](solution/src/copilot/rag/postgres_index.py) | Add full-text ranking. Use the same authorized candidate set for keyword and vector queries. |
| 2 | `rag/rank_fusion.py` **new** · [reference](solution/src/copilot/rag/rank_fusion.py) | Fuse ranked lists with reciprocal rank fusion and return one result per chunk. |
| 3 | [rag/service.py](starter/src/copilot/rag/service.py) · [reference](solution/src/copilot/rag/service.py) | Add the hybrid backend and combine the two result lists. |
| 4 | `rag/hybrid_benchmark.py` **new** · [reference](solution/src/copilot/rag/hybrid_benchmark.py) | Measure the rankings on the same benchmark questions. |

For additional wiring, see [config.py](solution/src/copilot/config.py), [cli.py](solution/src/copilot/cli.py), [rag/cli.py](solution/src/copilot/rag/cli.py).

Bring forward your results from the [previous session](../11-retrieval-and-metadata-filtering/RUNBOOK.md) and confirm the inherited tests pass in Step 3.

Follow the changed lines in the first reference file with this command from
the repository root. For the remaining rows, substitute their file paths.
Use `/dev/null` for a new file with no starter copy. Git exits with code 1
when it finds differences.

```text
git diff --no-index -- "sessions/12-hybrid-search/starter/src/copilot/rag/postgres_index.py" "sessions/12-hybrid-search/solution/src/copilot/rag/postgres_index.py"
```

The [runnable reference script](reference.py) also accompanies this lesson.

Follow the [numbered lab instructions](STEPS_TO_FOLLOW.md) for the deliberate
failure exercise and full exit criteria.

## 5. Run your code and check the result

**macOS (Terminal)**
```bash
python scripts/session.py test 12 --variant starter
python scripts/session.py run 12 --variant starter
ls -l 'reports/cohort/session-12/starter/rag-hybrid-compare.json'
git status --short
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py test 12 --variant starter
& $py scripts/session.py run 12 --variant starter
Get-Item 'reports/cohort/session-12/starter/rag-hybrid-compare.json'
git status --short
```

The learner tests and run should both succeed. Select one error-code query and one paraphrase. Explain which ranking method helped on each. Save the commands and
observed results in [evidence.md](evidence.md).

To compare with the root application, run:

**macOS (Terminal)**
```bash
python -m copilot rag-hybrid-compare
```

**Windows (PowerShell)**
```powershell
& $py -m copilot rag-hybrid-compare
```

The `--variant starter` command above runs your learner code. This comparison
runs the integrated application from the repository root.
