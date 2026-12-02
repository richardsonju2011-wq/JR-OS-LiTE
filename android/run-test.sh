#!/bin/bash
set -euo pipefail
mkdir -p "$HOME" "$ANDROID_USER_HOME" "$ANDROID_EMULATOR_HOME"
python3 -B scripts/guest_profile.py --probe-host > "$JR_ANDROID_OUT/container-probe.json"
libdirs=$(find "$ANDROID_HOME/emulator/lib64" -name '*.so*' -printf '%h\n' | sort -u | paste -sd:)
# The SDK launcher supplies its bundled library paths before execing QEMU.
LD_LIBRARY_PATH="$libdirs${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}" \
    ldd "$ANDROID_HOME/emulator/qemu/linux-x86_64/qemu-system-x86_64" > "$JR_ANDROID_OUT/emulator-libraries.txt"
if grep -q 'not found' "$JR_ANDROID_OUT/emulator-libraries.txt"; then
    cat "$JR_ANDROID_OUT/emulator-libraries.txt"
    exit 1
fi
"$ANDROID_HOME/emulator/emulator" -version > "$JR_ANDROID_OUT/emulator-version.txt" 2>&1
if "$ANDROID_HOME/emulator/emulator" -accel-check > "$JR_ANDROID_OUT/accel-check.txt" 2>&1; then
    export JR_ANDROID_ACCEL=auto
else
    export JR_ANDROID_ACCEL=off
fi
dpkg-query -W -f='${binary:Package}\t${Version}\n' > "$JR_ANDROID_OUT/container-packages.txt"
xvfb-run -a python3 -B android/test-runtime.py
