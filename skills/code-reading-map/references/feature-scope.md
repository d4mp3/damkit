# Mapping one feature

A feature map answers how exactly one behaviour works: from every trigger to every effect, failure
paths included, in the order things happen. Its paths cross modules, and nothing is cut at a
module's boundary.

## File and scope

- The argument names a behaviour, what a user or the system does ("GeoPackage export", "password
  reset", "nightly parcel sync"), not where code lives. When it could also be a module, ask.
- Write to `docs/reading-map-<feature>.md`, `<feature>` in kebab case from the glossary's name for
  it (`geopackage-export`). If a module map already holds that name, append `-feature`.
- The `Scope` line is `feature: <the behaviour in one sentence>`. A run updates only the map with
  the same scope.
- If `docs/reading-map.md` exists, reuse its summary, entry points and domain data: the feature's
  entry points are usually a subset of its inventory. Open each one again before you use it.

## Step 1: recon becomes collecting the feature's names

Keep the system to 2–3 sentences. Then gather the words the code uses for this feature; they
are the search terms for step 2:

- the glossary term and its synonyms in `GLOSSARY.md`, the ADRs that mention it;
- UI copy, route names, task and command names, the feature flag that switches it;
- the commits that built or changed it: `git log --oneline -i -E --grep '<term>|<synonym>' | head -20`,
  then `git show --stat <sha>` for the files each one touched.

Done when you have the search terms and the candidate files from history.

## Step 2: the feature's entry points

Search every entry-point type from the skill's step 2 for those terms: routes and views, the UI
element that starts it, tasks and schedules, consumers and webhooks, commands, admin actions,
signals on its entities, settings and flags. Sort each candidate:

- **In:** it starts or continues the behaviour.
- **Adjacent:** it shares code or data but does another job (an import that writes the table the
  export reads). Name it with the reason; don't trace it.

Follow the chain too: what a slice enqueues, emits or schedules is the next entry point, even if
no search term matched it. Write both lists in the map's **Feature scope** with a one-line reason
each. Where the feature ends is the user's notion: when a large part could go either way (the
admin re-run of an export), ask before tracing it.

## Step 3: domain data

Read only the entities the feature's slices touch. Pick the **main entity**, the one whose state
the feature moves forward (`Export`, `PasswordResetToken`). Find every assignment of its state
field (`git grep -n '<field> *=' `, the ORM's `update(<field>=`) and build its lifecycle: state,
where it is set, by which slice.

## Step 4: slices

- Trace each slice end to end, across modules. `slice-tracer` gets no boundary; give it the main
  entity and its state field, so it reports every step that changes them.
- Every slice ends with **Leads to**: the task it enqueues, the event it emits, the record a later
  job picks up. A hand-over through polling or a shared table can't be followed as a call: mark
  it `⚠ unverified` and name the job that reads it.
- Trace the main failure path of each slice: retries, the error state, what the user sees, any
  compensation. A map without it answers half of "how exactly does it work".

## Step 5: order

In the order things happen: the first trigger, then each slice it leads to. Mark branches that
can run in parallel or arrive in either order (a webhook racing a poll). The one-hour path is
the happy path from the first trigger to the last effect.

## Map sections

A feature map calls its summary "The feature in brief" and adds, after it:

- **Feature scope**: the In and Adjacent lists from step 2.
- **Flow**: the chain of slices as numbered steps (`1. POST /exports (slice 1) → enqueues
  build_export (slice 2) → …`); a Mermaid `sequenceDiagram` instead when more than three actors take part.
- **Lifecycle** of the main entity: a table of state, set at `path:line`, slice.

It replaces **Hotspots** with **History**: the commits from step 1 that built or changed the feature.

## Step 6: updating

- Diff the files of the map's slices: `git diff --stat <sha>..HEAD -- <files in the slices>`.
- Re-run the search for the terms from step 1 in full: a new trigger can appear anywhere. A new
  match goes to Feature scope as **New**, In or Adjacent.
