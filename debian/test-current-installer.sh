#!/bin/bash
# Disposable complete-payload installation, using the actual candidate kernel.
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive SOURCE_DATE_EPOCH=1796083200
apt-get update
apt-get install -y --no-install-recommends qemu-system-arm e2fsprogs python3 systemd \
    cgpt vboot-kernel-utils device-tree-compiler u-boot-tools lz4 python3-pil xdotool
cd /out
(cd /current-rootfs && sha256sum -c SHA256SUMS)
mkdir current-installer
cd current-installer
ln -s /out/kernel-build kernel-build
# Reuse the reviewed overlay/isolation/signing inputs; these research keys do
# not establish firmware acceptance. Nothing in this directory is released.
dtb=kernel-build/arch/arm64/boot/dts/mediatek
mkdir overlay-build
cp "$dtb/mt8189-skywalker-obiwan-kb.dtbo" "$dtb/mt8189-skywalker-obiwan-rt5682s-rt1019p.dtbo" overlay-build/
fdtoverlay -i "$dtb/mt8189-skywalker-obiwan.dtb" -o merged.dtb \
    "$dtb/mt8189-skywalker-obiwan-kb.dtbo" "$dtb/mt8189-skywalker-obiwan-rt5682s-rt1019p.dtbo"
python3 -B /input/scripts/isolate_dtb.py merged.dtb isolated.dtb > isolation.json
python3 -B /input/scripts/validate_obiwan_dtb.py isolated.dtb > dt-validation.json
python3 -B /input/scripts/check_storage_mapping.py /input/hardware/build011-round1/observations.json isolation.json > storage-mapping.json
lz4 -f kernel-build/arch/arm64/boot/Image Image.lz4
mkimage -D '-I dts -O dtb -p 2048' -f auto -A arm64 -O linux -T kernel \
    -C lz4 -a 0 -d Image.lz4 -b isolated.dtb jr-obiwan.itb
printf '%s\n' 'console=tty1 root=PARTUUID=%U/PARTNROFF=1 rootwait ro noresume' > cmdline
dd if=/dev/zero of=bootloader.bin bs=512 count=1 status=none
keys=/usr/share/vboot/devkeys
vbutil_kernel --pack jr-obiwan-research.kpart --keyblock "$keys/kernel.keyblock" \
    --signprivate "$keys/kernel_data_key.vbprivk" --version 1 --config cmdline \
    --bootloader bootloader.bin --vmlinuz jr-obiwan.itb --arch arm
cp "$keys/kernel_subkey.vbpubk" jr-developer.vbpubk
vbutil_kernel --verify jr-obiwan-research.kpart --signpubkey jr-developer.vbpubk > signature-check.txt
sha256sum jr-obiwan.itb jr-obiwan-research.kpart isolated.dtb > FIT-SHA256SUMS
mkdir live-root
tar -xzf /current-rootfs/jr-os-lite-arm64.tar.gz -C live-root
test "$(dpkg-query --admindir="$PWD/live-root/var/lib/dpkg" -W -f='${Version}' libsystemd-shared)" = "$(cat /out/systemd-version.txt)"
cp -a /out/systemd-overlay/usr/. live-root/usr/
cp -a /out/new-modules/lib/modules live-root/usr/lib/
chroot live-root useradd -m jr-test
python3 -c 'import secrets; print(secrets.token_hex(16))' > live-root/root/jr-ci-password
chmod 600 live-root/root/jr-ci-password
printf 'jr-test:%s\n' "$(cat live-root/root/jr-ci-password)" | chroot live-root chpasswd
# Test login only, excluded from the archived/distributable rootfs. Actual
# authenticated GDM and lock qualification is a separate, unchanged test suite.
printf '[daemon]\nWaylandEnable=false\nAutomaticLoginEnable=true\nAutomaticLogin=jr-test\nRemoteLoginEnable=false\n' > live-root/etc/gdm3/daemon.conf
install -m 0644 /input/debian/jr-lite.desktop live-root/usr/share/xsessions/
install -d live-root/var/lib/AccountsService/users live-root/home/jr-test/.config/jr-os-lite
printf '[User]\nSession=jr-lite\nSessionType=x11\nSystemAccount=false\n' > live-root/var/lib/AccountsService/users/jr-test
printf '%s\n' '{"schema":1,"preferences":{"desktop":"lite","browser":"later","automatic_login":false,"performance":"maximum","updates":"manual"},"complete":true,"applied":[]}' > live-root/home/jr-test/.config/jr-os-lite/setup.json
uid=$(chroot live-root id -u jr-test); gid=$(chroot live-root id -g jr-test)
for script in qualification-vm.py qualification-gui.py installed-vm-check.py qemu-security-check; do
    install -m 0755 "/input/kernel/$script" live-root/usr/bin/
done
install -m 0644 /input/debian/qemu-user-command.py live-root/usr/bin/
cp /usr/bin/xdotool live-root/usr/bin/
find /usr/lib -name 'libxdo.so*' -exec cp -a --parents '{}' live-root \;
install -m 0755 /out/jr-mount-probe /out/jr-test-mount-compat live-root/usr/bin/
install -d live-root/usr/lib/jr-kernel-tests
install -m 0644 /out/jr-probe-signed.ko live-root/usr/lib/jr-kernel-tests/signed.ko
install -m 0644 /out/jr-probe-unsigned.ko live-root/usr/lib/jr-kernel-tests/unsigned.ko
printf '[Unit]\nAfter=graphical.target\n[Service]\nType=oneshot\nTimeoutStartSec=1800\nExecStart=/usr/bin/qualification-vm.py\n' > live-root/etc/systemd/system/jr-qualification.service
printf '[Timer]\nOnBootSec=20\nUnit=jr-qualification.service\n[Install]\nWantedBy=timers.target\n' > live-root/etc/systemd/system/jr-qualification.timer
systemctl --root="$PWD/live-root" enable jr-qualification.timer
systemctl --root="$PWD/live-root" mask serial-getty@ttyAMA0.service
cp -a live-root installed-fixture
sed -i 's|/usr/bin/qualification-vm.py|/usr/bin/installed-vm-check.py|' installed-fixture/etc/systemd/system/jr-qualification.service
printf '%s\n' '/dev/root / ext4 rw,relatime 0 0' > installed-fixture/etc/fstab
chown -R "$uid:$gid" live-root/home/jr-test installed-fixture/home/jr-test
# Retain the real 2.49 GB disk size if the complete payload fits; fail honestly
# rather than replacing its contents or pretending a larger image was copied.
du -sm installed-fixture > rootfs-size.txt
python3 -B /input/scripts/debian_external.py --root installed-fixture \
    --signed-kernel jr-obiwan-research.kpart --public-key jr-developer.vbpubk \
    --root-mib 2304 --output "$PWD/installer-source.img" > installer-source.json
sha256sum installer-source.img > INSTALLER-SHA256SUMS
cp installer-source.img live-root/home/jr-test/source.img
cp INSTALLER-SHA256SUMS live-root/home/jr-test/expected.sha256
chown -R "$uid:$gid" live-root/home/jr-test installed-fixture/home/jr-test
truncate -s 12G live-root.ext4
mkfs.ext4 -q -F -d live-root live-root.ext4
timeout 2100 env JR_CAPTURE_SUBDIR=installer-live JR_CAPTURE_INTERVAL=5 \
    python3 -B /input/debian/capture-boot.py qemu-system-aarch64 -machine virt -cpu max -accel tcg -smp 2 -m 3072 \
    -vnc 127.0.0.1:0 \
    -display none -serial stdio -monitor none -nic none -device virtio-gpu-pci,xres=1920,yres=1080 \
    -drive "file=$PWD/live-root.ext4,format=raw,if=virtio" \
    -kernel /out/kernel-build/arch/arm64/boot/Image \
    -append 'root=/dev/vda rw console=ttyAMA0 systemd.journald.forward_to_console=1' > live-boot.log 2>&1
grep -q JR_LIVE_INSTALLER_GUI_PASSED live-boot.log
grep -q JR_EXTENDED_REBOOT_PASSED live-boot.log
! grep -q 'JR_EXTENDED_FAILED\|JR_KERNEL_SECURITY_FAILED\|Kernel panic' live-boot.log
test "$(grep -c '^JR_KERNEL_SECURITY_READY' <(tr -d '\r' < live-boot.log))" -eq 2
e2fsck -fn live-root.ext4 > live-fsck.txt 2>&1
debugfs -R "dump /var/lib/jr-qualification/result.json $PWD/live-guest.json" live-root.ext4
debugfs -R "dump /home/jr-test/.local/share/jr-installer/installed.img $PWD/installed-from-gui.img" live-root.ext4
sha256sum installed-from-gui.img > INSTALLER-COPY-SHA256SUMS
test "$(cut -d' ' -f1 INSTALLER-COPY-SHA256SUMS)" = "$(cut -d' ' -f1 INSTALLER-SHA256SUMS)"
root_uuid=$(cgpt show -i 3 -u installed-from-gui.img | tr 'A-F' 'a-f')
timeout 600 env JR_CAPTURE_SUBDIR=installer-copied JR_CAPTURE_INTERVAL=5 \
    python3 -B /input/debian/capture-boot.py qemu-system-aarch64 -machine virt -cpu max -accel tcg -smp 2 -m 3072 \
    -vnc 127.0.0.1:0 \
    -display none -serial stdio -monitor none -nic none -device virtio-gpu-pci,xres=1920,yres=1080 \
    -drive "file=$PWD/installed-from-gui.img,format=raw,if=virtio" \
    -kernel /out/kernel-build/arch/arm64/boot/Image \
    -append "root=PARTUUID=$root_uuid rw console=ttyAMA0 systemd.journald.forward_to_console=1" > installed-boot.log 2>&1
grep -q JR_INSTALLED_DESKTOP_REBOOT_READY installed-boot.log
! grep -q 'JR_INSTALLED_FAILED\|JR_KERNEL_SECURITY_FAILED\|Kernel panic' installed-boot.log
python3 -B /input/kernel/check-installed-fs.py "$PWD"
python3 - <<'PY'
import json
from pathlib import Path
live=json.loads(Path('live-guest.json').read_text())
installed=json.loads(Path('installed-guest.json').read_text())
assert live['installer']['size_bytes']==2485125120
assert live['installer']['gui_cancellation_and_retry']
assert installed['native_desktop'] and installed['security_replayed']
Path('current-installer-verification.json').write_text(json.dumps({
    'actual_copy_bytes':live['installer']['size_bytes'],
    'sha256_before_installed_boot':live['installer']['sha256'],
    'scope':'Complete Build 020 ARM64 rootfs, candidate kernel, GDM/Lite fixture, real GUI cancellation/retry/copy, SHA-256, reboot and read-only fsck. No physical qualification or released binaries.',
    'live':live,'installed':installed},indent=2)+'\n')
PY
