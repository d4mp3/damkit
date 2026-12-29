# ADR-0039: The final test run is a plain command, `test-runner` diagnoses failures

- Status: Accepted (refines [ADR-0013](0013-process-belongs-to-matt-pocock-skills.md))
- Date: 2026-12-29

## Context

The `CLAUDE.md` template delegated every final test, lint and type run to `test-runner`. The agent keeps
long logs out of the main context, but it starts from nothing: it reads its instructions, finds the
commands, runs them and writes a report. On a green run that buys a line the command itself prints
("212 passed"). Lint and types of the changed files have by then passed in the `Stop` hook as well.

## Decision

- Claude runs the final tests, linters and type checks itself, with quiet flags and only the end of the
  output, and fixes failures with an obvious cause.
- `test-runner` gets the failing command when many tests fail, the output doesn't show the cause, a test
  is flaky or CI is red. It looks for the shared cause of many failures first.
- The rule lives in the `## Workflow` section of the template and in the agent's description.

## Alternatives considered

- **Keep delegating every run**: the main context stays smallest, but each green run costs an agent.
- **Tests in the `Stop` hook**: no tokens when green, but the hook runs at the end of every turn with
  uncommitted changes, so a suite of minutes delays every answer.
- **Drop the agent**: long logs of a hard failure would land in the main context, where they cost
  tokens on every later turn.

## Consequences

- Whether a cause is obvious is Claude's judgment, so it will sometimes delegate too early or too late.
- The final run is still an instruction. CI remains the check that can't be skipped.
- Projects set up earlier keep delegating until their `## Workflow` line is replaced.
