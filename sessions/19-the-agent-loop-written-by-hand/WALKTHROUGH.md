# Session 19 walkthrough: The agent loop written by hand

Screenshots show macOS; on Windows, run the PowerShell version of each command. The output is the same.

This session writes an agent loop (ReAct: decide, call a tool, observe, repeat) by hand, without a framework. It has an allow-list of tools, argument validation and a step limit. The slow-laptop question becomes a bounded diagnosis that suggests fixes from the knowledge base and writes no ticket.

**Before you start:** do [Session 00](../00-software-installation/RUNBOOK-MACOS.md) once. In a terminal at the repository root, run `source .venv/bin/activate`. Every command below runs from the repository root.

**How to read this page:** each step gives the commands to type, a screenshot of what came back and the result to check. The screenshots are rendered from the real terminal output of a run on macOS with Python 3.12 on 13 December 2026. Long output is trimmed to its last lines and marked `…`. No paid model provider is called in this session.

Steps 1–5 follow this session's [RUNBOOK.md](RUNBOOK.md). [STEPS_TO_FOLLOW.md](STEPS_TO_FOLLOW.md) has the full checklist and exit criteria.

## Step 1: Run the finished example

**macOS (Terminal)**
```bash
python scripts/session.py run 19
python scripts/session.py test 19
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py run 19
& $py scripts/session.py test 19
```

![Terminal: the agent loop run and 58 passing tests](walkthrough/1-finished.png)

The run uses the local decision fixture, so no paid model is used. The tests report **58 passed**.

## Step 2: Inspect the output

**macOS (Terminal)**
```bash
python -c "import json; r=json.load(open('reports/cohort/session-19/solution/react-verify.json')); t=r['trajectory']; print('status:', t['status'], ' documents:', t['documents']); [print('  step', e['step'], e['tool'], e['arguments'], '->', e['outcome']) for e in t['events']]; print('runaway:', r['runaway']); print('tickets_written:', r['tickets_written'], ' paid_calls:', r['paid_calls'])"
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py -c "import json; r=json.load(open('reports/cohort/session-19/solution/react-verify.json')); t=r['trajectory']; print('status:', t['status'], ' documents:', t['documents']); [print('  step', e['step'], e['tool'], e['arguments'], '->', e['outcome']) for e in t['events']]; print('runaway:', r['runaway']); print('tickets_written:', r['tickets_written'], ' paid_calls:', r['paid_calls'])"
```

![Terminal: the three-step trace, the KB-1054 result and the stopped runaway case](walkthrough/2-inspect.png)

Read the trace in order:

1. `get_assets` finds the employee's Windows laptop `LH-L-00166`, with 9 pending updates.
2. `check_service_status` finds one active incident (SecureTunnel VPN degraded in APAC).
3. `search_kb` with `laptop slow performance` on Windows returns **KB-1054**, *Speed up a slow laptop on Windows*.

The result is `suggested_fixes`, citing `KB-1054`. The **runaway** case repeats `get_assets` and is stopped at the step limit (`escalated`, reason `step_limit`). `tickets_written` and `paid_calls` are both **0**.

## Step 3: Run the tests on the untouched starter

**macOS (Terminal)**
```bash
python scripts/session.py test 19 --variant starter --previous-only
python scripts/session.py test 19 --variant starter
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 19 --variant starter --previous-only
& $py scripts/session.py test 19 --variant starter
```

![Terminal: 56 inherited tests pass; 2 new agent tests fail on the untouched starter](walkthrough/3-starter.png)

The first command checks what you carried forward and should report **56 passed**. The second fails 2 tests, `test_react_budget_and_allowed_actions` and `test_slow_laptop_uses_typed_tools_and_keeps_the_thread_scoped`, with `No module named 'copilot.agents'`. A failing starter is expected: these tests define what you build in Step 4.

## Step 4: Write the code

Open `sessions/19-the-agent-loop-written-by-hand/starter/src/copilot/` and make these changes in order. Rerun the Step 3 test command after each one.

| Order | File | Change |
| --- | --- | --- |
| 1 | `agents/react.py (new)` | Write the loop, the tool allow-list, argument validation and the step limit. |
| 2 | `agents/diagnostics.py (new)` | Wire the asset, incident and KB lookups, and keep the observations in the result. |
| 3 | `api/app.py` | Run the diagnostic loop from the authenticated slow-laptop route. |
| 4 | `agents/verify_react.py (new)` | Check the expected trace and the escalation when the same decision repeats. |

To compare a file with the reference, run:

**macOS (Terminal)**
```bash
git diff --no-index -- /dev/null sessions/19-the-agent-loop-written-by-hand/solution/src/copilot/agents/react.py
```

**Windows (PowerShell)**
```powershell
git diff --no-index -- /dev/null sessions/19-the-agent-loop-written-by-hand/solution/src/copilot/agents/react.py
```

For this walkthrough the reference changes from `solution/` were applied to the starter (a new `agents/` folder, plus 16 lines added and 1 removed in `api/app.py`). They were reverted afterwards, so the starter in the repository is still the version with TODOs.

![Terminal: the starter after adding the agents folder](walkthrough/4-code.png)

## Step 5: Run your code and check the result

**macOS (Terminal)**
```bash
python scripts/session.py test 19 --variant starter
python scripts/session.py run 19 --variant starter
python -m copilot react-verify
ruff check . && ruff format --check .
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 19 --variant starter
& $py scripts/session.py run 19 --variant starter
& $py -m copilot react-verify
& $py -m ruff check .; if ($?) { & $py -m ruff format --check . }
```

![Terminal: 58 tests pass and both runs match](walkthrough/5-after.png)

Your starter now reports **58 passed**, and its run writes a report identical to the reference: the same three-step trace, `KB-1054`, and the runaway case stopped with zero tickets written. `ruff` reports **All checks passed!**

The runbook also has a live exercise (`scripts/verify_react_live.py` with an instructor-approved spending limit). It costs money, so it was not run here.

## Finish the session

1. **Deliberate failure exercise:** Make the decision step return the same tool request every time. Check that the run escalates at the configured limit and that the ticket count stays at its seeded value. Record what failed and what you changed in [evidence.md](evidence.md).
2. **Evidence to record:** The bounded slow-laptop trace and a runaway-loop regression test. Record the values you observed, not target values.
3. **Commit** only this session's changes and evidence. Never commit `.env`, runtime databases or tokens.

### Checklist

- [ ] Step 1: the finished example runs and its tests pass
- [ ] Step 3: the starter fails only on this session's new tests
- [ ] Step 5: the starter passes, its run matches the reference, and `ruff` passes
- [ ] The deliberate failure exercise and `evidence.md` are complete
