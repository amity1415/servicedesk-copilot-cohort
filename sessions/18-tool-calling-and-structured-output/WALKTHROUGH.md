# Session 18 walkthrough: Tool calling and structured output

Screenshots show macOS; on Windows, run the PowerShell version of each command. The output is the same.

This session gives the service desk typed tools: KB search, employee and asset lookup, service status, and ticket create and update. Every tool checks who is calling and which assets they own before it returns a record or writes anything. A model's proposed ticket draft is validated against a schema, with one repair attempt allowed.

**Before you start:** do [Session 00](../00-software-installation/RUNBOOK-MACOS.md) once. In a terminal at the repository root, run `source .venv/bin/activate`. Every command below runs from the repository root.

**How to read this page:** each step gives the commands to type, a screenshot of what came back and the result to check. The screenshots are rendered from the real terminal output of a run on macOS with Python 3.12 on 13 December 2026. Long output is trimmed to its last lines and marked `…`. No paid model provider is called in this session.

Steps 1–5 follow this session's [RUNBOOK.md](RUNBOOK.md). [STEPS_TO_FOLLOW.md](STEPS_TO_FOLLOW.md) has the full checklist and exit criteria.

## Step 1: Run the finished example

**macOS (Terminal)**
```bash
python scripts/session.py run 18
python scripts/session.py test 18
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py run 18
& $py scripts/session.py test 18
```

![Terminal: the tool run and 56 passing tests](walkthrough/1-finished.png)

The run calls the tools through a local HTTP service, and no paid model is called. The tests report **56 passed**.

## Step 2: Inspect the output

**macOS (Terminal)**
```bash
python -c "import json; r=json.load(open('reports/cohort/session-18/solution/tools-verify.json')); print(json.dumps({k: r[k] for k in ('search_documents','incident_ids','paid_calls','rejected_calls','ticket')}, indent=2))"
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py -c "import json; r=json.load(open('reports/cohort/session-18/solution/tools-verify.json')); print(json.dumps({k: r[k] for k in ('search_documents','incident_ids','paid_calls','rejected_calls','ticket')}, indent=2))"
```

![Terminal: allowed and refused tool calls from the report](walkthrough/2-inspect.png)

Check these results:

- **Allowed calls:** KB search returns `KB-1017`, and the status check finds incident `2`.
- **Refused calls:** an invalid draft gets **422**; a draft naming another employee's device **403**; a write without an idempotency key **400**; an employee trying to update a ticket **403**.
- **Ticket:** `INC0020061` was created with status **Awaiting User**, and `idempotent_replay` is **true**, so repeating the request did not create a duplicate.
- `paid_calls` is **0**.

The full report also shows the tool lists: employees get five tools, and analysts get those plus `update_ticket`.

## Step 3: Run the tests on the untouched starter

**macOS (Terminal)**
```bash
python scripts/session.py test 18 --variant starter --previous-only
python scripts/session.py test 18 --variant starter
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 18 --variant starter --previous-only
& $py scripts/session.py test 18 --variant starter
```

![Terminal: 54 inherited tests pass; 2 new tool tests fail on the untouched starter](walkthrough/3-starter.png)

The first command checks what you carried forward and should report **54 passed**. The second fails 2 tests, `test_typed_service_desk_tools_authorize_before_writing` and `test_model_tool_choice_and_single_draft_repair`, because `copilot.tools.verify_tools` and `copilot.llm.service_desk` don't exist yet. A failing starter is expected: these tests define what you build in Step 4.

## Step 4: Write the code

Open `sessions/18-tool-calling-and-structured-output/starter/src/copilot/` and make these changes in order. Rerun the Step 3 test command after each one.

| Order | File | Change |
| --- | --- | --- |
| 1 | `tools/ticketing.py` | Define `TicketDraft` with its required fields and allowed values. |
| 2 | `tools/service_desk.py (new)` | Check the caller and asset scope before returning records or writing a ticket. |
| 3 | `api/tools.py (new)` | Expose the tool endpoints with typed request and response structures. |
| 4 | `llm/service_desk.py (new)` | Validate the proposed structured result and allow only the lesson's single repair attempt. |

To compare a file with the reference, run:

**macOS (Terminal)**
```bash
git diff --no-index -- sessions/18-tool-calling-and-structured-output/starter/src/copilot/tools/ticketing.py sessions/18-tool-calling-and-structured-output/solution/src/copilot/tools/ticketing.py
```

**Windows (PowerShell)**
```powershell
git diff --no-index -- sessions/18-tool-calling-and-structured-output/starter/src/copilot/tools/ticketing.py sessions/18-tool-calling-and-structured-output/solution/src/copilot/tools/ticketing.py
```

For this walkthrough the reference changes from `solution/` were applied to the starter (5 new files including `tools/directory.py` and `tools/verify_tools.py`, plus 116 lines added and 22 removed in `tools/ticketing.py`, `api/app.py`, `llm/client.py`, `tools/password_reset.py` and `tools/verify_workflow.py`). They were reverted afterwards, so the starter in the repository is still the version with TODOs.

![Terminal: the starter after the tool and schema changes](walkthrough/4-code.png)

## Step 5: Run your code and check the result

**macOS (Terminal)**
```bash
python scripts/session.py test 18 --variant starter
python scripts/session.py run 18 --variant starter
python -m copilot tools-verify
ruff check . && ruff format --check .
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 18 --variant starter
& $py scripts/session.py run 18 --variant starter
& $py -m copilot tools-verify
& $py -m ruff check .; if ($?) { & $py -m ruff format --check . }
```

![Terminal: 56 tests pass and both runs match](walkthrough/5-after.png)

Your starter now reports **56 passed**, and its run writes a report identical to the reference: the same refusals, the same ticket and the same replay result. `ruff` reports **All checks passed!**

The runbook also has a live exercise against a real model provider (`scripts/verify_tools_live.py` with an instructor-approved spending limit). It costs money, so it was not run here.

## Finish the session

1. **Deliberate failure exercise:** Send an otherwise valid draft that names another employee's device. Check that the request returns `403` and the ticket count doesn't change. Use the local fixture to try both a successful repair and an escalation to an analyst. Record what failed and what you changed in [evidence.md](evidence.md).
2. **Evidence to record:** A tool-choice sample, 20 validated drafts and the invalid-output escalation test. Record the values you observed, not target values.
3. **Commit** only this session's changes and evidence. Never commit `.env`, runtime databases or tokens.

### Checklist

- [ ] Step 1: the finished example runs and its tests pass
- [ ] Step 3: the starter fails only on this session's new tests
- [ ] Step 5: the starter passes, its run matches the reference, and `ruff` passes
- [ ] The deliberate failure exercise and `evidence.md` are complete
