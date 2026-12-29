# ADR-0037: Skills that only the user starts leave the context

- Status: Accepted (refines [ADR-0015](0015-qrspi-steps-extend-matts-flow.md), [ADR-0029](0029-split-pr-step.md) and [ADR-0031](0031-code-reading-map-step.md))
- Date: 2026-12-29

## Context

The descriptions of damkit's skills and agents are loaded into every session, about 3.7k tokens.
`skillOverrides` doesn't work for skills of marketplace plugins, so a user can't switch single ones
off. Some of these skills are only ever started by hand, and their descriptions buy nothing.
`disable-model-invocation: true` takes a description out of the context and leaves the slash command
working, but Claude can then no longer start the skill, and agents can't preload it.

## Decision

- `split-pr`, `to-research-questions`, `to-design-discussion` and `knowledge-session` get
  `disable-model-invocation: true`, like `ask`, `merge-stack` and `setup-damkit` before them.
- The `CLAUDE.md` template tells Claude to suggest the two QRSPI commands to the user instead of
  starting them.
- `review-changes` stays model-invoked, because the template has Claude run it after `/code-review`.
  `review-standards` and the knowledge skills stay as they are: agents preload some of them, and
  the rest are useful only if Claude reaches for them itself.
- `mentor` and `code-reading-map` stay model-invoked, because people ask for them in their own words.
  The description of `code-reading-map` keeps a few trigger phrases, in English only: the model
  matches a request in another language to them.
- Agents have no such flag, so the four longest agent descriptions are shortened.

## Alternatives considered

- **The flag on every process skill**: saves a little more, but breaks the Risk axis step and
  "teach me…".
- **Splitting damkit into several plugins**: users could leave out whole groups, at the price of
  several versions and cross-plugin references.
- **Leaving it to the user's settings**: `skillOverrides` doesn't reach plugin skills.

## Consequences

- Asking for one of the four skills in plain words no longer starts it; the user types the command.
- Projects set up earlier keep the old `## Workflow` text until it is updated. There Claude may try
  to start a QRSPI step and can't.
- A new skill needs a decision: does Claude ever start it, or does an agent preload it? If neither,
  it gets the flag.
