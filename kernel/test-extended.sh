#!/bin/bash
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y --no-install-recommends qemu-system-arm e2fsprogs python3 systemd cgpt vboot-kernel-utils
cd /out
mkdir extended-root
tar -xzf preserved-build005.tar.gz -C extended-root
cp -a systemd-overlay/usr/. extended-root/usr/
cp -a new-modules/lib/modules extended-root/usr/lib/
install -m 0755 /input/debian/jr-debian-session extended-root/usr/bin/
install -m 0644 /input/debian/jr-desktop.service extended-root/usr/lib/systemd/user/
install -d extended-root/usr/share/applications
install -m 0644 /input/debian/jr-android.desktop extended-root/usr/share/applications/
for component in desktop installer inspect_image android_runtime android_emulator android_apps build_metadata shell desktop_mode; do
    install -m 0644 "/input/scripts/$component.py" extended-root/usr/share/jr-os-lite/
done
chroot extended-root useradd -m jr-test
printf 'jr-test:*\n' | chroot extended-root chpasswd -e
cat > extended-root/etc/lightdm/lightdm.conf.d/90-jr-ci.conf <<'EOF'
[Seat:*]
autologin-user=jr-test
autologin-session=jr-os-lite
autologin-user-timeout=0
EOF
test_uid=$(chroot extended-root id -u jr-test)
test_gid=$(chroot extended-root id -g jr-test)
chown -R "$test_uid:$test_gid" extended-root/home/jr-test
for name in qualification-vm.py qualification-gui.py qemu-security-check; do
    install -m 0755 "/input/kernel/$name" extended-root/usr/bin/
done
install -m 0755 jr-mount-probe jr-test-mount-compat extended-root/usr/bin/
mkdir -p extended-root/usr/lib/jr-kernel-tests
cp jr-probe-signed.ko extended-root/usr/lib/jr-kernel-tests/signed.ko
cp jr-probe-unsigned.ko extended-root/usr/lib/jr-kernel-tests/unsigned.ko
cat > extended-root/etc/systemd/system/jr-qualification.service <<'EOF'
[Unit]
Description=Bounded VM-only release qualification
After=graphical.target
[Service]
Type=oneshot
TimeoutStartSec=1200
ExecStart=/usr/bin/qualification-vm.py
EOF
cat > extended-root/etc/systemd/system/jr-qualification.timer <<'EOF'
[Timer]
OnBootSec=20
Unit=jr-qualification.service
[Install]
WantedBy=timers.target
EOF
systemctl --root="$PWD/extended-root" enable jr-qualification.timer
# Dedicated disposable installation source: same reviewed kernel/libraries/JR
# components, with a VM-only locked account and qualification service. Never
# distribute this autologin test fixture or alter the preserved rootfs archive.
cp -a extended-root installer-fixture-root
rm installer-fixture-root/etc/systemd/system/timers.target.wants/jr-qualification.timer
install -m 0755 /input/kernel/installed-vm-check.py installer-fixture-root/usr/bin/
sed 's|/usr/bin/qualification-vm.py|/usr/bin/installed-vm-check.py|' \
    extended-root/etc/systemd/system/jr-qualification.service \
    > installer-fixture-root/etc/systemd/system/jr-qualification.service
systemctl --root="$PWD/installer-fixture-root" enable jr-qualification.timer
printf '%s\n' '/dev/root / ext4 rw,relatime 0 0' > installer-fixture-root/etc/fstab
python3 -B /input/scripts/debian_external.py --root installer-fixture-root \
    --signed-kernel jr-obiwan-research.kpart --public-key jr-developer.vbpubk \
    --root-mib 2304 --output /out/installer-source.img > installer-source.json
sha256sum installer-source.img > INSTALLER-SHA256SUMS
cp installer-source.img extended-root/home/jr-test/source.img
cp INSTALLER-SHA256SUMS extended-root/home/jr-test/expected.sha256
chown -R "$test_uid:$test_gid" extended-root/home/jr-test
truncate -s 8G extended-root.ext4
mkfs.ext4 -q -F -d extended-root extended-root.ext4
# One real guest reset is allowed, then the second boot requests poweroff.
set +e
timeout 1500 qemu-system-aarch64 -machine virt -cpu max -accel tcg -smp 2 -m 1024 \
    -display none -serial stdio -monitor none -nic none -device virtio-gpu-pci \
    -drive file=/out/extended-root.ext4,format=raw,if=virtio \
    -kernel /out/kernel-build/arch/arm64/boot/Image \
    -append 'root=/dev/vda rw console=ttyAMA0 systemd.journald.forward_to_console=1' > extended-boot.log 2>&1
rc=$?
set -e
cat extended-boot.log
test "$rc" -eq 0
grep -q 'JR_LIVE_INSTALLER_GUI_PASSED' extended-boot.log
grep -q 'JR_EXTENDED_REBOOT_PASSED' extended-boot.log
! grep -q 'JR_EXTENDED_FAILED\|JR_KERNEL_SECURITY_FAILED\|Kernel panic' extended-boot.log
test "$(grep -c '^JR_KERNEL_SECURITY_READY' <(tr -d '\r' < extended-boot.log))" -eq 2
e2fsck -f -n extended-root.ext4 > extended-fsck.txt 2>&1
debugfs -R 'dump /var/lib/jr-qualification/result.json /out/extended-guest.json' extended-root.ext4
debugfs -R 'dump /home/jr-test/.local/share/jr-installer/installed.img /out/installed-from-gui.img' extended-root.ext4
test -s extended-guest.json
test "$(sha256sum installed-from-gui.img | cut -d' ' -f1)" = "$(cut -d' ' -f1 INSTALLER-SHA256SUMS)"
root_uuid=$(cgpt show -i 3 -u installed-from-gui.img | tr 'A-F' 'a-f')
# Preserve the exact post-copy digest, then allow the installed disposable disk
# to make ordinary OS writes and persist a real reboot. No physical block paths.
sha256sum installed-from-gui.img > INSTALLER-COPY-SHA256SUMS
set +e
timeout 480 qemu-system-aarch64 -machine virt -cpu max -accel tcg -smp 2 -m 1024 \
    -display none -serial stdio -monitor none -nic none -device virtio-gpu-pci \
    -drive file=/out/installed-from-gui.img,format=raw,if=virtio \
    -kernel /out/kernel-build/arch/arm64/boot/Image \
    -append "root=PARTUUID=$root_uuid rw console=ttyAMA0 systemd.journald.forward_to_console=1" \
    > installer-copy-boot.log 2>&1
rc=$?
set -e
cat installer-copy-boot.log
test "$rc" -eq 0
grep -q 'JR_INSTALLED_DESKTOP_REBOOT_READY' installer-copy-boot.log
grep -q 'Started .*User Login Management' installer-copy-boot.log
! grep -q 'Kernel panic\|Read-only file system\|JR_INSTALLED_FAILED' installer-copy-boot.log
python3 -B /input/kernel/check-installed-fs.py /out
printf '{"clean_shutdown_and_fsck":true,"copied_candidate_booted":true,"postcopy_sha256_matched":true,"installed_native_desktop_reboot":true,"ram_mib":1024}\n' > extended-host.json
python3 -B /input/kernel/qualification-report.py /out
chmod 0644 extended-boot.log installer-copy-boot.log
