#!/usr/bin/env python3
"""Capture QEMU scanout losslessly; UI operations are real virtual input."""
from pathlib import Path
from PIL import Image, ImageStat
import hashlib
import json
import os
import socket
import subprocess
import time

out = Path('/out/screenshots')
out.mkdir()
disk = Path('/out/screenshot-root.ext4')
def sha(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        while data := stream.read(1048576): digest.update(data)
    return digest.hexdigest()
before = sha(disk)
command = ['qemu-system-aarch64','-machine','virt','-cpu','max','-accel','tcg',
           '-smp','2','-m','1536','-display','none','-serial','stdio','-monitor','none',
           '-nic','none','-no-reboot','-qmp','unix:/out/qmp.sock,server=on,wait=off',
           '-device','virtio-gpu-pci,xres=1920,yres=1080',
           '-device','virtio-keyboard-pci','-device','virtio-tablet-pci',
           '-drive',f'file={disk},format=raw,if=virtio,snapshot=on',
           '-kernel',os.environ['JR_CAPTURE_KERNEL'],'-initrd',os.environ['JR_CAPTURE_INITRD'],
           '-append','root=/dev/vda rw console=tty0 console=ttyAMA0']
log = (out/'boot.log').open('wb')
process = subprocess.Popen(command,stdout=log,stderr=log)
started = time.monotonic()
client = socket.socket(socket.AF_UNIX)
client.settimeout(20)
for _ in range(100):
    try:
        client.connect('/out/qmp.sock'); break
    except (FileNotFoundError,ConnectionRefusedError):
        if process.poll() is not None: raise RuntimeError('QEMU exited before QMP')
        time.sleep(.1)
wire = client.makefile('rwb', buffering=0)
json.loads(wire.readline())
sequence = 0
def qmp(execute, arguments=None):
    global sequence
    sequence += 1
    wire.write((json.dumps(dict(execute=execute,arguments=arguments or {},id=sequence))+'\n').encode())
    while True:
        result = json.loads(wire.readline())
        if result.get('id') == sequence:
            if 'error' in result: raise RuntimeError(result['error'])
            return result.get('return')
qmp('qmp_capabilities')
captures = []
def shot(name, description):
    raw = Path('/out/frame.ppm')
    qmp('screendump',{'filename':str(raw)})
    with Image.open(raw) as frame:
        frame.save(out/name,format='PNG')
        size = frame.size
    captures.append({'file':name,'size':size,'description':description,
                     'elapsed_seconds':time.monotonic()-started,'sha256':sha(out/name)})
    return size
def key(combo):
    qmp('human-monitor-command',{'command-line':'sendkey '+combo})
    time.sleep(.35)
def click(x,y,button='left'):
    events = [{'type':'abs','data':{'axis':'x','value':round(x/1920*32767)}},
              {'type':'abs','data':{'axis':'y','value':round(y/1080*32767)}}]
    qmp('input-send-event',{'events':events})
    qmp('input-send-event',{'events':[{'type':'btn','data':{'down':True,'button':button}}]})
    time.sleep(.15)
    qmp('input-send-event',{'events':[{'type':'btn','data':{'down':False,'button':button}}]})
    time.sleep(1)

try:
    # Keep chronological boot observations rather than fabricate a splash.
    boot_saved = False
    for _ in range(100):
        if process.poll() is not None: raise RuntimeError('Guest exited during boot')
        raw = Path('/out/frame.ppm')
        qmp('screendump',{'filename':str(raw)})
        with Image.open(raw) as frame:
            brightness = sum(ImageStat.Stat(frame).mean)/3
            visible = frame.getbbox() is not None
        serial = (out/'boot.log').read_text(errors='replace')
        if visible and not boot_saved and brightness < 80:
            shot('01-boot-screen.png','First nonblank QEMU boot scanout; no custom splash injected')
            boot_saved = True
        if 'Reached target graphical.target' in serial or 'Reached target Graphical Interface' in serial:
            break
        time.sleep(.5)
    time.sleep(30)
    if not boot_saved:
        shot('01-boot-screen.png','First available boot/display scanout; dedicated JR splash not implemented')
    shot('02-jr-desktop.png','Actual native JR desktop in Openbox, unchanged source')
    # Desktop menu: invoke the supplied Openbox root menu outside the JR window.
    click(70,850,'right')
    shot('03-application-menu.png','Actual Openbox application/context menu supplied by this session')
    key('esc')
    # Maximize the existing JR window; no application code or screen scaling.
    click(940,520)
    key('alt-f10')
    time.sleep(2)
    click(1860,53)
    key('tab'); key('tab'); key('spc')
    time.sleep(2)
    shot('04-system-page.png','Actual System information page; a full settings app is not implemented')
    click(1860,53)
    time.sleep(1)
    shot('05-try-install.png','Actual Home page containing Try JR OS / Install JR OS controls')
    for _ in range(5): key('tab')
    key('spc')
    time.sleep(5)
    shot('06-graphical-installer.png','Actual image-file installer opened by its desktop control; no write initiated')
    qmp('system_powerdown')
    try: process.wait(timeout=40)
    except subprocess.TimeoutExpired:
        qmp('quit'); process.wait(timeout=10)
finally:
    if process.poll() is None:
        process.terminate(); process.wait(timeout=10)
    wire.close(); client.close(); log.close()

after = sha(disk)
assert before == after, 'Snapshot boot altered the backing file'
manifest = {'os_source':'d04a1671bb01f49cf464329c7fbaa5b8a213d628',
            'scope':'Actual current JR ARM64 userspace under QEMU virt, Debian generic ARM64 virtual-test kernel; not MT8189 firmware boot',
            'kernel':os.environ['JR_CAPTURE_KERNEL'], 'qemu_command':command,
            'captures':captures,'backing_disk_unchanged':before==after,
            'rootfs_sha256':sha(Path('/out/jr-os-lite-arm64.tar.gz')),
            'pixel_processing':'QMP raw PPM to lossless PNG only; no resizing, cropping, overlays or mockups',
            'test_fixture':'Same locked jr-test autologin used by existing QEMU tests; disposable image, production archive/source unchanged',
            'android_started':False,'physical_hardware_accessed':False}
(out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps(manifest,indent=2),flush=True)
