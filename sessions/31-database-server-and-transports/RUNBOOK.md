# Session 31 — Database Server and Transports

Build on [Session 30](../30-tools-resources-and-prompts/RUNBOOK.md). Connect
the assets tools to PostgreSQL using fixed, bounded queries. Run native SDK
clients against the documents, assets, and ticketing Streamable HTTP servers.
Compare document and asset reads with stdio.

## 1. Prepare the environment and run the finished example

Use the repository root and the course environment from Session 30. Follow
the [macOS setup](../00-software-installation/RUNBOOK-MACOS.md) or the
[Windows setup](../00-software-installation/RUNBOOK-WINDOWS.md) on a fresh
checkout. Start the seeded Compose database. The verifier creates a
temporary reader on this local database and drops it at exit. The existing
local `COPILOT_DATABASE_URL` must identify the seeded database and a role
that can create the reader and grant table access. Only the temporary reader
credentials reach the assets tool process. The verifier starts its own
loopback ticketing mock and makes no provider calls.

**macOS (Terminal)**
```bash
source .venv/bin/activate
python -m pip install -e ".[dev,ticketing,course,agents,postgres,protocols]"
export COPILOT_ANSWER_MODE=extractive
export COPILOT_RETRIEVAL_BACKEND=tfidf
export COPILOT_TRANSPORT=direct
docker compose up -d --wait db
docker compose exec -T db pg_isready -U copilot -d copilot
python scripts/session.py run 31
python scripts/session.py test 31
python -m json.tool reports/cohort/session-31/solution/mcp-transports.json
```

**Windows (PowerShell)**
```powershell
$py = '.\.venv\Scripts\python.exe'
& $py -m pip install -e ".[dev,ticketing,course,agents,postgres,protocols]"
$env:COPILOT_ANSWER_MODE = 'extractive'
$env:COPILOT_RETRIEVAL_BACKEND = 'tfidf'
$env:COPILOT_TRANSPORT = 'direct'
docker compose up -d --wait db
docker compose exec -T db pg_isready -U copilot -d copilot
& $py scripts/session.py run 31
& $py scripts/session.py test 31
Get-Content reports/cohort/session-31/solution/mcp-transports.json -Raw | ConvertFrom-Json | ConvertTo-Json -Depth 6
```

The [reference launcher](reference.py) runs the same cumulative solution.

## 2. Check inherited behavior and reproduce the starter failure

**macOS (Terminal)**
```bash
python scripts/session.py test 31 --variant starter --previous-only
python scripts/session.py test 31 --variant starter
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py test 31 --variant starter --previous-only
& $py scripts/session.py test 31 --variant starter
```

The inherited suite includes the SDK document and ticketing tests. The
[new acceptance test](starter/tests/test_mcp_postgres_assets.py) checks
that asset reads bind an employee ID as a SQL parameter and reject a foreign
asset request. The untouched starter lacks the assets adapter, so this test
fails before the new behaviour is implemented.

## 3. Implement the bounded database and transport boundaries

| Order | Reference | Coding steps |
| --- | --- | --- |
| 1 | [PostgreSQL assets adapter](solution/src/copilot/mcp_servers/assets.py) | Add fixed SELECT statements for the employee profile, owned assets, regional incidents, catalogue, and aggregate licences. Bind the employee, region, app ID and limits through query parameters. Check actor scope before reading another employee's assets. Keep the SQL vocabulary outside the tool schema. |
| 2 | [Reader provisioning](solution/src/copilot/mcp_servers/database_roles.py) | Create the isolated login without administrative privileges. Grant schema usage and SELECT on only the five data tables needed for the tools. Run the zero-row INSERT probe and verify SQLSTATE `42501`. Drop the temporary role after all connections close. |
| 3 | [HTTP server](solution/src/copilot/mcp_servers/http.py) · [Server factory](solution/src/copilot/mcp_servers/servers.py) | Bind the HTTP bearer token to the server identity. Wire the same assets adapter into both transports. Use the read-only DSN when provided. The existing fixture adapter remains available for local workflows without a database. |
| 4 | [SDK client](solution/src/copilot/mcp_servers/client.py) · [Verifier](solution/src/copilot/mcp_servers/verify_transports.py) | Initialize the three Streamable HTTP services and compare document and asset results with stdio. Confirm a denied foreign asset request, one persisted ticket, and idempotent replay. |
| 5 | [CLI](solution/src/copilot/cli.py) | Register `mcp-transports-verify` and write the observed report beside the earlier MCP reports. |

Compare the CLI wiring line by line in either shell. Git returns exit code
1 when it finds differences.

**macOS (Terminal)**
```bash
git diff --no-index -- sessions/31-database-server-and-transports/starter/src/copilot/cli.py sessions/31-database-server-and-transports/solution/src/copilot/cli.py
```

**Windows (PowerShell)**
```powershell
git diff --no-index -- sessions/31-database-server-and-transports/starter/src/copilot/cli.py sessions/31-database-server-and-transports/solution/src/copilot/cli.py
```

For the Compose overlay outside the temporary lab, set
`COPILOT_ASSETS_DATABASE_URL` for the assets service to an
operator-provisioned reader DSN reachable from that service. Keep the local
bootstrap DSN on the verifier host.

## 4. Finish the lab and compare the integrated report

**macOS (Terminal)**
```bash
python scripts/session.py test 31 --variant starter
python scripts/session.py run 31 --variant starter
python -m copilot mcp-transports-verify
```

**Windows (PowerShell)**
```powershell
& $py scripts/session.py test 31 --variant starter
& $py scripts/session.py run 31 --variant starter
& $py -m copilot mcp-transports-verify
```

Compare `reports/cohort/session-31/starter/mcp-transports.json` and
`reports/integrated/agents/mcp-transports.json`. The seeded run saw 300
employees and returned two owned assets for `E1261`. PostgreSQL rejected
the INSERT probe with SQLSTATE `42501`. The read tools returned the same
customer-visible data over stdio and HTTP. The HTTP ticketing replay left
one persisted ticket for `E1261`. The report records zero paid calls.

Save the transcript, the denied write and the SDK comparison in
[evidence.md](evidence.md). Carry forward the transport contracts to Session 32.
