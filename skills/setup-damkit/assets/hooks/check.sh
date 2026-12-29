#!/usr/bin/env bash
# Stop hook: before Claude ends its turn, lint and type-check the files changed in this turn,
# committed or not, and look for changes that weaken tests or checks (a skip, a noqa, a removed test,
# a rule turned off). Findings go to stderr and exit 2 sends Claude back; a clean run, or no changed
# files, lets the turn end.
#
# The turn starts at the commit turn-start.sh recorded. Without that record (the hook isn't
# registered) only the changes since the last commit are checked.
#
# Usage: check.sh [check ...]   checks: ruff mypy eslint biome tsc weakening
#                               (default: all of them; a tool runs only if the project uses it)
#
# One repair cycle: when this stop already follows a block (stop_hook_active), whatever remains
# no longer blocks, the user sees it instead. A weakening is reported to Claude once:
# it either reverts it or keeps it and says why in its answer, which the user then reads.
#
# Only errors in the changed files count. Type checkers see the whole project, but a pre-existing
# error in a file Claude didn't touch doesn't block the turn. The full test suite doesn't run here:
# it would run after every answer. Tests belong to the final run of a task and CI.

input=$(cat)

ROOT=$(git -C "${CLAUDE_PROJECT_DIR:-.}" rev-parse --show-toplevel 2>/dev/null) || exit 0
cd "$ROOT" || exit 0
. "$(dirname "$0")/lib.sh"
active=$(printf '%s' "$input" | hook_stop_active)
session=$(printf '%s' "$input" | hook_session_id)
BASE=$(turn_base "$session")
STATE="$(git rev-parse --absolute-git-dir)/damkit-weakening-reported"

wanted=" ${*:-ruff mypy eslint biome tsc weakening} "
want() { case "$wanted" in *" $1 "*) return 0 ;; *) return 1 ;; esac; }

changed=$( { git diff --name-only --diff-filter=d "$BASE" 2>/dev/null; git ls-files --others --exclude-standard; } | sort -u)
# A turn that only deletes files still has something to check: a test file may be among them.
[ -n "$changed" ] || ! git diff --quiet "$BASE" 2>/dev/null || { rm -f "$STATE"; end_turn "$session"; exit 0; }

errors=$(mktemp) || exit 0
trap 'rm -f "$errors"' EXIT
failed=0
report() { printf '%s\n%s\n\n' "$1" "$2" >>"$errors"; failed=1; }

# only_changed <tool output> <newline-separated paths>: keep the lines that report one of the paths
# (mypy "path:line:", tsc "path(line,col)").
only_changed() {
  printf '%s\n' "$1" | awk -v list="$2" '
    BEGIN { n = split(list, f, "\n") }
    { for (i = 1; i <= n; i++) { l = length(f[i])
        if (l && substr($0, 1, l) == f[i] && index(":(", substr($0, l + 1, 1)) > 0) { print; next } } }'
}

# groups <extension regex> <marker>: one line per project directory (relative to ROOT, "." for the
# root) that holds changed files of that type.
groups() {
  printf '%s\n' "$changed" | grep -E "$1" | while IFS= read -r f; do
    d=$(nearest "$ROOT/$f" "$2") || d=$ROOT
    [ "$d" = "$ROOT" ] && echo . || echo "${d#"$ROOT"/}"
  done | sort -u
}

# files_in <dir> <extension regex>: the changed files under <dir>, relative to it.
files_in() {
  printf '%s\n' "$changed" | grep -E "$2" | while IFS= read -r f; do
    if [ "$1" = . ]; then echo "$f"; else case "$f" in "$1"/*) echo "${f#"$1"/}" ;; esac; fi
  done
}

PY='\.pyi?$'
for dir in $(groups "$PY" pyproject.toml); do
  files=$(files_in "$dir" "$PY"); [ -n "$files" ] || continue
  (
    cd "$ROOT/$dir" || exit 0
    rc=0
    if want ruff && tool=$(py_tool ruff) && [ -n "$tool" ]; then
      out=$(printf '%s\n' "$files" | xargs "$tool" check --quiet --output-format=concise 2>&1) ||
        { report "ruff check ($dir):" "$out"; rc=1; }
    fi
    if want mypy && tool=$(py_tool mypy) && [ -n "$tool" ]; then
      out=$(printf '%s\n' "$files" | xargs "$tool" --no-error-summary 2>&1)
      errs=$(only_changed "$out" "$files")
      [ -z "$errs" ] || { report "mypy ($dir):" "$errs"; rc=1; }
    fi
    exit $rc
  ) || failed=1
done

JS='\.(js|jsx|mjs|cjs|ts|tsx|mts|cts)$'
TS='\.(ts|tsx|mts|cts)$'
for dir in $(groups "$JS" package.json); do
  files=$(files_in "$dir" "$JS"); [ -n "$files" ] || continue
  (
    cd "$ROOT/$dir" || exit 0
    rc=0
    if want eslint && any_file eslint.config.* .eslintrc* && tool=$(node_tool eslint) && [ -n "$tool" ]; then
      out=$(printf '%s\n' "$files" | xargs "$tool" --quiet 2>&1) ||
        { report "eslint ($dir):" "$out"; rc=1; }
    elif want biome && tool=$(node_tool biome) && [ -n "$tool" ]; then
      out=$(printf '%s\n' "$files" | xargs "$tool" lint 2>&1) ||
        { report "biome lint ($dir):" "$out"; rc=1; }
    fi
    tsfiles=$(printf '%s\n' "$files" | grep -E "$TS")
    if want tsc && [ -n "$tsfiles" ] && [ -f tsconfig.json ] && tool=$(node_tool tsc) && [ -n "$tool" ]; then
      # Vite-style roots list "references" and check nothing themselves: build mode follows them.
      if grep -q '"references"' tsconfig.json; then out=$("$tool" -b 2>&1)
      else out=$("$tool" --noEmit -p . 2>&1); fi
      errs=$(only_changed "$out" "$tsfiles")
      [ -z "$errs" ] || { report "tsc ($dir):" "$errs"; rc=1; }
    fi
    exit $rc
  ) || failed=1
done

# Weakening: added lines that skip or silence a check, tests removed, rules turned off in the
# lint/type/test config. Untracked files count as all added.
weakened=""
if want weakening; then
  weakened=$( {
    git diff "$BASE" -U0 --no-color --no-ext-diff 2>/dev/null
    git ls-files --others --exclude-standard | while IFS= read -r f; do
      [ -f "$f" ] && grep -Iq . "$f" 2>/dev/null || continue
      printf 'diff --git a/%s b/%s\n+++ b/%s\n@@\n' "$f" "$f" "$f"; sed 's/^/+/' "$f"
    done
  } | awk '
    function src(p) { return p ~ /\.(pyi?|[cm]?[jt]sx?|[cm]ts)$/ }
    function cfg(p,  b) { b = p; sub(/.*\//, "", b)
      return b ~ /^(pyproject\.toml|ruff\.toml|\.ruff\.toml|mypy\.ini|\.mypy\.ini|setup\.cfg|tox\.ini|pytest\.ini|\.flake8|biome\.jsonc?|tsconfig.*\.json|eslint\.config\..*|\.eslintrc.*|(jest|vitest)\.config\..*)$/ }
    function test_def(l) { return l ~ /^[-+][ \t]*(async[ \t]+)?def[ \t]+test_/ || l ~ /^[-+][ \t]*(it|test)\(/ }
    /^diff --git / { hdr = 1; path = ""; next }
    hdr && /^@@/ { hdr = 0; next }
    hdr { if ($0 ~ /^\+\+\+ b\//) path = substr($0, 7); next }
    /^@@/ { next }
    /^\+/ {
      if (test_def($0)) added++
      line = substr($0, 2)
      if (src(path) && line ~ /pytest\.mark\.(skip|xfail)|pytest\.skip\(|unittest\.skip|#[ \t]*type:[ \t]*ignore|#[ \t]*noqa|#[ \t]*pyright:[ \t]*ignore|(^|[^A-Za-z0-9_.])(it|test|describe)\.(skip|only)\(|(^|[^A-Za-z0-9_.])x(it|describe|test)\(|eslint-disable|@ts-(ignore|expect-error|nocheck)/)
        { gsub(/^[ \t]+/, "", line); printf "  %s: %s\n", path, line }
      else if (cfg(path) && line ~ /ignore|exclude|disable|skip|deselect|"off"|\047off\047|[:= ][ \t]*false/)
        { gsub(/^[ \t]+/, "", line); printf "  %s: %s\n", path, line }
      next
    }
    /^-/ { if (test_def($0)) removed++ }
    END { if (removed > added) printf "  %d test function(s) removed\n", removed - added }
  ')
fi

# Report only what an earlier stop hasn't: Claude answered those then. The state file keeps all
# current findings and lives in .git, outside the working tree.
all=$weakened
if [ -z "$all" ]; then rm -f "$STATE"
elif [ -f "$STATE" ]; then weakened=$(printf '%s\n' "$all" | grep -vxF -f "$STATE")
fi

if [ "$active" = true ]; then
  # Claude has had its repair cycle: let the turn end, but tell the user what is left. A new
  # weakening isn't marked as reported: if it is still uncommitted, the next stop raises it with Claude.
  [ -z "$weakened" ] || report "These changes weaken tests or checks:" "$weakened"
  [ "$failed" = 0 ] || system_message "check.sh: problems remain after one repair attempt:
$(cat "$errors")"
  end_turn "$session"
  exit 0
fi

[ -z "$weakened" ] || printf '%s\n' "$all" >"$STATE"

[ "$failed" = 0 ] && [ -z "$weakened" ] && { end_turn "$session"; exit 0; }
[ "$failed" = 0 ] || cat "$errors" >&2
[ -z "$weakened" ] || printf '%s\n%s\n%s\n' \
  "These changes weaken tests or checks:" "$weakened" \
  "Revert them, or keep them and say in your answer which ones and why. Each one is reported once." >&2
exit 2
