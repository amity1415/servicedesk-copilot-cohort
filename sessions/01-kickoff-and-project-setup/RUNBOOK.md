# Session 01 — Kickoff and setup

Read a JSONL export (one JSON object per line), count tickets, and configure structured logging.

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

**For this session.** A Git checkout and the base course Python install. The ticket export is supplied.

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
python scripts/session.py run 1
python scripts/session.py test 1
```

**Windows (PowerShell)**
```powershell
$py = '.\.venv\Scripts\python.exe'
& $py --version
& $py scripts/session.py run 1
& $py scripts/session.py test 1
```

Before editing, run the first command below to see the expected starter
failure for this lesson. After Step 4, rerun it and continue once it passes.

**macOS (Terminal)**
```bash
python scripts/session.py test 1 --variant starter
python scripts/session.py run 1 --variant starter
python -m copilot tickets-stats
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py test 1 --variant starter
& $py scripts/session.py run 1 --variant starter
& $py -m copilot tickets-stats
```

Use Steps 2 and 5 below to identify the output to inspect. The optional
PowerShell inspection commands display selected fields from the same output.

## 2. Run the finished example

The first command runs the completed lesson. The second checks it with
pytest. Wait for the PowerShell prompt before moving to the next command.

**macOS (Terminal)**
```bash
python scripts/session.py run 1
python scripts/session.py test 1
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py run 1
& $py scripts/session.py test 1
```

Inspect the output:

**macOS (Terminal)**
```bash
head -n 2 data/tickets/historical_tickets.jsonl
python scripts/session.py run 1 -- tickets-stats --by priority
```

**Windows (PowerShell)**
```powershell
Get-Content data/tickets/historical_tickets.jsonl -TotalCount 2
& $py scripts/session.py run 1 -- tickets-stats --by priority
```

The completed solution prints 5,000 tickets, including 850 Network & VPN tickets, and passes 17 tests. The priority command groups the same records by a different field.

**Observed example.** The local run printed `5000 tickets by category` and `Network & VPN: 850`.

## 3. Run the learner's tests

**macOS (Terminal)**
```bash
python scripts/session.py test 1 --variant starter
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py test 1 --variant starter
```

The final command checks new learner behavior. A new acceptance check should
fail on the untouched starter. Open the first failing test named by PowerShell
under the starter's `tests` folder and look at its input and expected result.
This session's new test files are [test_config.py](starter/tests/test_config.py), [test_logging_setup.py](starter/tests/test_logging_setup.py), [test_tickets.py](starter/tests/test_tickets.py), [test_source_identity.py](starter/tests/test_source_identity.py).

## 4. Write the code

In the VS Code Explorer, open `sessions/01-kickoff-and-project-setup/starter/src/copilot`.
The paths below are relative to that folder. Create files marked **new** in the
starter tree. Save with **Ctrl+S** after each change and rerun the final command
from Step 3. Use the reference links to compare one function at a time.

| Order | File | Change to make |
| --- | --- | --- |
| 1 | [tickets.py](starter/src/copilot/tickets.py) · [reference](solution/src/copilot/tickets.py) | Implement `iter_tickets`. Open UTF-8, skip blank lines, validate each record, and attach the filename and line number to malformed-record errors. |
| 2 | [tickets.py](starter/src/copilot/tickets.py) · [reference](solution/src/copilot/tickets.py) | Implement `count_by`. Check the field against `COUNTABLE_FIELDS`, then count each value. |
| 3 | [logging_setup.py](starter/src/copilot/logging_setup.py) · [reference](solution/src/copilot/logging_setup.py) | Implement `configure_logging`. Apply the selected format and level, retain request IDs, and avoid duplicate handlers. |

This lesson establishes the baseline for the following sessions.

Follow the changed lines in the first reference file with this command from
the repository root. For the remaining rows, substitute their file paths.
Use `/dev/null` for a new file with no starter copy. Git exits with code 1
when it finds differences.

```text
git diff --no-index -- "sessions/01-kickoff-and-project-setup/starter/src/copilot/tickets.py" "sessions/01-kickoff-and-project-setup/solution/src/copilot/tickets.py"
```

The [runnable reference script](reference.py) also accompanies this lesson.

Follow the [numbered lab instructions](STEPS_TO_FOLLOW.md) for the deliberate
failure exercise and full exit criteria.

## 5. Run your code and check the result

**macOS (Terminal)**
```bash
python scripts/session.py test 1 --variant starter
python scripts/session.py run 1 --variant starter
git status --short
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py test 1 --variant starter
& $py scripts/session.py run 1 --variant starter
git status --short
```

The learner tests and run should both succeed. Confirm your starter prints the same total. Open the malformed-record test and explain the error that it expects. Save the commands and
observed results in [evidence.md](evidence.md).

To compare with the root application, run:

**macOS (Terminal)**
```bash
python -m copilot tickets-stats
```

**Windows (PowerShell)**
```powershell
& $py -m copilot tickets-stats
```

The `--variant starter` command above runs your learner code. This comparison
runs the integrated application from the repository root.
