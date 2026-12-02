#!/bin/bash
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y --no-install-recommends qemu-system-arm linux-image-arm64 \
    initramfs-tools e2fsprogs python3-pil vncdotool
cd /out
sha256sum -c SHA256SUMS
mkdir screenshot-root
tar -xzf jr-os-lite-arm64.tar.gz -C screenshot-root
kernel=$(ls -1 /boot/vmlinuz-* | sort -V | tail -1)
version=${kernel#/boot/vmlinuz-}
mkdir -p screenshot-root/usr/lib/modules
cp -a "/lib/modules/$version" screenshot-root/usr/lib/modules/
# Same disposable locked autologin fixture used by the existing QEMU tests.
# No production source/archive changes, screenshot widgets or guest test apps.
chroot screenshot-root useradd -m jr-test
printf 'jr-test:*\n' | chroot screenshot-root chpasswd -e
cat > screenshot-root/etc/lightdm/lightdm.conf.d/90-jr-ci.conf <<'EOF'
[Seat:*]
autologin-user=jr-test
autologin-session=jr-os-lite
autologin-user-timeout=0
EOF
truncate -s 1536M screenshot-root.ext4
mkfs.ext4 -q -F -d screenshot-root screenshot-root.ext4
export JR_CAPTURE_KERNEL="$kernel" JR_CAPTURE_INITRD="/boot/initrd.img-$version"
timeout 360 python3 -u -B /input/.capture/qmp-capture.py
