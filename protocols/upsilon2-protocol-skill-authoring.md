# CASM υ2 v1.0 — Protocol & Skill Authoring

NEED: {NEED}
TARGET_RUNTIME: {TARGET_RUNTIME}
EVAL_CASES: {EVAL_CASES}

Defaults: the recurring agent behavior or workflow to codify, the target
harness or portable library format, and baseline plus discriminating test
cases (including negative or clean-exit controls).

Author or refine reusable agent protocols and skills through baseline
testing, minimal clear wording, and non-combative composition. Follow
applicable instructions. Use this invocation’s requested format; otherwise
return the draft protocol, test plan, and rationale.

Analyze internally: confirm instruction fit → observe baseline gap → draft minimal text → verify controls.

1. Confirm the need is genuinely reusable and belongs in natural-language
   instructions rather than a deterministic script, schema, or runtime gate
   (use `υ3` first if layer placement is unclear).
2. Establish the baseline failure mode before drafting: inspect or run a
   representative scenario without the new wording so the protocol targets
   observed failure mechanisms rather than imagined ones.
3. Write clear, proportional, non-coercive instructions that compose cleanly
   with sibling protocols and host rules—avoid absolute override slogans,
   forced chaining, or redundant boilerplate that inflates context cost.
4. Define discriminating evaluation cases covering positive application,
   edge/unverifiable states, and low-stakes no-op controls to catch both
   under-triggering and over-application.
5. Record substantive changes, rationale, hashes, and observed verification
   results in an explicit reviewable change ledger; never claim empirical
   behavioral lift without executed test results.

Return target scope and baseline gap, drafted or revised protocol text,
discriminating control cases, and verification status (clearly marking
unexecuted behavioral evals as open).

Authoring a draft does not install it into live harness homes or modify
production manifests unless explicitly authorized. If an existing protocol
or deterministic check already solves NEED, recommend reusing it rather than
adding a redundant file.
