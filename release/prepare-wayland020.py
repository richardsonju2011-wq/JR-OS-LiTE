"""Separate native-authenticated Wayland fixture, never distributable media."""
import ast,hashlib,json,shutil,sys
from pathlib import Path
source,destination,reports=map(Path,sys.argv[1:])
if destination.resolve()==source.resolve():raise ValueError('Separate fixture required')
destination.mkdir(exist_ok=False);reports.mkdir(exist_ok=False)
shutil.copytree(source/'debian',destination/'debian')
p=destination/'debian/test-qemu.sh';s=p.read_text()
old='WaylandEnable=false\nAutomaticLoginEnable=true\nAutomaticLogin=jr-test\nRemoteLoginEnable=false'
assert s.count(old)==1
s=s.replace(old,'RemoteLoginEnable=false')
needle='install -d "$root/var/lib/AccountsService/users"'
# Use the product's actual registered Wayland entry, not a fixture replacement.
s=s.replace(needle,needle+'\ntest -f "$root/usr/share/wayland-sessions/jr-wayland.desktop"\ncmp /product/debian/jr-gnome.desktop "$root/usr/share/wayland-sessions/jr-wayland.desktop"')
s=s.replace('"${JR_TEST_MODE:-lite}" "${JR_TEST_MODE:-lite}" > "$root/var/lib/AccountsService/users/jr-test"',
            'wayland wayland > "$root/var/lib/AccountsService/users/jr-test"')
s=s.replace('SystemAccount=false\\n', 'SessionType=wayland\\nSystemAccount=false\\n',1)
needle='systemctl --root="$root" enable qemu-desktop-check.service'
assert s.count(needle)==1
stage=r'''touch "$root/etc/jr-test-wayland"
install -m 0644 /product/release/qemu-wayland020.py "$root/usr/bin/qemu-wayland020.py"
install -m 0644 /product/release/qemu-keyboard020.py "$root/usr/bin/qemu_keyboard020.py"
mkdir -p "$root/etc/systemd/system/qemu-desktop-check.service.d"
printf '[Service]\nType=simple\nExecStart=\nExecStart=/usr/bin/python3 -B /usr/bin/qemu-wayland020.py\nStandardOutput=tty\nStandardError=tty\nTTYPath=/dev/%s\n' "$serial" > "$root/etc/systemd/system/qemu-desktop-check.service.d/wayland.conf"
printf '[org/gnome/desktop/interface]\ntoolkit-accessibility=true\n' > "$root/usr/share/gdm/dconf/99-jr-accessibility-test"
'''
s=s.replace(needle,stage+needle)
s+='\ntr -d "\\r" < "$work/boot.log" | grep -Fx JR_GNOME_WAYLAND_AUTHENTICATED\n! grep -q JR_GNOME_WAYLAND_FAILED \"$work/boot.log\"\ne2fsck -fn "$work/root.ext4"\n'
gpu='-device virtio-gpu-pci,xres=1920,yres=1080'
assert s.count(gpu)==1
s=s.replace(gpu,'"${wayland_gpu_args[@]}"')
setup='''case "$arch" in
 amd64) wayland_gpu_args=(-vga none -device virtio-vga,xres=1920,yres=1080) ;;
 arm64) wayland_gpu_args=(-device virtio-gpu-pci,xres=1920,yres=1080) ;;
 *) exit 1 ;;
esac
'''
assert s.count('work=$(mktemp -d)')==1
s=s.replace('work=$(mktemp -d)',setup+'work=$(mktemp -d)')
p.write_text(s,newline='\n')
p=destination/'debian/qemu-user-command.py';s=p.read_text()
old="if b'DISPLAY' not in values or b'XAUTHORITY' not in values:"
assert old in s
s=s.replace(old,"if b'WAYLAND_DISPLAY' not in values and (b'DISPLAY' not in values or b'XAUTHORITY' not in values):")
s=s.replace("('DISPLAY', 'XAUTHORITY',", "('DISPLAY', 'XAUTHORITY', 'WAYLAND_DISPLAY',")
ast.parse(s);p.write_text(s,newline='\n')
p=destination/'debian/qemu-gdm-widget.py';s=p.read_text()
needle='if showing and matches:'
assert s.count(needle)==1
s=s.replace(needle,"if showing and matches and (sys.argv[1]!='password' or (item.get_state_set().contains(Atspi.StateType.ENABLED) and item.get_state_set().contains(Atspi.StateType.FOCUSED))):")
ast.parse(s);p.write_text(s,newline='\n')
(reports/'scope.json').write_text(json.dumps({'private_fixture':True,'native_authentication_required':True,
 'greeter_preference':'unchanged native default; no Wayland disabling','user_session_required':'wayland',
 'product_registration_qualified':False,'default_new_account_route_qualified':False,
 'product_entry_under_test':'jr-wayland; no fixture replacement','kernel':'packaged QEMU test kernel; not physical MT8189',
 'original_test_script_sha256':hashlib.sha256((source/'debian/test-qemu.sh').read_bytes()).hexdigest()},indent=2)+'\n')
