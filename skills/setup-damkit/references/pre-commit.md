# Proposing a pre-commit config

pre-commit covers the commits Claude's hooks don't see: the ones people make, and those of
`implementation-worker`, because `check.sh` runs on `Stop` in the main session only.

## When to propose

- The repo has `.pre-commit-config.yaml`, `lefthook.yml`, `.husky/`, `lint-staged` or
  `simple-git-hooks`, or `git config core.hooksPath` is set → it has its own mechanism: leave it as it is.
- No formatter, linter or type checker in the project → nothing to run: skip it.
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

- `pass_filenames: false` for a tool that runs in a subdirectory (the paths pre-commit passes are
  relative to the repo root) or checks a whole project (mypy, tsc).
- mypy and tsc only when they take a few seconds: workers commit in small steps, and each commit waits.
- No tests. A fast subset can go to `pre-push`; the full suite belongs to CI.
- No `--fix` in the linter hook: it changes code nobody looked at.
- Offer a secret scanner (gitleaks) as a separate choice: it is a new tool and its hook comes from a remote
  repo. Take the `rev` from its latest release tag, never from memory.

## Check it and hand it over

1. `pre-commit validate-config`, if pre-commit is installed.
2. Don't run `pre-commit run --all-files`: the format hook would rewrite the whole repo. Suggest it to
   the user as a commit of its own.
3. Tell the user to run `pre-commit install`. The hook lives in `.git/`, so everyone does it once per
   clone; worktrees of that clone share it. A new worktree has no `node_modules`, so frontend
   hooks fail there until its dependencies are installed.
4. If CI doesn't run the same checks, say so: `git commit --no-verify` skips pre-commit, CI can't be skipped.
