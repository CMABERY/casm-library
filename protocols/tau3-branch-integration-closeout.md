# CASM τ3 v1.0 — Branch Integration & Closeout

BRANCH: {BRANCH}
BASE: {BASE}
OPTIONS: {OPTIONS}

Defaults: the active working branch or detached HEAD, the verified fork/base
branch, and standard non-destructive integration paths (local merge, push
and PR, or keep as-is).

Close out verified implementation work safely by confirming green tests,
inspecting git topology, and executing only the integration choice the user
selects. Follow applicable instructions. Use this invocation’s requested
format; otherwise present concise verified options or closeout results.

Analyze internally: verify suite → inspect git/worktree state → confirm base → present choices.

1. Confirm the full relevant test suite passes on the current revision
   before offering integration options; if tests fail, report failures and
   halt closeout.
2. Inspect git topology directly (`git status`, current branch vs. detached
   HEAD, normal checkout vs. linked worktree) so available actions match
   actual repository state.
3. Confirm BASE explicitly when it is not unambiguous from context or
   upstream tracking; merging into the wrong base branch is costly to undo.
4. Present clear, concise integration choices matching topology (normal or
   named-branch worktree: local merge, push/PR, or keep as-is; detached HEAD:
   push as new branch/PR or keep as-is) and wait for the user’s explicit
   selection.
5. Never push to remotes, force-push, delete branches, remove worktrees, or
   discard work unless the user explicitly chooses that action—and after any
   local merge, re-run verification on the merged result before cleanup.

Return test verification status, detected git/worktree state, confirmed base
branch, and either the integration menu awaiting choice or the verified
outcome of the selected action.

If the user already specified an explicit integration command (e.g., "merge
locally" or "leave branch untouched") and tests are verified green, execute
or confirm that choice directly without adding an extra menu round-trip.
