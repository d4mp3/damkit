# ADR-0036: The project settings and `check.sh` guard the checks against being weakened

- Status: Accepted (refines [ADR-0024](0024-setup-writes-project-settings.md) and [ADR-0025](0025-check-hooks-ship-as-scripts.md))
- Date: 2026-12-29

## Context

The `Stop` hook sends Claude back on red lint and type checks. The cheapest way back to green is
often to change the check rather than the code: a `skip`, a `# noqa`, a deleted test, a rule turned
off, or an edit to `check.sh` itself. Harness write-ups such as LogRocket's "Build a Claude Code
harness with hooks and tests" guard the files that define the checks and bound the repair loop with
`stop_hook_active`. `check.sh` discarded its input and relied on Claude Code's own limit on
consecutive blocks.

## Decision

- The settings template denies `Edit(./.claude/hooks/**)` and asks before editing
  `.github/workflows/**`, `.gitlab-ci.yml` and `.pre-commit-config.yaml`. Setup copies the hooks before
  writing the settings, and never works around the rule to update them.
- Test files and lint/type config stay editable. `check.sh` gains a `weakening` check that lists, from
  the changes since the last commit, added skip/silence markers, added `ignore`/`disable`/`off`
  settings in lint, type and test config, and a net loss of test functions. Each finding is reported to
  Claude once (state in `.git/damkit-weakening-reported`): it reverts it or justifies it in its answer.
- `check.sh` reads `stop_hook_active`. After one repair cycle, remaining lint and type errors no longer
  block: the user sees them in a `systemMessage`.
- `code-reviewer` reports a change that makes an existing test weaker as a regression.
- CODEOWNERS and required checks are documented for the user, not written by setup.

## Alternatives considered

- **A `PreToolUse` guard script on `Edit|Write` with a path list**, as in the article: does what the
  `Edit` rules do with more code to maintain.
- **Deny edits to tests or CI config**: blocks writing tests and the `ci-pipelines` skill.
- **Block on every weakening, every stop**: a justified `noqa` would block every later turn until
  the commit.
- **Keep relying on Claude Code's built-in loop limit**: several failed attempts before the turn ends,
  and the user isn't told what is left.

## Consequences

- Text matching catches markers, not intent: a loosened assertion passes the hook and is left to
  `code-reviewer`. Config matching has false positives (a rule set to `false` that tightens), which
  cost one justification.
- `Edit` rules don't stop writes through Bash unless the sandbox is on; CI and CODEOWNERS remain the
  guard Claude can't reach.
- Updating a project's hooks is a manual copy.
