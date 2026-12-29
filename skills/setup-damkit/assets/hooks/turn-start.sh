#!/usr/bin/env bash
# UserPromptSubmit hook: record the commit this turn starts from, so check.sh (Stop) also sees what
# Claude commits during the turn. Prints nothing: stdout here would go into Claude's context.

input=$(cat)

ROOT=$(git -C "${CLAUDE_PROJECT_DIR:-.}" rev-parse --show-toplevel 2>/dev/null) || exit 0
cd "$ROOT" || exit 0
. "$(dirname "$0")/lib.sh"
start_turn "$(printf '%s' "$input" | hook_session_id)"
exit 0
