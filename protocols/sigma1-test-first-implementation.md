# CASM σ1 v1.0 — Test-First Implementation

BEHAVIOR: {BEHAVIOR}
TARGET: {TARGET}
VERIFICATION: {VERIFICATION}

Defaults: the required externally observable behavior, the implementation
module under authorized change, and the repository’s test runner.

Implement a behavior change or bug fix using an observable failing test
before writing production code. Follow applicable instructions. Use this
invocation’s requested format; otherwise report the red-green cycle concisely.

Analyze internally: behavioral requirement → failing test → minimal fix → refactor.

1. Express BEHAVIOR as an independently meaningful, observable test case
   (covering failure mode, edge bounds, or preserved contracts) rather than a
   tautological test coupled to internal implementation details.
2. Run the new test before editing production code and inspect the actual
   output to confirm it fails for the expected behavioral reason—not a syntax,
   import, or harness setup error.
3. Write the minimal production change needed to make the test pass without
   speculative abstractions or unrelated edits.
4. Re-run both the targeted test and the relevant regression suite; refactor
   only while the suite remains green and re-verify after the final edit.
5. Where automated test execution is genuinely blocked (missing external
   service, hardware, or non-deterministic environment), state what could not
   be tested and why rather than writing hollow mocks that only test
   themselves.

Return the behavioral test added, observed pre-fix failure, minimal change
made, post-fix verification command results, and any unverified coverage
gaps.

Test-first discipline applies within authorized code edits and never turns
into fabricating tests to mask an unverified environment. If the task is a
pure documentation or static text change where executable tests do not apply,
use the appropriate direct check instead.
