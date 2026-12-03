#!/bin/bash
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
test "$(dpkg --print-architecture)" = arm64
cd /out
sha256sum -c SHA256SUMS
apt-get update
apt-get install -y --no-install-recommends qemu-system-arm linux-image-arm64 \
    initramfs-tools e2fsprogs plymouth plymouth-themes python3-pil
install -d /usr/share/plymouth/themes/jr
install -m 0644 /input/debian/plymouth/* /usr/share/plymouth/themes/jr/
printf '\nvirtio_gpu\n' >> /etc/initramfs-tools/modules
plymouth-set-default-theme -R jr
work=$(mktemp -d)
root=$work/root
mkdir "$root"
tar -xzf /out/jr-os-lite-arm64.tar.gz -C "$root"
kernel=$(ls -1 /boot/vmlinuz-* | sort -V | tail -1)
version=${kernel#/boot/vmlinuz-}
mkdir -p "$root/usr/lib/modules"
cp -a "/lib/modules/$version" "$root/usr/lib/modules/"
# This temporary, isolated VM login is excluded from the distributable rootfs.
chroot "$root" useradd -m jr-test
install -m 0644 /input/debian/jr-lite.desktop "$root/usr/share/xsessions/"
install -m 0644 /input/debian/jr-gnome.desktop "$root/usr/share/xsessions/"
printf '%s\n' "${JR_TEST_MODE:-lite}" > "$root/etc/jr-test-mode"
printf 'jr-test:*\n' | chroot "$root" chpasswd -e
cat > "$root/etc/lightdm/lightdm.conf.d/90-jr-ci.conf" <<'EOF'
[Seat:*]
autologin-user=jr-test
autologin-session=jr-lite
autologin-user-timeout=0
EOF
if [ "${JR_TEST_MODE:-lite}" = gnome ]; then
    sed -i 's/autologin-session=jr-lite/autologin-session=jr-gnome/' "$root/etc/lightdm/lightdm.conf.d/90-jr-ci.conf"
fi
install -m 0755 /input/debian/qemu-desktop-check "$root/usr/bin/"
install -m 0644 /input/debian/qemu-desktop-check.service "$root/etc/systemd/system/"
systemctl --root="$root" enable qemu-desktop-check.service
truncate -s 6G "$work/root.ext4"
mkfs.ext4 -q -F -d "$root" "$work/root.ext4"
set +e
timeout 360 python3 -B /input/debian/capture-boot.py qemu-system-aarch64 -machine virt -cpu max -accel tcg -smp 2 -m 3072 \
    -vnc 127.0.0.1:0 -serial stdio -monitor none -nic none -no-reboot \
    -device virtio-gpu-pci,xres=1920,yres=1080 \
    -drive "file=$work/root.ext4,format=raw,if=virtio" \
    -kernel "$kernel" -initrd "/boot/initrd.img-$version" \
    -append "root=/dev/vda rw console=tty0 console=ttyAMA0 splash plymouth.ignore-serial-consoles" | tee "$work/boot.log"
rc=${PIPESTATUS[0]}
set -e
test "$rc" -eq 0
tr -d '\r' < "$work/boot.log" | grep -Fx JR_DEBIAN_DESKTOP_READY
