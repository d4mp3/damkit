# ADR-0040: Setup offers a pre-commit config that belongs to the project

- Status: Accepted (refines [ADR-0025](0025-check-hooks-ship-as-scripts.md))
- Date: 2026-12-29

## Context

`check.sh` covers Claude's main session. It doesn't see commits made by people, nor those of
`implementation-worker`: a `Stop` hook doesn't run for subagents, and the workers commit as they go.
pre-commit covers both, but setup only guarded an existing config and never helped to create one.

## Decision

- `setup-damkit` checks whether the repo already has git hooks. If it has none but uses formatters or
  linters, it asks whether to add pre-commit and writes `.pre-commit-config.yaml` only on a yes.
- The config is generated from the project's tools as `repo: local` hooks, with no tests in it. The rules
  are in `skills/setup-damkit/references/pre-commit.md`.
- An existing mechanism (pre-commit, lefthook, husky) is left alone. The user runs `pre-commit install`.

## Alternatives considered

- **Git hooks shipped by the plugin**: they would miss everyone without damkit.
- **A config template in `assets/`**: every line depends on the project's tools and layout.
- **Remote ruff and mypy hooks**: the usual form, but with their own tool versions, which drift from the
  ones `check.sh` and CI use.
- **Always writing the config**: a new tool for the whole team is the user's decision.

## Consequences

- Local hooks need the project's environment installed, also in each new worktree.
- pre-commit can be skipped with `--no-verify` and works only after `pre-commit install`, so CI stays
  the enforced check.
