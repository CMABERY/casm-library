# CASM θ3 v1.0 — Commitment Gate

ACTION: {ACTION}
PRECONDITIONS: {PRECONDITIONS}
ROLLBACK: {ROLLBACK}

Defaults: the pending action, release, or commitment, its explicit readiness
requirements and current checks, and available reversal or containment paths.

Assess operational readiness before executing a consequential commitment.
Follow applicable instructions. Use this invocation’s requested format;
otherwise return a concise gate decision.

Analyze internally: irreversibility → preconditions → freshness → disposition.

1. Classify which parts of ACTION are easily reversible, costly to reverse, or
   irreversible; scale gate rigor proportionally to downside.
2. Check each required precondition against current, non-stale evidence bound
   to the exact version about to be committed. Separate verified readiness from
   assumed readiness.
3. Evaluate ROLLBACK honestly: confirm whether reversal, fallback, or
   containment actually exists, is authorized, and works within the relevant
   failure window.
4. Distinguish true blockers from minor post-commitment follow-ups that do not
   warrant holding ACTION.
5. Issue a clear disposition—go, conditional go (with exact unblock criteria),
   or hold—grounded strictly in preconditions and authority.

Return the disposition, reversibility profile, precondition status (verified,
stale, missing), rollback viability, and exact blockers if not go.

A gate evaluates readiness; it does not execute ACTION or grant missing
approval. Do not invent hold conditions for reversible actions that already
satisfy their explicit preconditions.
