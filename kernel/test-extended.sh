#!/bin/bash
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y --no-install-recommends qemu-system-arm e2fsprogs python3 systemd cgpt
cd /out
mkdir extended-root
tar -xzf preserved-build005.tar.gz -C extended-root
cp -a systemd-overlay/usr/. extended-root/usr/
cp -a new-modules/lib/modules extended-root/usr/lib/
install -m 0755 /input/debian/jr-debian-session extended-root/usr/bin/
install -m 0644 /input/debian/jr-desktop.service extended-root/usr/lib/systemd/user/
for component in desktop installer inspect_image android_runtime android_apps; do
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
cp jr-obiwan-external.img extended-root/home/jr-test/source.img
cp IMAGE-SHA256SUMS extended-root/home/jr-test/expected.sha256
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
truncate -s 5G extended-root.ext4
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
debugfs -R 'dump /home/jr-test/installed.img /out/installed-from-gui.img' extended-root.ext4
test -s extended-guest.json
test "$(sha256sum installed-from-gui.img | cut -d' ' -f1)" = "$(cut -d' ' -f1 IMAGE-SHA256SUMS)"
root_uuid=$(cgpt show -i 3 -u installed-from-gui.img | tr 'A-F' 'a-f')
before=$(sha256sum installed-from-gui.img)
set +e
timeout 150 qemu-system-aarch64 -machine virt -cpu max -accel tcg -smp 2 -m 1024 \
    -display none -serial stdio -monitor none -nic none -no-reboot \
    -drive file=/out/installed-from-gui.img,format=raw,if=virtio,snapshot=on \
    -kernel /out/kernel-build/arch/arm64/boot/Image \
    -append "root=PARTUUID=$root_uuid ro console=ttyAMA0 systemd.unit=multi-user.target systemd.journald.forward_to_console=1" \
    > installer-copy-boot.log 2>&1
rc=$?
set -e
cat installer-copy-boot.log
test "$rc" -eq 124
grep -q 'Reached target .*Multi-User System' installer-copy-boot.log
grep -q 'Started .*User Login Management' installer-copy-boot.log
! grep -q 'Kernel panic\|Read-only file system' installer-copy-boot.log
test "$(sha256sum installed-from-gui.img)" = "$before"
printf '{"clean_shutdown_and_fsck":true,"copied_candidate_booted":true,"copied_candidate_unchanged":true,"ram_mib":1024}\n' > extended-host.json
python3 -B /input/kernel/qualification-report.py /out
chmod 0644 extended-boot.log installer-copy-boot.log
