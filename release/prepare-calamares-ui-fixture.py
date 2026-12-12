"""Construct a separate disposable GUI fixture; never modify product sources."""
import ast,hashlib,json,shutil,sys
from pathlib import Path

source,destination,reports=map(Path,sys.argv[1:])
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
chroot "$root" apt-get install -y --no-install-recommends dbus-x11 calamares calamares-settings-debian grub2-common grub-pc-bin grub-efi-amd64-bin efibootmgr squashfs-tools
python3 -B /product/release/configure-calamares.py "$root" > /evidence/native-installer-profile.json
install -m 0644 /product/release/live-welcome.py "$root/usr/share/jr-installer/welcome.py"
rm "$root/usr/sbin/policy-rc.d" "$root/etc/resolv.conf"
sha256sum "$root/usr/bin/calamares" "$root/usr/share/polkit-1/actions/com.github.calamares.calamares.policy" "$root/usr/share/jr-installer/welcome.py" > /evidence/native-installer-SHA256SUMS
dpkg-query --admindir="$root/var/lib/dpkg" -W -f='${binary:Package}\t${Version}\n' > /evidence/native-installer-packages.tsv
'''
text=text.replace(needle,stage+'\n'+needle)
marker='JR_APP_CENTER_REAL_INSTALL_LAUNCH_REMOVE_PASSED'
assert text.count(marker)==1
test.write_text(text.replace(marker,'JR_CALAMARES_NATIVE_AUTH_CANCEL_PASSED'),encoding='utf-8',newline='\n')
driver=(source/'release/qualify-calamares-ui.py').read_bytes();ast.parse(driver)
(destination/'debian/qemu-app-center.py').write_bytes(driver)
(reports/'fixture-scope.json').write_text(json.dumps({'scope':'actual x86 native Try/Install chooser and Calamares authorization/welcome/cancel only; no disk installation',
    'original_test_sha256':hashlib.sha256(before).hexdigest(),'fixture_test_sha256':hashlib.sha256(test.read_bytes()).hexdigest(),
    'driver_sha256':hashlib.sha256(driver).hexdigest(),'physical_targets':False,'native_authentication':'unchanged auth_admin; wrong/correct password required',
    'disk_install_qualified':False},indent=2)+'\n')
