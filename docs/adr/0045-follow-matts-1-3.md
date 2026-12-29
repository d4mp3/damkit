# ADR-0045: Workers serve `/implement-spec`, and the glossary is `GLOSSARY.md`

- Status: Accepted (refines [ADR-0013](0013-process-belongs-to-matt-pocock-skills.md) and [ADR-0024](0024-setup-writes-project-settings.md))
- Date: 2026-12-29

## Context

Version 1.3 of Matt's skills ships `/implement-spec`, which runs implementer subagents over the ticket graph
and collects their work on an integration branch, and renames `CONTEXT.md` to `GLOSSARY.md`. damkit
mentioned neither. `implementation-worker` fits the implementer role, but was forbidden to merge the
integration branch into its own, which the skill requires. The skill also has implementers reset onto
that branch, while the project settings deny `git reset --hard`. Subagent worktrees start from the remote's
default branch, so later tickets missed the ones merged locally before them.

## Decision

- The `CLAUDE.md` template names `implementation-worker` as the implementer of `/implement-spec`, and adds the
  final run, `/verify` and the Risk axis on the integration branch.
- The worker fast-forwards its fresh worktree to the branch named in the brief, or reports `blocked`. It never
  resets. It may merge that branch into its own when the brief asks for it.
- The project settings set `worktree.baseRef` to `"head"`.
- damkit reads and names only `GLOSSARY.md`. Setup suggests `git mv` to a project with the old name.

## Alternatives considered

- **Allowing `git reset --hard`**: it discards uncommitted work, and a fresh worktree doesn't need it.
- **A separate worker for `/implement-spec`**: the same role with one line of difference.
- **Reading both glossary names**: Matt's skills would still write to the new file, so terms would split.

## Consequences

- damkit's glossary pointers expect Matt's skills 1.3 or newer.
- With `"head"`, a worktree also starts from local commits that aren't pushed, or from the wrong branch if the
  main session has one checked out. The worker's check of the named branch catches the second case.
