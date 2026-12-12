#!/usr/bin/env bash
# Run a shell command on the UNO Q Linux side with a sane environment.
# Usage: scripts/board.sh 'arduino-app-cli app ps'
set -euo pipefail

ADB="$("$(dirname "$0")/find-adb.sh")"
# adb shellはTMPDIR=/data/local/tmpを設定するが、UNO Qには存在せずarduino-app-cliのビルドが失敗する
exec "$ADB" shell "export TMPDIR=/tmp; cd ~; $*"
