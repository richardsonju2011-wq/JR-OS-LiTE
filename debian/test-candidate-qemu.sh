#!/bin/bash
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y --no-install-recommends qemu-system-arm linux-image-arm64 \
    initramfs-tools cgpt
cd /out
sha256sum -c IMAGE-SHA256SUMS
before=$(sha256sum jr-obiwan-external.img)
kernel=$(ls -1 /boot/vmlinuz-* | sort -V | tail -1)
version=${kernel#/boot/vmlinuz-}
root_uuid=$(cgpt show -i 3 -u jr-obiwan-external.img | tr 'A-F' 'a-f')
log=$(mktemp)
set +e
# Direct boot of the generic kernel tests the GPT disk/rootfs only.
# Snapshot mode keeps the external candidate bytes untouched.
timeout 120 qemu-system-aarch64 -machine virt -cpu max -accel tcg -smp 2 -m 1536 \
    -display none -serial stdio -monitor none -nic none -no-reboot \
    -drive file=/out/jr-obiwan-external.img,format=raw,if=virtio,snapshot=on \
    -kernel "$kernel" -initrd "/boot/initrd.img-$version" \
    -append "root=PARTUUID=$root_uuid ro console=ttyAMA0 systemd.unit=multi-user.target" \
    > "$log" 2>&1
rc=$?
set -e
cat "$log"
test "$rc" -eq 124
grep -q 'Debian GNU/Linux 13' "$log"
grep -q 'Reached target .*Multi-User System' "$log"
! grep -q 'Kernel panic' "$log"
test "$(sha256sum jr-obiwan-external.img)" = "$before"
printf 'JR_GPT_ROOTFS_QEMU_VERIFIED\n'
