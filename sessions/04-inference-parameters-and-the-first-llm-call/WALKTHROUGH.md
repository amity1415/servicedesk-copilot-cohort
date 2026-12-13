# Session 04 walkthrough: Inference parameters and the first LLM call

Screenshots show macOS; on Windows, run the PowerShell version of each command. The output is the same.

You build a bounded model client (timeout, limited retries, usage and latency logging) and validate its reply against a typed classification schema. Everything runs against an offline HTTP fixture, so no key is needed and nothing is paid for.

**Before you start:** do [Session 00](../00-software-installation/RUNBOOK-MACOS.md) once. In a terminal at the repository root, run `source .venv/bin/activate`. Every command below runs from the repository root.

**How to read this page:** each step gives the commands to type, a screenshot of what came back and the result to check. The screenshots are rendered from the real terminal output of a run on macOS with Python 3.12 on 13 December 2026. Long output is trimmed to its last lines and marked `…`. No paid model provider is called in this session.

Steps 1–5 follow this session's [RUNBOOK.md](RUNBOOK.md). [STEPS_TO_FOLLOW.md](STEPS_TO_FOLLOW.md) has the full checklist and exit criteria.

## Step 1: Run the finished example

**macOS (Terminal)**
```bash
python scripts/session.py run 4
python scripts/session.py test 4
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py run 4
& $py scripts/session.py test 4
```

![Terminal: Finished example: offline fixture and 28 tests](walkthrough/1-finished.png)

The run returns `mode: offline_schema_fixture`, `paid_calls: 0` and a **P3 Hardware & Devices** classification. The test command reports **28 passed**.

The log line shows a `POST` to `api.openai.com` with `200 OK`. That request never leaves the machine: the fixture's mock transport answers it, which is why the model is `fixture` and latency is 0.000 s.

## Step 2: Inspect the output

**macOS (Terminal)**
```bash
python -m json.tool reports/cohort/session-04/solution/llm-smoke.json
```

**Windows (PowerShell)**
```powershell
Get-Content reports/cohort/session-04/solution/llm-smoke.json -Raw | ConvertFrom-Json | ConvertTo-Json -Depth 6
```

![Terminal: The smoke report](walkthrough/2-inspect.png)

`accuracy` and `cost` are `null`, and `live_comparison` says it is not measured. The course records unmeasured values as unknown instead of guessing.

## Step 3: Run the tests on the untouched starter

**macOS (Terminal)**
```bash
python scripts/session.py test 4 --variant starter --previous-only
python scripts/session.py test 4 --variant starter
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 4 --variant starter --previous-only
& $py scripts/session.py test 4 --variant starter
```

![Terminal: Inherited tests pass; 4 new tests fail](walkthrough/3-starter.png)

The first command checks what you carried forward and should report **24 passed**. **4 failed, 24 passed.** The new tests in `test_inference.py` cover output repair, stopping after one repair, no retry on a 401 and bounded retries on transient errors. A failing starter is expected: these tests define what you build in Step 4.

## Step 4: Write the code

Open `sessions/04-inference-parameters-and-the-first-llm-call/starter/src/copilot/` and make these changes in order. Rerun the Step 3 test command after each one.

| Order | File | Change |
| --- | --- | --- |
| 1 | `llm/client.py` | Read endpoint and model from settings. Set a timeout, retry transient errors within a limit and record usage and elapsed time. |
| 2 | `llm/classify.py` | Validate the result; allow at most one repair attempt on a schema failure. |
| 3 | `cli.py` | Connect the smoke command to the offline response fixture. |

To compare a file with the reference, run:

**macOS (Terminal)**
```bash
git diff --no-index -- sessions/04-inference-parameters-and-the-first-llm-call/starter/src/copilot/llm/client.py sessions/04-inference-parameters-and-the-first-llm-call/solution/src/copilot/llm/client.py
```

**Windows (PowerShell)**
```powershell
git diff --no-index -- sessions/04-inference-parameters-and-the-first-llm-call/starter/src/copilot/llm/client.py sessions/04-inference-parameters-and-the-first-llm-call/solution/src/copilot/llm/client.py
```

For this walkthrough the reference changes from `solution/` were applied to the starter (4 files changed, 122 insertions, 11 deletions). They were reverted afterwards, so the starter in the repository is still the version with TODOs.

![Terminal: Files changed in the starter](walkthrough/4-code.png)

## Step 5: Run your code and check the result

**macOS (Terminal)**
```bash
python scripts/session.py test 4 --variant starter
python scripts/session.py run 4 --variant starter
python -m copilot llm-smoke
ruff check . && ruff format --check .
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 4 --variant starter
& $py scripts/session.py run 4 --variant starter
& $py -m copilot llm-smoke
& $py -m ruff check .; if ($?) { & $py -m ruff format --check . }
```

![Terminal: Starter passes; integrated llm-smoke and lint](walkthrough/5-after.png)

The starter reports **28 passed** and returns the same classification. The integrated app's `llm-smoke` uses `http://fixture.local` and also makes zero paid calls.

## Finish the session

1. **Deliberate failure exercise:** Return a permanent 401 and prove only one request is made. Compare output schemas instead of eyeballing prose. Record what failed and what you changed in [evidence.md](evidence.md).
2. **Evidence to record:** An ADR with accuracy, measured latency, token usage and actual pricing. The live result stays unmeasured until the instructor approves a provider. The live exercise is separate and was not run here. Record the values you observed, not target values.
3. **Commit** only this session's changes and evidence. Never commit `.env`, runtime databases or tokens.

### Checklist

- [ ] Step 1: the finished example runs and its tests pass
- [ ] Step 3: the starter fails only on this session's new tests
- [ ] Step 5: the starter passes, its run matches the reference, and `ruff` passes
- [ ] The deliberate failure exercise and `evidence.md` are complete
