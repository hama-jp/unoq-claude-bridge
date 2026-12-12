#!/usr/bin/env bash
# Forward localhost:7100 on the Mac to the claude-bridge MCP server on the UNO Q.
# Run again after reconnecting the USB cable, then reconnect with /mcp in Claude Code.
set -euo pipefail

ADB="$("$(dirname "$0")/find-adb.sh")"
"$ADB" get-state >/dev/null
"$ADB" forward tcp:7100 tcp:7100 >/dev/null
echo "Forwarding localhost:7100 -> UNO Q :7100"
