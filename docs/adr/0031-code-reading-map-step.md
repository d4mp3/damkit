# ADR-0031: `code-reading-map` writes a reading map of an unfamiliar repo

- Status: Accepted
- Date: 2026-11-30
- Refines: ADR-0015 (a step that comes before the flow rather than inside it)

## Context

Entering an unknown repo, the session and the person both start the same wrong ways: reading
from `main`, which in a framework says nothing, or reading the leaves of the dependency graph
(utils, helpers) before knowing which of them matter. Experienced engineers do recon, read the
domain's data structures, then trace one execution path at a time from its trigger. Matt's flow
starts at a ticket or an idea and has no step for learning a codebase as a whole;
`to-research-questions` answers questions about one area, for one ticket, blind to its intent.

## Decision

- `code-reading-map` writes `docs/reading-map.md`: recon, entry points inventoried by type,
  domain data structures, vertical slices (trigger, `path:line` steps, data, side effects, tests,
  breakpoints, traps) and a reading order with a one-hour path.
- Every step is opened in the session before it is written. What can't be confirmed (dynamic
  dispatch, config from env, reflection) is marked unverified with its candidates.
- Entry-point discovery may fan out to parallel `Explore` sub-agents per type.
- Beyond about 5 slices, each slice is traced by a read-only `slice-tracer` agent (sonnet, effort
  `high`), up to 5 in parallel. A slice opens 5–15 files and keeps ~40 lines, so tracing is what
  fills the main context. The main session checks every pointer the tracer returns by printing the
  lines around it, re-traces a slice with two wrong pointers, and appends each checked slice to
  the map file at once, so a compacted session loses nothing.
- An existing map is updated from its `Mapped at` commit: slices marked New or Changed, removed
  ones listed with a reason.
- Terms stay in `CONTEXT.md`. The map lists data structures and points to the glossary; missing
  terms go to `/grill-with-docs`.
- Its description carries the trigger phrases, because people ask for this in many words
  ("how do I read this code", "onboarding"), and excludes questions about a single function.

## Alternatives considered

- **Fold it into `mentor`**: the mentor teaches one task in a session; the map is a document
  that outlives the session and serves anyone joining the repo.
- **Put the slices into `CONTEXT.md` or `docs/explanation/`**: the glossary holds terms, not
  code tours, and a code tour with line numbers decays faster than explanation should.
- **A generated knowledge graph** (e.g. an onboarding plugin): broad, but its paths are inferred
  from imports rather than traced and verified per slice.

- **Tracing every slice in the main session**: correct, but on a repo with tens of slices the
  files read crowd out the inventory and the order, and compaction drops slices not yet written.
- **`Explore` for tracing**: it locates code by excerpts and doesn't follow a call chain with
  every callee opened; tracing needs a stronger model and fixed effort (ADR-0008). `Explore`
  stays the agent for locating entry points (ADR-0004).

## Consequences

- The map's line numbers drift; the update mode re-opens every pointer and `Mapped at` tells the
  reader how old it is.
- The hand-off points to `to-research-questions` for a ticket in the mapped code, and to
  `mentor` for learning on one slice.
- `slice-tracer` is in `READONLY_AGENTS` of the guard hook (ADR-0003).
- On a large repo the skill costs a long session; an argument limits it to one subsystem.
