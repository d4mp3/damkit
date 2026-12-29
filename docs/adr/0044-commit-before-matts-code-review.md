# ADR-0044: Commit before `/code-review`, and call Matt's by its full name

- Status: Accepted (refines [ADR-0019](0019-setup-damkit-writes-project-claude-md.md))
- Date: 2026-12-29

## Context

Matt's `/implement` reviews first and commits last, but his `/code-review` reads `git diff <fixed-point>...HEAD`,
which leaves uncommitted work out. Claude Code also ships a `/code-review` of its own that hunts bugs and
has no Standards or Spec axis. Installed as a plugin, Matt's skill is `mattpocock-skills:code-review`. The
documentation doesn't say which one a call to plain `code-review` starts, and the bundled one is the likely answer.

## Decision

- The `CLAUDE.md` template has Claude commit on the branch before the review, use the commit the work started
  from as the fixed point, and put fixes in a follow-up commit.
- The template tells Claude to call `mattpocock-skills:code-review` when the skill list has it.
- `review-changes` says so when the review before it had no Standards and Spec sections.
- The docs keep the short `/code-review` and explain once which skill it is.

## Alternatives considered

- **Editing Matt's skills**: they update from upstream (ADR-0013).
- **A damkit skill that wraps his review**: competes for the same trigger.
- **Denying the bundled skill in the project settings**: in a project where Matt's copy replaces it, the
  same rule could block his.

## Consequences

- These are instructions to the model, not enforced rules.
- The branch history shows the review's fixes as commits of their own.
