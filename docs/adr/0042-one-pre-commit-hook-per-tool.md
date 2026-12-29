# ADR-0042: One pre-commit hook per tool, and setup offers to split aggregate scripts

- Status: Accepted (refines [ADR-0040](0040-setup-offers-pre-commit.md))
- Date: 2026-12-29

## Context

A project had a single pre-commit hook calling its own `scripts/check.sh`: dependency sync, format, lint,
import rules, types and tests that need PostgreSQL. Every commit waited for all of it, and the hook's name
didn't say what failed. The name also invites confusion with damkit's `.claude/hooks/check.sh`. The
instructions showed one hook per tool but didn't rule out a script, and ADR-0040 leaves existing hooks alone.

## Decision

- A generated pre-commit config has one hook per tool. It never calls an aggregate script or damkit's `check.sh`.
- When an existing pre-commit hook calls a script that runs several checks, setup offers to split it and
  changes the config only on a yes. The script stays, because CI or people may call it.
- Other existing hooks and other mechanisms (lefthook, husky) are still left alone.

## Alternatives considered

- **Leaving existing aggregate hooks alone**: the rule would then only help projects without pre-commit.
- **Splitting without asking**: moving tests from commit to push changes the team's gate.
- **Reusing damkit's `check.sh` in pre-commit**: it checks the working tree, not the staged files, and
  reports a weakening only once.

## Consequences

- The list of checks can exist twice, in the script and in the pre-commit config, until the project
  retires the script.
- Moving tests to push means a commit can hold failing tests.
