#!/bin/bash
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y --no-install-recommends qemu-system-arm e2fsprogs curl ca-certificates kmod python3 systemd
cd /out
curl -fL --retry 2 https://github.com/richardsonju2011-wq/JR-OS-LiTE/releases/download/build-005-debian/jr-os-lite-arm64.tar.gz -o preserved-build005.tar.gz
printf '%s  %s\n' 19efaf9f3a5833adbe6965b0806c5701f50eee9bd65d77baf58348ce9dd98bb4 preserved-build005.tar.gz | sha256sum -c -
mkdir qemu-root
tar -xzf preserved-build005.tar.gz -C qemu-root
test "$(dpkg-query --admindir="$PWD/qemu-root/var/lib/dpkg" -W -f='${Version}' libsystemd-shared)" = "$(cat systemd-version.txt)"
cp -a systemd-overlay/usr/. qemu-root/usr/
cp -a new-modules/lib/modules qemu-root/usr/lib/
install -m 0755 /input/debian/jr-debian-session qemu-root/usr/bin/
install -m 0644 /input/debian/jr-desktop.service qemu-root/usr/lib/systemd/user/
install -d qemu-root/usr/share/applications
install -m 0644 /input/debian/jr-android.desktop qemu-root/usr/share/applications/
for component in desktop installer inspect_image android_runtime android_emulator android_apps build_metadata shell desktop_mode; do
    install -m 0644 "/input/scripts/$component.py" qemu-root/usr/share/jr-os-lite/
done
chroot qemu-root useradd -m jr-test
printf 'jr-test:*\n' | chroot qemu-root chpasswd -e
cat > qemu-root/etc/lightdm/lightdm.conf.d/90-jr-ci.conf <<'EOF'
[Seat:*]
autologin-user=jr-test
autologin-session=jr-os-lite
autologin-user-timeout=0
EOF
install -m 0755 /input/debian/qemu-desktop-check qemu-root/usr/bin/
# Desktop observer dependencies belong in this disposable test filesystem too.
# No kernel source/configuration or preserved rootfs archive is changed.
install -m 0644 /input/debian/qemu-user-command.py /input/debian/measure-session.py qemu-root/usr/bin/
install -m 0755 /input/kernel/qemu-security-check qemu-root/usr/bin/
install -m 0755 /out/jr-mount-probe qemu-root/usr/bin/
install -m 0755 /out/jr-test-mount-compat qemu-root/usr/bin/
cat > qemu-root/etc/systemd/system/jr-kernel-test.service <<'EOF'
[Unit]
Description=Test kernel security after the graphical target is active
After=graphical.target
[Service]
Type=oneshot
ExecStart=/usr/bin/qemu-security-check
EOF
cat > qemu-root/etc/systemd/system/jr-kernel-test.timer <<'EOF'
[Unit]
Description=Schedule VM-only kernel qualification
[Timer]
OnBootSec=20
Unit=jr-kernel-test.service
[Install]
WantedBy=timers.target
EOF
systemctl --root="$PWD/qemu-root" enable jr-kernel-test.timer
mkdir -p qemu-root/usr/lib/jr-kernel-tests
cp jr-probe-signed.ko qemu-root/usr/lib/jr-kernel-tests/signed.ko
cp jr-probe-unsigned.ko qemu-root/usr/lib/jr-kernel-tests/unsigned.ko
truncate -s 1536M qemu-root.ext4
mkfs.ext4 -q -F -d qemu-root qemu-root.ext4
set +e
timeout 480 qemu-system-aarch64 -machine virt -cpu max -accel tcg -smp 2 -m 2048 \
    -display none -serial stdio -monitor none -nic none -no-reboot -device virtio-gpu-pci \
    -drive file=/out/qemu-root.ext4,format=raw,if=virtio \
    -kernel /out/kernel-build/arch/arm64/boot/Image \
    -append 'root=/dev/vda rw console=ttyAMA0 systemd.journald.forward_to_console=1' \
    > security-boot.log 2>&1
rc=$?
set -e
cat security-boot.log
test "$rc" -eq 0
grep -qx 'JR_KERNEL_SECURITY_READY' <(tr -d '\r' < security-boot.log)
grep -qx 'JR_ORDINARY_MOUNT_CONTROL_PASSED' <(tr -d '\r' < security-boot.log)
grep -qx 'JR_SECURE_MOUNT_REGRESSION_PASSED' <(tr -d '\r' < security-boot.log)
grep -qx 'JR_GRAPHICAL_TARGET_ACTIVE' <(tr -d '\r' < security-boot.log)
grep -qx 'JR_DEBIAN_DESKTOP_READY' <(tr -d '\r' < security-boot.log)
! grep -q 'JR_KERNEL_SECURITY_FAILED\|Kernel panic' security-boot.log
python3 - <<'PY' > runtime-security.json
import json
print(json.dumps({'compiled_kernel_qemu_boot':True, 'signed_module_load':True,
 'unsigned_module_rejected':True,'loadpin_other_filesystem_rejected':True,
 'chromiumos_symlink_mount_rejected':True,'unprivileged_dmesg_rejected':True,
 'ordinary_mount_control':True,
 'secure_mount_regression':True,
 'graphical_target_active':True,
 'native_graphical_desktop':True,'target_hardware_qualified':False,
 'scope':'Same newly compiled ARM64 kernel on QEMU virt, not MT8189 hardware. LSM presence does not qualify SELinux/AppArmor/SafeSetID/BPF policy coverage.'},indent=2))
PY
chmod 0644 security-boot.log
# Discard this disposable login/test filesystem, not the preserved archive.
rm qemu-root.ext4
rm -rf qemu-root
