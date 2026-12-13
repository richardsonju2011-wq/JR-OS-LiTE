"""Private direct-kernel fixture parity with the real SquashFS live boot.

Use ordinary matching packaged modules and a real read-only source mount.
Never alter kernel configuration, signatures, filesystem checks or policy.
"""
import json
from pathlib import Path
import subprocess


def prepare(source):
    assert Path('/etc/jr-test-installer-full').is_file()
    assert subprocess.check_output(['systemd-detect-virt'], text=True).strip() == 'qemu'
    source = Path(source)
    assert source == Path('/run/live/medium/live/filesystem.squashfs')
    assert source.is_file() and not source.is_symlink()
    for name in ('loop', 'squashfs'):
        subprocess.run(['/usr/sbin/modprobe', name], check=True, timeout=30)
    assert 'squashfs' in Path('/proc/filesystems').read_text().split()
    mount = Path('/run/jr-squashfs-source-check')
    mount.mkdir(exist_ok=False)
    subprocess.run(['mount', '-t', 'squashfs', '-o', 'loop,ro,nodev,nosuid,noexec',
                    str(source), str(mount)], check=True, timeout=30)
    try:
        assert subprocess.check_output(['findmnt', '-n', '-o', 'FSTYPE', '--target', str(mount)], text=True).strip() == 'squashfs'
        flags = subprocess.check_output(['findmnt', '-n', '-o', 'OPTIONS', '--target', str(mount)], text=True).strip().split(',')
        assert {'ro', 'nodev', 'nosuid', 'noexec'} <= set(flags)
        assert (mount / 'usr/share/jr-os-lite/shell.py').is_file()
    finally:
        subprocess.run(['umount', str(mount)], check=True, timeout=30)
    assert not mount.is_mount()
    print('JR_NATIVE_ACTUAL_SQUASHFS_SOURCE_READY', json.dumps({
        'kernel': subprocess.check_output(['uname', '-r'], text=True).strip(),
        'ordinary_module_loading': True, 'actual_readonly_source_mount': True,
        'kernel_or_policy_changes': False, 'installation_qualified': False}), flush=True)
