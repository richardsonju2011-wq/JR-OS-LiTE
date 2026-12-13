"""Extend the qualified private preflight into an actual disk-install test.

The distributable ISO and existing preflight generator are unchanged. This
fixture alone attaches the qualified ISO, actuates final native confirmation,
then firmware-boots the instrumented disposable result. No release binary.
"""
import ast
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import textwrap

firmware=os.environ.get('JR_INSTALL_FIRMWARE','bios')
if firmware not in ('bios','uefi'):raise ValueError('Unsupported private firmware mode')
source, destination, reports = map(Path, sys.argv[1:])
subprocess.run([sys.executable, '-B', str(source / 'release/prepare-calamares-ui-fixture.py'),
                str(source), str(destination), str(reports), '--disk-preflight'], check=True)
test = destination / 'debian/test-qemu.sh'
text = test.read_text(encoding='utf-8')
# The ordinary fixture's hexadecimal secret can fail native cracklib's
# systematic-input rule. Preserve entropy, add character classes; never
# change native policy or substitute a public test password.
credential = "python3 -c 'import secrets; print(secrets.token_hex(16))'"
assert text.count(credential) == 1
text = text.replace(credential, "python3 -c 'import secrets; print(\"Jr!\"+secrets.token_urlsafe(24)+\"7zA#\")'")
package_line = 'apt-get install -y --no-install-recommends "$emulator_package" "$kernel_package" '
assert text.count(package_line) == 1
text = text.replace(package_line, package_line + 'fdisk ovmf dosfstools ')
assert text.count('work=$(mktemp -d)')==1
text=text.replace('work=$(mktemp -d)','test -x /usr/sbin/fsck.fat\nwork=$(mktemp -d)')
needle = 'cp /usr/bin/xdotool "$root/usr/bin/"\n'
assert text.count(needle) == 1
text = text.replace(needle, '''touch "$root/etc/jr-test-installer-full"
install -m 0644 /product/release/calamares-full-install020.py "$root/usr/bin/calamares_full_install020.py"
install -m 0644 /product/release/installed-gdm020.py "$root/usr/bin/installed-gdm020.py"
install -m 0644 /product/release/installed-auth020.py "$root/usr/bin/installed-auth020.py"
install -m 0644 /product/release/capture-kpm020.py "$root/usr/bin/capture_kpm020.py"
install -m 0644 /product/release/prepare-squashfs-source020.py "$root/usr/bin/prepare_squashfs_source020.py"
''' + needle)
needle = '    -kernel "$kernel" "${boot_initrd[@]}" '
assert text.count(needle) == 1
text = text.replace(needle, '    "${install_firmware_args[@]}" ' + chr(92) + '\n    -cdrom /installer-iso/JR-OS-LiTE-x86_64.iso ' + chr(92) + '\n' + needle)
firmware_setup='''install_firmware_args=()
case "${JR_INSTALL_FIRMWARE:-bios}" in
    bios) ;;
    uefi) test -f /usr/share/OVMF/OVMF_CODE_4M.fd
          install_firmware_args=(-drive if=pflash,format=raw,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.fd) ;;
    *) exit 1 ;;
esac
printf '%s\\n' "${JR_INSTALL_FIRMWARE:-bios}" > "$root/etc/jr-test-install-firmware"
'''
needle='truncate -s 6G "$work/root.ext4"'
assert text.count(needle)==1
text=text.replace(needle,firmware_setup+needle)

needle = 'test ! -e "$work/installer-target.img"'
assert text.count(needle) == 1
text = text.replace(needle, '''test -f /installer-iso/JR-OS-LiTE-x86_64.iso
printf '%s  %s\\n' 9898bab74ee99b58c5f3057f989cf329c89e487dc184bf694385079fb5701996 /installer-iso/JR-OS-LiTE-x86_64.iso | sha256sum -c -
''' + needle)
needle = 'sha256sum -c "$work/installer-target-SHA256SUMS"'
assert text.count(needle) == 1
text = text.replace(needle, '''cp "$work/installer-target-SHA256SUMS" /evidence/blank-target-SHA256SUMS
sha256sum "$work/installer-target.img" > /evidence/installed-target-before-boot-SHA256SUMS
! cmp -s "$work/installer-target-SHA256SUMS" /evidence/installed-target-before-boot-SHA256SUMS
''')
text = text.replace('JR_CALAMARES_NATIVE_AUTH_CANCEL_PASSED', 'JR_NATIVE_FULL_DISK_INSTALL_SOURCE_PHASE_PASSED')
text += '''
bash /product/release/test-installed-disk020.sh "$work/installer-target.img" "$work"
'''
test.write_text(text, encoding='utf-8', newline='\n')

driver = destination / 'debian/qemu-app-center.py'
text = driver.read_text(encoding='utf-8')
start = text.index('cancel=[w for w in page')
end = text.index("assert chooser_window()==chooser", start)
original_cancel = text[start:end]
text = text[:start] + '''if Path('/etc/jr-test-installer-full').is_file():
    from calamares_full_install020 import install
    install(call,widgets,activate,wait,running,target,live,password)
    result=Path('/run/jr-native-install-result.json')
    assert result.is_file()
    print('JR_NATIVE_INSTALL_RESULT',json.dumps(json.loads(result.read_text(encoding='utf-8')),separators=(',',':')),flush=True)
else:
''' + textwrap.indent(original_cancel, '    ') + text[end:]
text = text.replace('JR_CALAMARES_NATIVE_AUTH_CANCEL_PASSED', 'JR_NATIVE_FULL_DISK_INSTALL_SOURCE_PHASE_PASSED')
ast.parse(text)
driver.write_text(text, encoding='utf-8', newline='\n')
probe = destination / 'debian/qemu-accessible-widgets.py'
text = probe.read_text(encoding='utf-8')
needle = "'password':item.get_role()==Atspi.Role.PASSWORD_TEXT,"
assert text.count(needle) == 1
text = text.replace(needle, needle + "\n                        'checked':states.contains(Atspi.StateType.CHECKED),")
needle = "installer_only=sys.argv[1:]==['--installer']"
assert text.count(needle) == 1
text = text.replace(needle, "installer_error=sys.argv[1:]==['--installer-error']\ninstaller_only=installer_error or sys.argv[1:]==['--installer']")
needle = "                    if passwords_only and widgets[-1]['password'] and widgets[-1]['enabled']:"
assert text.count(needle) == 1
text = text.replace(needle, """                    if installer_error and not widgets[-1]['password'] and not widgets[-1]['editable']:
                        # Read only the native failure details, never entry contents.
                        iface=item.get_text_iface()
                        if iface is not None:
                            widgets[-1]['error_text']=iface.get_text(0,min(iface.get_character_count(),16384))
""" + needle)
probe.write_text(text, encoding='utf-8', newline='\n')
scope = json.loads((reports / 'fixture-scope.json').read_text(encoding='utf-8'))
scope.update(scope='Actual native x86 installation to disposable 16 GiB disk; BIOS/installed GDM boot and explicit Xorg JR session native password login attempted; no pass inferred by fixture generation.',
             actual_install_attempt=True, virtual_firmware=firmware, secure_boot_qualified=False, qualified_source_iso_sha256='9898bab74ee99b58c5f3057f989cf329c89e487dc184bf694385079fb5701996',
             generated_test_sha256=hashlib.sha256(test.read_bytes()).hexdigest(),
             generated_driver_sha256=hashlib.sha256(driver.read_bytes()).hexdigest(),
             qa_instrumented_target_only=True, publish_binary=False)
(reports / 'fixture-scope.json').write_text(json.dumps(scope, indent=2) + '\n',encoding='utf-8',newline='\n')
