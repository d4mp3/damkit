# ADR-0032: `code-reading-map` maps one module into its own file

- Status: Accepted
- Date: 2026-11-30
- Refines: ADR-0031 (the reading map gets a module scope)

## Context

`code-reading-map` took a path as an argument, but the process was written for a whole repo.
Run on one module it went wrong in four ways. It wrote to `docs/reading-map.md`, so its update
mode treated the repo map as its own and moved every slice outside the module to "Removed",
along with the reader's notes. It looked for routes, commands and consumers in the module, and a
domain or library module has none: it is called, not triggered, so it got few slices or none.
Hotspots came from the whole repo's history. And `slice-tracer` followed each path to its effect
far outside the module, which filled the map with the rest of the system.

## Decision

- With a path or a module name as the argument, the map goes to `docs/reading-map-<module>.md`.
  A run updates only the map with its own scope, and a module run never edits the repo map.
- A module's entry points are the ones registered in it plus its interface called from outside.
  Outside callers come from the language server (`findReferences`, `incomingCalls` on the module's
  public symbols) where one covers the language, from `git grep` for imports otherwise, and always
  from `git grep` for the string references a framework resolves, which no language server sees. A **Boundary** section lists both directions: outside callers and what the module
  calls outside itself.
- Recon of the system shrinks to 2–3 sentences, or reuses the repo map when one exists. Hotspots
  are limited to the module's paths.
- Slices start at an outside trigger, but only the steps inside the module are traced in full:
  one step where the path enters, one for each exit. `slice-tracer` gets the module's paths as its
  boundary.
- The module variant of each step lives in the skill's `references/module-scope.md`, so the
  repo-wide path in `SKILL.md` stays short.

## Alternatives considered

- **Module slices as a section of the repo map**: one file, but a module run would rewrite a
  file it only partly re-traced, and the update mode couldn't tell a removed slice from one out of scope.
- **A separate skill for modules**: steps 4–7 are identical, and two descriptions with "map" in
  them would compete for the same requests.
- **Trace slices to their effect even outside the module**: complete paths, but the map then
  describes the systems around the module more than the module itself.

## Consequences

- A repo can hold one repo map and any number of module maps; a module map links to the repo map
  when it exists, the repo map doesn't list the module maps.
- The outside-callers search runs in full on every update, because a new caller can appear
  anywhere in the repo.
- The workflow's situation index has a row for one module, so `ask` routes module questions to
  the same workflow.
