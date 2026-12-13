# Session 01 walkthrough: Kickoff and project setup

Screenshots show macOS; on Windows, run the PowerShell version of each command. The output is the same.

You load the 5,000-ticket JSONL export, count it by category and priority, and set up structured logging that keeps request IDs.

**Before you start:** do [Session 00](../00-software-installation/RUNBOOK-MACOS.md) once. In a terminal at the repository root, run `source .venv/bin/activate`. Every command below runs from the repository root.

**How to read this page:** each step gives the commands to type, a screenshot of what came back and the result to check. The screenshots are rendered from the real terminal output of a run on macOS with Python 3.12 on 13 December 2026. Long output is trimmed to its last lines and marked `…`. No paid model provider is called in this session.

Steps 1–5 follow this session's [RUNBOOK.md](RUNBOOK.md). [STEPS_TO_FOLLOW.md](STEPS_TO_FOLLOW.md) has the full checklist and exit criteria.

## Step 1: Run the finished example

**macOS (Terminal)**
```bash
python scripts/session.py run 1
python scripts/session.py test 1
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py run 1
& $py scripts/session.py test 1
```

![Terminal: Finished example: run and test session 1](walkthrough/1-finished.png)

The run prints `5000 tickets by category`, with `Network & VPN: 850`. The test command reports **17 passed**.

## Step 2: Inspect the output

**macOS (Terminal)**
```bash
head -1 data/tickets/historical_tickets.jsonl
python scripts/session.py run 1 -- tickets-stats --by priority
```

**Windows (PowerShell)**
```powershell
Get-Content data/tickets/historical_tickets.jsonl -TotalCount 1
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py run 1 -- tickets-stats --by priority
```

![Terminal: Ticket record and the priority breakdown](walkthrough/2-inspect.png)

Each line of the export is one ticket as a JSON object. The priority view groups the same 5,000 records differently: P3 2,808, P4 1,629, P2 543 and P1 20.

## Step 3: Run the tests on the untouched starter

**macOS (Terminal)**
```bash
python scripts/session.py test 1 --variant starter
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 1 --variant starter
```

![Terminal: Untouched starter: 10 failing tests](walkthrough/3-starter.png)

**10 failed, 7 passed.** Every failure is a `NotImplementedError` naming the function to write: `configure_logging`, `iter_tickets` or `count_by`. A failing starter is expected: these tests define what you build in Step 4.

## Step 4: Write the code

Open `sessions/01-kickoff-and-project-setup/starter/src/copilot/` and make these changes in order. Rerun the Step 3 test command after each one.

| Order | File | Change |
| --- | --- | --- |
| 1 | `tickets.py` | `iter_tickets`: open the file as UTF-8, skip blank lines, validate each record and put the filename and line number in malformed-record errors. |
| 2 | `tickets.py` | `count_by`: check the field against `COUNTABLE_FIELDS`, then count each value. |
| 3 | `logging_setup.py` | `configure_logging`: apply the format and level, keep request IDs and avoid duplicate handlers. |

To compare a file with the reference, run:

**macOS (Terminal)**
```bash
git diff --no-index -- sessions/01-kickoff-and-project-setup/starter/src/copilot/tickets.py sessions/01-kickoff-and-project-setup/solution/src/copilot/tickets.py
```

**Windows (PowerShell)**
```powershell
git diff --no-index -- sessions/01-kickoff-and-project-setup/starter/src/copilot/tickets.py sessions/01-kickoff-and-project-setup/solution/src/copilot/tickets.py
```

For this walkthrough the reference changes from `solution/` were applied to the starter (2 files changed, 31 insertions, 11 deletions). They were reverted afterwards, so the starter in the repository is still the version with TODOs.

![Terminal: Files changed in the starter](walkthrough/4-code.png)

## Step 5: Run your code and check the result

**macOS (Terminal)**
```bash
python scripts/session.py test 1 --variant starter
python scripts/session.py run 1 --variant starter
python -m copilot tickets-stats
ruff check . && ruff format --check .
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 1 --variant starter
& $py scripts/session.py run 1 --variant starter
& $py -m copilot tickets-stats
& $py -m ruff check .; if ($?) { & $py -m ruff format --check . }
```

![Terminal: Starter passes; integrated app and lint](walkthrough/5-after.png)

The starter now reports **17 passed** and prints the same `5000 tickets` totals as the reference. The integrated app shows the same counts with percentages. `ruff` passes.

## Finish the session

1. **Deliberate failure exercise:** Set an invalid timeout and confirm startup fails. Then put a fake secret in an untracked scratch file and explain how the commit hook would catch it. Record what failed and what you changed in [evidence.md](evidence.md).
2. **Evidence to record:** A clean-install transcript, the ticket counts and a decision record naming the three enterprise boundaries. Record the values you observed, not target values.
3. **Commit** only this session's changes and evidence. Never commit `.env`, runtime databases or tokens.

### Checklist

- [ ] Step 1: the finished example runs and its tests pass
- [ ] Step 3: the starter fails only on this session's new tests
- [ ] Step 5: the starter passes, its run matches the reference, and `ruff` passes
- [ ] The deliberate failure exercise and `evidence.md` are complete
