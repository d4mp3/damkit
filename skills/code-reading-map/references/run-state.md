# Run state

The map file carries the run's state, so the session's context doesn't have to. Any session can
stop after a slice and the next one continues from the file.

## Header and rows

- `**Status:**` is one of:
  - `in progress (7 of 23 slices traced)`: a first run, not finished;
  - `updating from <old sha> (3 of 9 re-traced)`: an update, not finished;
  - `complete`.
- `**Mapped at:**` is the commit the run, or the update, works against.
- The **Slice** column of the Entry points table holds the slice's number once it is traced and
  checked, `pending` before that, `stale` when its files changed since it was traced, or
  `not traced: <reason>`.

The checker lists the files each slice points to, which is how changed files map to slices:

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/code-reading-map/scripts/check_pointers.py <map> --files
```

## Resume (`in progress` or `updating`)

1. Read the header, Entry points, Domain data and the scope's own sections. Don't read the slices.
2. If `HEAD` moved since `Mapped at`, run `git diff --name-only <Mapped at>..HEAD`. Rows whose
   slices point to a changed file become `stale`; new entry points in changed files are added as
   `pending`. Set `Mapped at` to `HEAD`.
3. Continue at step 4 with the `pending` and `stale` rows, within the session's budget.

## Update (`complete`)

1. Run `git diff --stat <Mapped at>..HEAD`, limited as the scope's variant says. Redo steps 1–3
   only for what changed: new entry points, changed models.
2. Rows whose slices point to a changed file become `stale`; new entry points are `pending`. Set
   `Status: updating from <old sha>` and `Mapped at` to `HEAD`.
3. Run the checker over the whole map (no `--slice`). For each failed pointer in a slice you keep,
   fix the line from the one the checker reports, or mark the row `stale` when the name is gone.
4. Resume as above. A re-traced slice replaces its section and gets **Changed** (one line on what
   changed) in Reading order; a new one gets **New**. Entry points that no longer exist move to
   "Removed since <old sha>" with the reason.
5. Keep the reader's own notes: change only what the code changed.
