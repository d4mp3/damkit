# ADR-0041: Setup offers to run the tests in a pre-push hook

- Status: Accepted (refines [ADR-0040](0040-setup-offers-pre-commit.md))
- Date: 2026-12-29

## Context

Nothing on the developer's machine enforces the tests. The `Stop` hook leaves them out because it runs at
every turn's end, the pre-commit config because workers commit in small steps, and the final run is an
instruction Claude can skip. The first enforced run is CI, after the push.

## Decision

- `setup-damkit` offers a `pre-push` hook in `.pre-commit-config.yaml`, as a choice separate from the checks
  on commit. It runs the project's own test command, or a fast subset the project already has.
- It is offered only when the repo has tests and they take about a minute or less.
- It may be added to an existing pre-commit config, without changing the other hooks. Other mechanisms
  (lefthook, husky) are left alone.

## Alternatives considered

- **Tests in the `Stop` hook**: they would run at the end of every turn with uncommitted changes.
- **Tests on commit**: each small commit would wait for them.
- **A Claude Code hook on `git push`**: covers only Claude, not people.
- **A separate skill**: setup already reads the commands and the git hooks, and can be run again.

## Consequences

- The hook tests the working tree, not the pushed commits, and runs once per pushed branch, which makes
  pushing a stack slower. CI remains the check of what was pushed.
- Tests that need a service block the push when it is down.
