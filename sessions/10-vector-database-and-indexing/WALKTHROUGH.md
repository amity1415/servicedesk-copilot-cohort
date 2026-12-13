# Session 10 walkthrough: Vector database and indexing

Screenshots show macOS; on Windows, run the PowerShell version of each command. The output is the same.

You move the vectors into PostgreSQL with pgvector. The index records the model identity and dimension, searches only allowed sources, and replaces or withdraws documents atomically, so a failed update never leaves a half-written index.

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

![Terminal: Database ready with pgvector; encoder prepared](walkthrough/0-prepare.png)

This session needs a database. The course starts it with Docker as the `db` service in `docker-compose.yml`, using the `pgvector/pgvector:pg17` image and the seed scripts in `data/db/`.

**For this run:** Docker was not installed on the machine, so the same setup was reproduced without it. That meant PostgreSQL 17 with pgvector 0.8.1, installed from conda-forge, with the same user, password, database and port (`127.0.0.1:5432`), and the three `data/db/*.sql` scripts applied in order. The screenshot shows the readiness check and the pgvector version from that database. The database must use UTF-8 encoding, as the Docker image does. With `SQL_ASCII`, text comes back as bytes and the run fails with `KeyError: b'KB-1017…'`.

## Step 1: Run the finished example

**macOS (Terminal)**
```bash
python scripts/session.py run 10
python scripts/session.py test 10
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py run 10
& $py scripts/session.py test 10
```

![Terminal: Finished example: pgvector run and 47 tests](walkthrough/1-finished.png)

The run reports `mode: pgvector-extractive`. The test command reports **47 passed**.

The `WARNING psycopg: … pipeline aborted` line is expected. The verifier deliberately fails a replacement halfway to prove it rolls back, and the driver logs that aborted transaction.

## Step 2: Inspect the output

**macOS (Terminal)**
```bash
python -m json.tool reports/cohort/session-10/solution/rag-postgres-verify.json
```

**Windows (PowerShell)**
```powershell
Get-Content reports/cohort/session-10/solution/rag-postgres-verify.json -Raw | ConvertFrom-Json | ConvertTo-Json -Depth 6
```

![Terminal: Dimension, chunks, search, rollback and withdrawal](walkthrough/2-inspect.png)

The screenshot pulls the key fields out with `python -c`. pgvector is **0.8.1** and vectors have **384** dimensions. **209 chunks** were published, and the Mac VPN search returns **KB-1017** first. The deliberately failed replacement was rolled back (`failed_replace_rolled_back: True`), and a withdrawal removed **1 chunk**. Exact search and the approximate index return the same top 5 (`top5_overlap: 1.0`).

## Step 3: Run the tests on the untouched starter

**macOS (Terminal)**
```bash
python scripts/session.py test 10 --variant starter --previous-only
python scripts/session.py test 10 --variant starter
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 10 --variant starter --previous-only
& $py scripts/session.py test 10 --variant starter
```

![Terminal: Inherited tests pass; 1 new test fails](walkthrough/3-starter.png)

The first command checks what you carried forward and should report **46 passed**. **1 failed, 46 passed.** The new test checks that pgvector receives only authorized, matching chunks. It fails because `VectorRag` does not accept a `persistent_index` yet. A failing starter is expected: these tests define what you build in Step 4.

## Step 4: Write the code

Open `sessions/10-vector-database-and-indexing/starter/src/copilot/` and make these changes in order. Rerun the Step 3 test command after each one.

| Order | File | Change |
| --- | --- | --- |
| 1 | `rag/postgres_index.py (new)` | Create generation and vector storage with a known model identity and dimension. |
| 2 | `rag/postgres_index.py (new)` | Implement allowed-source top-k search and atomic replacement or withdrawal. |
| 3 | `rag/service.py` | Build the configured persistent index and encoder. |
| 4 | `rag/postgres_benchmark.py (new)` | Use isolated verifier state to test retrieval, failure rollback and withdrawal. For more wiring, see `cli.py` and `rag/cli.py` in `solution/`. |

To compare a file with the reference, run:

**macOS (Terminal)**
```bash
git diff --no-index -- /dev/null sessions/10-vector-database-and-indexing/solution/src/copilot/rag/postgres_index.py
```

**Windows (PowerShell)**
```powershell
git diff --no-index -- /dev/null sessions/10-vector-database-and-indexing/solution/src/copilot/rag/postgres_index.py
```

For this walkthrough the reference changes from `solution/` were applied to the starter (3 files changed, 37 insertions, 8 deletions, plus the new rag/postgres_index.py and rag/postgres_benchmark.py). They were reverted afterwards, so the starter in the repository is still the version with TODOs.

![Terminal: Files changed in the starter](walkthrough/4-code.png)

## Step 5: Run your code and check the result

**macOS (Terminal)**
```bash
python scripts/session.py test 10 --variant starter
python scripts/session.py run 10 --variant starter
python -m copilot rag-postgres-verify
ruff check . && ruff format --check .
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 10 --variant starter
& $py scripts/session.py run 10 --variant starter
& $py -m copilot rag-postgres-verify
& $py -m ruff check .; if ($?) { & $py -m ruff format --check . }
```

![Terminal: Starter passes; integrated verify and lint](walkthrough/5-after.png)

The starter reports **47 passed** and its verification run succeeds against the same database. The integrated app's `rag-postgres-verify` writes `reports/integrated/rag/rag-postgres-verify.json`.

## Finish the session

1. **Deliberate failure exercise:** Change one source and assert that its old chunk IDs disappear. Compare the approximate search with an exact scan. Record what failed and what you changed in [evidence.md](evidence.md).
2. **Evidence to record:** The pgvector version, the dimension, the retrieved sources, the rollback result and the withdrawal result. Record the values you observed, not target values.
3. **Commit** only this session's changes and evidence. Never commit `.env`, runtime databases or tokens.

### Checklist

- [ ] Step 1: the finished example runs and its tests pass
- [ ] Step 3: the starter fails only on this session's new tests
- [ ] Step 5: the starter passes, its run matches the reference, and `ruff` passes
- [ ] The deliberate failure exercise and `evidence.md` are complete
