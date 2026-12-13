# Session 14 walkthrough: Grounded prompting with citations

Screenshots show macOS; on Windows, run the PowerShell version of each command. The output is the same.

You add a versioned prompt that wraps retrieved sources in delimiters and asks for a structured answer with evidence. Then you validate what comes back: right shape, citations from the retrieved set, and quoted text that really appears in the source. If any check fails or the evidence is thin, the copilot abstains.

**Before you start:** do [Session 00](../00-software-installation/RUNBOOK-MACOS.md) once. In a terminal at the repository root, run `source .venv/bin/activate`. Every command below runs from the repository root.

**How to read this page:** each step gives the commands to type, a screenshot of what came back and the result to check. The screenshots are rendered from the real terminal output of a run on macOS with Python 3.12 on 13 December 2026. Long output is trimmed to its last lines and marked `…`. No paid model provider is called in this session.

Steps 1–5 follow this session's [RUNBOOK.md](RUNBOOK.md). [STEPS_TO_FOLLOW.md](STEPS_TO_FOLLOW.md) has the full checklist and exit criteria.

## Step 1: Run the finished example

**macOS (Terminal)**
```bash
python scripts/session.py run 14
python scripts/session.py test 14
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py run 14
& $py scripts/session.py test 14
```

![Terminal: Finished example: citation fixture and 51 tests](walkthrough/1-finished.png)

The run reports `mode: offline-citation-contract-fixture`. The test command reports **51 passed**.

The log lines show requests to `https://fixture.invalid`. That address cannot exist on the internet: a built-in fixture answers it, so nothing leaves the machine and nothing is paid for.

## Step 2: Inspect the output

**macOS (Terminal)**
```bash
python -m json.tool reports/cohort/session-14/solution/rag-grounded-verify.json
```

**Windows (PowerShell)**
```powershell
Get-Content reports/cohort/session-14/solution/rag-grounded-verify.json -Raw | ConvertFrom-Json | ConvertTo-Json -Depth 6
```

![Terminal: Two cited answers and one abstention](walkthrough/2-inspect.png)

The screenshot pulls each case out with `python -c`.

| Question | Cited | Abstained |
| --- | --- | --- |
| How do I set up VPN on my Mac? | KB-1017 | no |
| How do I fix Windows VPN error 809? | KB-1018 | no |
| What does policy POL-999999999 require? | none | yes (`no_supporting_source`) |

The report says `live_generation_verified: false` and `human_review_completed: false`, which is honest: a fixture proves the contract, not live model quality. A valid citation ID also doesn't prove the passage supports the answer. You still have to read it.

## Step 3: Run the tests on the untouched starter

**macOS (Terminal)**
```bash
python scripts/session.py test 14 --variant starter --previous-only
python scripts/session.py test 14 --variant starter
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 14 --variant starter --previous-only
& $py scripts/session.py test 14 --variant starter
```

![Terminal: Inherited tests pass; 1 new test fails](walkthrough/3-starter.png)

The first command checks what you carried forward and should report **50 passed**. **1 failed, 50 passed.** The new test checks that the grounded contract rejects made-up and irrelevant citations. It fails because `copilot.rag.grounded` does not exist yet. A failing starter is expected: these tests define what you build in Step 4.

## Step 4: Write the code

Open `sessions/14-grounded-prompting-with-citations/starter/src/copilot/` and make these changes in order. Rerun the Step 3 test command after each one.

| Order | File | Change |
| --- | --- | --- |
| 1 | `rag/prompts/grounded-v3.md (new)` | Version the prompt, delimit retrieved content and ask for a structured evidence response. |
| 2 | `rag/grounded.py (new)` | Validate the output shape, retrieved IDs and supported excerpts; abstain when validation fails or evidence is thin. |
| 3 | `rag/grounded_fixture.py (new)` | Cover Mac VPN, Windows error 809 and an unknown policy with controlled responses. |
| 4 | `llm/client.py` | Apply the approved request settings and bounded model behaviour. |

To compare a file with the reference, run:

**macOS (Terminal)**
```bash
git diff --no-index -- /dev/null sessions/14-grounded-prompting-with-citations/solution/src/copilot/rag/grounded.py
```

**Windows (PowerShell)**
```powershell
git diff --no-index -- /dev/null sessions/14-grounded-prompting-with-citations/solution/src/copilot/rag/grounded.py
```

For this walkthrough the reference changes from `solution/` were applied to the starter (5 files changed, 29 insertions, 2 deletions, plus the new rag/grounded.py, rag/grounded_fixture.py and rag/prompts/). They were reverted afterwards, so the starter in the repository is still the version with TODOs.

![Terminal: Files changed in the starter](walkthrough/4-code.png)

## Step 5: Run your code and check the result

**macOS (Terminal)**
```bash
python scripts/session.py test 14 --variant starter
python scripts/session.py run 14 --variant starter
python -m copilot rag-grounded-verify
ruff check . && ruff format --check .
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 14 --variant starter
& $py scripts/session.py run 14 --variant starter
& $py -m copilot rag-grounded-verify
& $py -m ruff check .; if ($?) { & $py -m ruff format --check . }
```

![Terminal: Starter passes; integrated verify and lint](walkthrough/5-after.png)

The starter reports **51 passed** and gives the same three outcomes. The integrated app's `rag-grounded-verify` does too.

## Finish the session

1. **Deliberate failure exercise:** Make the model cite a chunk that exists but is irrelevant, and explain why checking that the ID is in the retrieved set doesn't catch it. Also open each cited passage and check that it supports the answer. Record what failed and what you changed in [evidence.md](evidence.md).
2. **Evidence to record:** Transcripts for requests 1 and 2, the citation-membership tests and a human check that each cited passage supports its answer. Record the values you observed, not target values.
3. **Commit** only this session's changes and evidence. Never commit `.env`, runtime databases or tokens.

### Checklist

- [ ] Step 1: the finished example runs and its tests pass
- [ ] Step 3: the starter fails only on this session's new tests
- [ ] Step 5: the starter passes, its run matches the reference, and `ruff` passes
- [ ] The deliberate failure exercise and `evidence.md` are complete
