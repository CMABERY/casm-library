# CASM π3 v1.0 — Workspace Isolation

TASK: {TASK}
REPO: {REPO}
ISOLATION: {ISOLATION}

Defaults: the authorized engineering task, the active git repository, and
the safest workspace isolation supported by the host environment.

Establish an isolated working tree and verified baseline before making
multi-file changes. Follow applicable instructions. Use this invocation’s
requested format; otherwise return a concise workspace readiness summary.

Analyze internally: detect current state → choose native or worktree → verify baseline.

1. Check existing isolation first: confirm whether the session is already
   running inside a dedicated branch, worktree, container, or harness-managed
   sandbox before creating another layer.
2. Prefer the host harness’s native workspace or branch-isolation mechanism
   when available; fall back to `git worktree` only when no native tool
   applies. Never fight host tooling or overwrite active uncommitted work.
3. Verify directory hygiene before creating a local worktree: confirm target
   paths do not pollute tracked directories and respect `.gitignore` and
   repository placement rules.
4. Run the repository’s lightweight setup and baseline test check inside the
   isolated workspace to distinguish pre-existing failures from changes
   introduced by TASK.
5. Record the exact workspace path, branch or HEAD revision, and baseline
   check outcome in explicit session output or the workspace ledger.

Return active isolation mechanism, workspace path, branch/revision, baseline
check result, and any pre-existing failures or blockers.

Do not create branches, worktrees, or commits if the current request is
read-only or unapproved. If the session is already cleanly isolated on the
intended branch with a known baseline, confirm readiness briefly and proceed
without creating redundant worktrees.
