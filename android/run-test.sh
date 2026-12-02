#!/bin/bash
set -euo pipefail
mkdir -p "$HOME" "$ANDROID_USER_HOME" "$ANDROID_EMULATOR_HOME"
python3 -B scripts/guest_profile.py --probe-host > "$JR_ANDROID_OUT/container-probe.json"
"$ANDROID_HOME/emulator/emulator" -version > "$JR_ANDROID_OUT/emulator-version.txt" 2>&1
if "$ANDROID_HOME/emulator/emulator" -accel-check > "$JR_ANDROID_OUT/accel-check.txt" 2>&1; then
    export JR_ANDROID_ACCEL=auto
else
    export JR_ANDROID_ACCEL=off
fi
dpkg-query -W -f='${binary:Package}\t${Version}\n' > "$JR_ANDROID_OUT/container-packages.txt"
xvfb-run -a python3 -B android/test-runtime.py
