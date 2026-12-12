#!/usr/bin/env bash
# Copy an Arduino App from board-app/ to the UNO Q, build and start it, then forward its port.
# Usage: scripts/deploy.sh [app-name]   (default: claude-bridge)
set -euo pipefail

SCRIPTS="$(cd "$(dirname "$0")" && pwd)"
ADB="$("$SCRIPTS/find-adb.sh")"
APP_NAME="${1:-claude-bridge}"
LOCAL_DIR="$(dirname "$SCRIPTS")/board-app/${APP_NAME}"
REMOTE_DIR="/home/arduino/ArduinoApps/${APP_NAME}"

[[ -f "${LOCAL_DIR}/app.yaml" ]] || { echo "No Arduino App at ${LOCAL_DIR}" >&2; exit 1; }
"$ADB" get-state >/dev/null

echo "==> Copying ${APP_NAME} to the board"
"$ADB" shell "rm -rf ${REMOTE_DIR} && mkdir -p ${REMOTE_DIR}"
"$ADB" push "${LOCAL_DIR}/." "${REMOTE_DIR}/" >/dev/null

echo "==> Building and starting (the sketch build takes 1-2 minutes)"
"$SCRIPTS/board.sh" "arduino-app-cli app stop user:${APP_NAME} >/dev/null 2>&1; arduino-app-cli app start user:${APP_NAME}"

if [[ "$APP_NAME" == "claude-bridge" ]]; then
  "$SCRIPTS/connect.sh"
fi
