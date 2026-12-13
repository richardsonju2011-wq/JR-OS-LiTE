#!/bin/bash
# Run only inside a disposable native amd64 Debian container. No block targets.
set -euo pipefail
test -f /.dockerenv
test "$(dpkg --print-architecture)" = amd64
test -f /out/jr-os-lite-amd64.tar.gz
test ! -e /out/live-work
test ! -e /out/JR-OS-LiTE-x86_64.iso
export DEBIAN_FRONTEND=noninteractive
snapshot=${JR_LIVE_SNAPSHOT:-20261211T000000Z}
[[ "$snapshot" =~ ^[0-9]{8}T[0-9]{6}Z$ ]]
printf 'deb [check-valid-until=no] http://snapshot.debian.org/archive/debian/%s/ trixie main\ndeb [check-valid-until=no] http://snapshot.debian.org/archive/debian-security/%s/ trixie-security main\n' "$snapshot" "$snapshot" > /tmp/jr-live-snapshot.list
apt_options=(-o Dir::Etc::sourcelist=/tmp/jr-live-snapshot.list -o Dir::Etc::sourceparts=-)
apt-get "${apt_options[@]}" update
apt-get "${apt_options[@]}" install -y --no-install-recommends grub-pc-bin grub-efi-amd64-bin grub-common \
    xorriso mtools squashfs-tools python3 faketime
mkdir -p /out/live-work/root /out/live-work/iso/live /out/live-work/iso/boot/grub
cd /out/live-work
tar -xzf /out/jr-os-lite-amd64.tar.gz -C root
test ! -e root/dev/null
mknod -m 0666 root/dev/null c 1 3
mknod -m 0666 root/dev/zero c 1 5
mknod -m 0666 root/dev/random c 1 8
mknod -m 0666 root/dev/urandom c 1 9
cp /etc/resolv.conf root/etc/resolv.conf
cp /tmp/jr-live-snapshot.list root/tmp/
# Suppress services only while assembling this copy, never in its runtime.
test ! -e root/usr/sbin/policy-rc.d
printf '#!/bin/sh\nexit 101\n' > root/usr/sbin/policy-rc.d
chmod 0755 root/usr/sbin/policy-rc.d
chroot root apt-get "${apt_options[@]}" update
mkdir -p root/etc/initramfs-tools/conf.d
printf 'MODULES=most\n' > root/etc/initramfs-tools/conf.d/jr-live
printf '\nvirtio_gpu\n' >> root/etc/initramfs-tools/modules
chroot root apt-get "${apt_options[@]}" install -y --no-install-recommends live-boot initramfs-tools kmod linux-base
if [ "${JR_LIVE_INSTALLER:-none}" = calamares ]; then
    chroot root apt-get "${apt_options[@]}" install -y --no-install-recommends dbus-x11 e2fsprogs dosfstools cracklib-runtime wamerican calamares calamares-settings-debian \
        grub2-common grub-pc-bin grub-efi-amd64-bin efibootmgr squashfs-tools
    chroot root update-cracklib
    chroot root python3 -B - < /input/release/check-password-dictionary020.py > /out/password-dictionary.json
    chroot root python3 -B - < /input/release/check-filesystem-tools020.py > /out/filesystem-tools.json
    python3 -B /input/release/configure-calamares.py "$PWD/root" > /out/native-installer-profile.json
    install -m 0644 /input/release/live-welcome.py root/usr/share/jr-installer/welcome.py
fi
# Preserve JR's runtime linux-image* APT exclusion. Resolve/download the new
# native kernel using the construction container's authenticated Debian index,
# then install that exact Debian package (including dpkg hooks/inventory) only
# into this disposable live tree. Never relax the runtime pins to build it.
kernel_package=$(apt-cache "${apt_options[@]}" depends linux-image-amd64 | awk '/Depends: linux-image-/ {print $2; exit}')
test -n "$kernel_package"
mkdir kernel-deb
(cd kernel-deb && apt-get "${apt_options[@]}" download "$kernel_package")
mapfile -t kernel_archives < <(find kernel-deb -maxdepth 1 -name '*.deb')
test "${#kernel_archives[@]}" -eq 1
test "$(dpkg-deb -f "${kernel_archives[0]}" Architecture)" = amd64
cp "${kernel_archives[0]}" root/tmp/jr-live-kernel.deb
chroot root dpkg -i /tmp/jr-live-kernel.deb
rm root/tmp/jr-live-kernel.deb root/usr/sbin/policy-rc.d
epoch=1796083200
SOURCE_DATE_EPOCH=$epoch chroot root update-initramfs -u -k all
version=$(find root/boot -maxdepth 1 -name 'vmlinuz-*' -printf '%f\n' | sort -V | tail -1)
test -n "$version"
version=${version#vmlinuz-}
cp "root/boot/vmlinuz-$version" iso/live/vmlinuz
cp "root/boot/initrd.img-$version" iso/live/initrd
# Restrict live media discovery to this unique ISO filesystem; no persistence
# or local swap probing. In-session desktop automount is disabled as well.
install -d root/usr/share/glib-2.0/schemas
cat > root/usr/share/glib-2.0/schemas/99-jr-live.gschema.override <<'EOF'
[org.gnome.desktop.media-handling]
automount=false
automount-open=false
EOF
chroot root glib-compile-schemas /usr/share/glib-2.0/schemas
install -m 0755 /input/release/live-splash-handoff.py root/usr/bin/jr-live-splash-handoff.py
cat > root/etc/systemd/system/jr-live-splash-handoff.service <<'EOF'
[Unit]
Description=Hand off live first-account splash after native Shell startup
After=gdm.service
ConditionPathExists=/run/live/medium
[Service]
Type=simple
ExecStart=/usr/bin/python3 -B /usr/bin/jr-live-splash-handoff.py
StandardOutput=journal+console
RuntimeMaxSec=190
[Install]
WantedBy=graphical.target
EOF
chroot root systemctl enable jr-live-splash-handoff.service
install -m 0755 /input/release/live-self-test root/usr/bin/jr-live-self-test
install -m 0755 /input/release/live-diagnostics root/usr/bin/jr-live-diagnostics
cat > root/etc/systemd/system/jr-live-diagnostics.service <<'EOF'
[Unit]
Description=Read-only live startup diagnostics
After=gdm.service
ConditionKernelCommandLine=jr.selftest
[Service]
Type=simple
ExecStart=/usr/bin/jr-live-diagnostics
StandardOutput=tty
StandardError=tty
TTYPath=/dev/ttyS0
[Install]
WantedBy=graphical.target
EOF
chroot root systemctl enable jr-live-diagnostics.service
install -m 0644 /input/release/jr-live-self-test.service root/etc/systemd/system/jr-live-self-test.service
chroot root systemctl enable jr-live-self-test.service
chroot root apt-get clean
rm root/etc/resolv.conf root/tmp/jr-live-snapshot.list
find root/var/log -type f -exec truncate -s 0 '{}' +
dpkg-query --admindir="$PWD/root/var/lib/dpkg" -W -f='${binary:Package}\t${Version}\t${source:Package}\t${source:Version}\n' > /out/iso-packages.tsv
printf '%s\n' "$snapshot" > /out/iso-source.txt
# Package installation may regenerate a D-Bus identity in the image template.
python3 -B /input/release/normalize-live-state020.py root > /out/live-state-normalization.json
squash_exclude=()
if [ -e root/var/cache/ldconfig/aux-cache ] || [ -L root/var/cache/ldconfig/aux-cache ]; then
    test -f root/var/cache/ldconfig/aux-cache
    test ! -L root/var/cache/ldconfig/aux-cache
    # This is ldconfig's inode-dependent builder accelerator, not the runtime
    # /etc/ld.so.cache. Keep the builder file; omit only this derived member.
    squash_exclude=(-e var/cache/ldconfig/aux-cache)
fi
# Read-only per-file identities locate actual staged-payload differences.
# GNU find does not follow symlinks; hashes record public package bytes only.
(cd root && find . -type f -print0 | LC_ALL=C sort -z | xargs -0 -r sha256sum) > /out/iso-staged-files-SHA256SUMS
mksquashfs root iso/live/filesystem.squashfs -noappend -comp zstd -Xcompression-level 6 -processors 2 -mem 256M -all-time "$epoch" -mkfs-time "$epoch" "${squash_exclude[@]}"
cat > iso/boot/grub/grub.cfg <<'EOF'
serial --unit=0 --speed=115200
terminal_input console serial
terminal_output console serial
set timeout=15
set default=0
echo JR_GRUB_READY
menuentry 'Try JR OS Lite' {
    linux /live/vmlinuz boot=live live-media=/dev/disk/by-label/JR_LITE_020 nopersistence noswap console=tty0 console=ttyS0,115200
    initrd /live/initrd
}
menuentry 'Live boot diagnostics (virtual qualification)' {
    linux /live/vmlinuz boot=live live-media=/dev/disk/by-label/JR_LITE_020 nopersistence noswap console=tty0 console=ttyS0,115200 jr.selftest
    initrd /live/initrd
}
EOF
find iso -exec touch -h -d "@$epoch" '{}' +
python3 -B /input/release/iso-identity020.py iso > /out/iso-identity.json
guid=$(python3 -c 'import json; print(json.load(open("/out/iso-identity.json"))["gpt_disk_guid"])')
bash /input/release/master-live-iso.sh iso /out/JR-OS-LiTE-x86_64.iso "$guid"
(cd iso && sha256sum live/vmlinuz live/initrd live/filesystem.squashfs boot/grub/grub.cfg > /out/ISO-STAGE-SHA256SUMS)
xorriso -indev /out/JR-OS-LiTE-x86_64.iso -report_el_torito plain -report_system_area plain > /out/iso-structure.txt 2>&1
(cd /out && sha256sum JR-OS-LiTE-x86_64.iso iso-packages.tsv iso-source.txt > ISO-SHA256SUMS)
printf '%s\n' 'Candidate only: no qualified disk installer or Secure Boot chain; do not publish binary.' > /out/iso-release-status.txt
