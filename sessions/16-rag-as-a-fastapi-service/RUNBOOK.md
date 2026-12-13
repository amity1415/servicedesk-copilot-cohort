# Session 16 — FastAPI and Streamlit

Put the retrieval pipeline behind authenticated HTTP and display answers and citations in a browser.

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

**For this session.** Use the base install with FastAPI, Uvicorn, and Streamlit. The verifier starts its own loopback API.

### macOS terminal

Open the checkout in VS Code. In a terminal at the repository root, follow the
[macOS installation steps](../00-software-installation/RUNBOOK-MACOS.md) if
you still need to create the environment. Run these commands to prepare the
lesson, check the finished example and verify the inherited baseline.

**macOS (Terminal)**
```bash
source .venv/bin/activate
python --version
python scripts/session.py run 16
python scripts/session.py test 16
python -m json.tool reports/cohort/session-16/solution/rag-http-verify.json
python scripts/session.py test 16 --variant starter --previous-only
```

**Windows (PowerShell)**
```powershell
$py = '.\.venv\Scripts\python.exe'
& $py --version
& $py scripts/session.py run 16
& $py scripts/session.py test 16
Get-Content reports/cohort/session-16/solution/rag-http-verify.json -Raw | ConvertFrom-Json | ConvertTo-Json -Depth 6
& $py scripts/session.py test 16 --variant starter --previous-only
```

Before editing, run the first command below to see the expected starter
failure for this lesson. After Step 4, rerun it and continue once it passes.

**macOS (Terminal)**
```bash
python scripts/session.py test 16 --variant starter
python scripts/session.py run 16 --variant starter
python -m copilot rag-http-verify
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py scripts/session.py test 16 --variant starter
& $py scripts/session.py run 16 --variant starter
& $py -m copilot rag-http-verify
```

Use Steps 2 and 5 below to identify the output to inspect. The PowerShell
inspection commands display selected fields from the same output.

## 2. Run the finished example

The first command runs the completed lesson. The second checks it with
pytest. Wait for the PowerShell prompt before moving to the next command.

**macOS (Terminal)**
```bash
python scripts/session.py run 16
python scripts/session.py test 16
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py run 16
& $py scripts/session.py test 16
```

Inspect the output:

**macOS (Terminal)**
```bash
python -c 'import json, sys; r=json.load(open(sys.argv[1], encoding="utf-8-sig")); print(json.dumps(r["health"], indent=2))' 'reports/cohort/session-16/solution/rag-http-verify.json'
python -c 'import json, sys; r=json.load(open(sys.argv[1], encoding="utf-8-sig")); print(json.dumps(r["requests"], indent=2))' 'reports/cohort/session-16/solution/rag-http-verify.json'
python -c 'import json, sys; r=json.load(open(sys.argv[1], encoding="utf-8-sig")); print(json.dumps(r["ui"], indent=2))' 'reports/cohort/session-16/solution/rag-http-verify.json'
```

**Windows (PowerShell)**
```powershell
$r = Get-Content 'reports/cohort/session-16/solution/rag-http-verify.json' -Raw | ConvertFrom-Json
$r.health | Format-List
$r.requests | ConvertTo-Json -Depth 4
$r.ui | ConvertTo-Json -Depth 5
```

Check basic readiness, permissions and the UI walkthrough for Mac VPN and Windows 809 with its follow-up.

**Observed example.** The archived loopback service reported health `status: ok`, `mode: tfidf-vector-extractive` and `documents: 209`.

## 3. Run the learner's tests

**macOS (Terminal)**
```bash
python scripts/session.py test 16 --variant starter --previous-only
python scripts/session.py test 16 --variant starter
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py test 16 --variant starter --previous-only
& $py scripts/session.py test 16 --variant starter
```

The first command checks the inherited baseline. It should pass before you edit. The final command checks new learner behavior. A new acceptance check should
fail on the untouched starter. Open the first failing test named by PowerShell
under the starter's `tests` folder and look at its input and expected result.
This session's new test files are [test_rag_http.py](starter/tests/test_rag_http.py).

## 4. Write the code

In the VS Code Explorer, open `sessions/16-rag-as-a-fastapi-service/starter/src/copilot`.
The paths below are relative to that folder. Create files marked **new** in the
starter tree. Save with **Ctrl+S** after each change and rerun the final command
from Step 3. Use the reference links to compare one function at a time.

| Order | File | Change to make |
| --- | --- | --- |
| 1 | `api/http.py` **new** · [reference](solution/src/copilot/api/http.py) | Define input and response schemas, enforce bearer identity and capture request IDs. |
| 2 | `api/app.py` **new** · [reference](solution/src/copilot/api/app.py) | Expose health, ask and restricted ingestion. Apply thread ownership and employee scope. |
| 3 | `ui/rag_chat.py` **new** · [reference](solution/src/copilot/ui/rag_chat.py) | Send an authenticated question and preserve citations across Streamlit reruns. |
| 4 | `api/verify.py` **new** · [reference](solution/src/copilot/api/verify.py) | Exercise the loopback requests and the browser test harness using the seeded personas. |

For additional wiring, see [ui/chat.py](solution/src/copilot/ui/chat.py).

Bring forward your results from the [previous session](../15-rag-evaluation/RUNBOOK.md)
and confirm the inherited tests pass in Step 3.

Follow the changed lines in the first reference file with this command from
the repository root. For the remaining rows, substitute their file paths.
Use `/dev/null` for a new file with no starter copy. Git exits with code 1
when it finds differences.

```text
git diff --no-index -- "/dev/null" "sessions/16-rag-as-a-fastapi-service/solution/src/copilot/api/http.py"
```

The [runnable reference script](reference.py) also accompanies this lesson.

Follow the [numbered lab instructions](STEPS_TO_FOLLOW.md) for the deliberate
failure exercise and full exit criteria.

## 5. Run your code and check the result

**macOS (Terminal)**
```bash
python scripts/session.py test 16 --variant starter
python scripts/session.py run 16 --variant starter
ls -l 'reports/cohort/session-16/starter/rag-http-verify.json'
git status --short
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py test 16 --variant starter
& $py scripts/session.py run 16 --variant starter
Get-Item 'reports/cohort/session-16/starter/rag-http-verify.json'
git status --short
```

The learner tests and run should both succeed. In the browser, confirm Mac results cite `KB-1017` and the Windows follow-up keeps `KB-1018`. Save the commands and
observed results in [evidence.md](evidence.md).

To compare with the root application, run:

**macOS (Terminal)**
```bash
python -m copilot rag-http-verify
```

**Windows (PowerShell)**
```powershell
& $py -m copilot rag-http-verify
```

The `--variant starter` command above runs your learner code. This comparison
runs the integrated application from the repository root.

## Open the learner app in the browser

Use two terminals. Close any existing learner API or Streamlit process with
**Ctrl+C** first so ports 8082 and 8501 are available. In **Terminal A**, from
the repository root, export your completed starter to a fresh folder and
give it its own Python environment:

**macOS (Terminal)**
```bash
repo="$(pwd)"
name="session-16-$(uuidgen | tr -d - | cut -c1-8)"
learner="$repo/.work/$name"
python scripts/session.py export 16 --variant starter --out $learner
cd "$learner"
pwd
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
export COPILOT_AUTH_TOKENS='{"course-mac":"E1261","course-windows":"E1068"}'
python -m copilot serve --host 127.0.0.1 --port 8082
```

**Windows (PowerShell)**
```powershell
$repo = (Get-Location).Path
$name = 'session-16-' + [guid]::NewGuid().ToString('N').Substring(0, 8)
$learner = Join-Path $repo ".work\$name"
& $py scripts/session.py export 16 --variant starter --out $learner
Set-Location $learner
Get-Location
python -m venv .venv
$appPy = '.\.venv\Scripts\python.exe'
& $appPy -m pip install -e ".[dev]"
$env:COPILOT_AUTH_TOKENS = '{"course-mac":"E1261","course-windows":"E1068"}'
& $appPy -m copilot serve --host 127.0.0.1 --port 8082
```

Leave Terminal A running. In **Terminal B**, change to the folder printed by
`Get-Location` in Terminal A. Paste that exact path in place of
`YOUR_EXPORTED_PATH`.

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
.\.venv\Scripts\python.exe -m streamlit run src/copilot/ui/chat.py
```

**macOS Terminal A.** From the repository root with the course environment
activated, export the starter and start its API.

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

**macOS Terminal B.** Replace `YOUR_EXPORTED_PATH` with the path printed by
`pwd` in Terminal A.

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

1. Open `http://localhost:8501`. Set **API URL** to
   `http://localhost:8082` and enter `course-mac` as your access token.
2. Ask **How do I set up VPN on my Mac?** Check for `KB-1017`.
3. Change the token to `course-windows`. Ask **How do I fix Windows VPN
   error 809?** Then ask **It still doesn't work.** in the same chat.
   Check for `KB-1018` in both Windows replies.
4. Press **Ctrl+C** in both terminals when finished. Return your terminal to the
   original repository before beginning Session 17.
