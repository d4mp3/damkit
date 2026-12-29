# Proposing a pre-commit config, with tests on push

pre-commit covers the commits Claude's hooks don't see: the ones people make, and those of
`implementation-worker`, because `check.sh` runs on `Stop` in the main session only.

## When to propose

- The repo has `.pre-commit-config.yaml` but nothing runs tests on push → offer only the
  [pre-push tests](#tests-on-push), and add them to that file without changing its other hooks.
- A hook in `.pre-commit-config.yaml` calls a script that runs several checks (e.g. `scripts/check.sh` with
  ruff, pyright and pytest) → offer to [split it](#splitting-an-aggregate-script).
  This goes before the pre-push offer above: the split decides where the tests run.
- The repo has `lefthook.yml`, `.husky/`, `lint-staged` or `simple-git-hooks`, or `git config core.hooksPath`
  is set → it has its own mechanism: leave it as it is.
- No formatter, linter or type checker in the project → nothing to run on commit; pre-push tests can still
  be offered.
- Python in the project → propose pre-commit. JS/TS only → say that lefthook or husky with lint-staged
  avoids a Python dependency, and let the user choose; write nothing until they do.

## What to write

Only tools the project already depends on, through `repo: local` and the project's own runner, so
pre-commit, `check.sh` and CI use the same version and config. The remote ruff or mypy hooks install their
own copy, which drifts from the project's. Example for uv and pnpm with the frontend in `frontend/`:

```yaml
repos:
  - repo: local
    hooks:
      - id: ruff-format
        name: ruff format
        entry: uv run ruff format --force-exclude
        language: system
        types_or: [python, pyi]
        require_serial: true
      - id: ruff-check
        name: ruff check
        entry: uv run ruff check --force-exclude
        language: system
        types_or: [python, pyi]
        require_serial: true
      - id: eslint
        name: eslint
        entry: pnpm --dir frontend exec eslint .
        language: system
        files: ^frontend/.*\.(js|jsx|ts|tsx)$
        pass_filenames: false
```

- One hook per tool, never a script that runs several, nor damkit's `.claude/hooks/check.sh`. Separate hooks
  show which check failed, run only for the files they concern and can be skipped one at a time
  (`SKIP=mypy`). damkit's script is made for the end of Claude's turn: it checks the whole working tree
  instead of the staged files, and reports a weakened test only once, so a second commit would pass.
- `pass_filenames: false` for a tool that runs in a subdirectory (the paths pre-commit passes are
  relative to the repo root) or checks a whole project (mypy, tsc).
- mypy and tsc only when they take a few seconds: workers commit in small steps, and each commit waits.
- No tests on commit. They go to [pre-push](#tests-on-push).
- No `--fix` in the linter hook: it changes code nobody looked at.
- Offer a secret scanner (gitleaks) as a separate choice: it is a new tool and its hook comes from a remote
  repo. Take the `rev` from its latest release tag, never from memory.

## Tests on push

A push is rarer than a commit and is the last moment before others see the code, so tests fit there. Offer
them as a separate choice, only when the repo has tests. Ask how long the suite takes if you can't tell:

- about a minute or less → the test command from `## Commands`;
- longer → a fast subset the project already has (a marker, a unit test directory, a script). With none,
  don't invent one: say that CI is the place for the suite, and leave pre-push out.

```yaml
default_install_hook_types: [pre-commit, pre-push]
default_stages: [pre-commit]
repos:
  - repo: local
    hooks:
      - id: tests
        name: tests
        entry: uv run pytest -q --tb=short
        language: system
        stages: [pre-push]
        pass_filenames: false
        always_run: true
```

- `default_stages` keeps the format and lint hooks off the push: a hook without `stages` runs on every
  installed hook type. In an existing config, first check that no hook relies on the default.
- `default_install_hook_types` makes a plain `pre-commit install` install both hooks.
- One hook per test command (`uv run pytest`, `pnpm --dir frontend exec vitest run`). No e2e tests.
- Tests that need a database or another service fail when it is down, and the push with them. Tell the user,
  or pick the subset that doesn't need it.

Tell the user what the hook doesn't do: it tests the working tree, not the pushed commits, so uncommitted
changes count, and pushing a branch that isn't checked out tests the wrong code. That matters for a stack of
PRs, where every branch pushed also runs the tests again. CI stays the check of what was pushed.

## Splitting an aggregate script

Show the user the hooks that would replace the script, and change the config only on a yes:

1. Give each command in the script its own hook with the same arguments, except those the rules above
   replace. Lint and format go on commit, a type checker too if it takes a few seconds, otherwise on
   push. Tests go on push if they fit [the limit there](#tests-on-push), otherwise to CI.
2. Setup lines become checks of their own or go away: `uv sync --locked` → a hook with `uv lock --check` for
   `pyproject.toml` and `uv.lock`. Name every command that has no hook afterwards.
3. Leave the script itself: CI or people may call it. Say where it is still used, and name the ADR or docs
   that describe it as the gate, for the user to update.

## Check it and hand it over

1. `pre-commit validate-config`, if pre-commit is installed.
2. Don't run `pre-commit run --all-files`: the format hook would rewrite the whole repo. Suggest it to
   the user as a commit of its own.
3. Tell the user to run `pre-commit install`, again if pre-push hooks were added to an existing config. The hook lives in `.git/`, so everyone does it once per
   clone; worktrees of that clone share it. A new worktree has no `node_modules`, so frontend
   hooks fail there until its dependencies are installed.
4. If CI doesn't run the same checks, say so: `--no-verify` skips the hooks on commit and on push, CI can't be skipped.
