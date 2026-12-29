# ADR-0043: `check.sh` checks the whole turn, commits included

- Status: Accepted (refines [ADR-0025](0025-check-hooks-ship-as-scripts.md) and [ADR-0036](0036-guard-checks-against-weakening.md))
- Date: 2026-12-29

## Context

`check.sh` compared the working tree with the last commit. `/implement` commits before its turn ends, so the
`Stop` hook found a clean tree: a `pytest.mark.skip` blocked the turn uncommitted and passed once committed.

## Decision

- A new `UserPromptSubmit` hook, `turn-start.sh`, records the commit the turn starts from in
  `.git/damkit-turn-base-<session>`. `check.sh` compares with it and removes it when the turn ends.
- An open turn keeps its start: `UserPromptSubmit` also fires in the middle of work, e.g. when a background
  subagent reports.
- Commits already on the remote's default branch don't count, so a pull doesn't blame Claude for others' code.
- Without a record, `check.sh` checks only uncommitted changes, as before.
- What remains after the repair cycle, a weakening included, goes to the user, because it may be committed.

## Alternatives considered

- **Compare with the default branch**: every turn on a long branch would check all of it again, people's
  commits included.
- **Record the commit at the end of the previous turn**: misses the first turn of a session and counts
  commits people make between turns.
- **Block `git commit` until the checks pass**: that is pre-commit's job, and workers commit in small steps.

## Consequences

- A turn that rewrites history or switches branches is compared from the common ancestor.
- An interrupted turn has no `Stop`, so the next one in that session also covers its commits.
- Projects set up earlier update three scripts by hand and register the new hook.
