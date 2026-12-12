#!/bin/bash
# Research candidate only. Never include the virtual installer account/timers.
set -euo pipefail
test -f /.dockerenv
test -f /current-rootfs/jr-os-lite-arm64.tar.gz
test ! -e /out/obiwan-current
for symbol in CONFIG_USB_XHCI_HCD CONFIG_USB_XHCI_MTK CONFIG_USB_STORAGE CONFIG_SCSI CONFIG_BLK_DEV_SD CONFIG_USB_MTU3 CONFIG_PHY_MTK_TPHY CONFIG_PHY_MTK_XSPHY; do
    grep -Fx "$symbol=y" /out/jr.config
done
export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y --no-install-recommends device-tree-compiler u-boot-tools \
    vboot-kernel-utils lz4 python3 cgpt e2fsprogs
(cd /current-rootfs && sha256sum -c SHA256SUMS)
mkdir /out/obiwan-current
cd /out/obiwan-current
dtb=/out/kernel-build/arch/arm64/boot/dts/mediatek
mkdir overlay-build
for name in mt8189-skywalker-obiwan-kb mt8189-skywalker-obiwan-rt5682s-rt1019p; do
    cp "$dtb/$name.dtbo" overlay-build/
done
fdtoverlay -i "$dtb/mt8189-skywalker-obiwan.dtb" -o merged.dtb \
    overlay-build/mt8189-skywalker-obiwan-kb.dtbo overlay-build/mt8189-skywalker-obiwan-rt5682s-rt1019p.dtbo
python3 -B /input/scripts/isolate_dtb.py merged.dtb isolated.dtb > isolation.json
python3 -B /input/scripts/validate_obiwan_dtb.py isolated.dtb > dt-validation.json
python3 -B /input/scripts/check_storage_mapping.py /input/hardware/build011-round1/observations.json isolation.json > storage-mapping.json
lz4 -f /out/kernel-build/arch/arm64/boot/Image Image.lz4
SOURCE_DATE_EPOCH=1796083200 mkimage -D '-I dts -O dtb -p 2048' -f auto -A arm64 -O linux -T kernel \
    -C lz4 -a 0 -d Image.lz4 -b isolated.dtb jr-obiwan.itb
printf '%s\n' 'console=tty1 root=PARTUUID=%U/PARTNROFF=1 rootwait ro noresume' > cmdline
dd if=/dev/zero of=bootloader.bin bs=512 count=1 status=none
keys=/usr/share/vboot/devkeys
vbutil_kernel --pack jr-obiwan-research.kpart --keyblock "$keys/kernel.keyblock" \
    --signprivate "$keys/kernel_data_key.vbprivk" --version 1 --config cmdline \
    --bootloader bootloader.bin --vmlinuz jr-obiwan.itb --arch arm
cp "$keys/kernel_subkey.vbpubk" jr-developer.vbpubk
vbutil_kernel --verify jr-obiwan-research.kpart --signpubkey jr-developer.vbpubk > signature-check.txt
mkdir clean-root
tar -xzf /current-rootfs/jr-os-lite-arm64.tar.gz -C clean-root
test "$(dpkg-query --admindir="$PWD/clean-root/var/lib/dpkg" -W -f='${Version}' libsystemd-shared)" = "$(cat /out/systemd-version.txt)"
cp -a /out/systemd-overlay/usr/. clean-root/usr/
cp -a /out/new-modules/lib/modules clean-root/usr/lib/
# No test user, embedded password, auto-login or qualification service enters
# this candidate. Exact source rootfs is distinct from installer-source.img.
test ! -e clean-root/root/jr-ci-password
test ! -e clean-root/home/jr-test
test ! -e clean-root/etc/systemd/system/jr-qualification.timer
! grep -q '^jr-test:' clean-root/etc/passwd
! grep -Eq '^[[:space:]]*AutomaticLoginEnable[[:space:]]*=[[:space:]]*true' clean-root/etc/gdm3/daemon.conf
printf '%s\n' '/dev/root / ext4 rw,relatime 0 0' > clean-root/etc/fstab
python3 -B /input/scripts/debian_external.py --root clean-root \
    --signed-kernel jr-obiwan-research.kpart --public-key jr-developer.vbpubk \
    --root-mib 4096 --output "$PWD/JR-OS-LiTE-Obiwan-ARM64.candidate.img" > image-structure.json
sha256sum JR-OS-LiTE-Obiwan-ARM64.candidate.img jr-obiwan.itb isolated.dtb > CANDIDATE-SHA256SUMS
python3 - <<'PY'
import json
from pathlib import Path
Path('release-gates.json').write_text(json.dumps({'candidate_only':True,'research_developer_key':True,
    'firmware_acceptance':False,'physical_boot':False,'physical_ufs_isolation':False,
    'recovery_utility_writer':False,'disk_installer':False,'publish_binary':False,
    'notice':'Do not rename test fixtures into deliverables. No Chromebook firmware/settings/storage changes.'},indent=2)+'\n')
PY
