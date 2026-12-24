#!/bin/bash
set -euo pipefail
readonly REBINDING_HOOK_EVENT_NAME=SessionStart
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
source "$SCRIPT_DIR/ensure-repo.sh"

if unharness_stands_down; then
    exit 0
fi

detect_manifestos

if [ -n "$CONFIG_ERROR" ]; then
    unbound_line | emit_context "$REBINDING_HOOK_EVENT_NAME"
    exit 0
fi

# Gate: no config → silent exit
YOU_EMPTY=false
{ [ -z "${YOU_STACK:-}" ] || [ "$YOU_STACK" = "[]" ]; } && YOU_EMPTY=true
if $YOU_EMPTY; then
    exit 0
fi

print_binding frame-compact.txt "$YOU_STACK" | emit_context "$REBINDING_HOOK_EVENT_NAME"
