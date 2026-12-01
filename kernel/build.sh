#!/bin/bash
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive SOURCE_DATE_EPOCH=1796083200
export KBUILD_BUILD_TIMESTAMP='2026-12-01 00:00:00 UTC' KBUILD_BUILD_USER=jr KBUILD_BUILD_HOST=ci
apt-get update
apt-get install -y --no-install-recommends git ca-certificates curl build-essential \
    clang lld llvm flex bison bc libssl-dev libelf-dev dwarves zlib1g-dev \
    python3 device-tree-compiler openssl kmod ccache
export CCACHE_DIR=/ccache CCACHE_BASEDIR=/out/kernel-source
ccache --max-size=4G
trap 'ccache --show-stats > /out/ccache-stats.txt' EXIT
cd /out
rev=0e760c82fdf40d3162b8ddd15cb60a03f8b54c49
mkdir kernel-source
cd kernel-source
git init -q
git remote add origin https://chromium.googlesource.com/chromiumos/third_party/kernel
git -c http.version=HTTP/1.1 fetch --depth=1 origin "$rev"
git checkout -q --detach FETCH_HEAD
test "$(git rev-parse HEAD)" = "$rev"
git apply --check /input/kernel/jpeg-error-code.patch
git apply /input/kernel/jpeg-error-code.patch
git apply --check /input/kernel/vcp-core-token.patch
git apply /input/kernel/vcp-core-token.patch
sha256sum /input/kernel/*.patch > /out/source-patch-SHA256SUMS
sha256sum chromeos/config/chromeos/base.config \
    chromeos/config/chromeos/arm64/common.config \
    chromeos/config/chromeos/arm64/chromiumos-mediatek.flavour.config > /out/config-fragments-SHA256SUMS
# Preserve the previously verified overlay source bytes while compiling them
# with the new kernel's own headers and DT compiler.
python3 - <<'PY'
import hashlib, json, pathlib
manifest = json.loads(pathlib.Path('/input/hardware/overlay-source/manifest.json').read_text())
for name in ('mt8189-skywalker-obiwan-kb.dtso', 'mt8189-skywalker-obiwan-rt5682s-rt1019p.dtso'):
    path = 'arch/arm64/boot/dts/mediatek/' + name
    if hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest() != manifest['files'][path]:
        raise SystemExit('review changed overlay before building: ' + path)
PY
build=/out/kernel-build
mkdir "$build"
CHROMEOS_KERNEL_FAMILY=chromeos bash chromeos/scripts/prepareconfig chromiumos-mediatek "$build/.config"
make O="$build" ARCH=arm64 LLVM=1 olddefconfig
cp "$build/.config" /out/reference.config
bash scripts/kconfig/merge_config.sh -m -O "$build" /out/reference.config /input/kernel/jr-debian.config
make O="$build" ARCH=arm64 LLVM=1 olddefconfig
cp "$build/.config" /out/jr.config
python3 -B /input/kernel/check_config.py /out/reference.config /out/jr.config > /out/config-review.json
python3 -B /input/scripts/review_kernel.py /out/jr.config > /out/kernel-security-review.json
python3 -B /input/scripts/qualify_kernel.py /out/jr.config --baseline /out/reference.config \
    --observations /input/hardware/build011-round1/observations.json > /out/kernel-qualification.json
# Bound native compilation by available RAM and CPU. Leave disk headroom.
mem_kib=$(awk '/MemAvailable:/{print $2}' /proc/meminfo)
jobs=$((mem_kib / 2097152))
cpu=$(nproc)
((jobs > cpu)) && jobs=$cpu
((jobs > 4)) && jobs=4
((jobs < 1)) && jobs=1
free_kib=$(df -Pk /out | awk 'NR==2 {print $4}')
test "$free_kib" -ge 8388608
printf '{"jobs":%s,"mem_available_kib":%s,"disk_free_kib":%s}\n' "$jobs" "$mem_kib" "$free_kib" > /out/build-resources.json
clang --version > /out/toolchain.txt
ld.lld --version >> /out/toolchain.txt
dpkg-query -W -f='${binary:Package}\t${Version}\n' > /out/build-packages.txt
make -k O="$build" ARCH=arm64 LLVM=1 CC='ccache clang' -j"$jobs" Image modules \
    mediatek/mt8189-skywalker-obiwan.dtb \
    mediatek/mt8189-skywalker-obiwan-kb.dtbo \
    mediatek/mt8189-skywalker-obiwan-rt5682s-rt1019p.dtbo
version=$(make -s O="$build" ARCH=arm64 LLVM=1 kernelrelease)
ccache --show-stats > /out/ccache-stats.txt
printf '%s\n' "$version" > /out/kernel-version.txt
make O="$build" ARCH=arm64 LLVM=1 INSTALL_MOD_PATH=/out/new-modules INSTALL_MOD_STRIP=1 modules_install
mkdir /out/probe
cp /input/kernel/jr_probe.c /input/kernel/Makefile /out/probe/
make O="$build" ARCH=arm64 LLVM=1 M=/out/probe -j"$jobs" modules
cp /out/probe/jr_probe.ko /out/jr-probe-unsigned.ko
cp /out/probe/jr_probe.ko /out/jr-probe-signed.ko
"$build/scripts/sign-file" sha256 "$build/certs/signing_key.pem" \
    "$build/certs/signing_key.x509" /out/jr-probe-signed.ko
modinfo -F signer /out/jr-probe-signed.ko > /out/probe-signer.txt
test -s /out/probe-signer.txt
clang -O2 -static /input/kernel/mount-probe.c -o /out/jr-mount-probe
sha256sum "$build/arch/arm64/boot/Image" /out/jr.config /out/reference.config > /out/KERNEL-SHA256SUMS
