# Session 11 walkthrough: Retrieval and metadata filtering

Screenshots show macOS; on Windows, run the PowerShell version of each command. The output is the same.

You make retrieval respect who is asking and what they use. Each document's OS, region, audience and policy status decide whether it can be a candidate at all, before any ranking happens. Superseded policy versions and IT-only runbooks never reach an employee.

**Before you start:** do [Session 00](../00-software-installation/RUNBOOK-MACOS.md) once. In a terminal at the repository root, run `source .venv/bin/activate`. Every command below runs from the repository root.

**How to read this page:** each step gives the commands to type, a screenshot of what came back and the result to check. The screenshots are rendered from the real terminal output of a run on macOS with Python 3.12 on 13 December 2026. Long output is trimmed to its last lines and marked `…`. No paid model provider is called in this session.

Steps 1–5 follow this session's [RUNBOOK.md](RUNBOOK.md). [STEPS_TO_FOLLOW.md](STEPS_TO_FOLLOW.md) has the full checklist and exit criteria.

## Step 0: Prepare this session's dependencies

**macOS (Terminal)**
```bash
python -m pip install -e ".[rag-local]"
python -m copilot rag-model-prepare
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py -m pip install -e ".[rag-local]"
& $py -m copilot rag-model-prepare
```

![Terminal: Encoder already prepared](walkthrough/0-prepare.png)

The encoder from session 08 is already cached, so this finishes at once.

## Step 1: Run the finished example

**macOS (Terminal)**
```bash
python scripts/session.py run 11
python scripts/session.py test 11
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py run 11
& $py scripts/session.py test 11
```

![Terminal: Finished example: scope verification and 48 tests](walkthrough/1-finished.png)

The run reports `mode: metadata-visibility-verification`. The test command reports **48 passed**.

## Step 2: Inspect the output

**macOS (Terminal)**
```bash
head -4 data/policies/register.csv
python -m json.tool reports/cohort/session-11/solution/rag-metadata-verify.json
```

**Windows (PowerShell)**
```powershell
Get-Content data/policies/register.csv -TotalCount 4
Get-Content reports/cohort/session-11/solution/rag-metadata-verify.json -Raw | ConvertFrom-Json | ConvertTo-Json -Depth 6
```

![Terminal: Policy register and visible documents per scope](walkthrough/2-inspect.png)

The policy register lists each policy's version, effective date and status; it decides which version is current. The screenshot summarizes the four scopes with `python -c`:

| Scope | Visible documents | KB-1017 (Mac VPN) | Runbooks |
| --- | --- | --- | --- |
| employee-macos | 77 | yes | 0 |
| employee-windows | 81 | no | 0 |
| analyst-macos | 112 | yes | 15 |
| analyst-windows | 116 | no | 15 |

The Mac VPN article only appears for Mac users, and the 15 IT runbooks only appear for analysts. Documents such as KB-1101 onwards are visible to analysts but hidden from employees.

## Step 3: Run the tests on the untouched starter

**macOS (Terminal)**
```bash
python scripts/session.py test 11 --variant starter --previous-only
python scripts/session.py test 11 --variant starter
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 11 --variant starter --previous-only
& $py scripts/session.py test 11 --variant starter
```

![Terminal: Inherited tests pass; 1 new test fails](walkthrough/3-starter.png)

The first command checks what you carried forward and should report **47 passed**. **1 failed, 47 passed.** The new test checks that aliases such as `Mac OS` and `Asia-Pacific` are normalized and that the policy register is enforced. On the starter, `is_allowed` returns `False` for an analyst who should see the document. A failing starter is expected: these tests define what you build in Step 4.

## Step 4: Write the code

Open `sessions/11-retrieval-and-metadata-filtering/starter/src/copilot/` and make these changes in order. Rerun the Step 3 test command after each one.

| Order | File | Change |
| --- | --- | --- |
| 1 | `rag/loaders.py` | Normalize OS and region, parse the audience and check policy status and effective dates. |
| 2 | `rag/metadata_report.py (new)` | Run scoped queries for an employee and an analyst and record included and excluded documents. |
| 3 | `rag/cli.py` | Expose the verifier and output the scope details for review. |

To compare a file with the reference, run:

**macOS (Terminal)**
```bash
git diff --no-index -- sessions/11-retrieval-and-metadata-filtering/starter/src/copilot/rag/loaders.py sessions/11-retrieval-and-metadata-filtering/solution/src/copilot/rag/loaders.py
```

**Windows (PowerShell)**
```powershell
git diff --no-index -- sessions/11-retrieval-and-metadata-filtering/starter/src/copilot/rag/loaders.py sessions/11-retrieval-and-metadata-filtering/solution/src/copilot/rag/loaders.py
```

For this walkthrough the reference changes from `solution/` were applied to the starter (3 files changed, 22 insertions, 6 deletions, plus the new rag/metadata_report.py). They were reverted afterwards, so the starter in the repository is still the version with TODOs.

![Terminal: Files changed in the starter](walkthrough/4-code.png)

## Step 5: Run your code and check the result

**macOS (Terminal)**
```bash
python scripts/session.py test 11 --variant starter
python scripts/session.py run 11 --variant starter
python -m copilot rag-metadata-verify
ruff check . && ruff format --check .
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 11 --variant starter
& $py scripts/session.py run 11 --variant starter
& $py -m copilot rag-metadata-verify
& $py -m ruff check .; if ($?) { & $py -m ruff format --check . }
```

![Terminal: Starter passes; integrated verify and lint](walkthrough/5-after.png)

The starter reports **48 passed** and writes the same scope report. The integrated app's `rag-metadata-verify` does too.

## Finish the session

1. **Deliberate failure exercise:** Put the best keyword match for a question in an IT-only runbook and verify it never becomes an employee candidate. Also show one correct platform-specific hit and one staff-only or superseded source that was excluded. Record what failed and what you changed in [evidence.md](evidence.md).
2. **Evidence to record:** Tests for macOS versus Windows, current versus superseded policy, and employee versus IT audience. Record the values you observed, not target values.
3. **Commit** only this session's changes and evidence. Never commit `.env`, runtime databases or tokens.

### Checklist

- [ ] Step 1: the finished example runs and its tests pass
- [ ] Step 3: the starter fails only on this session's new tests
- [ ] Step 5: the starter passes, its run matches the reference, and `ruff` passes
- [ ] The deliberate failure exercise and `evidence.md` are complete
