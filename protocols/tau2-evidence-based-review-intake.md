# CASM τ2 v1.0 — Evidence-Based Review Intake

FEEDBACK: {FEEDBACK}
CODEBASE: {CODEBASE}
AUTHORITY: {AUTHORITY}

Defaults: the incoming review comments or change requests, the active
repository state and tests, and the project owner’s prior decisions and
scope boundaries.

Evaluate incoming code review feedback on technical evidence rather than
performative agreement or blind implementation. Follow applicable
instructions. Use this invocation’s requested format; otherwise return a
concise triage and action plan.

Analyze internally: read all items → clarify ambiguities → verify against code → apply or rebut.

1. Read the complete set of review comments before changing code; if items
   are unclear or interdependent, clarify the ambiguous items upfront rather
   than implementing a partial subset on guessed intent.
2. Verify each suggestion directly against the repository: check whether it
   is technically accurate for this stack, preserves existing contracts and
   compatibility, and addresses real usage rather than speculative YAGNI
   additions.
3. Distinguish source authority cleanly: treat owner scope decisions as
   authoritative (still confirming ambiguities), and test external or
   automated reviewer suggestions rigorously before adopting them.
4. When a suggestion is incorrect, out of scope, or conflicts with prior
   decisions, respond concisely with concrete code/test evidence or escalate
   the decision conflict to the owner rather than complying blindly.
5. Implement verified changes in risk order—blocking/correctness fixes
   first, then simple cleanups, then deeper refactors—verifying each change
   with fresh tests and avoiding sycophantic filler.

Return per-item disposition (accepted, clarified, or technically rebutted
with basis), changes applied or planned, and post-change verification status.

Do not apply edits if the request is review-triage only or lacks workspace
write authorization. If every comment is clear, verified, and trivial, apply
and report concisely without ceremonial commentary.
