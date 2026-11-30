# ADR-0034: The reading map holds its run's state, a session traces a bounded number of slices

- Status: Accepted
- Date: 2026-11-30
- Refines: ADR-0031 (how a long run protects the main context)

## Context

Delegating tracing to `slice-tracer` keeps the files a slice opens out of the main session, but
not the slice itself: each report (~60 lines) and the code printed to check its pointers stay in
the context until it is compacted. A repo with 40 slices puts thousands of lines into one session.
The instruction to "keep only the row" couldn't be followed, since a model can't drop tool results
from its context. A run also couldn't be resumed: the header and inventory were written only at the
end, so a session cleared halfway left a map without `Mapped at` that the next run had no rule for.

## Decision

- The map file is the run's state. After the domain data is read, the skill writes the skeleton:
  header with `Status: in progress (N of M slices traced)`, entry points with every slice
  `pending`. Each checked slice is appended and its row set to its number.
- A run that finds its scope's map `in progress` or `updating` resumes from the `pending` and
  `stale` rows, reading only the header, the inventory and the domain data. If `HEAD` moved, rows
  whose slices point to changed files become `stale`.
- A session traces at most 10 slices, or the number the user gives, then stops and tells the user
  to `/clear` and run the same command. Ordering and the one-hour path are done by the session
  that traces the last slice, from a `grep` outline of the slices.
- Pointers are checked by `scripts/check_pointers.py`, which prints only pointers whose file, line
  or name doesn't match the code (with the line where the name is now) and the `⚠` steps. By hand
  the session reads only the `⚠` candidates and one hand-over per slice that isn't a plain call.
- Updates use the same machinery: changed slices become `stale`, and the checker over the whole
  map finds drifted pointers in the slices kept.

## Alternatives considered

- **Rely on auto-compaction**: it keeps the session alive, but decides on its own what to drop,
  and the run still has no resume point.
- **Let `slice-tracer` write its slice to the file**: the report would never enter the main
  context, but the tracer would no longer be read-only (ADR-0003), and the main session would
  check slices it hasn't seen.
- **Check pointers by printing code around each step**: it also checks the hand-over to the next
  step, but costs about seven lines per step; the script covers file, line and name, and the
  hand-overs a name check can't judge are still read by hand.
- **Budget by context percentage**: the model doesn't see its own context usage reliably; a count
  of slices is predictable.

## Consequences

- A large repo takes several sessions; each one's context is bounded by the budget, not by the repo.
- The map template's pointer format is now a contract with the script: a pointer written in
  another form goes unchecked. `slice-tracer` is told the exact form.
- The script has tests: `python3 skills/code-reading-map/scripts/test_check_pointers.py`.
