# Session 13 walkthrough: Reranking and query rewriting

Screenshots show macOS; on Windows, run the PowerShell version of each command. The output is the same.

You rewrite incomplete follow-up questions using the thread's earlier turns and known acronyms, then rerank the top 30 authorized candidates with a cross-encoder. Then you decide whether the quality gain is worth the extra latency.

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
python -m copilot rag-reranker-prepare
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py -m pip install -e ".[rag-local,postgres]"
docker compose up -d --wait db
docker compose exec -T db pg_isready -U copilot -d copilot
& $py -m copilot rag-model-prepare
& $py -m copilot rag-reranker-prepare
```

![Terminal: Database ready; encoder and reranker prepared](walkthrough/0-prepare.png)

The last command downloads the pinned cross-encoder `cross-encoder/ms-marco-MiniLM-L6-v2` once.

**For this run:** Docker was not installed, so the database was PostgreSQL 17 with pgvector 0.8.1 from conda-forge. It was set up like the course's `db` service: same user, password, database and port (`127.0.0.1:5432`), UTF-8 encoding and the `data/db/*.sql` seed scripts. See the [session 10 walkthrough](../10-vector-database-and-indexing/WALKTHROUGH.md#step-0-prepare-this-sessions-dependencies).

## Step 1: Run the finished example

**macOS (Terminal)**
```bash
python scripts/session.py run 13
python scripts/session.py test 13
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py run 13
& $py scripts/session.py test 13
```

![Terminal: Finished example: reranking comparison and 50 tests](walkthrough/1-finished.png)

The run reports `mode: local-reranking-comparison`. The test command reports **50 passed**. Expect this session to take under a minute.

## Step 2: Inspect the output

**macOS (Terminal)**
```bash
python -m json.tool reports/cohort/session-13/solution/rag-rerank-compare.json
```

**Windows (PowerShell)**
```powershell
Get-Content reports/cohort/session-13/solution/rag-rerank-compare.json -Raw | ConvertFrom-Json | ConvertTo-Json -Depth 6
```

![Terminal: Recall and p95 latency, with and without reranking](walkthrough/2-inspect.png)

The screenshot pulls the summary out with `python -c`.

| Ranking | Recall@5 | p95 latency |
| --- | --- | --- |
| hybrid | 0.85 | 25 ms |
| reranked hybrid | 0.80 | 766 ms |

On these 20 draft questions the reranker makes recall slightly worse and is about 30 times slower. On this evidence you would leave it off. The runbook asks for exactly this call: measure quality and p95 latency before turning the reranker on.

## Step 3: Run the tests on the untouched starter

**macOS (Terminal)**
```bash
python scripts/session.py test 13 --variant starter --previous-only
python scripts/session.py test 13 --variant starter
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 13 --variant starter --previous-only
& $py scripts/session.py test 13 --variant starter
```

![Terminal: Inherited tests pass; 1 new test fails](walkthrough/3-starter.png)

The first command checks what you carried forward and should report **49 passed**. **1 failed, 49 passed.** The new test checks that the reranker sees only the 30 authorized candidates and keeps current IDs. It fails because `copilot.rag.query` does not exist yet. A failing starter is expected: these tests define what you build in Step 4.

## Step 4: Write the code

Open `sessions/13-reranking-and-query-rewriting/starter/src/copilot/` and make these changes in order. Rerun the Step 3 test command after each one.

| Order | File | Change |
| --- | --- | --- |
| 1 | `rag/query.py (new)` | Rewrite incomplete follow-ups with thread context and curated acronym expansions. |
| 2 | `rag/reranker.py (new)` | Score query and passage pairs with the pinned cross-encoder. |
| 3 | `rag/service.py` | Apply scope before choosing candidates, rerank them and then apply the final limit. |
| 4 | `rag/reranker_benchmark.py (new)` | Compare hybrid and reranked hybrid on identical cases. |

To compare a file with the reference, run:

**macOS (Terminal)**
```bash
git diff --no-index -- /dev/null sessions/13-reranking-and-query-rewriting/solution/src/copilot/rag/query.py
```

**Windows (PowerShell)**
```powershell
git diff --no-index -- /dev/null sessions/13-reranking-and-query-rewriting/solution/src/copilot/rag/query.py
```

For this walkthrough the reference changes from `solution/` were applied to the starter (4 files changed, 66 insertions, 32 deletions, plus the new rag/query.py, rag/reranker.py and rag/reranker_benchmark.py). They were reverted afterwards, so the starter in the repository is still the version with TODOs.

![Terminal: Files changed in the starter](walkthrough/4-code.png)

## Step 5: Run your code and check the result

**macOS (Terminal)**
```bash
python scripts/session.py test 13 --variant starter
python scripts/session.py run 13 --variant starter
python -m copilot rag-rerank-compare
ruff check . && ruff format --check .
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 13 --variant starter
& $py scripts/session.py run 13 --variant starter
& $py -m copilot rag-rerank-compare
& $py -m ruff check .; if ($?) { & $py -m ruff format --check . }
```

![Terminal: Starter passes; integrated comparison and lint](walkthrough/5-after.png)

The starter reports **50 passed** and runs the same comparison. The integrated app's `rag-rerank-compare` does too.

## Finish the session

1. **Deliberate failure exercise:** Have two users discuss different VPN errors at the same time and prove one thread's history cannot leak into the other. Also check the Windows follow-up in the learner tests. Record what failed and what you changed in [evidence.md](evidence.md).
2. **Evidence to record:** Two-turn retrieval tests, the reranking difference and the p95 latency measurement. Record the values you observed, not target values.
3. **Commit** only this session's changes and evidence. Never commit `.env`, runtime databases or tokens.

### Checklist

- [ ] Step 1: the finished example runs and its tests pass
- [ ] Step 3: the starter fails only on this session's new tests
- [ ] Step 5: the starter passes, its run matches the reference, and `ruff` passes
- [ ] The deliberate failure exercise and `evidence.md` are complete
