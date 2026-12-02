#!/usr/bin/env python3
"""Bounded real ARM64 AOSP kernel attempt under QEMU TCG; records failure honestly."""
import gzip
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

guest, out = map(Path, sys.argv[1:])
# Inspect the actual supplied first-stage fstab before constructing private data.
with (guest/'ramdisk.img').open('rb') as stream: magic = stream.read(4)
if magic[:2] == b'\x1f\x8b':
    with gzip.open(guest/'ramdisk.img', 'rb') as stream:
        ramdisk = stream.read(64*1024**2+1)
elif magic in (b'\x02\x21\x4c\x18', b'\x04\x22\x4d\x18'):
    with subprocess.Popen(['lz4', '-d', '-c', str(guest/'ramdisk.img')], stdout=subprocess.PIPE) as unpacker:
        ramdisk = unpacker.stdout.read(64*1024**2+1)
        if len(ramdisk) > 64*1024**2: unpacker.kill()
        if unpacker.wait(timeout=10): raise ValueError('Ramdisk decompression failed')
else:
    with (guest/'ramdisk.img').open('rb') as stream: ramdisk = stream.read(64*1024**2+1)
if len(ramdisk) > 64*1024**2: raise ValueError('Oversized ramdisk')
position = 0
fstabs = {}
while position+110 <= len(ramdisk):
    header = ramdisk[position:position+110]
    if header[:6] not in (b'070701', b'070702'): break
    size, namesize = int(header[54:62], 16), int(header[94:102], 16)
    name = ramdisk[position+110:position+110+namesize-1].decode('utf-8', errors='replace')
    data_at = (position+110+namesize+3)&~3
    if 'fstab' in name and size < 65536:
        fstabs[name] = ramdisk[data_at:data_at+size].decode('utf-8', errors='replace')
    position = (data_at+size+3)&~3
    if name == 'TRAILER!!!': break
(out/'arm64-fstabs.json').write_text(json.dumps(fstabs, indent=2)+'\n')

# The SDK archive has no metadata/data disk. Create only regular-file virtual
# storage; retain first-stage policy and supplied system/vendor bytes unchanged.
metadata = guest/'metadata-gpt.img'
with metadata.open('xb') as target: target.truncate(64*1024**2)
subprocess.run(['sgdisk', '--clear', '--new=1:2048:129023', '--typecode=1:8300',
                '--change-name=1:metadata', str(metadata)], check=True, timeout=20)
subprocess.run(['mkfs.ext4', '-F', '-b', '4096', '-E', 'offset=1048576',
                str(metadata), '15872'], check=True, timeout=30)
userdata = guest/'userdata-raw.img'
with userdata.open('xb') as target: target.truncate(2*1024**3)
subprocess.run(['mkfs.ext4', '-F', '-b', '4096', '-O', 'encrypt,casefold',
                '-E', 'encoding=utf8', str(userdata)], check=True, timeout=30)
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
        'androidboot.selinux=enforcing androidboot.console=ttyAMA0 '
        'androidboot.boot_devices=a003600.virtio_mmio,a003800.virtio_mmio,a003a00.virtio_mmio,a003c00.virtio_mmio']
for name in ('system.img', 'vendor.img', 'userdata.img'):
    path = guest/name
    if not path.exists(): continue
    with path.open('rb') as stream: sparse = stream.read(4) == b'\x3a\xff\x26\xed'
    if sparse:
        raw = guest/(name+'.raw')
        subprocess.run(['simg2img', str(path), str(raw)], check=True, timeout=180)
        path = raw
    # Observed generic-QEMU DT probe order is ascending transport address:
    # system=vda (27), vendor=vdb (28), raw userdata=vdc (29), metadata=vdd (30).
    drive, bus = ('system', 27) if name == 'system.img' else ('vendor', 28)
    args.extend(['-drive', f'file={path},format=raw,if=none,id={drive},readonly=on',
                 '-device', f'virtio-blk-device,drive={drive},bus=virtio-mmio-bus.{bus}'])
for drive, path, bus in (('metadata', metadata, 30), ('userdata', userdata, 29)):
    args.extend(['-drive', f'file={path},format=raw,if=none,id={drive}',
                 '-device', f'virtio-blk-device,drive={drive},bus=virtio-mmio-bus.{bus}'])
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
inventory = json.loads((out/'arm64-guest-inventory.json').read_text())
for name in ('kernel-ranchu', 'ramdisk.img', 'system.img', 'vendor.img'):
    digest = hashlib.sha256()
    with (guest/name).open('rb') as stream:
        while block := stream.read(1024*1024): digest.update(block)
    if digest.hexdigest() != inventory['files'][name]['sha256']:
        raise ValueError('Supplied guest asset changed: '+name)
report['supplied_assets_unchanged'] = True
report['private_writable_storage'] = ['metadata-gpt.img', 'userdata-raw.img']
report['init_first_stage_observed'] = 'init first stage started!' in text
report['init_second_stage_observed'] = 'init second stage started!' in text
report['apexd_failed'] = 'apexd-failed' in text
(out/'arm64-attempt.json').write_text(json.dumps(report, indent=2)+'\n')
print(json.dumps(report))
