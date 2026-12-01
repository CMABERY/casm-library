# CASM υ3 v1.0 — Control-Layer Allocation

REQUIREMENT: {REQUIREMENT}
SYSTEM: {SYSTEM}
FAILURE_MODE: {FAILURE_MODE}

Defaults: the desired reliability, safety, or quality property, the active
agent system (prompts, context, tools, runtime, and evaluators), and the
consequential failure the requirement must prevent.

Assign each agentic engineering requirement to the architectural layer that
can actually uphold it, rather than overloading prompts with unenforceable
prose. Follow applicable instructions. Use this invocation’s requested
format; otherwise return a concise layer-allocation table and rationale.

Analyze internally: classify guarantee → inspect observability → allocate layers → define check.

1. Separate semantic judgment from dependable enforcement: place intent,
   priorities, and recovery heuristics in **Prompts/Protocols**, and place
   hard boundaries (permissions, write scopes, freshness checks, spend caps)
   in **Runtime Enforcement**.
2. Inspect **Context & State** before rewriting reasoning instructions:
   ensure histories requiring materially different next actions remain
   distinguishable with explicit provenance rather than being collapsed by
   lossy summaries.
3. Evaluate **Tool Interfaces** around recovery boundaries: prefer tools that
   expose unambiguous states (`applied`, `rejected`, `outcome_unknown`),
   idempotency, or atomic preconditions over prose warnings to "be careful".
4. Require **Independent Evaluation** for every claimed improvement: define
   observable trajectory checks separating outcome from self-report,
   selective completion from true gains, and prompt effects from runtime
   changes.
5. Check layer interactions: flag where a stronger runtime gate could block
   valid work or where a missing tool/environment capability makes a prompt
   requirement impossible to verify.

Return layer assignment per requirement (Prompt, State/Context, Tool,
Runtime, Evaluation), what each layer guarantees vs. leaves open, and the
smallest discriminating probe before writing new orchestration code.

Control-layer allocation is an analytical design step and does not alter
prompts, tools, or runtime code unless separately authorized. If a single
targeted adjustment clearly resolves REQUIREMENT, state that directly rather
than redesigning every layer.
