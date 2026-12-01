#!/bin/bash
set -euo pipefail

# Use a disposable Debian container. All output paths are ordinary files.
export DEBIAN_FRONTEND=noninteractive SOURCE_DATE_EPOCH=1796083200
apt-get update
apt-get install -y --no-install-recommends ca-certificates curl python3 \
    device-tree-compiler u-boot-tools vboot-kernel-utils lz4
python3 -B /input/scripts/test_isolate_dtb.py
cd /out
test ! -e jr-obiwan-research.kpart
url=https://github.com/hexdump0815/linux-chromeos-kernel/releases/download/6.6.119-skw-150%2B/6.6.119-skw-150%2B.tar.gz
curl -fL --retry 2 "$url" -o kernel-reference.tar.gz
printf '%s  %s\n' 2c8d6354adae3ff2d11c98fb7bb015cdec12fcfd73c268e2306d4ff7ea26bc18 \
    kernel-reference.tar.gz | sha256sum -c -
mkdir kernel-input
tar -xzf kernel-reference.tar.gz -C kernel-input \
    boot/Image-6.6.119-skw-150+ \
    boot/config-6.6.119-skw-150+ \
    boot/dtb-6.6.119-skw-150+/mt8189-skywalker-obiwan.dtb
printf '%s  %s\n' f9e6cb776b5c5963890406539d8ab0816a7abba646ee2938b20f4fb2f3e17f3b \
    kernel-input/boot/config-6.6.119-skw-150+ | sha256sum -c -
python3 -B /input/scripts/review_kernel.py \
    kernel-input/boot/config-6.6.119-skw-150+ > kernel-security-review.json
python3 -B /input/scripts/isolate_dtb.py \
    kernel-input/boot/dtb-6.6.119-skw-150+/mt8189-skywalker-obiwan.dtb \
    isolated-obiwan.dtb > isolation.json
lz4 -f kernel-input/boot/Image-6.6.119-skw-150+ Image.lz4
mkimage -D "-I dts -O dtb -p 2048" -f auto -A arm64 -O linux \
    -T kernel -C lz4 -a 0 -d Image.lz4 -b isolated-obiwan.dtb jr-obiwan.itb
dumpimage -l jr-obiwan.itb > fit-inventory.txt
printf '%s\n' 'console=tty1 root=PARTUUID=%U/PARTNROFF=1 rootwait ro noresume' > cmdline
dd if=/dev/zero of=bootloader.bin bs=512 count=1 status=none
keydir=/usr/share/vboot/devkeys
vbutil_kernel --pack jr-obiwan-research.kpart --keyblock "$keydir/kernel.keyblock" \
    --signprivate "$keydir/kernel_data_key.vbprivk" --version 1 --config cmdline \
    --bootloader bootloader.bin --vmlinuz jr-obiwan.itb --arch arm
cp "$keydir/kernel_subkey.vbpubk" jr-developer.vbpubk
vbutil_kernel --verify jr-obiwan-research.kpart --signpubkey jr-developer.vbpubk \
    > signature-check.txt
futility dump_kernel_config jr-obiwan-research.kpart > signed-cmdline.txt
sha256sum jr-obiwan-research.kpart jr-obiwan.itb isolated-obiwan.dtb \
    jr-developer.vbpubk isolation.json > FIT-SHA256SUMS
