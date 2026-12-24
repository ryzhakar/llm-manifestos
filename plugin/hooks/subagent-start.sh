#!/bin/bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
source "$SCRIPT_DIR/ensure-repo.sh"

detect_manifestos

if [ -n "$CONFIG_ERROR" ]; then
    unbound_line | emit_context SubagentStart
    exit 0
fi

# Gate: exit only when BOTH you: and subagents: are empty (AND logic)
YOU_EMPTY=false
{ [ -z "${YOU_STACK:-}" ] || [ "$YOU_STACK" = "[]" ]; } && YOU_EMPTY=true
SUBAGENT_EMPTY=false
{ [ -z "${SUBAGENT_SECTION:-}" ] || [ "${SUBAGENT_SECTION}" = "{}" ]; } && SUBAGENT_EMPTY=true
if $YOU_EMPTY && $SUBAGENT_EMPTY; then
    exit 0
fi

# Read agent_type from stdin JSON; handle missing/malformed input
AGENT_TYPE=$(python3 -c '
import sys, json
try:
    data = json.load(sys.stdin)
    print(data.get("agent_type", ""))
except:
    print("")
' 2>/dev/null || echo "")
export AGENT_TYPE CONFIG_MODULE

MATCH_ERRORS=$(mktemp)
MATCH_STATUS=0
MATCHED_ELEMENTS=$(python3 << 'PYEOF' 2>"$MATCH_ERRORS"
import json, os, sys

sys.path.insert(0, os.path.dirname(os.environ["CONFIG_MODULE"]))
from config import subagent_key

agent_type = os.environ.get("AGENT_TYPE", "").strip()
sub_raw = os.environ.get("SUBAGENT_SECTION", "{}")

try:
    sub = json.loads(sub_raw)
except ValueError:
    sub = {}

key = subagent_key(agent_type, list(sub)) if sub and isinstance(sub, dict) else None
print(json.dumps([] if key is None else sub[key]))
PYEOF
) || MATCH_STATUS=$?
if [ "$MATCH_STATUS" -ne 0 ]; then
    cat "$MATCH_ERRORS" >&2
    CONFIG_ERROR=$(tail -n1 "$MATCH_ERRORS")
fi
rm -f "$MATCH_ERRORS"

if [ -n "$CONFIG_ERROR" ]; then
    unbound_line | emit_context SubagentStart
    exit 0
fi

print_binding frame-subagent.txt "$MATCHED_ELEMENTS" | emit_context SubagentStart
