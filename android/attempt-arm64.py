#!/usr/bin/env python3
"""Bounded real ARM64 AOSP kernel attempt under QEMU TCG; records failure honestly."""
import gzip
import json
import os
from pathlib import Path
import subprocess
import sys
import time

guest, out = map(Path, sys.argv[1:])
kernel = guest/'kernel-ranchu'
with kernel.open('rb') as stream:
    header = stream.read(64)
if header[:2] == b'\x1f\x8b':
    import shutil
    with gzip.open(kernel, 'rb') as source, (guest/'Image').open('xb') as target:
        shutil.copyfileobj(source, target, 1024*1024)
    kernel = guest/'Image'
with kernel.open('rb') as stream:
    if stream.read(64)[56:60] != b'ARM\x64':
        raise ValueError('Official guest kernel is not an ARM64 Image')
args = ['qemu-system-aarch64', '-machine', 'virt', '-cpu', 'max', '-accel', 'tcg',
        '-smp', '2', '-m', '2048', '-display', 'none', '-serial', 'stdio',
        '-monitor', 'none', '-nic', 'none', '-no-reboot', '-kernel', str(kernel),
        '-initrd', str(guest/'ramdisk.img'), '-append',
        'console=ttyAMA0 earlycon=pl011,0x9000000 androidboot.hardware=ranchu '
        'androidboot.selinux=enforcing androidboot.console=ttyAMA0']
for name in ('system.img', 'vendor.img', 'userdata.img'):
    path = guest/name
    if not path.exists(): continue
    with path.open('rb') as stream: sparse = stream.read(4) == b'\x3a\xff\x26\xed'
    if sparse:
        raw = guest/(name+'.raw')
        subprocess.run(['simg2img', str(path), str(raw)], check=True, timeout=180)
        path = raw
    args.extend(['-drive', f'file={path},format=raw,if=virtio,snapshot=on'])
started = time.monotonic()
with (out/'arm64-qemu.log').open('wb') as log:
    process = subprocess.Popen(args, stdout=log, stderr=subprocess.STDOUT,
                               env=dict(os.environ, TMPDIR='/tmp'))
    timed_out = False
    try: code = process.wait(timeout=180)
    except subprocess.TimeoutExpired:
        timed_out = True
        process.terminate()
        try: code = process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            process.kill(); code = process.wait()
text = (out/'arm64-qemu.log').read_text(errors='replace')
report = {'command':args, 'seconds':time.monotonic()-started, 'returncode':code,
          'timeout':timed_out, 'kernel_output_observed':'Linux version ' in text,
          'android_boot_verified':False, 'adb_app_verified':False,
          'crosvm_used':False, 'sandbox_qualified':False,
          'scope':'SDK ranchu on generic QEMU virt exploratory attempt; no framework boot assertion',
          'physical_device_access':False, 'android_autostart':False}
(out/'arm64-attempt.json').write_text(json.dumps(report, indent=2)+'\n')
print(json.dumps(report))
