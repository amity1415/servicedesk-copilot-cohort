# Session 16 walkthrough: RAG as a FastAPI service

Screenshots show macOS; on Windows, run the PowerShell version of each command. The output is the same.

In this session the RAG pipeline becomes an HTTP service. You add typed `/ask` and `/health` routes, bearer-token sign-in, request IDs, an ingestion route only an admin can use, and a Streamlit chat page that keeps its citations.

**Before you start:** do [Session 00](../00-software-installation/RUNBOOK-MACOS.md) once. In a terminal at the repository root, run `source .venv/bin/activate`. Every command below runs from the repository root.

**How to read this page:** each step gives the commands to type, a screenshot of what came back and the result to check. The screenshots are rendered from the real terminal output of a run on macOS with Python 3.12 on 13 December 2026. Long output is trimmed to its last lines and marked `…`. No paid model provider is called in this session.

Steps 1–5 follow this session's [RUNBOOK.md](RUNBOOK.md). [STEPS_TO_FOLLOW.md](STEPS_TO_FOLLOW.md) has the full checklist and exit criteria.

## Step 1: Run the finished example

**macOS (Terminal)**
```bash
python scripts/session.py run 16
python scripts/session.py test 16
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py run 16
& $py scripts/session.py test 16
```

![Terminal: the finished RAG service run and its 53 passing tests](walkthrough/1-finished.png)

The run starts the service on a local port and sends it the verification requests; nothing leaves your machine. The tests report **53 passed**.

## Step 2: Inspect the output

**macOS (Terminal)**
```bash
python -c "import json; r=json.load(open('reports/cohort/session-16/solution/rag-http-verify.json')); print(json.dumps({k: r[k] for k in ('health','requests','ui','paid_calls')}, indent=2))"
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py -c "import json; r=json.load(open('reports/cohort/session-16/solution/rag-http-verify.json')); print(json.dumps({k: r[k] for k in ('health','requests','ui','paid_calls')}, indent=2))"
```

![Terminal: health, refused requests and UI citations from the report](walkthrough/2-inspect.png)

Check these results:

- **Health:** `status: ok`, mode `tfidf-vector-extractive`, **209** chunks.
- **Requests that must fail:** no token gives **401**, an oversized question **422**, another employee's thread **403**, and an employee trying to ingest **403**. An admin ingest loads **150** documents, and the streamed answer cites `KB-1017`. Every response carried a request ID.
- **UI check:** the Mac question cites `KB-1017`; the Windows question and its follow-up both cite `KB-1018`, and the citations survive a Streamlit rerun.
- `paid_calls` is **0**.

## Step 3: Run the tests on the untouched starter

**macOS (Terminal)**
```bash
python scripts/session.py test 16 --variant starter --previous-only
python scripts/session.py test 16 --variant starter
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 16 --variant starter --previous-only
& $py scripts/session.py test 16 --variant starter
```

![Terminal: 52 inherited tests pass; the new API test fails on the untouched starter](walkthrough/3-starter.png)

The first command checks what you carried forward and should report **52 passed**. The second fails 1 test, `test_typed_rag_api_scopes_threads_and_cleans_errors`, with `No module named 'copilot.api'`. A failing starter is expected: these tests define what you build in Step 4.

## Step 4: Write the code

Open `sessions/16-rag-as-a-fastapi-service/starter/src/copilot/` and make these changes in order. Rerun the Step 3 test command after each one.

| Order | File | Change |
| --- | --- | --- |
| 1 | `api/http.py (new)` | Define input and response schemas, enforce bearer identity and capture request IDs. |
| 2 | `api/app.py (new)` | Expose health, ask and restricted ingestion. Apply thread ownership and employee scope. |
| 3 | `ui/rag_chat.py (new)` | Send an authenticated question and keep its citations across Streamlit reruns. |
| 4 | `api/verify.py (new)` | Run the loopback requests and the browser test harness with the seeded personas. |

To compare a file with the reference, run:

**macOS (Terminal)**
```bash
git diff --no-index -- /dev/null sessions/16-rag-as-a-fastapi-service/solution/src/copilot/api/http.py
```

**Windows (PowerShell)**
```powershell
git diff --no-index -- /dev/null sessions/16-rag-as-a-fastapi-service/solution/src/copilot/api/http.py
```

For this walkthrough the reference changes from `solution/` were applied to the starter (new `api/` and `ui/` folders, including the `ui/chat.py` wiring). They were reverted afterwards, so the starter in the repository is still the version with TODOs.

![Terminal: the starter after adding the api and ui folders](walkthrough/4-code.png)

## Step 5: Run your code and check the result

**macOS (Terminal)**
```bash
python scripts/session.py test 16 --variant starter
python scripts/session.py run 16 --variant starter
python -m copilot rag-http-verify
ruff check . && ruff format --check .
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 16 --variant starter
& $py scripts/session.py run 16 --variant starter
& $py -m copilot rag-http-verify
& $py -m ruff check .; if ($?) { & $py -m ruff format --check . }
```

![Terminal: 53 tests pass and both runs match](walkthrough/5-after.png)

Your starter now reports **53 passed**, and its run writes a report identical to the reference: the same status codes and the same citations. The integrated app's `rag-http-verify` agrees, and `ruff` reports **All checks passed!**

## Step 6: Open the learner app in the browser

This step uses two terminals. Stop anything already using ports 8082 and 8501 first. In **Terminal A**, export your completed starter to its own folder, give it its own environment and start its API:

**macOS (Terminal)**
```bash
learner=".work/session-16-$(uuidgen)"
python scripts/session.py export 16 --variant starter --out "$learner"
cd "$learner"
pwd
python -m venv .venv
.venv/bin/python -m pip install -e ".[dev]"
export COPILOT_AUTH_TOKENS='{"course-mac":"E1261","course-windows":"E1068"}'
.venv/bin/python -m copilot serve --host 127.0.0.1 --port 8082
```

**Windows (PowerShell)**
```powershell
$learner = '.work/session-16-' + [guid]::NewGuid().ToString('N')
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py export 16 --variant starter --out "$learner"
Set-Location $learner
Get-Location
python -m venv .venv
& .\.venv\Scripts\python.exe -m pip install -e ".[dev]"
$env:COPILOT_AUTH_TOKENS = '{"course-mac":"E1261","course-windows":"E1068"}'
& .\.venv\Scripts\python.exe -m copilot serve --host 127.0.0.1 --port 8082
```

In **Terminal B**, go to the folder that `pwd` printed, check the API and start the chat UI:

**macOS (Terminal)**
```bash
cd 'YOUR_EXPORTED_PATH'
curl --fail --silent --show-error http://127.0.0.1:8082/health
.venv/bin/python -m streamlit run src/copilot/ui/chat.py
```

**Windows (PowerShell)**
```powershell
Set-Location 'YOUR_EXPORTED_PATH'
Invoke-RestMethod http://127.0.0.1:8082/health
& .\.venv\Scripts\python.exe -m streamlit run src/copilot/ui/chat.py
```

![Terminal: the exported learner app's API and chat UI running](walkthrough/6-app.png)

The exported API reports `status: ok` with 209 chunks, and each question you ask appears in Terminal A as a `route=/ask status=200` line with its own request ID.

Open `http://localhost:8501`, set **API URL** to `http://localhost:8082` and enter the token `course-mac`. Ask **How do I set up VPN on my Mac?**

![Browser: the Mac VPN answer, citing KB-1017](walkthrough/6-browser-mac.png)

The answer ends with **Source KB-1017**. Now change the token to `course-windows`; the chat starts again for the new user. Ask **How do I fix Windows VPN error 809?**, then **It still doesn't work.** in the same chat.

![Browser: the Windows follow-up, still citing KB-1018](walkthrough/6-browser-windows.png)

Both Windows replies cite **KB-1018**, so the follow-up kept the thread's context. Press **Ctrl+C** in both terminals when you finish, and go back to the repository root before Session 17.

## Finish the session

1. **Deliberate failure exercise:** Send an oversized request, a request with no token and a request using another user's thread ID. Check that no error reveals private state. Capture the failing behaviour first, then fix it and keep the regression check. Record what failed and what you changed in [evidence.md](evidence.md).
2. **Evidence to record:** The authenticated API tests and the UI walkthrough of requests 1 and 2 (Mac `KB-1017`; Windows and its follow-up `KB-1018`). The session ends at the `v0.2-rag` tag, created after CI passes on your completion commit. Record the values you observed, not target values.
3. **Commit** only this session's changes and evidence. Never commit `.env`, runtime databases or tokens.

### Checklist

- [ ] Step 1: the finished example runs and its tests pass
- [ ] Step 3: the starter fails only on this session's new tests
- [ ] Step 5: the starter passes, its run matches the reference, and `ruff` passes
- [ ] The deliberate failure exercise and `evidence.md` are complete
