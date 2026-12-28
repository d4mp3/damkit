# ADR-0035: damkit uses LSP servers from user-installed official plugins instead of shipping them

- Status: Accepted
- Date: 2026-12-18
- Supersedes: [ADR-0016](0016-lsp-servers-in-plugin.md)

## Context

damkit shipped its own `.lsp.json` with TypeScript and Pyright servers, and the project settings
template disabled the official `typescript-lsp` and `pyright-lsp` plugins so the servers wouldn't
start twice. I install and update LSP plugins myself, once, in my own Claude Code. A project-level
`false` switched off that install in every project with damkit, and the copied configuration had to
follow the official one by hand.

## Decision

damkit has no `.lsp.json` and its project settings don't mention the LSP plugins. It only uses
LSP where a server is present: code agents keep the `LSP` tool, and `setup-damkit` writes the
Code Intelligence section into the project `CLAUDE.md` of a TypeScript or Python project. Installing
`typescript-lsp` and `pyright-lsp` (and their binaries) is the user's job, at user scope.

## Alternatives considered

- **Keep `.lsp.json` and the disabled entries** (ADR-0016): no extra step, but it overrides my own
  plugin choice and duplicates the official configuration.
- **Enable the official plugins in the project settings**: teammates would be prompted to install
  them, which is the plugin deciding about installation again.

## Consequences

- Without the plugins, a project has no LSP diagnostics; agents fall back to `git grep` and the
  Code Intelligence section tells Claude to use Grep where LSP isn't available.
- Projects set up earlier still hold `"typescript-lsp@claude-plugins-official": false` and
  `"pyright-lsp@claude-plugins-official": false` in `.claude/settings.json`; remove them by hand.
