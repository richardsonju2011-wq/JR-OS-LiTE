#!/bin/bash
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive SOURCE_DATE_EPOCH=1796083200
apt-get update
apt-get install -y --no-install-recommends device-tree-compiler u-boot-tools \
    vboot-kernel-utils lz4 python3 cgpt e2fsprogs qemu-system-arm
cd /out
mkdir overlay-build
dtb=kernel-build/arch/arm64/boot/dts/mediatek
for name in mt8189-skywalker-obiwan-kb mt8189-skywalker-obiwan-rt5682s-rt1019p; do
    cp "$dtb/$name.dtbo" overlay-build/
done
fdtoverlay -i "$dtb/mt8189-skywalker-obiwan.dtb" -o merged-obiwan.dtb \
    overlay-build/mt8189-skywalker-obiwan-kb.dtbo \
    overlay-build/mt8189-skywalker-obiwan-rt5682s-rt1019p.dtbo
python3 -B /input/scripts/isolate_dtb.py merged-obiwan.dtb isolated-obiwan.dtb > isolation.json
python3 -B /input/scripts/validate_obiwan_dtb.py isolated-obiwan.dtb > dt-validation.json
python3 -B /input/scripts/check_storage_mapping.py /input/hardware/build011-round1/observations.json isolation.json > storage-mapping.json
lz4 -f kernel-build/arch/arm64/boot/Image Image.lz4
mkimage -D '-I dts -O dtb -p 2048' -f auto -A arm64 -O linux -T kernel \
    -C lz4 -a 0 -d Image.lz4 -b isolated-obiwan.dtb jr-obiwan.itb
dumpimage -l jr-obiwan.itb > fit-inventory.txt
printf '%s\n' 'console=tty1 root=PARTUUID=%U/PARTNROFF=1 rootwait ro noresume' > cmdline
dd if=/dev/zero of=bootloader.bin bs=512 count=1 status=none
keydir=/usr/share/vboot/devkeys
vbutil_kernel --pack jr-obiwan-research.kpart --keyblock "$keydir/kernel.keyblock" \
    --signprivate "$keydir/kernel_data_key.vbprivk" --version 1 --config cmdline \
    --bootloader bootloader.bin --vmlinuz jr-obiwan.itb --arch arm
cp "$keydir/kernel_subkey.vbpubk" jr-developer.vbpubk
vbutil_kernel --verify jr-obiwan-research.kpart --signpubkey jr-developer.vbpubk > signature-check.txt
futility dump_kernel_config jr-obiwan-research.kpart > signed-cmdline.txt
sha256sum jr-obiwan.itb jr-obiwan-research.kpart isolated-obiwan.dtb overlay-build/*.dtbo > FIT-SHA256SUMS
mkdir candidate-root
tar -xzf preserved-build005.tar.gz -C candidate-root
test "$(dpkg-query --admindir="$PWD/candidate-root/var/lib/dpkg" -W -f='${Version}' libsystemd-shared)" = "$(cat systemd-version.txt)"
cp -a systemd-overlay/usr/. candidate-root/usr/
cp -a new-modules/lib/modules candidate-root/usr/lib/
install -m 0755 /input/debian/jr-debian-session candidate-root/usr/bin/
install -m 0644 /input/debian/jr-desktop.service candidate-root/usr/lib/systemd/user/
install -d candidate-root/usr/share/applications
install -m 0644 /input/debian/jr-android.desktop candidate-root/usr/share/applications/
for component in desktop installer inspect_image android_runtime android_emulator android_apps build_metadata shell desktop_mode; do
    install -m 0644 "/input/scripts/$component.py" candidate-root/usr/share/jr-os-lite/
done
printf '%s\n' '/dev/root / ext4 rw,relatime 0 0' > candidate-root/etc/fstab
python3 -B /input/scripts/debian_external.py --root candidate-root \
    --signed-kernel jr-obiwan-research.kpart --public-key jr-developer.vbpubk \
    --output /out/jr-obiwan-external.img > candidate-report.json
sha256sum jr-obiwan-external.img > IMAGE-SHA256SUMS
root_uuid=$(cgpt show -i 3 -u jr-obiwan-external.img | tr 'A-F' 'a-f')
before=$(sha256sum jr-obiwan-external.img)
set +e
timeout 180 qemu-system-aarch64 -machine virt -cpu max -accel tcg -smp 2 -m 2048 \
    -display none -serial stdio -monitor none -nic none -no-reboot \
    -drive file=/out/jr-obiwan-external.img,format=raw,if=virtio,snapshot=on \
    -kernel /out/kernel-build/arch/arm64/boot/Image \
    -append "root=PARTUUID=$root_uuid ro console=ttyAMA0 systemd.unit=multi-user.target systemd.journald.forward_to_console=1" \
    > gpt-boot.log 2>&1
rc=$?
set -e
cat gpt-boot.log
test "$rc" -eq 124
grep -q 'Reached target .*Multi-User System' gpt-boot.log
grep -q 'Started .*User Login Management' gpt-boot.log
! grep -q 'Kernel panic\|Read-only file system' gpt-boot.log
test "$(sha256sum jr-obiwan-external.img)" = "$before"
printf '{"compiled_kernel_gpt_startup":true,"candidate_unchanged":true,"firmware_fit_execution":false,"physical_boot":false}\n' > gpt-test.json
chmod 0644 gpt-boot.log
