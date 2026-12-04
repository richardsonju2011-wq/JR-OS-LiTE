#!/bin/bash
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
arch=$(dpkg --print-architecture)
case "$arch" in
    arm64) emulator=qemu-system-aarch64; machine=virt; kernel_package=linux-image-arm64; serial=ttyAMA0; emulator_package=qemu-system-arm ;;
    amd64) emulator=qemu-system-x86_64; machine=q35; kernel_package=linux-image-amd64; serial=ttyS0; emulator_package=qemu-system-x86 ;;
    *) exit 1 ;;
esac
cd /out
sha256sum -c SHA256SUMS
apt-get update
apt-get install -y --no-install-recommends "$emulator_package" "$kernel_package" \
    initramfs-tools e2fsprogs plymouth plymouth-themes python3-pil xdotool
install -d /usr/share/plymouth/themes/jr
install -m 0644 /input/debian/plymouth/* /usr/share/plymouth/themes/jr/
printf '\nvirtio_gpu\n' >> /etc/initramfs-tools/modules
plymouth-set-default-theme -R jr
work=$(mktemp -d)
root=$work/root
mkdir "$root"
tar -xzf "/out/jr-os-lite-$arch.tar.gz" -C "$root"
kernel=$(ls -1 /boot/vmlinuz-* | sort -V | tail -1)
version=${kernel#/boot/vmlinuz-}
mkdir -p "$root/usr/lib/modules"
cp -a "/lib/modules/$version" "$root/usr/lib/modules/"
# This temporary, isolated VM login is excluded from the distributable rootfs.
chroot "$root" useradd -m jr-test
# Desktop-cycle tests represent an existing account. The separate onboarding
# suite must qualify first-account creation and the full setup wizard.
install -d "$root/home/jr-test/.config/jr-os-lite"
printf '%s\n' '{"schema":1,"preferences":{"desktop":"lite","browser":"later","automatic_login":false,"performance":"maximum","updates":"manual"},"complete":true,"applied":[]}' > "$root/home/jr-test/.config/jr-os-lite/setup.json"
chown -R "$(chroot "$root" id -u jr-test):$(chroot "$root" id -g jr-test)" "$root/home/jr-test/.config"
install -m 0644 /input/debian/jr-lite.desktop "$root/usr/share/xsessions/"
install -m 0644 /input/debian/jr-gnome.desktop "$root/usr/share/xsessions/"
printf '%s\n' "${JR_TEST_MODE:-lite}" > "$root/etc/jr-test-mode"
printf 'jr-test:*\n' | chroot "$root" chpasswd -e
# Random throwaway password exists only in this disposable VM, never the rootfs
# archive. It exercises normal PAM password login after the first autologin.
python3 -c 'import secrets; print(secrets.token_hex(16))' > "$root/root/jr-ci-password"
chmod 600 "$root/root/jr-ci-password"
printf 'jr-test:%s\n' "$(cat "$root/root/jr-ci-password")" | chroot "$root" chpasswd
cp /usr/bin/xdotool "$root/usr/bin/"
find /usr/lib -name 'libxdo.so*' -exec cp -a --parents '{}' "$root" \;
cat > "$root/etc/gdm3/daemon.conf" <<EOF
[daemon]
WaylandEnable=false
AutomaticLoginEnable=true
AutomaticLogin=jr-test
RemoteLoginEnable=false
EOF
install -d "$root/var/lib/AccountsService/users"
printf '[User]\nSession=jr-%s\nXSession=jr-%s\nSystemAccount=false\n' \
    "${JR_TEST_MODE:-lite}" "${JR_TEST_MODE:-lite}" > "$root/var/lib/AccountsService/users/jr-test"
install -m 0755 /input/debian/qemu-desktop-check "$root/usr/bin/"
install -m 0644 /input/debian/measure-session.py "$root/usr/bin/"
install -m 0644 /input/debian/qemu-user-command.py "$root/usr/bin/"
install -m 0644 /input/debian/qemu-session-switch.py "$root/usr/bin/"
install -m 0644 /input/debian/qemu-gdm-widget.py "$root/usr/bin/"
if [ "${JR_TEST_SWITCH:-0}" = 1 ]; then touch "$root/etc/jr-test-switch"; fi
install -m 0644 /input/debian/qemu-desktop-check.service "$root/etc/systemd/system/"
systemctl --root="$root" enable qemu-desktop-check.service
# The test service owns the emulated serial output. A concurrent agetty can
# vhangup/reset that same TTY and signal probes while they write their samples.
# This fixture-only mask leaves the archived rootfs and its consoles unchanged.
systemctl --root="$root" mask "serial-getty@$serial.service"
truncate -s 6G "$work/root.ext4"
mkfs.ext4 -q -F -d "$root" "$work/root.ext4"
set +e
timeout 900 python3 -B /input/debian/capture-boot.py "$emulator" -machine "$machine" -cpu max -accel tcg -smp 2 -m 3072 \
    -vnc 127.0.0.1:0 -serial stdio -monitor none -nic none -no-reboot \
    -device virtio-gpu-pci,xres=1920,yres=1080 \
    -drive "file=$work/root.ext4,format=raw,if=virtio" \
    -kernel "$kernel" -initrd "/boot/initrd.img-$version" \
    -append "root=/dev/vda rw console=tty0 console=$serial splash plymouth.ignore-serial-consoles" | tee "$work/boot.log" /evidence/boot.log
rc=${PIPESTATUS[0]}
set -e
test "$rc" -eq 0
tr -d '\r' < "$work/boot.log" | grep -Fx JR_DEBIAN_DESKTOP_READY
if [ "${JR_TEST_SWITCH:-0}" = 1 ]; then
    tr -d '\r' < "$work/boot.log" | grep -Fx JR_SESSION_SWITCHES_PASSED
fi
