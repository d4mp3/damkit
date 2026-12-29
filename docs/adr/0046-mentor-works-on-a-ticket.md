# ADR-0046: The mentor can work on a ticket in place of `/implement`

- Status: Accepted (refines [ADR-0013](0013-process-belongs-to-matt-pocock-skills.md))
- Date: 2026-12-29

## Context

I want to learn while building a project: design it with `/grill-with-docs`, `/to-spec` and `/to-tickets`,
then use each ticket as learning material. `/implement` writes all of the code, which leaves only a diff to
read. `mentor` knew nothing about tickets: no acceptance criteria, seams, tests, commits or review, and it
wrote `LEARNING.md` without ever reading it. A ticket is also too large a step for someone learning, and
splitting work into tasks is itself a skill that ready-made tickets take away.

## Decision

- `mentor` gets a ticket mode that takes the place of `/implement` for that ticket. Its input is a
  ticket from `/to-tickets`, and its output goes to the usual checks and `/code-review`.
- The user splits the ticket into 2–5 tasks by behavior and Claude reviews the split. The list lives in the
  conversation, and progress in the commits, never in the tracker.
- Claude writes the failing test first and the user the code that passes it. The user takes over the tests
  once they no longer need hints.
- A `TODO(human)` stub passes lint and types, because the `Stop` check hook would otherwise push Claude to
  write the user's part.
- `mentor` reads `LEARNING.md` and `## Learning goals` at the start.
- Tickets without a new concept still go through `/implement`.

## Alternatives considered

- **Tasks as sub-tickets in the tracker**: a second planning level that competes with `/to-tickets` and
  goes stale after the first task.
- **Claude splits the ticket**: faster, but it takes away the part worth practising.
- **`/implement` first, then an explanation of the diff**: reading a finished solution feels like
  understanding, but doesn't show whether the user could write it.
- **A separate skill**: a second description with the same triggers as `mentor`.

## Consequences

- A ticket takes several times longer than with `/implement`, so the user has to choose which ones are worth it.
- Without Matt's skills the ticket mode loses the seams and `tdd`; the plain recipe still works.
