# ADR-0033: `code-reading-map` traces one feature end to end

- Status: Accepted
- Date: 2026-11-30
- Refines: ADR-0032 (a third scope next to the repo and the module)

## Context

"How exactly does the GeoPackage export work?" is a question about a behaviour, not a place.
Given to the module scope, the name resolves to a directory: the whole `export/` module gets
mapped, or the paths of the feature that run in other modules (the view, the task, the mail) are
cut down to one boundary step each, which are the parts the question asks about. The module and
repo maps order slices from simplest to most complex, while a feature is read in the order
things happen, and its failure path is half the answer. A plain "how does X work?" in chat
didn't load the skill at all, which is right for a quick answer but leaves no verified walkthrough.

## Decision

- A behaviour as the argument selects the **feature** scope, written to
  `docs/reading-map-<feature>.md`. The skill says which scope it picked and asks when the
  argument could be a module as well.
- The feature's names (glossary, UI copy, route and task names, flags, the commits that built it)
  are the search terms for its entry points. Every candidate is listed as **In** or **Adjacent**
  with a reason, because where a feature ends is the user's notion; an unclear large part is
  asked about before tracing.
- Slices are traced end to end across modules, each with its failure path and what it **leads
  to**. The map adds a Flow of the chain and the Lifecycle of the main entity, orders slices by
  when they happen, and lists the feature's commits instead of hotspots.
- The description triggers on asking for a map or walkthrough of a feature, not on a plain "how
  does X work?": a chat answer settles most of those, and a cited answer file is Matt's `/research`.
- `On failure` and `Leads to` become slice fields in every scope.

## Alternatives considered

- **Module scope with the boundary switched off**: no cut, but the entry points would still be
  searched by path, and a feature's trigger often lives outside every path it names.
- **A separate skill for features**: steps 4–7 are shared, and a second "how does X work"
  description would compete with `/research` and with chat answers on every turn.
- **Leave it to `/research`**: it answers the question in prose with citations; it doesn't give
  a step-by-step path with breakpoints for reading the code yourself.

## Consequences

- A repo can hold the repo map, module maps and feature maps; each run updates only the map whose
  `Scope` line matches, and a name taken by a module map gets a `-feature` suffix.
- An update re-runs the search for the feature's terms in full, since a new trigger can appear anywhere.
- The workflow index separates the three asks: an answer (chat or `/research`), a feature to read
  yourself, a module or repo to learn.
