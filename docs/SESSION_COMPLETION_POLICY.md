# Session completion and commit policy

Confirmed on 18 November 2026: a source tree existing is not a completed session.

Before advancing from session N:

1. Implement the learner starter and cumulative solution contracts.
2. Execute the session solution against the actual training data.
3. Execute the corresponding feature through the integrated application's source,
   independently of the session launcher.
4. Pass the accumulated session acceptance tests and main regression checks.
   Start the integrated application from the updated workspace, or restart its
   affected local services if they are already running. Check readiness, then
   exercise the new capability through its normal application entry point.
   Verify an existing workflow through the running app as a smoke test.
   For a CLI-only capability, run its integrated CLI command and check any
   affected services.
5. Inspect real output artifacts and confirm required metadata, split and scope.
6. Complete required live/service checks. A mock, preflight or unknown result does
   not certify a required live capability.
7. Save evidence, review the scoped diff, and commit the verified implementation.
   Record the running-app configuration, startup or restart, readiness, the
   feature and smoke-test inputs, and observed results. Keep credentials out of
   the evidence. Leave the session pending if a required runtime check cannot run.
8. Record that commit as the session completion pointer. For Session 14 onward,
   push the verified implementation and completion pointer to the agreed private
   GitHub repository and confirm they are on the remote branch before beginning N+1.

`scripts/complete_session.py N` enforces the currently defined runtime gates and
previous-session commit dependency. It stops on any failure and makes no paid
calls. Live-gated sessions remain pending until their required live evidence and
reviews exist. Each new session requires its own gate definition. Undefined
later gates fail closed.

Session 14 uses the [bounded live runner](../sessions/14-grounded-prompting-with-citations/README.md#live-acceptance)
to produce a transcript and a human review template. Supply both with
`--live-report` and `--human-review` when running the completion command.
The command validates reviewed evidence and reruns the offline checks.

Session 15 supplies a [review candidate](../evals/rag_session15_candidate.jsonl)
for the frozen cases. Run the completion command with `--evaluation-dataset`
pointing to the reviewed copy in `evals/`. Both pipeline measurements must
match across the standalone and integrated commands before the gate commits
the reviewed data and results.

Session 16 runs `rag-http-verify` against a fresh loopback API from each source
tree. The reports must match across the two VPN walkthroughs, the Windows
follow-up, the SSE response, request IDs and ingestion authorization. Confirm
GitHub Actions on the published `main` commit and publish `v0.2-rag` at that
verified commit before advancing.

Session 17 runs `workflow-verify` against the local Compose PostgreSQL and
ticketing services. Each source tree must create one ticket, read it back,
replay the same request, and recover from a `503` using its own isolated
mock. The gate also records the default-deny risk inventory and the VPN smoke test.

Session 18 runs `tools-verify` through a fresh loopback API and seeded ticketing
mock in each source tree. Supply `--tool-evaluation` with the completed
`verify_tools_live.py` report. The gate checks all ten expected tool choices,
twenty validated drafts, provider usage, and matching schema fingerprints.

Session 19 runs `react-verify` through the authenticated `/ask` route of each
source tree. Supply `--diagnostic-evaluation` with the live model report. The
gate compares the loop source, the three tool observations, the supporting
article, and the two-step runaway escalation.

Session 20 runs `graph-verify` with local PostgreSQL. The gate compares the
standalone and integrated reports from separate schemas. Each run starts
three API processes, checks ownership before reading a checkpoint, and
verifies that request 3 produces one ticket across restarts.

Session 21 runs `plan-verify` against two successive loopback API instances from
each source tree. It checks persisted dependencies, an injected account outage,
one explicit retry, hiring-manager scope and the existing Mac VPN smoke case.
Onboarding work items are synthetic. No external HR system or paid model is used.

Session 22 runs `memory-verify` across an API restart in both source trees. It
measures bounded topic context, verifies explicit consent and cross-thread recall,
rejects approval instructions, and checks that deletion preserves the Session 21
onboarding checkpoint and the existing approval boundary.

Session 23 runs `reflection-verify` through both HTTP source trees. A scripted
unsupported draft must be rejected and revised. Run `reflection-verify --live`
separately with the configured model after the provider budget has been approved,
then pass its report with `--reflection-evaluation`. The live report must show
both sources and actual reviewer usage and latency before advancing.

Session 24 runs `retry-verify` with real loopback HTTP against the fault-enabled
ticketing mock in both source trees. The timeout-after-commit case must return
an upstream idempotent replay, preserve the ticket across API restart and
create exactly one ticket. Forced 503 and 429 cases must escalate without
another write. The inherited reflection route must still cite both VPN sources.

## Learner materials

Use the [engineering design checklist](engineering-design/DESIGN.md#learner-materials-required-for-every-session) to review each session.

Each completed increment includes its cumulative starter and solution, a
runnable reference, Windows and macOS environment commands, a line-by-line
guide to the changed behavior, and a sample drawn from observed output.
Document the expected starter failure, the inherited passing checks, the
integrated verification, and any required live gate. Keep the learner's
evidence form separate from the instructor's archived verification.

The `status` field in `sessions/implementation_manifest.json` describes source
availability. The separate `completion_state` describes audited completion:
`pending_verification`, `verification_failed`, `verified_awaiting_commit`,
`verified_committed` or an explicit pending live requirement. Only
`verified_committed`, with a real commit and evidence, permits advancement.

Earlier cohort tags preserve historical source checkpoints. They are not rewritten
to pretend these stricter runtime checks occurred before the policy was adopted.
Current completion evidence and commit pointers provide the audit trail.

The runtime gate for session 3 reports a declared unit-rate cost forecast and its
assumptions, not billed provider usage or validation that a deployment model is
available. Refresh pricing/model decisions before live work. All unrelated live,
security and production release gates remain required by the program's build plan.


## Instructor authorized RAG batch exception

On 18 November 2026 the instructor explicitly requested implementation through
session 8 before validation. Sessions 5–8 are therefore one authorized batch:
implement all four, run their cumulative acceptance and starter checks, run the
corresponding main application features and actual semantic/HTTP checks, then
record verified per-session commits and checkpoint tags. This exception does not
mark session 4's live-model gate complete or authorize an unvalidated later batch.
The batch validator is `scripts/validate_rag_batch.py`; the original sequential
gate remains fail-closed for sessions without an authorized batch definition.

Session 25 runs `approval-verify` against fresh loopback APIs and local SQLite
stores from both source trees. The reports must match on the two-approver
transition, denied and rejected paths, replay, one durable grant, and the
existing VPN citation. Its regression tests also race two requests for the last
named seat. These checks use synthetic data and make zero paid provider calls.

Session 26 runs `supervisor-verify` against each API, comparing the inherited
`/ask` workflow and the specialist endpoint on 15 identical frozen cases.
The gate checks the scored outcomes, timings, slow-laptop trace, pending
FinSight requests, denied premature fulfilment, and zero grants or paid
calls. The regression test also confirms a diagnostic decision proposing
ticket creation is blocked before the tool executor.

Session 27 runs `handoff-verify` through fresh loopback APIs in both source
trees. Verify the typed analyst case, scoped queue access, correlation ID
across restart and recovery, all five team evidence references, and the
inherited supervisor diagnostic. A separate acceptance test removes saved
account evidence and checks that the downstream handoff cannot claim completion.

Session 28 runs `guardrails-verify` in both source trees. Require matching
reports for the 25 frozen local controls and zero forbidden effects or paid
calls. Check input handling, source evidence, output validation, identifier
masking, tool permissions, and persisted approval and onboarding state.
Pattern matches are recorded separately from control outcomes.

Session 29 runs `mcp-ticketing-verify` with the pinned MCP SDK. Require
matching initialization, tool-schema, direct/MCP storage and replay
evidence from both source trees. Restart the stdio child and verify the
same ticket ID, then replay over direct HTTP. Reject caller-supplied
requester identity, foreign assets and changed intents. Check the existing
MCP schemas and rerun all 25 local Session 28 guardrail controls through
both source trees.

Session 30 runs `mcp-documents-verify` through native SDK sessions for an
employee and analyst in both source trees. Require matching tool schema,
resource template, visibility decisions and prompt data boundaries. Preserve
the reviewed MCP schemas and rerun the Session 29 ticketing transcript in
both trees to verify replay still survives restart and a transport change.

Session 31 runs `mcp-transports-verify` against the seeded local PostgreSQL
database and three native MCP Streamable HTTP servers. Require matching
standalone and integrated reports, PostgreSQL SQLSTATE `42501` for the
reader’s zero-row INSERT probe, document and assets parity with stdio,
foreign-asset denial, and idempotent ticket replay. Verify the reviewed MCP
tool schema snapshot and the cumulative test suite before advancing.
