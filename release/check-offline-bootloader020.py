"""Validate staged, signed-repository GRUB tools; native jobs install them.

No downloads, package-policy changes, foreign-OS probing or firmware writes.
This replaces the Debian live-pool-specific package installation hook only.
"""
import json
from pathlib import Path
import re
import subprocess


def check_files(root, efi):
    platform = 'x86_64-efi' if efi else 'i386-pc'
    for member in ('usr/sbin/grub-install', 'usr/sbin/grub-mkconfig',
                   'usr/lib/grub/' + platform + '/modinfo.sh', 'etc/default/grub',
                   'usr/lib/jr-installer/grub-install', 'etc/default/grub.d/99-jr-no-prober.cfg'):
        if not (root / member).is_file():
            raise ValueError('Missing offline bootloader input: ' + member)
    if (root / 'etc/default/grub.d/99-jr-no-prober.cfg').read_text().strip() != 'GRUB_DISABLE_OS_PROBER=true':
        raise ValueError('Foreign-storage probing protection differs')
    return platform


if __name__ == '__main__':
    assert subprocess.check_output(['uname', '-m'], text=True).strip() == 'x86_64'
    paths = subprocess.check_output(['findmnt', '-rn', '-t', 'proc', '-o', 'TARGET'], text=True).splitlines()
    roots = {Path(path).parent for path in paths if re.fullmatch(r'/tmp/calamares-root-[A-Za-z0-9_-]+/proc', path)}
    assert len(roots) == 1, 'Ambiguous native installer root'
    root = roots.pop()
    assert root.is_mount() and not root.is_symlink()
    info = root.stat()
    assert info.st_uid == 0 and info.st_mode & 0o022 == 0
    device = subprocess.check_output(['findmnt', '-n', '-o', 'SOURCE', '--target', str(root)], text=True).strip()
    if device.startswith('/dev/mapper/'):
        raise ValueError('Encrypted/LVM installation requires separate boot/initramfs qualification; no plaintext fallback')
    platform = check_files(root, Path('/sys/firmware/efi').is_dir())
    version = subprocess.check_output(['chroot', str(root), '/usr/sbin/grub-install', '--version'], text=True, timeout=30).strip()
    print(json.dumps({'offline_grub_inputs_ready': True, 'platform': platform,
        'version': version, 'package_policy_changed': False, 'firmware_writes': False,
        'native_grub_installation_still_required': True}), flush=True)
