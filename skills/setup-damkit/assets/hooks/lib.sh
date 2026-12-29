# Shared helpers for the damkit hooks in .claude/hooks/. Sourced, not run.
# Copied into the project by /damkit:setup-damkit; edit freely.

# Path of the edited file from the hook's JSON on stdin (empty when there is none).
hook_file_path() {
  if command -v jq >/dev/null 2>&1; then
    jq -r '.tool_input.file_path // empty' 2>/dev/null
  else
    python3 -c 'import json,sys; print(json.load(sys.stdin).get("tool_input",{}).get("file_path",""))' 2>/dev/null
  fi
}

# Whether this stop already follows a Stop-hook block ("true" or "false"), from the hook's JSON on stdin.
hook_stop_active() {
  if command -v jq >/dev/null 2>&1; then
    jq -r '.stop_hook_active // false' 2>/dev/null
  else
    python3 -c 'import json,sys; print(str(json.load(sys.stdin).get("stop_hook_active",False)).lower())' 2>/dev/null
  fi
}

# Id of the session from the hook's JSON on stdin, reduced to characters that are safe in a file name.
hook_session_id() {
  if command -v jq >/dev/null 2>&1; then
    jq -r '.session_id // empty' 2>/dev/null
  else
    python3 -c 'import json,sys; print(json.load(sys.stdin).get("session_id",""))' 2>/dev/null
  fi | tr -cd 'A-Za-z0-9_-'
}

# turn_base_file <session>: where the commit a session's turn started from is kept: in the git
# directory, outside the working tree, one file per session.
turn_base_file() { echo "$(git rev-parse --absolute-git-dir)/damkit-turn-base-${1:-none}"; }

# start_turn <session>: record the current commit, unless the turn is already open: a subagent's report
# or a message sent mid-turn must not move the start past commits check.sh hasn't seen. Records of
# sessions that never finished a turn are dropped after a week.
start_turn() {
  local f
  f=$(turn_base_file "$1")
  find "$(dirname "$f")" -maxdepth 1 -name 'damkit-turn-base-*' -mtime +7 -delete 2>/dev/null
  [ -s "$f" ] || git rev-parse --verify --quiet HEAD >"$f" || rm -f "$f"
}

# end_turn <session>: forget the start, so commits made between turns don't count.
end_turn() { rm -f "$(turn_base_file "$1")"; }

# turn_base <session>: the commit to compare with. The recorded one, or the point where the current
# branch left it after a switch or a rebase; HEAD when nothing is recorded. Commits already on the
# remote's default branch came with a pull, so they aren't this turn's work.
turn_base() {
  local base remote
  base=$(cat "$(turn_base_file "$1")" 2>/dev/null)
  [ -n "$base" ] && base=$(git merge-base "$base" HEAD 2>/dev/null) && [ -n "$base" ] || { echo HEAD; return; }
  remote=$(git merge-base origin/HEAD HEAD 2>/dev/null) &&
    git merge-base --is-ancestor "$base" "$remote" 2>/dev/null && base=$remote
  echo "$base"
}

# system_message <text>: hook JSON on stdout that shows <text> to the user (not to Claude).
system_message() {
  if command -v jq >/dev/null 2>&1; then
    printf '%s' "$1" | jq -Rs '{systemMessage: .}'
  else
    printf '%s' "$1" | python3 -c 'import json,sys; print(json.dumps({"systemMessage": sys.stdin.read()}))'
  fi
}

# nearest <file> <marker>: the closest directory at or above <file> that holds <marker>,
# without leaving the repository root ($ROOT). Prints nothing and fails when there is none.
nearest() {
  local d
  d=$(cd "$(dirname "$1")" 2>/dev/null && pwd) || return 1
  while :; do
    if [ -e "$d/$2" ]; then echo "$d"; return 0; fi
    if [ "$d" = "$ROOT" ] || [ "$d" = / ]; then return 1; fi
    d=$(dirname "$d")
  done
}

# py_configured <tool>: the Python project in the current directory configures <tool>.
py_configured() {
  case $1 in
    ruff)  [ -f ruff.toml ] || [ -f .ruff.toml ] || grep -qs '^\[tool\.ruff' pyproject.toml ;;
    black) grep -qs '^\[tool\.black' pyproject.toml ;;
    mypy)  [ -f mypy.ini ] || [ -f .mypy.ini ] || grep -qs '^\[tool\.mypy' pyproject.toml ||
           grep -qs '^\[mypy' setup.cfg ;;
    *) return 1 ;;
  esac
}

# py_tool <tool>: how to run a Python tool the project uses, from the current directory:
# the project's .venv first, then a tool on PATH if the project configures it. Empty if neither.
py_tool() {
  if [ -x ".venv/bin/$1" ]; then echo ".venv/bin/$1"
  elif [ -x "$ROOT/.venv/bin/$1" ]; then echo "$ROOT/.venv/bin/$1"
  elif py_configured "$1" && command -v "$1" >/dev/null 2>&1; then echo "$1"
  fi
}

# node_tool <tool>: a JS tool installed as a project dependency (local node_modules/.bin, then the
# repository root for workspaces). Empty if the project doesn't depend on it.
node_tool() {
  if [ -x "node_modules/.bin/$1" ]; then echo "$PWD/node_modules/.bin/$1"
  elif [ -x "$ROOT/node_modules/.bin/$1" ]; then echo "$ROOT/node_modules/.bin/$1"
  fi
}

# any_file <path>...: at least one of the paths (globs already expanded by the shell) exists.
any_file() {
  local f
  for f in "$@"; do [ -e "$f" ] && return 0; done
  return 1
}
