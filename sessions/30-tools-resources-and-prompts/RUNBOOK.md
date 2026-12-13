# Session 30 — MCP Tools, Resources, and Prompts

Build on [Session 29](../29-mcp-architecture-and-the-ticketing-server/RUNBOOK.md).
Add a read-only documents server. Search is a tool, a specific article is a
resource, and a prompt is a reusable message template. The authenticated
server identity supplies role and region for both search and article reads.

## 1. Set up the workspace and run the finished example

Start in the repository root. Use the course environment from Session 29
or follow the [macOS setup](../00-software-installation/RUNBOOK-MACOS.md) or
[Windows setup](../00-software-installation/RUNBOOK-WINDOWS.md). The native
SDK uses local child processes, extractive TF-IDF retrieval, and the supplied
corpus. The documents lab does not need Docker or an API key.

**macOS (Terminal)**
```bash
source .venv/bin/activate
python -m pip install -e ".[dev,ticketing,course,agents,postgres,protocols]"
python scripts/session.py run 30
python scripts/session.py test 30
python -m json.tool reports/cohort/session-30/solution/mcp-documents.json
```

**Windows (PowerShell)**
```powershell
$py = '.\.venv\Scripts\python.exe'
& $py -m pip install -e ".[dev,ticketing,course,agents,postgres,protocols]"
& $py scripts/session.py run 30
& $py scripts/session.py test 30
Get-Content reports/cohort/session-30/solution/mcp-documents.json -Raw | ConvertFrom-Json | ConvertTo-Json -Depth 6
```

The [reference launcher](reference.py) runs the same cumulative solution.

## 2. Check the inherited starter and reproduce the missing server

**macOS (Terminal)**
```bash
python scripts/session.py test 30 --variant starter --previous-only
python scripts/session.py test 30 --variant starter
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py test 30 --variant starter --previous-only
& $py scripts/session.py test 30 --variant starter
```

The first command includes the native ticketing test. The
[new test](starter/tests/test_mcp_stdio_documents.py) fails when the SDK
client cannot initialize the missing documents child. Once the server
initializes, the same test checks operations and permissions through MCP.

## 3. Build and verify each primitive

| Order | Reference | Lines to work through |
| --- | --- | --- |
| 1 | [Session transport](starter/src/copilot/mcp_servers/stdio.py) · [Server factory](solution/src/copilot/mcp_servers/documents.py) | Read the supplied client session. Bind the employee profile from host configuration when the child starts. Keep the requester identity out of tool and prompt arguments. |
| 2 | [Search tool](solution/src/copilot/mcp_servers/documents.py) | Register `search_kb`. Pass the bound role and region into the existing retriever. Accept an optional OS filter for relevance. |
| 3 | [Article resource](solution/src/copilot/mcp_servers/documents.py) | Accept a canonical `KB-####` ID. Resolve it in the local knowledge base. Reject invalid or ambiguous IDs, mismatched article metadata, restricted audiences or regions, and unusable source content. |
| 4 | [Prompt templates](solution/src/copilot/mcp_servers/documents.py) | Register ticket triage and incident summary. Validate the description and encode it separately as untrusted user data in the rendered template. |
| 5 | [Verifier](solution/src/copilot/mcp_servers/verify_documents.py) · [Solution CLI](solution/src/copilot/cli.py) | Register the CLI command. Follow the SDK calls from initialization through the tool list, resource template, reads and prompt results. Run the same restricted article case under employee and analyst identities. |

Compare the learner and reference CLI wiring in either shell. Git returns
exit code 1 when it finds differences. Read the new server file in the order
shown above.

**macOS (Terminal)**
```bash
git diff --no-index -- sessions/30-tools-resources-and-prompts/starter/src/copilot/cli.py sessions/30-tools-resources-and-prompts/solution/src/copilot/cli.py
```

**Windows (PowerShell)**
```powershell
git diff --no-index -- sessions/30-tools-resources-and-prompts/starter/src/copilot/cli.py sessions/30-tools-resources-and-prompts/solution/src/copilot/cli.py
```

## 4. Run the learner implementation and compare the integrated app

**macOS (Terminal)**
```bash
python scripts/session.py test 30 --variant starter
python scripts/session.py run 30 --variant starter
python -m copilot mcp-documents-verify
python scripts/session.py run 30 -- mcp-ticketing-verify
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py test 30 --variant starter
& $py scripts/session.py run 30 --variant starter
& $py -m copilot mcp-documents-verify
& $py scripts/session.py run 30 -- mcp-ticketing-verify
```

Inspect the learner report in
`reports/cohort/session-30/starter/mcp-documents.json` and the integrated
report in `reports/integrated/agents/mcp-documents.json`. The local SDK run
listed `search_kb`, read `KB-1017` for an employee, and denied that employee
direct access to the staff article `KB-1101`. The analyst could find and read
`KB-1101`. The employee could read EMEA article `KB-1030`, while the APAC
article and both invalid and unknown IDs were denied. Both prompt templates
returned the original description as untrusted data in a user message, with
zero paid calls. The inherited ticketing verifier still replays the same
ticket after a child restart and through direct HTTP.

Save the allowed and denied outcomes in [evidence.md](evidence.md) and carry
the regression tests into Session 31.
