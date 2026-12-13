# Session 17 walkthrough: Agents versus workflows

Screenshots show macOS; on Windows, run the PowerShell version of each command. The output is the same.

This session builds a fixed workflow, not an agent: a password-reset request that looks up the employee, opens one ticket in the company ticketing system over HTTP, and is safe to repeat. A default-deny policy decides which actions are allowed.

**Before you start:** do [Session 00](../00-software-installation/RUNBOOK-MACOS.md) once. In a terminal at the repository root, run `source .venv/bin/activate`. Every command below runs from the repository root.

**How to read this page:** each step gives the commands to type, a screenshot of what came back and the result to check. The screenshots are rendered from the real terminal output of a run on macOS with Python 3.12 on 13 December 2026. Long output is trimmed to its last lines and marked `…`. No paid model provider is called in this session.

Steps 1–5 follow this session's [RUNBOOK.md](RUNBOOK.md). [STEPS_TO_FOLLOW.md](STEPS_TO_FOLLOW.md) has the full checklist and exit criteria.

## Step 0: Prepare this session's dependencies

**macOS (Terminal)**
```bash
python -m pip install -e ".[postgres]"
docker compose up -d --wait db ticketing
docker compose exec -T db pg_isready -U copilot -d copilot
curl --fail --silent --show-error http://127.0.0.1:8081/health
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py -m pip install -e ".[postgres]"
docker compose up -d --wait db ticketing
docker compose exec -T db pg_isready -U copilot -d copilot
Invoke-RestMethod http://127.0.0.1:8081/health
```

![Terminal: PostgreSQL and the local ticketing service are ready](walkthrough/0-prepare.png)

**For this run:** Docker was not installed, so the database was PostgreSQL 17 with pgvector 0.8.1 from conda-forge. It was set up like the course's `db` service: same user, password, database and port (`127.0.0.1:5432`), UTF-8 encoding and the `data/db/*.sql` seed scripts. See the [session 10 walkthrough](../10-vector-database-and-indexing/WALKTHROUGH.md#step-0-prepare-this-sessions-dependencies).

**For this run:** Docker was not installed, so the ticketing service was started the way [its README](../../services/ticketing_mock/README.md) describes for running without Docker, with the same settings as the `ticketing` service in `docker-compose.yml`:

**macOS (Terminal)**
```bash
TICKETING_API_KEY=dev-ticketing-key TICKETING_SEED=data/tickets/open_tickets.json \
  TICKETING_EMPLOYEES=data/db/csv/employees.csv \
  uvicorn mockapi.main:app --app-dir services/ticketing_mock --host 127.0.0.1 --port 8081
```

**Windows (PowerShell)**
```powershell
$saved_TICKETING_API_KEY = $env:TICKETING_API_KEY
$saved_TICKETING_SEED = $env:TICKETING_SEED
$saved_TICKETING_EMPLOYEES = $env:TICKETING_EMPLOYEES
try {
    $env:TICKETING_API_KEY = 'dev-ticketing-key'
    $env:TICKETING_SEED = 'data/tickets/open_tickets.json'
    $env:TICKETING_EMPLOYEES = 'data/db/csv/employees.csv'
    $py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
    & $py -m uvicorn mockapi.main:app --app-dir services/ticketing_mock --host 127.0.0.1 --port 8081
} finally {
    $env:TICKETING_API_KEY = $saved_TICKETING_API_KEY
    $env:TICKETING_SEED = $saved_TICKETING_SEED
    $env:TICKETING_EMPLOYEES = $saved_TICKETING_EMPLOYEES
}
```

The database accepts connections and the ticketing service reports `status: ok` with **60** seed tickets.

## Step 1: Run the finished example

**macOS (Terminal)**
```bash
python scripts/session.py run 17
python scripts/session.py test 17
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py run 17
& $py scripts/session.py test 17
```

![Terminal: the workflow run, including the deliberate 503 outage, and 54 passing tests](walkthrough/1-finished.png)

The tests report **54 passed**. The run's log contains a `WARNING ... Password reset ticketing call failed (HTTPStatusError)` line and several `503 Service Unavailable` responses. That is expected: the verifier starts its own copy of the ticketing service and makes it fail on purpose, to check that the workflow survives an outage. Its last lines show the fault cleared and the ticket created with `201 Created`.

## Step 2: Inspect the output

**macOS (Terminal)**
```bash
python -c "import json; r=json.load(open('reports/cohort/session-17/solution/workflow-verify.json')); print(json.dumps({k: r[k] for k in ('directory','workflow','outage','paid_calls')}, indent=2))"
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py -c "import json; r=json.load(open('reports/cohort/session-17/solution/workflow-verify.json')); print(json.dumps({k: r[k] for k in ('directory','workflow','outage','paid_calls')}, indent=2))"
```

![Terminal: the workflow, replay and outage results from the report](walkthrough/2-inspect.png)

Check these results:

- **Directory:** 300 employees, 450 devices, 2 devices for the test employee.
- **Workflow:** employee `E1261` gets one ticket in **Access & Identity**, routed to **Identity & Access**. It runs exactly two steps, `get_employee` then `create_ticket`. `ticket_count_delta` is **1** and `idempotent_replay` is **true**: sending the same request again returned the same ticket instead of a second one.
- **Outage:** the ticketing service answered **503**, the workflow reported `ticket_unavailable`, and after recovery it reported `ticket_created`.
- `paid_calls` is **0**.

The full report also lists the action policy: reads are allowed, ticket writes are low-risk, access changes need approval, and `grant_admin`, `arbitrary_sql` and `disable_security` are forbidden.

## Step 3: Run the tests on the untouched starter

**macOS (Terminal)**
```bash
python scripts/session.py test 17 --variant starter --previous-only
python scripts/session.py test 17 --variant starter
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 17 --variant starter --previous-only
& $py scripts/session.py test 17 --variant starter
```

![Terminal: 53 inherited tests pass; the new workflow test fails on the untouched starter](walkthrough/3-starter.png)

The first command checks what you carried forward and should report **53 passed**. The second fails 1 test, `test_password_reset_workflow_uses_policy_and_retries_idempotently`, with `No module named 'copilot.tools'`. A failing starter is expected: these tests define what you build in Step 4.

## Step 4: Write the code

Open `sessions/17-agents-versus-workflows/starter/src/copilot/` and make these changes in order. Rerun the Step 3 test command after each one.

| Order | File | Change |
| --- | --- | --- |
| 1 | `tools/ticketing.py (new)` | Send the validated draft over HTTP with a stable idempotency key. |
| 2 | `tools/password_reset.py (new)` | Build the fixed password-reset intake and route the draft under the documented risk rules. |
| 3 | `api/app.py` | Route authenticated reset requests to the workflow and keep the thread context. |
| 4 | `tools/verify_workflow.py (new)` | Read the ticket back, and test a replay and a temporary service failure using isolated state. |

To compare a file with the reference, run:

**macOS (Terminal)**
```bash
git diff --no-index -- /dev/null sessions/17-agents-versus-workflows/solution/src/copilot/tools/ticketing.py
```

**Windows (PowerShell)**
```powershell
git diff --no-index -- /dev/null sessions/17-agents-versus-workflows/solution/src/copilot/tools/ticketing.py
```

For this walkthrough the reference changes from `solution/` were applied to the starter (a new `tools/` folder, plus 13 lines added and 2 removed in `api/app.py`). They were reverted afterwards, so the starter in the repository is still the version with TODOs.

![Terminal: the starter after adding the tools folder and updating api/app.py](walkthrough/4-code.png)

## Step 5: Run your code and check the result

**macOS (Terminal)**
```bash
python scripts/session.py test 17 --variant starter
python scripts/session.py run 17 --variant starter
python -m copilot workflow-verify
ruff check . && ruff format --check .
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 17 --variant starter
& $py scripts/session.py run 17 --variant starter
& $py -m copilot workflow-verify
& $py -m ruff check .; if ($?) { & $py -m ruff format --check . }
```

![Terminal: 54 tests pass and both runs match](walkthrough/5-after.png)

Your starter now reports **54 passed**. Its run shows the same deliberate 503 warning and writes a report identical to the reference, apart from its own ticket and request IDs. `ruff` reports **All checks passed!** To meet the runbook's check, note the ticket ID before and after the replay: both should name the same ticket.

## Finish the session

1. **Deliberate failure exercise:** The verifier runs a separate copy of the ticketing service that answers `503` to ticket requests. Check that the workflow reports the outage and leaves the ticket count unchanged. Then clear the fault and retry in the same thread: the first successful write creates exactly one ticket. Record what failed and what you changed in [evidence.md](evidence.md).
2. **Evidence to record:** Read the ticket back through the ticketing API, record its request ID, and check that actions not in the policy are refused before anything is written. Record the values you observed, not target values.
3. **Commit** only this session's changes and evidence. Never commit `.env`, runtime databases or tokens.

### Checklist

- [ ] Step 1: the finished example runs and its tests pass
- [ ] Step 3: the starter fails only on this session's new tests
- [ ] Step 5: the starter passes, its run matches the reference, and `ruff` passes
- [ ] The deliberate failure exercise and `evidence.md` are complete
