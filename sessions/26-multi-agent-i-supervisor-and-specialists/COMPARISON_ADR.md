# Decision record — scoped specialists for service-desk intake

## Decision

Expose the scoped specialist workflow beside the inherited `/ask` workflow.
Use a deterministic supervisor for the three lab intents. The dispatcher
enforces capabilities before invoking a tool. Preserve Session 25’s named
approvers and transactional licence allocation.

## Evidence

The loopback comparison uses 15 frozen synthetic cases with identical
identities and requests for both routes. Each route starts with fresh state.
The scorer checks expected response status and citations. The verifier also
checks pending approvals and persisted grants. The original course-wide
draft dataset remains separate from this focused comparison.

| Measurement | Inherited workflow | Scoped specialists |
| --- | ---: | ---: |
| Correct outcomes | 14 of 15 | 14 of 15 |
| Pending FinSight requests | 5 | 5 |
| Premature fulfilment | HTTP 403 | HTTP 403 |
| Persisted grants | 0 | 0 |
| Provider tokens | 0 | 0 |
| Example integrated median HTTP latency | 10.854 ms | 11.021 ms |

Both routes missed the expected article for `s26-05` (“Mac VPN setup
instructions”). The slow-laptop journey retained the three read tools and
`KB-1054`. The FinSight journey retained the pending state. The specialist
test also confirmed that proposing `create_ticket` from diagnostics made no
tool-executor call. The gate archives measurements for both source trees in
`verification/runtime-gate.json`. Timing includes local HTTP and
application processing and can vary by run.

## Trade-off

The comparison found outcome parity on this fixture. The separate route makes
the dispatcher boundary visible and testable while preserving the baseline
for future comparisons. Model-backed routing, production latency, and wider
retrieval quality require separate evidence.
