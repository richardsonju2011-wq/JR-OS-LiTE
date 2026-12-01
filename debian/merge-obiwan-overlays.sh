#!/bin/bash
set -euo pipefail
source_root=/input/hardware/overlay-source
# Verify original source bytes before preprocessing; retain source licenses.
python3 - "$source_root" <<'PY'
import hashlib, json, pathlib, sys
root = pathlib.Path(sys.argv[1])
for name, expected in json.loads((root / 'manifest.json').read_text())['files'].items():
    if hashlib.sha256((root / name).read_bytes()).hexdigest() != expected:
        raise SystemExit('source hash mismatch: ' + name)
PY
mkdir overlay-build
cp -R "$source_root/include" overlay-build/
# Git stores this binding as a relative symbolic link. Materialize its target
# in the disposable build directory so Windows source checkouts need no links.
cp overlay-build/include/uapi/linux/input-event-codes.h \
    overlay-build/include/dt-bindings/input/linux-event-codes.h
overlays=()
for name in mt8189-skywalker-obiwan-kb mt8189-skywalker-obiwan-rt5682s-rt1019p; do
    cpp -nostdinc -undef -D__DTS__ -x assembler-with-cpp \
        -I overlay-build/include \
        "$source_root/arch/arm64/boot/dts/mediatek/$name.dtso" > "overlay-build/$name.dts"
    dtc -@ -I dts -O dtb -o "overlay-build/$name.dtbo" "overlay-build/$name.dts"
    overlays+=("overlay-build/$name.dtbo")
done
fdtoverlay -i kernel-input/boot/dtb-6.6.119-skw-150+/mt8189-skywalker-obiwan.dtb \
    -o merged-obiwan.dtb "${overlays[@]}"
python3 -B /input/scripts/isolate_dtb.py merged-obiwan.dtb isolated-obiwan.dtb > isolation.json
python3 -B /input/scripts/validate_obiwan_dtb.py isolated-obiwan.dtb > dt-validation.json
# Regression: fail closed when an overlay property is lost after composition.
cp isolated-obiwan.dtb negative-keymap.dtb
keyboard=$(fdtget isolated-obiwan.dtb /__symbols__ keyboard_controller)
fdtput -d negative-keymap.dtb "$keyboard" linux,keymap
if python3 -B /input/scripts/validate_obiwan_dtb.py negative-keymap.dtb > /dev/null 2>&1; then
    echo 'validator accepted a missing keyboard map' >&2
    exit 1
fi
rm negative-keymap.dtb
