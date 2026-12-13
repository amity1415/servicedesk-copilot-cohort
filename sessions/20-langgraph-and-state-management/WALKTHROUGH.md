# Session 20 walkthrough: LangGraph and state management

Screenshots show macOS; on Windows, run the PowerShell version of each command. The output is the same.

This session moves the diagnostic loop into a LangGraph graph with typed state, and saves a checkpoint of each conversation in PostgreSQL. A diagnosis can pause, survive the API process being restarted, and resume later, but only for the employee who owns it. Creating the ticket twice still produces one ticket.

**Before you start:** do [Session 00](../00-software-installation/RUNBOOK-MACOS.md) once. In a terminal at the repository root, run `source .venv/bin/activate`. Every command below runs from the repository root.

**How to read this page:** each step gives the commands to type, a screenshot of what came back and the result to check. The screenshots are rendered from the real terminal output of a run on macOS with Python 3.12 on 13 December 2026. Long output is trimmed to its last lines and marked `…`. No paid model provider is called in this session.

Steps 1–5 follow this session's [RUNBOOK.md](RUNBOOK.md). [STEPS_TO_FOLLOW.md](STEPS_TO_FOLLOW.md) has the full checklist and exit criteria.

## Step 0: Prepare this session's dependencies

**macOS (Terminal)**
```bash
python -m pip install -e ".[agents,postgres]"
docker compose up -d --wait db
docker compose exec -T db pg_isready -U copilot -d copilot
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py -m pip install -e ".[agents,postgres]"
docker compose up -d --wait db
docker compose exec -T db pg_isready -U copilot -d copilot
```

![Terminal: PostgreSQL is ready](walkthrough/0-prepare.png)

**For this run:** Docker was not installed, so the database was PostgreSQL 17 with pgvector 0.8.1 from conda-forge. It was set up like the course's `db` service: same user, password, database and port (`127.0.0.1:5432`), UTF-8 encoding and the `data/db/*.sql` seed scripts. See the [session 10 walkthrough](../10-vector-database-and-indexing/WALKTHROUGH.md#step-0-prepare-this-sessions-dependencies).

The `agents` extra installs LangGraph 1.3 and its PostgreSQL checkpointer. The database accepts connections.

## Step 1: Run the finished example

**macOS (Terminal)**
```bash
python scripts/session.py run 20
python scripts/session.py test 20
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py run 20
& $py scripts/session.py test 20
```

![Terminal: three API processes, the 403 for the wrong employee, and 59 passing tests](walkthrough/1-finished.png)

The run starts three separate API processes one after another, on new ports each time: the request log shows the `403 Forbidden` for the wrong employee between them. The tests report **59 passed**.

## Step 2: Inspect the output

**macOS (Terminal)**
```bash
python -c "import json; r=json.load(open('reports/cohort/session-20/solution/graph-verify.json')); print(json.dumps({k: r[k] for k in ('request_3','paid_calls')}, indent=2))"
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py -c "import json; r=json.load(open('reports/cohort/session-20/solution/graph-verify.json')); print(json.dumps({k: r[k] for k in ('request_3','paid_calls')}, indent=2))"
```

![Terminal: the paused, resumed and ticket results from the report](walkthrough/2-inspect.png)

Check these results:

- **Before the pause:** the first process ran only `get_assets`.
- **Wrong employee:** resuming with another employee's token returned **403**.
- **Owner resumes:** the owner continued from the checkpoint with `check_service_status` and `search_kb`, which cited `KB-1054`.
- **Ticket:** one ticket, `INC0020061`, for requester `E1166` and laptop `LH-L-00166`: Hardware & Devices, P3, routed to Workplace Engineering. `tickets_created` is **1**, and `ticket_replayed_after_restart` is **true**.
- `paid_calls` is **0**.

The full report's `observed` section lists the three process IDs and the checkpoint IDs. The verifier works in its own temporary database schema, so your other data is not touched.

## Step 3: Run the tests on the untouched starter

**macOS (Terminal)**
```bash
python scripts/session.py test 20 --variant starter --previous-only
python scripts/session.py test 20 --variant starter
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 20 --variant starter --previous-only
& $py scripts/session.py test 20 --variant starter
```

![Terminal: 58 inherited tests pass; the new graph test fails on the untouched starter](walkthrough/3-starter.png)

The first command checks what you carried forward and should report **58 passed**. The second fails 1 test, `test_graph_resume_ports_diagnostics_and_freezes_the_ticket`, with `No module named 'copilot.agents.diagnostic_graph'`. A failing starter is expected: these tests define what you build in Step 4.

## Step 4: Write the code

Open `sessions/20-langgraph-and-state-management/starter/src/copilot/` and make these changes in order. Rerun the Step 3 test command after each one.

| Order | File | Change |
| --- | --- | --- |
| 1 | `agents/diagnostic_graph.py (new)` | Define the typed graph state, the decision and tool nodes, and the conditional routing. |
| 2 | `agents/checkpointed_diagnostics.py (new)` | Bind the PostgreSQL checkpoint to the thread owner and resume from the saved point. |
| 3 | `api/diagnostic_graph.py (new)` | Expose the authenticated streaming and resume endpoint. |
| 4 | `agents/verify_graph.py (new)` | Check that the checkpoint survives separate API processes, that only the owner can resume, and that the ticket is written once. |

To compare a file with the reference, run:

**macOS (Terminal)**
```bash
git diff --no-index -- /dev/null sessions/20-langgraph-and-state-management/solution/src/copilot/agents/diagnostic_graph.py
```

**Windows (PowerShell)**
```powershell
git diff --no-index -- /dev/null sessions/20-langgraph-and-state-management/solution/src/copilot/agents/diagnostic_graph.py
```

For this walkthrough the reference changes from `solution/` were applied to the starter (4 new files, plus 57 lines added and 29 removed in `agents/diagnostics.py`, `api/app.py` and `config.py`). They were reverted afterwards, so the starter in the repository is still the version with TODOs.

![Terminal: the starter after adding the graph files](walkthrough/4-code.png)

## Step 5: Run your code and check the result

**macOS (Terminal)**
```bash
python scripts/session.py test 20 --variant starter
python scripts/session.py run 20 --variant starter
python -m copilot graph-verify
ruff check . && ruff format --check .
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 20 --variant starter
& $py scripts/session.py run 20 --variant starter
& $py -m copilot graph-verify
& $py -m ruff check .; if ($?) { & $py -m ruff format --check . }
```

![Terminal: 59 tests pass and both runs match](walkthrough/5-after.png)

Your starter now reports **59 passed**, and its run writes a report identical to the reference apart from its own process and checkpoint IDs. It also used three separate processes and created one ticket. `ruff` reports **All checks passed!**

## Finish the session

1. **Deliberate failure exercise:** After the first process stops, resume the paused thread with another employee's token. Check for a `403` response, then resume with the owner's token at the next node. Record what failed and what you changed in [evidence.md](evidence.md).
2. **Evidence to record:** The process IDs, the tools run before and after the restart, the persisted ticket count, and the restart-and-resume transcript against PostgreSQL. Record the values you observed, not target values.
3. **Commit** only this session's changes and evidence. Never commit `.env`, runtime databases or tokens.

### Checklist

- [ ] Step 1: the finished example runs and its tests pass
- [ ] Step 3: the starter fails only on this session's new tests
- [ ] Step 5: the starter passes, its run matches the reference, and `ruff` passes
- [ ] The deliberate failure exercise and `evidence.md` are complete
