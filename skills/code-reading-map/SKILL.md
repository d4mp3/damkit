---
name: "code-reading-map"
description: "Write a code reading map (docs/reading-map.md) for an unfamiliar repo: recon, entry points, domain data structures and verified vertical slices in reading order. Use for \"how do I read this code\", \"code map\", \"onboarding to this repo\", \"vertical slices\", \"where do I start reading\", \"jak czytać ten kod\", \"mapa kodu\", \"od czego zacząć czytanie projektu\". Not for questions about one function or file."
argument-hint: "[subsystem or path to limit the map to]"
---

# Code Reading Map

Write `docs/reading-map.md`: a guide that lets a person enter an unfamiliar codebase the way a
senior engineer does. Short recon first, then the domain's data structures, then one execution
path (**vertical slice**) at a time, from its trigger to its effect. Never read from `main` down
or from the leaves of the dependency graph up.

The reader follows the map step by step, with the code open next to it. Every step you write
is a claim they will act on, so every step is checked against the code before it goes in.

If `CONTEXT.md` exists, read it first and name things in its vocabulary. The map's domain section
lists data structures, not term definitions: the glossary stays in `CONTEXT.md`.

With an argument, map only that subsystem or path, and say so in the map's scope line.

## Process

### 1. Recon, without reading logic

Read only what describes the system, never function bodies:

- `README`, the docs index, `CLAUDE.md`/`AGENTS.md`.
- The directory tree, 2–3 levels (`git ls-files | cut -d/ -f1-3 | sort -u`, or `tree -L 3 -I node_modules`).
- The dependency manifest (`pyproject.toml`, `package.json`, `go.mod`, `Cargo.toml`, `pom.xml`…):
  framework, ORM, queue, scheduler and HTTP clients tell you which entry-point types to expect.
- Run and deploy config: `Dockerfile`, compose files, Kubernetes manifests or Helm charts,
  `Procfile`, CI workflows. A container's `CMD`, a compose service or a `CronJob` is an entry point.
- Git hotspots, ignoring lockfiles and generated files in the result:
  `git log --format=format: --name-only | grep -v '^$' | sort | uniq -c | sort -rn | head -20`

Done when you can write 5–10 sentences: what the system does, what it runs on, which processes
it starts, and where its core is (the hotspots that are neither config nor lockfiles).

### 2. Inventory the entry points by type

Go through every type below, not just "where is main". Skip a type only after you have looked
for it; record "none found" and where you looked.

- HTTP and RPC routes (REST, GraphQL, gRPC, WebSocket).
- CLI commands (management commands, console scripts, `bin/`, `Makefile` targets that run code).
- Queue and event consumers (Celery tasks, Kafka/RabbitMQ/SQS consumers, webhooks, pub/sub).
- Scheduled jobs (cron, Celery beat, Kubernetes `CronJob`, APScheduler, CI schedules).
- Framework signals and hooks (ORM signals, lifecycle hooks, middleware, plugin registration).
- Migrations and data fixtures.
- One-off scripts (`scripts/`, notebooks, ad hoc maintenance commands).
- UI entry points for a frontend: the router, top-level pages.

**Inversion of control.** In a framework (Django, Spring, FastAPI, Rails, NestJS, Express) the
formal `main` says nothing: the framework calls your code. The real entry points are in routing
tables, decorators that register handlers, DI container config and settings that list apps,
middleware or plugins. Find them where the framework registers them, and note the registration
site for every entry point. Where to look per framework:
[references/entry-points.md](references/entry-points.md).

In a large repo (roughly several hundred source files or more than one service), split discovery
across parallel **`Explore`** sub-agents, one per entry-point type, each returning a list of
`file:line` with the registration site. Their lists are leads, not facts: open each registration
site before it enters the inventory.

Done when every type above has either a list of entry points with `file:line` or "none found".

### 3. Read the domain's data structures

Models, schemas, types and the latest migrations: entities, their relations, the key fields
(identity, state, foreign keys, units, time zones, nullability). These are the only leaves of the
graph worth reading up front, because every slice touches them.

Skip helpers, utils and base classes until a slice leads you to them.

Done when you have a table of entities with `file:line`, relations and key fields.

### 4. Trace the vertical slices

One slice per entry point, or per group of near-identical ones (five CRUD routes on one viewset
are one slice; name the members). Find as many as the inventory supports; when one slice stands
for a group, say which entry points it covers.

For each slice, start at the registration site and follow the code as it runs: open each callee
before you write its step. Write the slice with the fields in
[references/map-template.md](references/map-template.md): trigger, numbered path of
`path:line → function`, data touched, side effects, tests, breakpoints, traps.

- **Verified, not guessed.** Every step was opened in this session. A path inferred from file or
  function names is not a step.
- **Uncertain is a valid answer.** Dynamic dispatch, a handler picked from env or config,
  reflection, a string-keyed registry, code outside the repo: write the step as
  `⚠ unverified: <why>` and the candidates you found, instead of picking one.
- **Traps** are what line-by-line reading won't show: decorators, middleware, signals fired by a
  save, transactions opened by the framework, retries, lazy loading, monkeypatching in settings.
- **Tests** are executable documentation of intent: find the tests that exercise the slice
  (by entry point, by fixture, by called function) and name the one to read first.

**Who traces.** Tracing reads far more than the map keeps: a slice opens 5–15 files and leaves
~40 lines. Up to about 5 slices, trace them here. Beyond that, dispatch one **`damkit:slice-tracer`**
per slice, up to 5 in parallel, and keep your context for checking and ordering. Give each only:
the entry point and its registration site, the members of its group, the domain data table, and
the path to `CONTEXT.md`. A tracer's report is a claim, not a fact:

1. **Check every pointer yourself.** Print a few lines around each step in one call
   (`sed -n '<l-2>,<l+4>p' <path>` per step) and confirm the named function is there and reaches
   the next step. This costs a fraction of the tracing.
2. One pointer wrong: re-check that slice step by step and fix it. Two wrong: trace it again here.
3. Treat its "Possible slices found on the way" as new leads for the inventory.

**Write as you go.** Append each checked slice to `docs/reading-map.md` right away and keep only
its row (number, name, trigger, status) in this session. A long run gets compacted; the file
doesn't.

Done when every entry point from step 2 is in a slice or listed under "Not traced" with a reason.

### 5. Order the slices

Sort from simplest and most representative to most complex. The first slice should show the
typical path through the layers with the fewest traps. Mark prerequisites: "read slice 2 before
5, it introduces the unit-of-work pattern". Put an **If you have one hour** path of 3 slices
at the top of the map.

### 6. Write or update the map

Complete `docs/reading-map.md` around the slices already in it: header, summary, entry points,
domain data, reading order. Use the language of the repo's docs and
[references/map-template.md](references/map-template.md). Terse and technical: steps, pointers
and reasons, no introductions.

**If the map exists**, update it instead of rewriting it:

1. Read the `Mapped at` commit in its header and run `git diff --stat <sha>..HEAD`.
2. Re-run steps 1–3 for what changed, then re-trace (with the same split between this session and
   tracers as in step 4) every slice whose files appear in the diff and every new entry point.
3. Check every pointer of the slices you keep unchanged the same way as a tracer's; line numbers drift.
4. Mark each slice in the reading order as **New**, **Changed** (one line on what changed) or
   keep it unmarked. Move removed slices to "Removed since <previous sha>" with the reason.
5. Keep the reader's own notes in the map: change only what the code changed.

Done when the file exists, its `Mapped at` is the current `HEAD`, and every pointer in it was
opened in this session.

### 7. Report

Tell the user the path, the number of slices, the one-hour path, and every `⚠ unverified` step.
Suggest how to use it:

- Read with a debugger: the breakpoints in each slice are the places to stop.
- A ticket in this code next: `/damkit:to-research-questions <ticket>`. The map tells you which
  areas the ticket touches; the blind research still answers its questions in a fresh session.
- Learning a technology the map exposes: `/damkit:mentor <topic>` on one slice.
- Terms the map uses that `CONTEXT.md` lacks: `/grill-with-docs` adds them to the glossary.
