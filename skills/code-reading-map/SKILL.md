---
name: "code-reading-map"
description: "Write a code reading map (docs/reading-map*.md) of an unfamiliar repo, one of its modules, or one feature traced end to end: recon, entry points, domain data structures and verified vertical slices in reading order. Use for \"how do I read this code\", \"code map\", \"module map\", \"feature map\", \"walk me through the code of <feature>\", \"onboarding to this repo\", \"vertical slices\", \"where do I start reading\", \"jak czytać ten kod\", \"mapa kodu\", \"mapa modułu\", \"mapa funkcjonalności\", \"przeprowadź mnie przez kod <funkcjonalności>\", \"od czego zacząć czytanie projektu\". Not for a question about one function or file, nor a plain \"how does X work?\" that a chat answer settles."
argument-hint: "[module path or name | feature to trace; omit for the whole repo]"
---

# Code Reading Map

Write a reading map: a guide that lets a person enter an unfamiliar codebase the way a
senior engineer does. Short recon first, then the domain's data structures, then one execution
path (**vertical slice**) at a time, from its trigger to its effect. Never read from `main` down
or from the leaves of the dependency graph up.

The reader follows the map with the code open next to it, so every step is checked against the
code before it goes in. If `CONTEXT.md` exists, read it first and use its vocabulary; the map
lists data structures, not term definitions.

**Scope.** Pick it from the argument and say in one line which you picked; ask when two fit.

| Argument | Scope | File | Read before step 1 |
|---|---|---|---|
| none | the whole repo | `docs/reading-map.md` | |
| a path or module name | one module, cut at its boundary | `docs/reading-map-<module>.md` | [references/module-scope.md](references/module-scope.md) |
| a behaviour ("GeoPackage export") | one feature, end to end across modules | `docs/reading-map-<feature>.md` | [references/feature-scope.md](references/feature-scope.md) |

The variant changes steps 1–6. A run updates only the map whose `Scope` line matches its own;
"the map" below is that file.

**Run state.** The map file is the run's state, so a run can stop and resume in a fresh session
([references/run-state.md](references/run-state.md)). Before step 1, find the map of this scope:
no map → steps 1–7; `Status: in progress` or `updating` → resume at step 4 with the rows still
`pending` or `stale`; `Status: complete` → update it (step 6).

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

**Inversion of control.** In a framework (Django, Spring, FastAPI, Rails, NestJS, Express) `main`
says nothing: the framework calls your code. Find entry points where it registers them (routing
tables, handler decorators, DI config, settings listing apps, middleware, plugins) and note the
registration site of each: [references/entry-points.md](references/entry-points.md).

In a large repo (several hundred source files, or several services), split discovery across
parallel **`Explore`** sub-agents, one per entry-point type, each returning `file:line` of the
registration sites. Their lists are leads: open each site before it enters the inventory.

Done when every type above has either a list of entry points with `file:line` or "none found".

### 3. Read the domain's data structures

Models, schemas, types and the latest migrations: entities, their relations, the key fields
(identity, state, foreign keys, units, time zones, nullability). These are the only leaves of the
graph worth reading up front, because every slice touches them.

Skip helpers, utils and base classes until a slice leads you to them.

Done when you have a table of entities with `file:line`, relations and key fields. Then write
the map's skeleton: header with `Status: in progress`, summary, the scope's sections, entry points
with every slice `pending`, domain data. From here on the file holds the run's state.

### 4. Trace the vertical slices

One slice per entry point, or per group of near-identical ones (five CRUD routes on one viewset
are one slice; name the members). Find as many as the inventory supports; when one slice stands
for a group, say which entry points it covers.

For each slice, start at the registration site and follow the code as it runs: open each callee
before you write its step (`LSP` `goToDefinition` where a server covers the language). Write the slice with the fields in
[references/map-template.md](references/map-template.md): trigger, numbered path of
`path:line → function`, data touched, side effects, tests, breakpoints, traps.

- **Verified, not guessed.** Every step was opened in this session; a name that looks right is not a step.
- **Uncertain is a valid answer.** Dynamic dispatch, a handler picked from env or config,
  reflection, a string-keyed registry, code outside the repo: write the step as
  `⚠ unverified: <why>` and the candidates you found, instead of picking one.
- **Traps** are what line-by-line reading won't show: decorators, middleware, signals fired by a
  save, transactions opened by the framework, retries, lazy loading, monkeypatching in settings.
- **Tests** are executable documentation of intent: find the tests that exercise the slice
  (by entry point, by fixture, by called function) and name the one to read first.

**Who traces.** A slice opens 5–15 files and leaves ~40 lines. Up to about 5 slices, trace them
here; beyond that, one **`damkit:slice-tracer`** per slice, up to 5 in parallel. Give each only the
entry point and its registration site, its group, the domain data table, the path to `CONTEXT.md`,
and what the scope's variant adds (a module's boundary, a feature's main entity). A report is a
claim, not a fact: every slice, whoever traced it, is checked.

1. Append it to the map, then run
   `python3 ${CLAUDE_PLUGIN_ROOT}/skills/code-reading-map/scripts/check_pointers.py <map> --slice <N>`.
   It prints only pointers whose file, line or name doesn't match, and the `⚠` steps.
2. Read by hand only what it can't judge: each `⚠` step's candidates, and one hand-over per slice
   that isn't a plain call (a task, a signal, a registry).
3. One failed pointer: fix it from the line the checker reports. Two: trace the slice again.
4. Set its row from `pending` to its number, update the status count, and add the tracer's
   "Possible slices found on the way" to the entry points as `pending`.

**Budget.** Trace at most 10 slices per session, or the number the user gives. When it is spent
and rows are still `pending` or `stale`, stop and tell the user: `<N> of <M> slices traced; run
/clear, then <the same command> to continue`. Steps 5–7 run in the session that traces the last one.

Done when every entry point from step 2 is in a slice or listed under "Not traced" with a reason.

### 5. Order the slices

Read the slices' outline, not the slices: `grep -nE '^### Slice|^\*\*(Trigger|Covers|Leads to):' <map>`.
Sort from simplest and most representative to most complex (a feature map: in the order things
happen). The first slice should show the typical path through the layers with the fewest traps. Mark prerequisites: "read slice 2 before
5, it introduces the unit-of-work pattern". Put an **If you have one hour** path of 3 slices
at the top of the map.

### 6. Write or update the map

Add the reading order and the one-hour path, and set `Status: complete`. Use the language of the
repo's docs and [references/map-template.md](references/map-template.md). Terse and technical:
steps, pointers and reasons, no introductions.

**A complete map is updated, never rewritten:** stale and new rows are re-traced within the budget
like a resume, drifted pointers are fixed from the checker's output, and the reader's notes stay.
The steps: [references/run-state.md](references/run-state.md).

Done when the status is `complete`, `Mapped at` is `HEAD`, and the checker passes on the whole map.

### 7. Report

Tell the user the path, the scope, the number of slices, the one-hour path, and every
`⚠ unverified` step. Suggest what comes next: reading with a debugger at each slice's breakpoints;
`/damkit:to-research-questions <ticket>` for a ticket in this code (the map shows which areas it
touches, the blind research still answers in a fresh session); `/damkit:mentor <topic>` on one
slice; `/grill-with-docs` for terms the map uses that `CONTEXT.md` lacks.
