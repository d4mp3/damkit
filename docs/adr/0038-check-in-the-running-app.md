# ADR-0038: The flow checks a change in the running app with the built-in `/verify`

- Status: Accepted (refines [ADR-0019](0019-setup-damkit-writes-project-claude-md.md))
- Date: 2026-12-29

## Context

After `/implement`, the final test run proves that the tests pass and the reviewers read the diff. Only
`building-ui` and `frontend-reviewer` look at the running app, and only at the UI. A broken API flow, a
migration that doesn't apply to a real database or a side effect on a neighboring flow could reach the
commit with everything green. Matt's flow has no step for this either.

Claude Code ships `/verify` (builds and runs the app to confirm a change) and `/run-skill-generator`
(records how to start the project in `.claude/skills/run-<name>/`). A recipe that `/verify` records in
the project's `.claude/skills/verify/` replaces the bundled skill, and Claude Code then asks for it before
each commit that touches more than docs or tests.

## Decision

- The main flow gets a step between the final test run and `/code-review`: `/verify` on the changed flow and
  one neighboring flow, with a report that names what was not checked, and a stop after three failed
  attempts at the same problem.
- The rules live in the `## Workflow` section of the `CLAUDE.md` template, where `/implement` sees them. How
  to start the app stays in the project, recorded by `/run-skill-generator`.
- After parallel tickets the step runs once, on the merged diff, not in each worker.
- The hooks don't change.

## Alternatives considered

- **A damkit skill for verification**: competes with `/verify` for the same trigger, costs a description
  in every session and would still need the project's recipe.
- **An asset with a `verify` recipe**: starting the app differs per project, and a tool generates it.
- **Running it from the `Stop` hook**: starts the app at the end of every turn, and a script can't judge
  whether a flow works.
- **`test-runner` doing it**: the read-only guard blocks what starting an app often needs, such as
  `compose up`.

## Consequences

- The step is an instruction, not a gate: Claude can skip it, and CI stays the enforced check.
- Whether Claude may start the bundled `/verify` itself isn't documented, so the template has it ask
  the user when it can't.
- Changes take longer to finish, so the docs say when to skip the step.
- Projects set up earlier need the new `## Workflow` line copied in.
- Verifying inside workers would need separate ports and databases per worktree, which is left open.
