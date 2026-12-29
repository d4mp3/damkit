# Workflows

How to get work done with damkit and Matt Pocock's skills, one situation at a time. Matt's skills
run the process. damkit adds stack knowledge and specialist agents at certain steps.

To ask from inside a session instead of reading: `/damkit:ask <your situation>`.

In the steps below, **You** means you typing in the session, **Claude** means the main session,
and a name like **`damkit:test-runner`** means a subagent that Claude delegates to.

## Find your situation

| Situation | Workflow |
|---|---|
| A repo without damkit or Matt's skills yet | [Set up a new project](#set-up-a-new-project) |
| A small feature or bugfix that fits one session | [Everyday change](#everyday-change) |
| A feature that needs a spec and spans several sessions | [Larger feature](#larger-feature) |
| All tickets of a spec built in one run, without driving each one | [Whole spec in one run](#whole-spec-in-one-run) |
| Several tickets with all their blockers closed | [Parallel tickets](#parallel-tickets) |
| A repo you have to learn before working in it | [Reading an unfamiliar codebase](#reading-an-unfamiliar-codebase) |
| One module of a repo you have to learn, or a map limited to it | [Reading an unfamiliar codebase](#reading-an-unfamiliar-codebase), with the module as the argument |
| How one feature works end to end, to read or debug it yourself | [Reading an unfamiliar codebase](#reading-an-unfamiliar-codebase), with the feature as the argument |
| A quick question about how something works | Ask in the session. For an answer file with citations, Matt's `/research`. |
| A ticket in code that you or the session don't know yet | [Ticket in unfamiliar code](#ticket-in-unfamiliar-code) |
| A design to show the code owner before the spec | [Design review by the code owner](#design-review-by-the-code-owner) |
| A branch or PR too large to review in one piece | [Splitting a large PR](#splitting-a-large-pr) |
| A reviewed stack, or several PRs that must land in order | [Merging a stack of PRs](#merging-a-stack-of-prs) |
| An API in Django or FastAPI plus a React view | [Fullstack feature](#fullstack-feature) |
| A new screen or component | [New UI view](#new-ui-view) |
| A frontend without a design system | [Building a design system](#building-a-design-system) |
| Spatial data from PostGIS on a web map | [Map with spatial data](#map-with-spatial-data) |
| A model change, a migration or a slow query | [Database migration or query](#database-migration-or-query) |
| An app in the cluster is down or out of sync | [Something is broken in the cluster](#something-is-broken-in-the-cluster) |
| A red pipeline | [Red CI](#red-ci) |
| A bug that resists a first look, a flaky test | [Hard or intermittent bug](#hard-or-intermittent-bug) |
| A library or tool upgrade, a new technology | [Upgrade or new technology](#upgrade-or-new-technology) |
| A decision worth recording | [Architecture decision](#architecture-decision) |
| Learning something while doing a real task | [Learning on a task](#learning-on-a-task) |
| Building a feature or project yourself, ticket by ticket, to learn from it | [Learning through a feature](#learning-through-a-feature) |
| Understanding a topic through questions, with a note to keep | [Knowledge session](#knowledge-session) |
| Bug reports and requests from other people | Matt's `/triage`. damkit has no part in it. |
| Cleaning up the architecture | Matt's `/improve-codebase-architecture`. Knowledge skills give stack context for the chosen candidate. |
| Whether to continue, `/clear`, `/compact` or `/handoff` | `/ask-matt` |

---

## The main flow

Most work follows this path. Dashed arrows are optional detours.

```mermaid
flowchart TD
  RQ["/damkit:to-research-questions<br>then /research in a fresh session"] -.-> G
  G["/grill-with-docs"] -.->|needs running code| P["/prototype"]
  P -.-> G
  G -.->|worth a code-owner review| DD["/damkit:to-design-discussion"]
  DD -.-> S
  G --> S["/to-spec"] --> T["/to-tickets"]
  T --> I["/implement, one ticket"]
  T -.->|all tickets in one run| IS["/implement-spec"]
  IS -.->|integration branch| TR
  T -.->|several tickets ready| W["implementation-worker × N"]
  W -.-> M["merge the workers' branches"]
  I --> TR["tests, lint, types"]
  M --> TR
  TR -.->|unclear failure| D["damkit:test-runner"]
  D -.->|diagnosis, fix| TR
  TR -->|green| V["/verify in the running app"]
  V --> C["commit on the branch"] --> CR["/code-review"] --> RC["/damkit:review-changes"] --> F["fixes, follow-up commit"]
```

1. **You** run `/grill-with-docs` with the idea or the ticket. Claude interviews you and writes
   `GLOSSARY.md` (the project's glossary) and ADRs (records of decisions). damkit's knowledge
   skills suggest the questions and defaults typical for the stack: storage CRS, design system
   foundation, GitOps layout. `damkit:docs-researcher` answers questions that depend on a
   library version.
   - A question that only running code can settle: `/handoff`, `/prototype` in a fresh session,
     `/handoff` back with the conclusions.
   - A ticket in code nobody has read yet: start with [Ticket in unfamiliar code](#ticket-in-unfamiliar-code).
   - A design the code owner should see first: [Design review by the code owner](#design-review-by-the-code-owner).
2. **You** run `/to-spec`. Its "Testing Decisions" section names the *seams*, the places where
   tests attach to the code. Confirm them: workers and `/tdd` test only there.
3. **You** run `/to-tickets`. Tickets land in the tracker, each with the tickets that block it.
   Keep steps 1–3 in one context window, without `/clear`.
4. **You** run `/implement` for one ticket, and `/clear` before the next one. `/tdd` inside it
   writes a failing test, then the code. Knowledge skills load by themselves from the file paths.
   Several tickets ready at once: [Parallel tickets](#parallel-tickets). All of them in one go:
   [Whole spec in one run](#whole-spec-in-one-run).
5. **Claude** runs the final tests, linters and type checks as plain commands with short output, and fixes
   failures with an obvious cause. Only when many tests fail, the cause doesn't show or a test is
   flaky does it hand the failing command to **`damkit:test-runner`**, which keeps the logs out of your
   context and returns a diagnosis. Claude fixes it and runs the command again.
6. **Claude** checks the change in the running app with `/verify`, a skill built into Claude Code
   (type it yourself if Claude doesn't start it). See [Check in the running app](#check-in-the-running-app).
7. **Claude** commits the work on its branch. `/code-review` compares commits (`git diff main...HEAD`), so
   it doesn't see uncommitted changes.
8. **You** review the diff against a *fixed point* (the branch or commit you compare with, usually
   `main`): `/code-review main`, then `/damkit:review-changes main`.
9. **You** decide what to fix, and the fixes go into a follow-up commit. A fix that changes behavior goes through steps 5
   and 6 again.

### Check in the running app

Green tests say only that what they touch works. This step starts the app and uses it:

- the flow that changed, the way its user would: browser, `curl`, the command line;
- one neighboring flow that must not change;
- a report of what was run, what was observed and what was **not** checked. Read the last part first:
  it tells you what to try by hand.

After three failed attempts at the same problem Claude stops and reports what it tried, the last error
and its best hypothesis. Take it from there with [Hard or intermittent bug](#hard-or-intermittent-bug).

Skip the step when nothing changes at runtime: docs, types only, a refactor inside a tested seam, a
library with nothing to start.

### Review: three axes

`/code-review` in these workflows is Matt's skill. Claude Code has its own skill of the same name, which looks
for bugs and reports neither Standards nor Spec. Which one you get depends on how Matt's skills are installed:
- with `npx skills add` into the project, `/code-review` is Matt's: a project skill replaces the built-in one;
- as the `mattpocock-skills` plugin, type `/mattpocock-skills:code-review main`.

A report without `## Standards` and `## Spec` headings came from the built-in one.

| Axis | Run with | Asks |
|---|---|---|
| **Standards** | `/code-review` | Does the code follow the repo's documented standards? Any code smells? |
| **Spec** | `/code-review` | Does the diff do what the ticket asked, no less and no more? |
| **Risk** | `/damkit:review-changes` | What will break: correctness, regressions, test gaps, security, migration locks, deploy, UI states, stale docs and `GLOSSARY.md`. |

Run the Risk axis when the diff touches auth, the database, infrastructure or the frontend. It
always runs `code-reviewer`, and adds a specialist per kind of file: `security-reviewer`
(endpoints, permissions, uploads, tokens), `postgres-reviewer` (models, migrations, queries),
`platform-reviewer` (Docker, Kubernetes, CI) and `frontend-reviewer` (`.ts`, `.tsx`). The three
axes are reported separately and never merged or ranked together.

---

## Set up a new project

**When:** a repo where neither damkit nor Matt's skills are installed yet.

1. **You** install damkit for the project and commit the `.claude/settings.json` it writes:
   ```bash
   claude plugin install damkit@dampe --scope project
   ```
2. **You** add Matt's skills: `npx skills@latest add mattpocock/skills`.
3. **You** run `/damkit:setup-damkit` in a session. Claude reads the commands and the stack
   from the repo and asks only what it can't read:
   - the stack, when the repo is fresh or doesn't show it: backend, database, spatial data, frontend,
     images, Kubernetes. A layer you rule out gets no section in `CLAUDE.md`;
   - the languages of the conversation, UI copy, docs and commit messages;
   - optional learning goals for `/damkit:mentor`;
   - the cluster, when the repo doesn't show it ("run by the ops team, details unknown" is a valid answer);
   - whether to check format and lint on commit, and run the tests on push, when the repo doesn't yet;
   - whether to split a pre-commit hook that runs several checks from one script, when the repo has one.

   It writes `CLAUDE.md` and the shared `.claude/settings.json`, copies the format and check hooks
   to `.claude/hooks/`, and lists the placeholders still open. If you said yes to checks on commit
   or push, it also writes `.pre-commit-config.yaml`, and you run `pre-commit install` once per clone. What these settings do:
   [project-settings.md](project-settings.md).
4. **You** run `/setup-matt-pocock-skills`. It sets up the tracker, the triage labels and the
   layout of `GLOSSARY.md` and ADRs, and appends its block to the same `CLAUDE.md`.
5. **You** run `/grill-with-docs` about the project itself: stack, CRS, design system foundation,
   deployment. The first ADRs and `GLOSSARY.md` come out of it.
6. **You** run `/run-skill-generator` (built into Claude Code) once the app starts, if starting it takes
   a database, an env file or several steps. It records how to start the app in
   `.claude/skills/run-<name>/`, and `/verify` follows that recipe. Review and commit it. Then break
   something on purpose and check that `/verify` notices.
7. A frontend comes next? [Build the design system](#building-a-design-system) before the first
   screens. Then take the first feature through [Larger feature](#larger-feature) or
   [Everyday change](#everyday-change).

**Watch out:**
- Run step 3 before step 4. In the other order Matt's setup asks which file to create, and the
  `## Workflow` rules can end up apart from Matt's pointers.
- Don't create `GLOSSARY.md` or `docs/adr/` up front, and remove Matt's skills the project doesn't
  need (e.g. `migrate-to-shoehorn` without TypeScript courses). Every unused skill description costs
  context on every turn.
- `/verify` may record its own recipe in `.claude/skills/verify/SKILL.md`. Claude Code then also asks
  Claude to run it before each commit that changes more than docs or tests. If that is too slow for small
  commits, delete that file and keep the `run-<name>` recipe.
- A project set up earlier keeps its old `## Workflow`: compare it with the
  [template](../skills/setup-damkit/assets/CLAUDE.project.md) and copy the lines on `/verify`, the final run,
  the commit before `/code-review` and `/implement-spec`. Its hooks are updated by hand too: see
  [project-settings.md](project-settings.md#adjusting-and-debugging).
- A project that still has `CONTEXT.md`: `git mv CONTEXT.md GLOSSARY.md` (and `CONTEXT-MAP.md` to
  `GLOSSARY-MAP.md`), and update Matt's skills. Since 1.3 they read only the new names.
- Claude can't edit `.claude/hooks/` and asks before editing CI config. To update a hook, copy it
  yourself. CODEOWNERS on tests, CI and `.claude/`, plus required CI checks on the default branch,
  are yours to set in the repository: setup doesn't write them, and they are the only guard of the
  checks that Claude can't get around.
- LSP diagnostics come from the official `typescript-lsp` and `pyright-lsp` plugins, which you
  install once at user scope. damkit's settings don't enable, disable or install them.
- Don't enable a second process framework such as superpowers. Its skills compete for the same
  triggers. To disable it per project, add `"enabledPlugins": {"superpowers@claude-plugins-official": false}`
  to `.claude/settings.json`.

## Everyday change

**When:** a small feature or a bugfix that fits in one session and needs no spec.

1. **You** describe the change. Still unclear? Run a short `/grill-with-docs` first.
2. **You** run `/tdd` for one behavior, or `/implement` in the same session.
3. **Claude** runs the final tests, linters and type checks (`damkit:test-runner` only for an unclear failure).
4. **Claude** [checks the change in the running app](#check-in-the-running-app) with `/verify`.
5. **Claude** commits on a branch. **You** run `/code-review main`, then `/damkit:review-changes main`. Without a ticket the Spec
   axis reports "no spec available", and that's fine.
6. **You** decide what to fix. The fixes go into a follow-up commit.

**Watch out:** the cause of the bug isn't obvious? Switch to [Hard or intermittent bug](#hard-or-intermittent-bug).

## Larger feature

**When:** a feature that needs a spec and takes several tickets or sessions.

1. **You** run `/grill-with-docs`, then `/to-spec` (confirm the seams), then `/to-tickets`, all in
   one context window. See [the main flow](#the-main-flow), steps 1–3.
2. **You** take the tickets whose blockers are closed:
   - one at a time: `/implement`, then `/clear` before the next ticket;
   - one you want to learn from: [Learning through a feature](#learning-through-a-feature);
   - several at once: [Parallel tickets](#parallel-tickets);
   - all of them in one run: [Whole spec in one run](#whole-spec-in-one-run), instead of steps 3 and 4.
3. **You** review each ticket's diff as in the main flow, steps 5–9, and close the ticket.
4. Repeat step 2 until no tickets are left.

**Watch out:**
- A feature with an API and a view is one vertical ticket, not "backend" and "frontend" tickets:
  see [Fullstack feature](#fullstack-feature).
- A migration of a large table is several tickets: see
  [Database migration or query](#database-migration-or-query).

## Parallel tickets

**When:** several tickets from `/to-tickets` have all their blockers closed (this set is the
*frontier*), and they don't touch the same files.

1. **You** ask Claude to hand each ticket to its own worker:
   ```
   Tickets #12, #13 and #15 have their blockers closed. Give each to a separate implementation-worker, in parallel.
   ```
2. **Each `damkit:implementation-worker`** works in its own git worktree. It reads its ticket and
   the parent spec, writes tests first at the seams, and commits each small working step on its own
   branch. It reports `Status`, `Branch`, `Commits`, acceptance criteria and verification.
3. **You** merge the workers' branches (`git merge <Branch>` for each report), then take
   the merged diff once through [the main flow](#the-main-flow), steps 5–9: tests, `/verify`,
   `/code-review` and `/damkit:review-changes`. Many failures right after the merge are a job for
   `damkit:test-runner`.
4. **You** close the tickets. The tickets they blocked form the next frontier: go back to step 1.

**Watch out:**
- A worker that finds an open blocker or no agreed seams stops with `Status: blocked` instead of guessing.
- Run `/verify` after the merge, not in the workers: worktrees started side by side share ports and the
  database, so one could end up checking another's app.
- The next frontier must see the merged one. With `worktree.baseRef: "head"` in the project settings, workers
  start from your local `HEAD`; without it they start from the remote's default branch, so push the merge there first.
- Do overlapping tickets one at a time, even when neither formally blocks the other: shared files,
  or consecutive steps of one migration.

## Whole spec in one run

**When:** `/to-tickets` has split a spec into tickets, and you would rather have Claude run all of them than
start each one. For tickets you want to steer or review one by one, use [Larger feature](#larger-feature).

1. **You** start from the commit the work should build on and run Matt's `/implement-spec <spec>` in a fresh session.
2. **Claude** reads the tickets as a graph, creates an *integration branch* and gives each ticket of the
   frontier to a **`damkit:implementation-worker`** in its own worktree. The brief names the ticket and the
   integration branch.
3. **Each worker** checks that it starts from the integration branch, builds the ticket with `/tdd`, merges the
   branch's tip into its own and reports.
4. **Claude** has each finished branch merged into the integration branch and starts workers for the tickets
   this unblocks, until none are left.
5. **Claude** runs the final tests, linters and type checks on the integration branch. **You** or Claude
   [check it in the running app](#check-in-the-running-app) with `/verify`.
6. **Claude** runs `/code-review` once on the whole branch, then `/damkit:review-changes` on the same fixed
   point. One worker fixes the findings you accept.
7. **Claude** marks the PR ready or closes the tickets, and removes the worktrees. **You** merge the branch.

**Watch out:**
- Steps 5 and 6 beyond `/code-review` come from the `## Workflow` section of the project's `CLAUDE.md`, not from
  Matt's skill. A project set up earlier doesn't have those lines: copy them from the
  [template](../skills/setup-damkit/assets/CLAUDE.project.md).
- A worker whose worktree can't be fast-forwarded to the integration branch reports `blocked`. Set
  `worktree.baseRef` to `"head"` ([project-settings.md](project-settings.md)) and keep the integration branch
  checked out in the main session.
- The `Stop` hook doesn't run for the workers. pre-commit checks their commits, if the project has it.
- The result is one large diff. Too large to review? [Split it](#splitting-a-large-pr).

## Reading an unfamiliar codebase

**When:** you join a repo, or inherit one, and want to learn how it works before taking tickets
in it; or you need only one module of it, or one feature traced end to end.

1. **You** run `/damkit:code-reading-map` for the whole repo,
   `/damkit:code-reading-map <module path or name>` for one module, or
   `/damkit:code-reading-map <feature>` (e.g. `GeoPackage export`) for one feature. Claude says
   which scope it picked and asks when the argument could be a module or a feature.
2. **Claude** does recon without reading logic (README, tree, manifests, deploy config, git
   hotspots) and inventories the entry points by type: routes, CLI commands, consumers, scheduled
   jobs, framework hooks, migrations, scripts. For a module it also searches the rest of the repo
   for code that calls the module. For a feature it searches by the feature's names (glossary, UI
   copy, route and task names, the commits that built it) and lists what belongs to it and what
   is only adjacent, asking when a large part could go either way. In a large repo, **`Explore`** sub-agents search one type each.
3. **Claude** reads the models and schemas, then traces one vertical slice per entry point,
   opening every step. With more than about 5 slices, **`damkit:slice-tracer`** sub-agents trace
   them in parallel. Claude appends each slice to the map and checks its pointers with a script that
   prints only the ones that don't match the code.
4. **Claude** traces at most 10 slices per session. With more left, it stops and says how many are
   done; **You** run `/clear` and the same command again, and Claude continues from the map file.
   The session that traces the last slice adds the reading order and a one-hour path at the top. The whole repo goes to `docs/reading-map.md`, a module to
   `docs/reading-map-<module>.md`, a feature to `docs/reading-map-<feature>.md`.
5. **You** read the slices in order with a debugger, stopping at the breakpoints each one lists.
6. A ticket in this code next: [Ticket in unfamiliar code](#ticket-in-unfamiliar-code).

**Watch out:**
- Steps marked `⚠ unverified` are where the code picks a path at runtime. Confirm them in the debugger.
- Start in a fresh session. The map's `Status` line shows how far a run got; a run cut off
  anywhere resumes from the file. For another budget, say so: "trace 20 slices in this session".
- Run the skill again after larger changes: it updates the map from its `Mapped at` commit and
  marks new and changed slices instead of rewriting it. Check `docs/reading-map*.md` first: a map
  that already exists is updated, not started over.
- A module map adds a **Boundary** section: who calls the module from outside and what it calls
  outside itself. Slices start at an outside trigger, but only the steps inside the module are
  traced in full. A module with no routes of its own still gets slices through its callers.
- A feature map follows the paths across modules in the order things happen, failure paths
  included, and adds the chain of slices (Flow) and the states of the main entity (Lifecycle).
  Check its **Feature scope** list first: it says what was counted as part of the feature.
- A plain "how does X work?" doesn't start the skill. Ask for a feature map, or call it directly.
- Each scope has its own file, and a run updates only the file of its scope: a module or feature
  run never touches the repo map. To update a map, run the skill again with the same argument.
- The map isn't a glossary. Terms belong in `GLOSSARY.md`, through `/grill-with-docs`.

## Ticket in unfamiliar code

**When:** a ticket touches code that you or the session haven't read, and you want the facts
before the design.

1. **You** run `/damkit:to-research-questions <ticket>`. Claude writes questions about the
   current code, with no trace of what you plan to build.
2. **You** open a fresh session and run `/research` with only the questions file, never the
   ticket. You get `<area>-research.md`, with citations into the code.
3. **You** run `/grill-with-docs` with the ticket and the research file, and continue with
   [the main flow](#the-main-flow).

**Watch out:** the researcher must not see the ticket. One that knows the goal reports the code
that supports its favorite solution and skips the code that complicates it.

## Design review by the code owner

**When:** after `/grill-with-docs`, the design changes code someone else owns, and they should
review it before the spec is written.

1. **You** run `/damkit:to-design-discussion` in the same session as the grill. Claude writes
   about 200 lines: current state, target state, patterns to follow and to avoid, decisions
   (D1, D2…) and open questions. Every pointer to code is verified.
2. **You** send the document to the code owner.
3. **You** bring their comments back to the same session, resolve them, then run `/to-spec`.

## Splitting a large PR

**When:** a branch or an open PR is too large to review well in one piece (roughly over
600 changed lines, not counting lockfiles and generated code), usually after a long `/implement`
or several merged workers.

1. **You** run `/damkit:split-pr` on the branch. Claude pins the branch tip and a backup ref,
   checks whether `gh stack` is installed and plans the layers: docs, refactors, schema, logic,
   UI, then the flag flip. Each layer has 200–600 lines and is a two-way door except the last one.
2. **You** approve or change the plan table. Nothing is written before that.
3. **Sub-agents**, one per layer and one after another, build each branch on the previous one
   from the original commit, splitting shared files by hunk. Each runs the tests and checks that
   its layer is reversible: additive migrations, unchanged test assertions and contracts, new code
   unreachable with the flag off.
4. **Claude** checks that the top of the stack equals the original commit, then, after you agree,
   pushes the branches and opens the PRs (`gh stack submit`, or `gh pr create --base` per layer).
5. **You** review each PR against its parent: `/code-review <parent>`, plus
   `/damkit:review-changes <parent>` for layers in risk areas. Then merge it:
   [Merging a stack of PRs](#merging-a-stack-of-prs).

**Watch out:**
- A behavior change needs a feature flag. Claude adds it to the original branch before splitting,
  so the stack still ends identical to it.
- Keep the original branch and the backup ref until the stack is merged.
- Smaller PRs from the start are cheaper: tickets from `/to-tickets` are the first split.

## Merging a stack of PRs

**When:** the PRs of a stack (from `/damkit:split-pr` or built by hand) are reviewed, or several
independent PRs have to land on the trunk in a given order.

1. **You** run `/damkit:merge-stack` with the PR numbers bottom to top, or on any branch of the
   stack. Claude finds the order, the merge method the repo allows and the head commit of each PR.
2. **You** approve the plan table: CI, review and door of every PR. Nothing is merged before that.
3. **Claude** merges one PR at a time: waits for green CI, merges it pinned to the tested commit,
   then rebases the next PR onto the trunk, checks that its own diff didn't change, retargets it
   and waits for its CI again. The one-way door PR at the top is confirmed once more before it merges.
4. **Claude** reports the merge commits and suggests deleting the merged branches, the split-pr
   source branch and its backup ref.

**Watch out:**
- Claude stops at red CI, changes requested, a rebase conflict or a push it didn't make, and never
  merges the PRs above a stopped one. Fix the PR on its own branch, then run the skill again.
- It never uses `--admin` or skips required checks. The harness asks before each `gh pr merge`.
- A repo with a GitHub merge queue already serialises merges: the PRs only go into it in order.

## Fullstack feature

**When:** an API endpoint in Django or FastAPI plus a React view that uses it.

1. **Claude** builds the endpoint, the serializer or schema and its tests, with `/tdd` at the API
   seam. `django-conventions` or `fastapi-conventions` load by themselves.
2. **You** or Claude run `pnpm gen:api` to generate the TypeScript types and client from OpenAPI
   (`frontend-stack`). An API change that breaks the frontend now fails in `tsc`, not in production.
3. **Claude** builds the view as in [New UI view](#new-ui-view).
4. **Claude** runs pytest and vitest, and Playwright for the critical flow.
5. **Claude** [checks the feature in the running app](#check-in-the-running-app) with `/verify`, from the
   view through the API to the database.
6. **You** review: `/code-review`, then `/damkit:review-changes`. It runs `security-reviewer` and
   `postgres-reviewer` on the backend and `frontend-reviewer` on the UI.

**Watch out:** in `/to-tickets` this is one vertical ticket covering API, types and view.

## New UI view

**When:** a new screen or component.

1. **You** describe the view, e.g. "Build a list view of observations with a species filter".
   The layout itself is the open question? Try variants with `/prototype` first.
2. **Claude** (`building-ui`) finds the design system: tokens, `components/ui`, Storybook. It
   proposes the screen in 3–5 lines: goal, primary action, density, regions. **You** accept or correct.
3. **Claude** builds it only from the design system's tokens and components, with the loading,
   empty, error and overflow states.
4. **Claude** takes screenshots (`npx playwright screenshot` at 375 px, 1280 px and in dark mode),
   looks at them and fixes what's off.
5. **You** review. `frontend-reviewer` checks the code and takes its own screenshots.

**Watch out:** without a running dev server or Storybook, Claude must say plainly that nothing was
checked visually.

## Building a design system

**When:** a project with a frontend but no design system, before its first screens.

1. **You** decide the product character, density and foundation (shadcn/ui with Tailwind v4,
   Mantine or Radix) in `/grill-with-docs`. The result is an ADR.
2. **Claude** sets up tokens from `skills/building-ui/assets/tokens.css`: palette, typography,
   density, contrast, shown in a Storybook "Tokens" page.
3. **Claude** builds components from the list of screens: primitives, then composites, then
   patterns, each with stories for all its states.
4. **Claude** adds enforcement: a lint rule against arbitrary values, visual tests of the stories
   in CI, and a Design section in `CLAUDE.md`.

From then on, a missing component goes into the design system first and the feature second. A token
change comes with before and after screenshots. The full guide: [design-system.md](design-system.md).

## Map with spatial data

**When:** data from PostGIS shown on a map in React, e.g. "a layer of forest stands, filtered by species".

1. **You** choose the map library in `/grill-with-docs` (the result is an ADR). `web-maps` gives
   the trade-off: MapLibre for data in EPSG:3857, OpenLayers for WMTS in a national CRS such as EPSG:2180.
2. **You** choose the transport by data size: GeoJSON below about 5,000 features, vector tiles (MVT)
   from PostGIS with `ST_AsMVT` above that. `postgres-reviewer` checks the tile query.
3. **Claude** lays out the screen with `building-ui` (its data-dense and maps reference): map with
   a side panel, a bottom sheet on mobile, a legend.
4. **Claude** keeps the view state in the URL and loads data through TanStack Query, by bounding
   box and with an `AbortSignal`.
5. **You** review. `frontend-reviewer` checks the map instance, effect cleanup and the accessibility
   of map controls.

## Database migration or query

**When:** a new or changed model, a migration, or a query that is slow.

1. **You** or Claude write the model or migration. `postgres-postgis` suggests safe patterns.
2. **You** print the SQL (`python manage.py sqlmigrate app 00NN`) and ask:
   ```
   postgres-reviewer, assess this migration; the table has ~40M rows
   ```
3. **`damkit:postgres-reviewer`** reports the lock level and the risk, and gives an
   `EXPLAIN (ANALYZE, BUFFERS)` to run.
4. **You** run it on data shaped like production, paste the result and decide.

**Watch out:** a large table changes in three steps, each its own ticket blocked by the previous one:
add the new structure (*expand*), move the data, remove the old structure (*contract*).
A slow query whose cause doesn't show up: [Hard or intermittent bug](#hard-or-intermittent-bug),
with EXPLAIN as the feedback loop.

## Something is broken in the cluster

**When:** an app in Kubernetes is down or stuck: CrashLoopBackOff, Pending, ArgoCD OutOfSync, a
failing Tekton run.

1. **You** describe the symptom:
   ```
   cluster-investigator: the forest-web app hasn't been responding since this morning
   ```
2. **`damkit:cluster-investigator`** reads the cluster: context, `get`, `describe`, logs, events,
   `argocd app get` and `diff`. It reports the cause (confirmed or likely), the evidence and a fix.
3. **You** apply the fix in the GitOps repo, not with `kubectl apply`.
4. **You** run `/damkit:review-changes` (it adds `platform-reviewer`), commit, and let ArgoCD sync.

**Watch out:** the agent fixes nothing itself, and the read-only hook blocks its `apply`, `delete`,
`exec` and printing of Secrets. No cause after one run: [Hard or intermittent bug](#hard-or-intermittent-bug),
with the investigator supplying evidence.

## Red CI

**When:** a pipeline failed in GitHub Actions, GitLab CI or Tekton.

1. **You** paste the link or the log and ask "test-runner, diagnose".
2. **`damkit:test-runner`** reproduces the failure with the same commands CI runs, and classifies
   it: a bug, a wrong test, the environment, a flaky test, or "needs diagnosis".
3. **Claude** fixes it in the main session.

**Watch out:**
- "Needs diagnosis" goes to [Hard or intermittent bug](#hard-or-intermittent-bug), with the
  test-runner's command as the loop.
- The pipeline definition itself is broken? Review it with `platform-reviewer`. `ci-pipelines`
  knows the linters: `actionlint`, `glab ci lint`, `tkn`.

## Hard or intermittent bug

**When:** a bug that resists a first look, a flaky test, or a regression between two known-good states.

1. **You** run `/diagnosing-bugs`. It refuses to guess until it has one command that fails on this bug.
2. damkit supplies that command:
   - `damkit:test-runner` for a failing test or CI job;
   - `EXPLAIN` from `postgres-reviewer` for a slow query;
   - evidence from `cluster-investigator` for the cluster.
3. **Claude** fixes the bug with a regression test, and you review as in [the main flow](#the-main-flow).

## Upgrade or new technology

**When:** a library or tool upgrade, a new option, or a deprecation, so the answer depends on versions.

1. **You** ask, e.g.:
   ```
   docs-researcher: what changes when upgrading ArgoCD from 2.x to 3.x in our setup?
   ```
2. **`damkit:docs-researcher`** reads the versions in the repo (`Chart.yaml`, lockfiles), then the
   official release notes, and reports with sources. Want the result kept in the repo? Use `/research` instead.
3. The upgrade changes an earlier decision? **You** record it in `/grill-with-docs` as a new ADR
   that supersedes the old one.
4. **You** implement it as a [Larger feature](#larger-feature) or an [Everyday change](#everyday-change).

## Architecture decision

**When:** a choice that is hard to reverse, surprising without context, and between real
alternatives. All three must hold.

1. **You** talk it through in `/grill-with-docs`, e.g. "do we store geometries in EPSG:2180 or 4326?"
2. **Claude** (`domain-modeling`) writes `docs/adr/NNNN-….md` and adds new terms to `GLOSSARY.md`.
3. **Claude** adds a one-line pointer to the ADR in `CLAUDE.md` and an `ADR-NNNN` comment next to
   the code it constrains (`documenting-code`).

**Watch out:** `code-reviewer` flags a missing ADR by the same three criteria.

## Learning on a task

**When:** you want to learn a technology while doing a real task with it: homelab, platform
engineering, frontend.

1. **You** start the mentor with the task: `/damkit:mentor set up ArgoCD with app-of-apps on my k3s`.
2. **Claude** gives a mental model in up to 10 lines, the common pitfalls and a link to the docs.
3. **Claude** builds the scaffolding. **You** write the parts marked `TODO(human)`.
4. **Claude** asks you to predict a result ("what will `argocd app diff` show?"). You run it and compare.
5. **Claude** reviews your code like a senior would, and ends with a summary, an exercise and an
   entry in `LEARNING.md`.

**Watch out:** say "just do it" and the mentor switches to normal mode. For a plan across many
sessions, use `/teach` in a separate directory, and practice its milestones here with the mentor.

## Learning through a feature

**When:** you build a project or a larger feature and want to understand and write the important
parts yourself, instead of reading a finished diff.

1. **You** run `/grill-with-docs`, then `/to-spec`, then `/to-tickets`, as in
   [the main flow](#the-main-flow), steps 1–3. In the grill, give your own answer before you ask for
   Claude's recommendation: this is where you learn design.
2. **You** pick a ticket whose blockers are closed. Nothing new to learn in it? Use `/implement`.
   Otherwise, in a fresh session: `/damkit:mentor <ticket>, I want to understand <concept>`.
3. **Claude** shows the code the ticket touches. **You** say what happens there today and what must change.
4. **You** split the ticket into 2–5 tasks, each a behavior you can check. **Claude** reviews the split, and
   you agree who writes which task.
5. For each task **Claude** writes a failing test and the scaffolding, **you** write the code that
   passes it, explain why it works, and **Claude** commits. Later you write the tests too.
6. **Claude** goes through the acceptance criteria with you and runs the final checks and `/verify`.
7. **You** run `/code-review main`, then `/damkit:review-changes main`, explain the important findings and fix those in your code.
8. **Claude** ends with a summary and an entry in `LEARNING.md`, which the next session reads. **You**
   close the ticket and `/clear`.

**Watch out:**
- Don't run `/implement` on a ticket you want to learn from: it writes all of the code.
- Don't put every ticket through the mentor. It is much slower, so keep it for new concepts.
- The tasks stay in the session and in the commits, not in the tracker. More than 5 means the ticket
  is too large: split it with `/to-tickets`.

## Knowledge session

**When:** you want to understand how a framework, an architecture or a mechanism works, and keep
a note of it, with no task to deliver.

1. **You** run `/damkit:knowledge-session <topic>`, or paste your first question or notes after it.
2. **Claude** explains the mechanism underneath, the failure modes it causes, and the solutions
   with their trade-offs. **You** keep asking until it is clear.
3. **You** ask for a summary. **Claude** confirms the target file and writes the note, or appends
   to an existing one.

**Watch out:** Claude writes nothing until you ask for the summary. To learn by doing a real task,
use [Learning on a task](#learning-on-a-task).

---

## What to avoid

- `/damkit:review-changes` **instead of** `/code-review`. It adds the Risk axis; it doesn't replace the other two.
- ADRs in any format other than `domain-modeling`'s.
- A worker given a ticket with an open blocker or without agreed seams.
- Triaging tickets that `/to-tickets` produced. They are ready for an agent by design.
- Editing Matt's skills. Adjust damkit, or the `## Workflow` section in the project's `CLAUDE.md`.
- A second process framework next to these two.

## Without Matt's skills

damkit works on its own too: knowledge skills, reviewers, `test-runner`, `cluster-investigator`
and the read-only hook. References to `/code-review`, `/tdd`, `domain-modeling` and `docs/agents/`
are then skipped, and the Risk axis works as a regular review. damkit doesn't run a process or
write ADRs on its own.
