# Session 12 walkthrough: Hybrid search

Screenshots show macOS; on Windows, run the PowerShell version of each command. The output is the same.

You add PostgreSQL full-text (keyword) ranking beside vector search, run both over the same authorized candidates and fuse the two lists with reciprocal rank fusion. You measure the three rankings separately on error-code questions and paraphrased questions.

**Before you start:** do [Session 00](../00-software-installation/RUNBOOK-MACOS.md) once. In a terminal at the repository root, run `source .venv/bin/activate`. Every command below runs from the repository root.

**How to read this page:** each step gives the commands to type, a screenshot of what came back and the result to check. The screenshots are rendered from the real terminal output of a run on macOS with Python 3.12 on 13 December 2026. Long output is trimmed to its last lines and marked `…`. No paid model provider is called in this session.

Steps 1–5 follow this session's [RUNBOOK.md](RUNBOOK.md). [STEPS_TO_FOLLOW.md](STEPS_TO_FOLLOW.md) has the full checklist and exit criteria.

## Step 0: Prepare this session's dependencies

**macOS (Terminal)**
```bash
python -m pip install -e ".[rag-local,postgres]"
docker compose up -d --wait db
docker compose exec -T db pg_isready -U copilot -d copilot
python -m copilot rag-model-prepare
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py -m pip install -e ".[rag-local,postgres]"
docker compose up -d --wait db
docker compose exec -T db pg_isready -U copilot -d copilot
& $py -m copilot rag-model-prepare
```

![Terminal: Database ready; encoder prepared](walkthrough/0-prepare.png)

**For this run:** Docker was not installed, so the database was PostgreSQL 17 with pgvector 0.8.1 from conda-forge. It was set up like the course's `db` service: same user, password, database and port (`127.0.0.1:5432`), UTF-8 encoding and the `data/db/*.sql` seed scripts. See the [session 10 walkthrough](../10-vector-database-and-indexing/WALKTHROUGH.md#step-0-prepare-this-sessions-dependencies).

## Step 1: Run the finished example

**macOS (Terminal)**
```bash
python scripts/session.py run 12
python scripts/session.py test 12
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py run 12
& $py scripts/session.py test 12
```

![Terminal: Finished example: hybrid comparison and 49 tests](walkthrough/1-finished.png)

The run reports `mode: postgres-hybrid-comparison`. The test command reports **49 passed**.

## Step 2: Inspect the output

**macOS (Terminal)**
```bash
python -m json.tool reports/cohort/session-12/solution/rag-hybrid-compare.json
```

**Windows (PowerShell)**
```powershell
Get-Content reports/cohort/session-12/solution/rag-hybrid-compare.json -Raw | ConvertFrom-Json | ConvertTo-Json -Depth 6
```

![Terminal: Recall per subset for vector, keyword and hybrid](walkthrough/2-inspect.png)

The screenshot pulls the summary out with `python -c`.

| Ranking | Error-code Recall@5 (5 cases) | Paraphrase Recall@5 (15 cases) | Mean query time |
| --- | --- | --- | --- |
| vector | 0.40 | 1.00 | 6.3 ms |
| keyword | 0.40 | 0.93 | 4.3 ms |
| hybrid | 0.40 | 1.00 | 7.5 ms |

The vector result of 0.40 on the code cases matches the runbook. On this draft set, fusion keeps vector's paraphrase score but does not rescue the three missed error-code questions. With only five code cases, that is weak evidence either way. The labels are still a draft that needs instructor review.

## Step 3: Run the tests on the untouched starter

**macOS (Terminal)**
```bash
python scripts/session.py test 12 --variant starter --previous-only
python scripts/session.py test 12 --variant starter
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 12 --variant starter --previous-only
& $py scripts/session.py test 12 --variant starter
```

![Terminal: Inherited tests pass; 1 new test fails](walkthrough/3-starter.png)

The first command checks what you carried forward and should report **48 passed**. **1 failed, 48 passed.** The new test checks that keyword and vector search share the same authorized candidates and that fusion returns each chunk once. It fails because `VectorRag` does not accept `hybrid` yet. A failing starter is expected: these tests define what you build in Step 4.

## Step 4: Write the code

Open `sessions/12-hybrid-search/starter/src/copilot/` and make these changes in order. Rerun the Step 3 test command after each one.

| Order | File | Change |
| --- | --- | --- |
| 1 | `rag/postgres_index.py` | Add full-text ranking, using the same authorized candidate set as the vector query. |
| 2 | `rag/rank_fusion.py (new)` | Fuse ranked lists with reciprocal rank fusion and return one result per chunk. |
| 3 | `rag/service.py` | Add the hybrid backend and combine the two lists. |
| 4 | `rag/hybrid_benchmark.py (new)` | Measure all three rankings on the same questions. |

To compare a file with the reference, run:

**macOS (Terminal)**
```bash
git diff --no-index -- sessions/12-hybrid-search/starter/src/copilot/rag/postgres_index.py sessions/12-hybrid-search/solution/src/copilot/rag/postgres_index.py
```

**Windows (PowerShell)**
```powershell
git diff --no-index -- sessions/12-hybrid-search/starter/src/copilot/rag/postgres_index.py sessions/12-hybrid-search/solution/src/copilot/rag/postgres_index.py
```

For this walkthrough the reference changes from `solution/` were applied to the starter (5 files changed, 94 insertions, 26 deletions, plus the new rag/rank_fusion.py and rag/hybrid_benchmark.py). They were reverted afterwards, so the starter in the repository is still the version with TODOs.

![Terminal: Files changed in the starter](walkthrough/4-code.png)

## Step 5: Run your code and check the result

**macOS (Terminal)**
```bash
python scripts/session.py test 12 --variant starter
python scripts/session.py run 12 --variant starter
python -m copilot rag-hybrid-compare
ruff check . && ruff format --check .
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 12 --variant starter
& $py scripts/session.py run 12 --variant starter
& $py -m copilot rag-hybrid-compare
& $py -m ruff check .; if ($?) { & $py -m ruff format --check . }
```

![Terminal: Starter passes; integrated comparison and lint](walkthrough/5-after.png)

The starter reports **49 passed** and its comparison runs against the same database. The integrated app's `rag-hybrid-compare` does too.

## Finish the session

1. **Deliberate failure exercise:** Add a rare error code to an irrelevant article and check whether fusion pushes it too high. Also pick one error-code query and one paraphrase and explain which ranking helped each. Record what failed and what you changed in [evidence.md](evidence.md).
2. **Evidence to record:** Recall@5 per subset, the candidate IDs and a latency comparison. Record the values you observed, not target values.
3. **Commit** only this session's changes and evidence. Never commit `.env`, runtime databases or tokens.

### Checklist

- [ ] Step 1: the finished example runs and its tests pass
- [ ] Step 3: the starter fails only on this session's new tests
- [ ] Step 5: the starter passes, its run matches the reference, and `ruff` passes
- [ ] The deliberate failure exercise and `evidence.md` are complete
