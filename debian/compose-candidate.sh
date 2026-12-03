#!/bin/bash
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y --no-install-recommends cgpt vboot-kernel-utils e2fsprogs \
    ca-certificates curl python3
cd /out
test ! -e jr-obiwan-external.img
curl -fL --retry 2 \
    https://github.com/richardsonju2011-wq/JR-OS-LiTE/releases/download/build-005-debian/jr-os-lite-arm64.tar.gz \
    -o preserved-build005.tar.gz
printf '%s  %s\n' 19efaf9f3a5833adbe6965b0806c5701f50eee9bd65d77baf58348ce9dd98bb4 \
    preserved-build005.tar.gz | sha256sum -c -
mkdir candidate-root
tar -xzf preserved-build005.tar.gz -C candidate-root
# Add the reviewed RC user-space changes to a staging copy, leaving the pinned
# released rootfs archive intact. Package contents and Android autostart stay unchanged.
for component in desktop installer inspect_image android_runtime android_emulator android_apps build_metadata shell desktop_mode; do
    install -m 0644 "/input/scripts/$component.py" candidate-root/usr/share/jr-os-lite/
done
# The kernel initially mounts only its selected external root read-only. Let
# systemd remount that same root for login state; list no other storage/mounts.
printf '%s\n' '/dev/root / ext4 rw,relatime 0 0' > candidate-root/etc/fstab
# Preserve the released userspace while adding the matching candidate modules.
mkdir -p candidate-root/usr/lib/modules
tar -xzf kernel-reference.tar.gz -C candidate-root/usr lib/modules
python3 -B /input/scripts/debian_external.py --root candidate-root \
    --signed-kernel jr-obiwan-research.kpart --public-key jr-developer.vbpubk \
    --output /out/jr-obiwan-external.img > candidate-report.json
python3 -B /input/scripts/inspect_image.py jr-obiwan-external.img
sha256sum jr-obiwan-external.img > IMAGE-SHA256SUMS
