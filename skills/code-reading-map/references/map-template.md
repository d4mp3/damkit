# Reading map template

Write the map with these sections in this order. Leave out a section only when the repo has
nothing for it, and say so in one line. Pointers are `path:line` relative to the repo root, each
in its own backticks, a step as `` `path:line` → `name` ``: the checker script reads that form.

Sections that depend on the scope:

| Scope | Summary heading | Adds | Replaces Hotspots with |
|---|---|---|---|
| repo | The system in brief | | |
| module | The module in brief | Boundary | |
| feature | The feature in brief | Feature scope, Flow, Lifecycle | History |

<map-template>

# Reading map: <project, module or feature>

**Mapped at:** `<short sha>` (<YYYY-MM-DD>) · **Scope:** <whole repo · the module's paths · feature: <the behaviour in one sentence>>
**Status:** <in progress (N of M slices traced) · updating from `<old sha>` (N of M re-traced) · complete>
**Repo map:** <`docs/reading-map.md`, in a module or feature map when it exists>

## If you have one hour

1. [Slice N: <name>](#slice-n-name): <why it comes first, one line>
2. …
3. …

## The system in brief

<5–10 sentences: what it does, what it runs on, which processes it starts, where its core is.>

**Hotspots** (most changed files, lockfiles and generated files excluded):
`path` (N commits), …

**History** (feature map: commits that built or changed the feature):
`<sha>` <subject>, …

## Feature scope

**In:** `POST /exports` (starts it), `build_export` task (enqueued by it), `GET /exports/<id>/file` (delivers the result)
**Adjacent, not traced:** `import_layers` (writes the tables the export reads, another job)

## Flow

1. `POST /exports` (slice 1) → enqueues `build_export`
2. `build_export` (slice 2) → writes the file, sets `Export.status = done` → emails the link
3. `GET /exports/<id>/file` (slice 3) → streams the file

## Lifecycle of `Export`

| State | Set at | Slice |
|---|---|---|
| `pending` | `exports/services.py:40` | 1 |
| `running` | `exports/tasks.py:22` | 2 |
| `done` / `failed` | `exports/tasks.py:61` / `:70` | 2 |

## Boundary

**Used by** (callers outside the module):

| Module API | Called from | Slice |
|---|---|---|
| `billing.charge` | `orders/services.py:88`, `subscriptions/tasks.py:40` | 2 |

**Relies on** (calls out of the module):

| Target | Called at | Kind |
|---|---|---|
| `payments.client.post` | `billing/gateway.py:30` | external API |
| `orders.Order` | `billing/models.py:12` (FK) | foreign entity |

## Entry points

| Type | Entry point | Registered at | Slice |
|---|---|---|---|
| HTTP | `POST /orders` | `orders/urls.py:12` | 3 |
| CLI | `import-layers` | `cli/main.py:40` | 5 |
| Scheduled | `cleanup_expired` (daily 03:00) | `config/celery.py:58` | not traced: <reason> |
| HTTP | `GET /orders/<id>/invoice` | `orders/urls.py:15` | pending |
| Queue consumers | none found | searched `@shared_task`, `consumer`, `subscribe` | |

## Domain data

| Entity | Defined at | Key fields | Relations |
|---|---|---|---|
| `Order` | `orders/models.py:20` | `status` (enum, see `:31`), `total` (minor units, int) | `Customer` 1–N, `OrderLine` 1–N |

<Terms are defined in `GLOSSARY.md`; link to it instead of defining them here.>

## Reading order

| # | Slice | Read after | Status |
|---|---|---|---|
| 1 | List orders | | |
| 2 | Create order | 1 | New |
| 5 | Import layers | 2 (introduces the unit of work) | Changed: now streams the file |

## Slices

### Slice 1: <name>

**Trigger:** <`GET /orders`, command `import-layers`, task `sync_parcels` every 15 min>
**Covers:** <the other entry points this slice stands for, if any>

**Path**
1. `orders/urls.py:12` → `OrderViewSet` registered by `router.register`
2. `orders/views.py:44` → `OrderViewSet.create`
3. `orders/services.py:80` → `place_order`
4. ⚠ unverified: `payments/gateway.py:15` → `get_gateway()` picks the class from `PAYMENT_BACKEND` (env); candidates `StripeGateway`, `FakeGateway`
5. `orders/models.py:96` → `Order.save` → effect: row in `orders_order`

**Data:** `Order`, `OrderLine` (write), `Customer` (read), external payments API
**Side effects:** DB write in one transaction (`ATOMIC_REQUESTS`), `order_placed` signal, HTTP call to the gateway
**Tests:** `tests/orders/test_create.py::test_place_order_happy_path` (read first), …
**Breakpoints**
- `orders/services.py:82`: the validated payload and the customer it resolved
- `orders/models.py:96`: which signal receivers run after the save

**On failure:** <retries, the error state, what the user sees, compensation>
**Leads to:** <the slice this one hands over to and how: task enqueued, event emitted, record picked up by a job>
**Traps:** <decorators, middleware, signals, framework transactions, retries, lazy loading>

## Not traced

- <entry point>: <reason: generated code, outside the repo, out of scope>

## Removed since `<previous sha>`

- Slice N: <name>, <why: route deleted in `<sha>`>

</map-template>
