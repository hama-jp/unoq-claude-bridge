#!/usr/bin/env bash
# Print the path of an adb binary usable with the UNO Q.
# Search order: $ADB, adb on PATH, adb bundled with Arduino App Lab, Android SDK.
set -euo pipefail

candidates=(
  "${ADB:-}"
  "$(command -v adb 2>/dev/null || true)"
)
# App Labは初回起動時に~/Library/Arduino15へadbを展開するので、Android SDKがなくても使える
for p in "$HOME"/Library/Arduino15/packages/arduino/tools/adb/*/adb "$HOME"/.arduino15/packages/arduino/tools/adb/*/adb; do
  candidates+=("$p")
done
candidates+=("$HOME/Library/Android/sdk/platform-tools/adb")

for c in "${candidates[@]}"; do
  if [[ -n "$c" && -x "$c" ]]; then
    echo "$c"
    exit 0
  fi
done

echo "adb not found. Install Arduino App Lab (bundles adb) or Android platform-tools, or set ADB=/path/to/adb" >&2
exit 1
