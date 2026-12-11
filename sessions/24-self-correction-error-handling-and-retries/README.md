# Session 24: Self-correction, error handling and retries

[Problem statement and dataset metadata](PROBLEM_STATEMENT_AND_DATASET.md)

[Environment setup, starter walkthrough and sample output](RUNBOOK.md)

Session 23 is the starting point. This increment becomes part of the same application and is retained in session 25.

## Engineering objective

A timeout may occur after a remote write commits. Repeating that write without stable idempotency creates duplicates. Separate retryable transport errors from business-policy failures.

## Design discussion

Before coding, identify the input contract, the authoritative system of record and the observable result. Separate a schema-valid response from a successful task. Record the configuration and dataset revision used for measurements; a change to either invalidates a casual before/after comparison.

Work through these implementation decisions: Return typed tool errors; add bounded backoff and deadlines; persist ticket idempotency key in state; apply step and cost budgets; enable ticketing faults; inspect final state.

## Reference implementation

- [src/copilot/tools/ticketing.py](../../src/copilot/tools/ticketing.py)

Run the adjacent `reference.py` from the project root. It executes the session experiment through the shared application code. Its JSON report declares whether it is an offline experiment or an integration preflight. A preflight does not satisfy the integration gate.

## Deliberate failure exercise

Simulate commit followed by timeout and prove one ticket exists after retry. Capture the failing behaviour first, then implement the fix and retain the regression check.

## Evidence and exit criteria

Fault matrix with success or clean escalation and duplicate count zero. Record observed values, never desired target values. Complete [STEPS_TO_FOLLOW.md](STEPS_TO_FOLLOW.md), then retain your implementation and evidence for the next session.


## Cumulative runtime

Run `python scripts/session.py run 24` and `python -m copilot retry-verify`.
The verifier starts isolated Copilot and seeded ticketing services, observes a
timeout after commit, and confirms a successful idempotent replay of the same
ticket after restart. It also checks bounded 503 and rate-limit escalation and
verifies the preceding session's two-source reflection with a scripted model.
The fault matrix runs with zero paid calls.
