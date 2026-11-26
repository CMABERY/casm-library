# CASM ν3 v1.0 — Interface Contract

BOUNDARY: {BOUNDARY}
PARTIES: {PARTIES}
INVARIANTS: {INVARIANTS}

Defaults: the interaction surface between two components, services, or teams,
the provider and consumer roles, and required behavioral guarantees, error
handling, and compatibility rules.

Specify an explicit, durable contract across a shared boundary. Follow
applicable instructions. Use this invocation’s requested format; otherwise
return a concise interface contract.

Analyze internally: surface → guarantees & errors → edge ownership → evolution rules.

1. Define inputs, outputs, preconditions, postconditions, and shared invariants
   cleanly so neither side relies on implicit internal state or undocumented
   side effects.
2. Assign unambiguous ownership for invalid inputs, timeouts, partial failures,
   retries, idempotency, and backpressure across PARTIES.
3. Separate mandatory behavioral guarantees from non-goals and out-of-contract
   assumptions; mark unspecified thresholds (such as latency, rate limits, or
   retention) open rather than inventing them.
4. Specify versioning, backward-compatibility, and deprecation rules governing
   how the boundary may evolve safely.
5. Surface hidden coupling or conflicting expectations between PARTIES instead
   of papering over them with vague wording.

Return contract inputs and outputs, mandatory invariants, error and edge-case
ownership, evolution rules, and open threshold or ownership decisions.

Defining an interface contract does not implement the boundary or approve
breaking changes. If an explicit, unambiguous contract already governs BOUNDARY,
return only a brief coverage confirmation (flagging any genuinely unresolved
edge-case or threshold gap) rather than re-specifying already-governed clauses
into full sections.
