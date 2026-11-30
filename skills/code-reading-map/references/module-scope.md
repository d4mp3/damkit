# Mapping one module

A module map answers three questions: how the module works inside, who uses it, and what it
relies on. The rest of the system appears only at the module's boundary.

## File and scope

- Resolve the argument to concrete paths. A name ("billing", "the import pipeline") may match a
  package, an app, or several directories; when two candidates fit, ask which one.
- Write to `docs/reading-map-<module>.md`, `<module>` in kebab case from the module's path:
  `src/billing` → `billing`, `apps/geo/importers` → `geo-importers`.
- The `Scope` line lists the paths. A run updates only the map with the same scope: a module run
  never edits `docs/reading-map.md` or another module's map.
- If `docs/reading-map.md` exists, read its summary, entry points and domain data first: they
  replace most of the system recon. Link it from the module map's header.

## Step 1: recon

- **The system, briefly:** README and the dependency manifest, enough for 2–3 sentences on what the
  system is and where the module sits in it. Read deploy config only if the module owns a process
  (a worker, a `CronJob`, its own service).
- **The module:** its package docstring or README, its tree (`git ls-files <path> | cut -d/ -f1-4 | sort -u`),
  and its imports from outside itself, which name what it depends on.
- **Hotspots** of the module only:
  `git log --format=format: --name-only -- <path> | grep -v '^$' | sort | uniq -c | sort -rn | head -20`

Done when you can write 5–10 sentences: what the module is responsible for, what it depends on,
who uses it, and where its core is.

## Step 2: entry points and the boundary

A module is often called rather than triggered: a domain or library module has no routes of its
own. Its entry points are of two kinds:

1. **Registered in the module:** every type from step 2 of the skill, searched in its paths only.
2. **Called from outside:** the module's interface used by the rest of the repo. Where a language
   server covers the module's language, list its public symbols (`LSP` `documentSymbol` on each
   file that others import) and get their callers with `findReferences` or `incomingCalls`: exact
   and compact, with no import pattern to guess. Without a server, search the code outside the
   module for imports of it (`git grep -nE '<import pattern of the module>' -- . ':!<path>'`).
   Either way, also `git grep` the string references the framework resolves, which no language
   server sees: `include('<module>.urls')`, task names, DI tokens, signal senders, settings that
   list the module. Group the callers by the function or class of the module they use; each one
   used from outside is an entry point, with its callers.

Then list what the module calls **out of itself**: other modules, entities owned elsewhere,
external APIs, files, queues. Both directions go into the map's **Boundary** section.

A module with neither registered entry points nor outside callers is dead or loaded dynamically
(plugin discovery, `importlib`, entry-point groups): say so and list where you looked.

## Step 3: domain data

- **Own** entities: defined in the module. Read them as in the skill's step 3.
- **Foreign** entities: owned elsewhere, read or written by the module. Mark them with their
  owner's path, and read them only as far as the fields the module uses.

## Step 4: slices

- An entry point called from outside gets the most representative outside trigger that reaches
  it (a route, job or command). The other triggers go under **Covers**.
- Trace fully inside the module. Outside it, write one step where the path enters
  (`` `orders/services.py:88` → `place_order` `` calls `billing.charge`) and one step for each exit
  (`` `billing/gateway.py:30` → `Gateway.post` `` → effect outside the module), and stop there.
- Give `slice-tracer` the module's paths as its boundary.
- **Tests:** the module's own tests first, then tests outside it that exercise it.

## Step 6: updating

- Diff only the module and its callers: `git diff --stat <sha>..HEAD -- <paths> <callers under Boundary>`.
- Re-run the outside-callers search from step 2 in full: a new caller can appear anywhere in the repo.
