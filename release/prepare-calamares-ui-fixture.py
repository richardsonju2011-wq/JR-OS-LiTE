"""Construct a separate disposable GUI fixture; never modify product sources."""
import ast,hashlib,json,shutil,sys
from pathlib import Path

if len(sys.argv) not in (4,5) or len(sys.argv)==5 and sys.argv[4]!='--disk-preflight':raise ValueError('Unsupported fixture arguments')
source,destination,reports=map(Path,sys.argv[1:4])
disk_preflight=len(sys.argv)==5
if destination.resolve()==source.resolve():raise ValueError('Separate fixture required')
destination.mkdir(exist_ok=False);reports.mkdir(exist_ok=False)
shutil.copytree(source/'debian',destination/'debian')
test=destination/'debian/test-qemu.sh';before=test.read_bytes();text=before.decode()
needle='cp /usr/bin/xdotool "$root/usr/bin/"\n'
assert text.count(needle)==1
stage=r'''test "$arch" = amd64
for item in null:1:3 zero:1:5 random:1:8 urandom:1:9; do
    IFS=: read -r node major minor <<< "$item"
    test ! -e "$root/dev/$node"
    mknod -m 0666 "$root/dev/$node" c "$major" "$minor"
done
test ! -e "$root/usr/sbin/policy-rc.d"
printf '#!/bin/sh\nexit 101\n' > "$root/usr/sbin/policy-rc.d"
chmod 0755 "$root/usr/sbin/policy-rc.d"
cp /etc/resolv.conf "$root/etc/resolv.conf"
chroot "$root" apt-get update
chroot "$root" apt-get install -y --no-install-recommends dbus-x11 e2fsprogs dosfstools cracklib-runtime wamerican calamares calamares-settings-debian grub2-common grub-pc-bin grub-efi-amd64-bin efibootmgr squashfs-tools kmod
chroot "$root" update-cracklib
chroot "$root" python3 -B - < /product/release/check-password-dictionary020.py > /evidence/password-dictionary.json
chroot "$root" python3 -B - < /product/release/check-filesystem-tools020.py > /evidence/filesystem-tools.json
python3 -B /product/release/configure-calamares.py "$root" > /evidence/native-installer-profile.json
install -m 0644 /product/release/live-welcome.py "$root/usr/share/jr-installer/welcome.py"
rm "$root/usr/sbin/policy-rc.d" "$root/etc/resolv.conf"
sha256sum "$root/usr/bin/calamares" "$root/usr/share/polkit-1/actions/com.github.calamares.calamares.policy" "$root/usr/share/jr-installer/welcome.py" > /evidence/native-installer-SHA256SUMS
dpkg-query --admindir="$root/var/lib/dpkg" -W -f='${binary:Package}\t${Version}\n' > /evidence/native-installer-packages.tsv
'''
text=text.replace(needle,stage+'\n'+needle)
if disk_preflight:
    # Only a new regular file in this disposable container is attached, never
    # a host device. The original rootfs and default GUI fixture stay intact.
    text=text.replace('truncate -s 6G "$work/root.ext4"',
        'touch "$root/etc/jr-test-installer-preflight"\ntruncate -s 6G "$work/root.ext4"')
    boundary='set +e\nguest_timeout=900; capture_interval=2'
    assert text.count(boundary)==1
    text=text.replace(boundary,'''test ! -e "$work/installer-target.img"
truncate -s 16G "$work/installer-target.img"
sha256sum "$work/installer-target.img" > "$work/installer-target-SHA256SUMS"
'''+boundary)
    drive='    -drive "file=$work/root.ext4,format=raw,if=virtio" \\\n'
    assert text.count(drive)==1
    text=text.replace(drive,'    -drive "file=$work/root.ext4,format=raw,if=none,id=jr-live-root" \\\n    -device virtio-blk-pci,drive=jr-live-root,serial=JR-LIVE-SOURCE \\\n    -drive "file=$work/installer-target.img,format=raw,if=none,id=jr-install-target" \\\n    -device virtio-blk-pci,drive=jr-install-target,serial=JR-TEST-DISPOSABLE \\\n')
    text=text.replace(boundary,'''fixture_root_uuid=$(blkid -s UUID -o value "$work/root.ext4")
[[ "$fixture_root_uuid" =~ ^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$ ]]
'''+boundary)
    text=text.replace('"root=/dev/vda rw ', '"root=UUID=$fixture_root_uuid rw ')

    check='test "$rc" -eq 0\n'
    assert text.count(check)==1
    text=text.replace(check,check+'''sha256sum -c "$work/installer-target-SHA256SUMS"
cp "$work/installer-target-SHA256SUMS" /evidence/installer-target-SHA256SUMS
tr -d '\\r' < "$work/boot.log" | grep -Fx JR_CALAMARES_DISK_CAPACITY_AND_PARTITION_PAGE_PASSED
''')

# The App Center's longer backstop exceeds this native workflow's limit.
# Keep the same UI deadlines and leave time to preserve real failure evidence.
assert text.count('guest_timeout=2700; capture_interval=5')==1
text=text.replace('guest_timeout=2700; capture_interval=5','guest_timeout=1500; capture_interval=5')

marker='JR_APP_CENTER_REAL_INSTALL_LAUNCH_REMOVE_PASSED'
assert text.count(marker)==1
test.write_text(text.replace(marker,'JR_CALAMARES_NATIVE_AUTH_CANCEL_PASSED'),encoding='utf-8',newline='\n')
driver=(source/'release/qualify-calamares-ui.py').read_bytes();ast.parse(driver)
(destination/'debian/qemu-app-center.py').write_bytes(driver)
(reports/'fixture-scope.json').write_text(json.dumps({'scope':'actual x86 native Try/Install chooser and Calamares authorization/welcome/cancel only; no disk installation',
    'original_test_sha256':hashlib.sha256(before).hexdigest(),'fixture_test_sha256':hashlib.sha256(test.read_bytes()).hexdigest(),
    'driver_sha256':hashlib.sha256(driver).hexdigest(),'physical_targets':False,'native_authentication':'unchanged auth_admin; wrong/correct password required',
    'disk_install_qualified':False,'disposable_disk_preflight':disk_preflight},indent=2)+'\n')
