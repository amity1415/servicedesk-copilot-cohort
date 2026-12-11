# Learner materials audit for Sessions 01–20

Reviewed the session runbooks, implementation manifest, source links, learner
test files, and evidence pointers against the
[engineering design checklist](DESIGN.md#learner-materials-required-for-every-session).
All 20 runbooks provide setup and commands for Windows and macOS, a cumulative
starter and solution, a runnable reference, ordered coding steps with source
comparisons, completion steps, and an observed output example.
Sessions 02–20 link the previous runbook and show the inherited test command.
Session 01 establishes the baseline.

The runtime column links to existing archived evidence. This audit reran the Session 01–07 solution commands. Sessions 08–20
use archived results for their output examples. The full runtime gates and
live provider calls were outside the scope of this documentation audit.

| Session runbook | Output to inspect | Archived runtime evidence |
| --- | --- | --- |
| [01](../../sessions/01-kickoff-and-project-setup/RUNBOOK.md) | Terminal ticket counts | [Recorded report](../../sessions/01-kickoff-and-project-setup/verification/runtime-gate.json) |
| [02](../../sessions/02-ml-basics-on-ticket-data/RUNBOOK.md) | `ml.json` | [Recorded report](../../sessions/02-ml-basics-on-ticket-data/verification/runtime-gate.json) |
| [03](../../sessions/03-neural-networks-transformers-and-tokenization/RUNBOOK.md) | `ml.json` | [Recorded report](../../sessions/03-neural-networks-transformers-and-tokenization/verification/runtime-gate.json) |
| [04](../../sessions/04-inference-parameters-and-the-first-llm-call/RUNBOOK.md) | `llm-smoke.json` | Offline fixture documented. Live validation pending. |
| [05](../../sessions/05-why-rag-and-a-naive-baseline/RUNBOOK.md) | `rag-demo.json` | [Recorded report](../../reports/baselines/rag-batch-verification.json) |
| [06](../../sessions/06-document-ingestion-and-parsing/RUNBOOK.md) | `rag-ingest.json` | [Recorded report](../../reports/baselines/rag-batch-verification.json) |
| [07](../../sessions/07-chunking-i-fixed-and-recursive/RUNBOOK.md) | `rag-chunks.json` | [Recorded report](../../reports/baselines/rag-batch-verification.json) |
| [08](../../sessions/08-chunking-ii-semantic-and-parent-child/RUNBOOK.md) | `rag-benchmark.json` | [Recorded report](../../reports/baselines/rag-batch-verification.json) |
| [09](../../sessions/09-embeddings/RUNBOOK.md) | `rag-embedding-compare.json` | [Recorded report](../../sessions/09-embeddings/verification/runtime-gate.json) |
| [10](../../sessions/10-vector-database-and-indexing/RUNBOOK.md) | `rag-postgres-verify.json` | [Recorded report](../../sessions/10-vector-database-and-indexing/verification/runtime-gate.json) |
| [11](../../sessions/11-retrieval-and-metadata-filtering/RUNBOOK.md) | `rag-metadata-verify.json` | [Recorded report](../../sessions/11-retrieval-and-metadata-filtering/verification/runtime-gate.json) |
| [12](../../sessions/12-hybrid-search/RUNBOOK.md) | `rag-hybrid-compare.json` | [Recorded report](../../sessions/12-hybrid-search/verification/runtime-gate.json) |
| [13](../../sessions/13-reranking-and-query-rewriting/RUNBOOK.md) | `rag-rerank-compare.json` | [Recorded report](../../sessions/13-reranking-and-query-rewriting/verification/runtime-gate.json) |
| [14](../../sessions/14-grounded-prompting-with-citations/RUNBOOK.md) | `rag-grounded-verify.json` | [Recorded report](../../sessions/14-grounded-prompting-with-citations/verification/runtime-gate.json) |
| [15](../../sessions/15-rag-evaluation/RUNBOOK.md) | `rag-evaluate.json` | [Recorded report](../../sessions/15-rag-evaluation/verification/runtime-gate.json) |
| [16](../../sessions/16-rag-as-a-fastapi-service/RUNBOOK.md) | `rag-http-verify.json` | [Recorded report](../../sessions/16-rag-as-a-fastapi-service/verification/runtime-gate.json) |
| [17](../../sessions/17-agents-versus-workflows/RUNBOOK.md) | `workflow-verify.json` | [Recorded report](../../sessions/17-agents-versus-workflows/verification/runtime-gate.json) |
| [18](../../sessions/18-tool-calling-and-structured-output/RUNBOOK.md) | `tools-verify.json` | [Recorded report](../../sessions/18-tool-calling-and-structured-output/verification/runtime-gate.json) |
| [19](../../sessions/19-the-agent-loop-written-by-hand/RUNBOOK.md) | `react-verify.json` | [Recorded report](../../sessions/19-the-agent-loop-written-by-hand/verification/runtime-gate.json) |
| [20](../../sessions/20-langgraph-and-state-management/RUNBOOK.md) | `graph-verify.json` | [Recorded report](../../sessions/20-langgraph-and-state-management/verification/runtime-gate.json) |
