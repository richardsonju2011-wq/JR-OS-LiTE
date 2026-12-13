"""Actual ext4/FAT32 tool qualification inside a staged Debian construction chroot.

Only a newly created regular temporary image is formatted; never a device.
This qualifies required tools, not disk installation or booting.
"""
import json
from pathlib import Path
import subprocess
import tempfile

with tempfile.TemporaryDirectory(prefix='jr-ext4-preflight-') as directory:
    target = Path(directory) / 'regular.ext4'
    with target.open('xb') as stream:
        stream.truncate(16 * 1024 * 1024)
    assert target.is_file() and not target.is_symlink()
    subprocess.run(['/usr/sbin/mkfs.ext4', '-F', '-q', str(target)],
                   check=True, capture_output=True, timeout=30)
    check = subprocess.run(['/usr/sbin/e2fsck', '-f', '-n', str(target)],
                           check=True, capture_output=True, text=True, timeout=30)
    fat = Path(directory) / 'regular.fat32'
    with fat.open('xb') as stream:
        stream.truncate(96 * 1024 * 1024)
    assert fat.is_file() and not fat.is_symlink()
    subprocess.run(['/usr/sbin/mkfs.fat', '-F32', str(fat)],
                   check=True, capture_output=True, timeout=30)
    fat_check = subprocess.run(['/usr/sbin/fsck.fat', '-n', str(fat)],
                               check=True, capture_output=True, text=True, timeout=30)
    print(json.dumps({'regular_file_ext4_format': True, 'readonly_fsck_passed': True,
        'fsck_output': check.stdout + check.stderr,
        'regular_file_fat32_format': True, 'readonly_fat32_fsck_passed': True,
        'fat32_fsck_output': fat_check.stdout + fat_check.stderr, 'physical_devices_accessed': False,
        'disk_installation_qualified': False}, sort_keys=True))
